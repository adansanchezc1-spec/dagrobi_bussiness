"""Unit tests for the Unified Hub BFF (Skill 04 - CONTROL)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from portal.bff.adapters.github_crm_adapter import GitHubCrmAdapter
from portal.bff.adapters.jira_cloud_adapter import JiraCloudAdapter
from portal.bff.auth import HubAuthStore
from portal.bff.config import BffSettings
from portal.bff.main import create_app


class PortalBffUnitTests(unittest.TestCase):
    def test_settings_configured_flags(self) -> None:
        empty = BffSettings("", "owner/repo", "", "", "", "CRM", "Tarea")
        self.assertFalse(empty.github_configured)
        self.assertFalse(empty.jira_configured)

        ready = BffSettings(
            "gh-token",
            "adansanchezc1-spec/dagrobi_bussiness",
            "https://dagrobi.atlassian.net",
            "statsfirmco@gmail.com",
            "jira-token",
            "CRM",
            "Tarea",
        )
        self.assertTrue(ready.github_configured)
        self.assertTrue(ready.jira_configured)

    def test_github_crm_adapter_builds_prefixed_issue(self) -> None:
        adapter = GitHubCrmAdapter("fake-token", "adansanchezc1-spec/dagrobi_bussiness")
        adapter._request = MagicMock(
            return_value={
                "number": 42,
                "title": "[DEAL] [STATSFIRMCO] Corabastos — S6 Software",
                "html_url": "https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues/42",
            }
        )
        created = adapter.create_crm_issue(
            issue_type="crm:lead",
            unit="STATSFIRMCO",
            company="Corabastos",
            subject="S6 Software",
            body="Demo solicitada",
            sync_jira=True,
        )
        self.assertEqual(created["number"], 42)
        self.assertIn("sync:jira", created["labels"])
        self.assertIn("stage:new", created["labels"])

    def test_jira_cloud_adapter_formats_adf_and_creates_issue(self) -> None:
        adapter = JiraCloudAdapter(
            base_url="https://dagrobi.atlassian.net",
            user_email="statsfirmco@gmail.com",
            api_token="fake-token",
            project_key="CRM",
            issue_type="Tarea",
        )
        adf = adapter.to_adf("Linea A\n\nLinea B")
        self.assertEqual(adf["type"], "doc")
        self.assertEqual(len(adf["content"]), 2)

        adapter._request = MagicMock(return_value={"key": "CRM-9"})
        res = adapter.create_issue(
            summary="[STATSFIRMCO] S6 Entrega",
            description="Alcance técnico",
            labels=["dagrobi", "s6"],
        )
        self.assertEqual(res["key"], "CRM-9")
        self.assertEqual(res["url"], "https://dagrobi.atlassian.net/browse/CRM-9")

        adapter._request = MagicMock(
            return_value={"transitions": [{"id": "21", "name": "En curso"}, {"id": "31", "name": "Listo"}]}
        )
        transitions = adapter.get_transitions("CRM-9")
        self.assertEqual(len(transitions), 2)
        self.assertEqual(transitions[0]["name"], "En curso")

        adapter._request = MagicMock(return_value={})
        moved = adapter.transition_issue("CRM-9", "31")
        self.assertEqual(moved["status"], "transitioned")

    def test_fastapi_app_mounts_routes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = HubAuthStore(Path(tmp) / "test_auth.sqlite", secret_key="a" * 40)
            app = create_app(
                BffSettings("", "owner/repo", "", "", "", "CRM", "Tarea"),
                auth_store=store,
            )
            paths = {route.path for route in app.routes}
            self.assertIn("/admin-api/health", paths)
            self.assertIn("/admin-api/auth/bootstrap", paths)
            self.assertIn("/admin-api/auth/login", paths)
            self.assertIn("/admin-api/auth/users", paths)
            self.assertIn("/admin-api/status", paths)
            self.assertIn("/admin-api/crm/issues", paths)
            self.assertIn("/admin-api/jira/issues", paths)
            self.assertIn("/admin-api/jira/issues/{issue_key}/transitions", paths)

    def test_auth_store_bootstrap_rbac_and_revocation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = HubAuthStore(Path(tmp) / "auth.sqlite", secret_key="s" * 40)
            self.assertFalse(store.has_any_users())

            admin = store.bootstrap_admin(
                full_name="Adan Sanchez",
                email="admin@dagrobi.com",
                password="StrongPassword#2026",
            )
            self.assertEqual(admin["role"], "ADMIN")
            self.assertTrue(store.has_any_users())

            # Second bootstrap MUST be blocked
            with self.assertRaises(PermissionError):
                store.bootstrap_admin(
                    full_name="Otro",
                    email="otro@dagrobi.com",
                    password="StrongPassword#2026",
                )

            user, token = store.authenticate("admin@dagrobi.com", "StrongPassword#2026")
            self.assertTrue(user.has_permission("users:manage"))
            self.assertIsNotNone(store.verify_token(token))

            # Wrong password fails
            with self.assertRaises(PermissionError):
                store.authenticate("admin@dagrobi.com", "WrongPass123")

            # AUDITOR cannot manage users or write CRM/Jira
            auditor = store.create_user(
                full_name="Auditor Interno",
                email="auditor@dagrobi.com",
                password="AuditPassword#2026",
                role="AUDITOR",
            )
            aud_user, aud_token = store.authenticate("auditor@dagrobi.com", "AuditPassword#2026")
            self.assertFalse(aud_user.has_permission("users:manage"))
            self.assertFalse(aud_user.has_permission("crm:write"))
            self.assertTrue(aud_user.has_permission("legal:read"))

            # Deactivating user immediately invalidates token (POL-03)
            store.set_user_active(auditor["id"], False)
            self.assertIsNone(store.verify_token(aud_token))

    def test_auth_store_json_persistence_survives_restart(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            json_path = Path(tmp) / "hub_users.json"
            secret = "k" * 64

            store1 = HubAuthStore(json_path, secret_key=secret)
            self.assertFalse(store1.has_any_users())
            admin = store1.bootstrap_admin(
                full_name="Adan Sanchez",
                email="admin@dagrobi.com",
                password="StrongPassword#2026",
            )
            self.assertEqual(admin["role"], "ADMIN")
            _, token = store1.authenticate("admin@dagrobi.com", "StrongPassword#2026")

            # Simulate Cloud Run container restart / new revision with same mounted JSON & secret
            store2 = HubAuthStore(json_path, secret_key=secret)
            self.assertTrue(store2.has_any_users())
            verified = store2.verify_token(token)
            self.assertIsNotNone(verified)
            assert verified is not None
            self.assertEqual(verified.role, "ADMIN")

            # Revocation persists on JSON backend as well
            user2 = store2.create_user(
                full_name="Finanzas",
                email="finanzas@dagrobi.com",
                password="StrongPassword#2026",
                role="FINANZAS",
            )
            _, tok2 = store2.authenticate("finanzas@dagrobi.com", "StrongPassword#2026")
            store2.set_user_active(user2["id"], False)
            self.assertIsNone(store2.verify_token(tok2))

    def test_v3_crm_isolation_bpmn_roles_pancha_hitl_and_compliance(self) -> None:
        from portal.bff.adapters.compliance_monitor import ComplianceMonitor
        from portal.bff.adapters.pancha_ai_adapter import DeepSeekLlmAdapter, PanchaOrchestrator

        # 1. GitHub CRM strictly filters out non-CRM technical issues
        gh = GitHubCrmAdapter("fake", "adansanchezc1-spec/dagrobi_bussiness")
        gh._request = MagicMock(
            return_value=[
                {"number": 1, "title": "Fix CSS", "state": "open", "labels": [{"name": "bug"}], "html_url": "u1"},
                {"number": 2, "title": "[DEAL] Agro", "state": "open", "labels": [{"name": "crm:lead"}], "html_url": "u2"},
            ]
        )
        crm_only = gh.list_issues(crm_only=True)
        self.assertEqual(len(crm_only), 1)
        self.assertEqual(crm_only[0]["number"], 2)

        # 2. 8 BPMN roles enforce area & permissions
        with tempfile.TemporaryDirectory() as tmp:
            store = HubAuthStore(Path(tmp) / "bpmn.sqlite", secret_key="b" * 40)
            store.create_user(full_name="Laura", email="da@dagrobi.com", password="StrongPassword#2026", role="DA")
            store.create_user(full_name="Mateo", email="do@dagrobi.com", password="StrongPassword#2026", role="DO")
            da_user, _ = store.authenticate("da@dagrobi.com", "StrongPassword#2026")
            do_user, _ = store.authenticate("do@dagrobi.com", "StrongPassword#2026")
            self.assertEqual(da_user.area, "Dirección Comercial")
            self.assertTrue(da_user.has_permission("crm:write"))
            self.assertFalse(da_user.has_permission("legal:read"))
            self.assertTrue(do_user.has_permission("jira:write"))
            self.assertTrue(do_user.has_permission("linear:write"))

        # 3. Pancha AI Business enforces Human-in-the-Loop approval
        pancha = PanchaOrchestrator(DeepSeekLlmAdapter(api_key="", base_url="https://api.deepseek.com/v1"))
        reply = pancha.handle_prompt(
            user_email="dir@dagrobi.com",
            user_role="DIR",
            user_area="Dirección General",
            message="Crea una tarea en Jira DAG para revisar Wompi",
        )
        self.assertTrue(reply["requires_approval"])
        action_id = reply["pending_action"]["action_id"]
        self.assertEqual(reply["pending_action"]["payload"]["project_key"], "DAG")

        approved = pancha.approve_action(
            action_id=action_id,
            approver_email="dir@dagrobi.com",
            executor=lambda a: {"key": "DAG-99"},
        )
        self.assertEqual(approved["status"], "APPROVED_AND_EXECUTED")
        self.assertEqual(approved["result"]["key"], "DAG-99")

        # 4. LLM automatic fallback (gemini-2.5-pro -> gemini-2.5-flash)
        llm = DeepSeekLlmAdapter(
            api_key="AIzaFakeRealLengthKey12345",
            base_url="https://generativelanguage.googleapis.com/v1beta/openai",
            model="gemini-2.5-pro",
            fallback_model="gemini-2.5-flash",
        )
        llm._invoke_model = MagicMock(
            side_effect=[
                RuntimeError("HTTP 429 Quota Exceeded"),
                {"choices": [{"message": {"content": "Respuesta desde Gemini Flash"}}]},
            ]
        )
        fb_answer = llm.chat("sys", "hola")
        self.assertEqual(fb_answer, "Respuesta desde Gemini Flash")
        self.assertEqual(llm._invoke_model.call_count, 2)

        # 5. Compliance monitor catches unassigned/stale Jira and unreviewed GitHub PR
        jira_alerts = ComplianceMonitor.evaluate_jira_issues(
            [{"key": "DAG-5", "project_key": "DAG", "summary": "Test", "status": "En curso", "assignee": "Sin asignar", "updated": "2020-01-01T00:00:00Z", "url": "u"}]
        )
        self.assertEqual(len(jira_alerts), 2)
        pr_alerts = ComplianceMonitor.evaluate_github_prs(
            [{"number": 42, "title": "Feat", "draft": False, "user": "dev", "requested_reviewers": [], "updated_at": "2020-01-01T00:00:00Z", "html_url": "u"}]
        )
        self.assertEqual(len(pr_alerts), 2)

        # 5. New FastAPI v3.1 routes are mounted
        with tempfile.TemporaryDirectory() as tmp:
            store = HubAuthStore(Path(tmp) / "routes.sqlite", secret_key="r" * 40)
            app = create_app(BffSettings("", "owner/repo", "", "", "", "CRM", "Tarea"), auth_store=store)
            paths = {route.path for route in app.routes}
            for expected in (
                "/admin-api/dashboard/deliverables",
                "/admin-api/jira/projects",
                "/admin-api/linear/teams",
                "/admin-api/linear/issues",
                "/admin-api/meta/overview",
                "/admin-api/meta/posts",
                "/admin-api/meta/whatsapp",
                "/admin-api/mail/messages",
                "/admin-api/mail/send",
                "/admin-api/alerts/compliance",
                "/admin-api/pancha/chat",
                "/admin-api/pancha/actions/{action_id}/approve",
                "/admin-api/documents",
                "/admin-api/documents/{doc_id}",
                "/admin-api/documents/{doc_id}/export-docx",
                "/admin-api/wompi/config",
                "/admin-api/wompi/checkout-session",
            ):
                self.assertIn(expected, paths)

        # 6. MetaBusinessAdapter parses page, IG & publish responses
        from portal.bff.adapters.meta_business_adapter import MetaBusinessAdapter
        meta = MetaBusinessAdapter(access_token="tok", page_id="12345", ad_account_id="act_999")
        meta._request = MagicMock(
            return_value={
                "id": "12345",
                "name": "DagroBI Oficial",
                "followers_count": 450,
                "instagram_business_account": {"id": "777"},
            }
        )
        profile = meta.get_page_profile()
        self.assertEqual(profile["name"], "DagroBI Oficial")
        self.assertEqual(profile["ig_business_id"], "777")

    def test_document_editor_adapter_crud_security_and_docx_export(self) -> None:
        from portal.bff.adapters.document_editor_adapter import DocumentEditorAdapter

        with tempfile.TemporaryDirectory() as tmp:
            adapter = DocumentEditorAdapter(storage_dir=Path(tmp) / "editable_docs")
            docs = adapter.list_documents()
            self.assertGreaterEqual(len(docs), 8)

            prop = adapter.get_document("propuesta-comercial")
            self.assertIn("StatsolBI", prop["subtitle"])

            updated = adapter.save_document(
                "propuesta-comercial",
                {
                    **prop,
                    "title": "Propuesta Comercial Actualizada StatsolBI",
                    "version": "2.1",
                },
                updated_by="admin@statsolbi.com",
            )
            self.assertEqual(updated["title"], "Propuesta Comercial Actualizada StatsolBI")
            self.assertEqual(updated["updated_by"], "admin@statsolbi.com")

            filename, raw_docx = adapter.render_docx("propuesta-comercial")
            self.assertTrue(filename.endswith("_StatsolBI.docx"))
            # Valid OOXML ZIP header ("PK")
            self.assertTrue(raw_docx.startswith(b"PK"))
            self.assertGreater(len(raw_docx), 2000)

            # OWASP Path Traversal rejection
            with self.assertRaises(ValueError):
                adapter.get_document("../secret")
            with self.assertRaises(ValueError):
                adapter.get_document("..\\windows\\system32")

    def test_wompi_checkout_adapter_matches_official_sha256_integrity_spec(self) -> None:
        from portal.bff.adapters.wompi_checkout_adapter import (
            WompiCheckoutAdapter,
            compute_wompi_integrity_signature,
        )

        # Official Wompi Colombia documentation test vector:
        sig = compute_wompi_integrity_signature(
            reference="sk8-438k4-xmxm392-sn2m",
            amount_in_cents=2490000,
            currency="COP",
            integrity_secret="prod_integrity_Z5mMke9x0k8gpErbDqwrJXMqsI6SFli6",
        )
        self.assertEqual(sig, "37c8407747e595535433ef8f6a811d853cd943046624a0ec04662b17bbf33bf5")

        adapter = WompiCheckoutAdapter(
            public_key="pub_test_Q5yDA9xoKdePzhSGeVe9HAez7HgGORGf",
            integrity_secret="test_integrity_secret123",
            default_redirect_url="https://dagrobi.com/gracias",
        )
        self.assertTrue(adapter.configured)
        self.assertEqual(adapter.environment, "sandbox")

        session = adapter.create_checkout_session(
            reference="CONT-2026-0001-AB12",
            amount_in_cents=111000000,  # $1.110.000 COP exact
            customer_email="pagos@cliente.co",
            customer_name="Cliente B2B S.A.S.",
            customer_nit="900.123.456-8",
        )
        self.assertEqual(session["amount_in_cents"], 111000000)
        self.assertIn("amount-in-cents=111000000", session["checkout_url"])
        self.assertIn("signature%3Aintegrity=", session["checkout_url"])
        self.assertNotIn("test_integrity_secret123", str(session))

    def test_jira_sales_rbac_and_transitions_support_inline_state_moves(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = HubAuthStore(Path(tmp) / "sales_rbac.sqlite", secret_key="s" * 40)
            store.bootstrap_admin(full_name="Admin", email="admin@statsolbi.com", password="Password123!")
            store.create_user(full_name="Ventas DA", email="ventas@statsolbi.com", password="Password123!", role="DA")
            da_user, _ = store.authenticate("ventas@statsolbi.com", "Password123!")
            self.assertTrue(da_user.has_permission("jira:read"))
            self.assertTrue(da_user.has_permission("jira:write"))

        adapter = JiraCloudAdapter(
            base_url="https://dagrobi.atlassian.net",
            user_email="test@statsolbi.com",
            api_token="tok",
            project_key="CRM",
            issue_type="Tarea",
            engineering_project_key="DAG",
        )
        adapter._request = MagicMock(
            side_effect=[
                {"transitions": [{"id": "21", "name": "En curso", "to": {"name": "En curso"}}]},
                {},
            ]
        )
        transitions = adapter.get_transitions("CRM-4")
        self.assertEqual(transitions, [{"id": "21", "name": "En curso", "to_status": "En curso"}])
        moved = adapter.transition_issue("CRM-4", "21")
        self.assertEqual(moved["status"], "transitioned")


if __name__ == "__main__":
    unittest.main()
