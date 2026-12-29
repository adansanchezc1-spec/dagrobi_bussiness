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
            self.assertTrue(da_user.has_permission("legal:read"))
            self.assertFalse(do_user.has_permission("legal:read"))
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
                "/admin-api/pancha/fill-document",
                "/admin-api/pancha/actions/{action_id}/approve",
                "/admin-api/documents",
                "/admin-api/documents/lead-close-package",
                "/admin-api/documents/{doc_id}",
                "/admin-api/documents/{doc_id}/render-lead-docx",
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

    def test_pancha_fills_document_template_from_uploaded_source(self) -> None:
        import io
        import json
        from unittest.mock import patch

        from docx import Document
        from fastapi.testclient import TestClient

        from portal.bff.adapters.document_editor_adapter import DocumentEditorAdapter
        from portal.bff.adapters.pancha_ai_adapter import (
            DeepSeekLlmAdapter,
            PanchaOrchestrator,
            extract_document_text,
        )

        docx_buffer = io.BytesIO()
        docx = Document()
        docx.add_paragraph("Cliente: Agro S.A.S.")
        docx.add_paragraph("Proyecto: Implementación de analítica")
        docx.save(docx_buffer)
        extracted_text = extract_document_text("soporte.docx", docx_buffer.getvalue())
        self.assertIn("Agro S.A.S.", extracted_text)
        self.assertIn("Implementación de analítica", extracted_text)
        with self.assertRaisesRegex(ValueError, "Formato no compatible"):
            extract_document_text("soporte.exe", b"contenido")

        llm = DeepSeekLlmAdapter(api_key="AIzaFakeRealLengthKey12345")
        llm._invoke_model = MagicMock(
            return_value={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {"variables": {"cliente_razon_social": "Agro S.A.S.", "cliente_nit": ""}}
                            )
                        }
                    }
                ]
            }
        )
        orchestrator = PanchaOrchestrator(llm)
        result = orchestrator.fill_document_variables(
            document={
                "title": "Contrato",
                "variables": {
                    "cliente_razon_social": "",
                    "cliente_nit": "",
                    "cliente_ciudad": "Bogotá D.C.",
                },
            },
            source_text=extracted_text,
        )
        self.assertEqual(result["variables"], {"cliente_razon_social": "Agro S.A.S."})
        self.assertEqual(result["unfilled"], ["cliente_nit"])

        with tempfile.TemporaryDirectory() as tmp:
            store = HubAuthStore(Path(tmp) / "pancha.sqlite", secret_key="p" * 40)
            store.bootstrap_admin(full_name="Admin", email="admin@dagrobi.com", password="StrongPassword#2026")
            _, token = store.authenticate("admin@dagrobi.com", "StrongPassword#2026")
            store.create_user(
                full_name="Procesos",
                email="pf@dagrobi.com",
                password="StrongPassword#2026",
                role="PF",
            )
            _, pf_token = store.authenticate("pf@dagrobi.com", "StrongPassword#2026")
            app = create_app(
                BffSettings(
                    "", "owner/repo", "", "", "", "CRM", "Tarea",
                    llm_api_key="AIzaFakeRealLengthKey12345",
                ),
                auth_store=store,
                doc_editor=DocumentEditorAdapter(storage_dir=Path(tmp) / "docs"),
            )
            client = TestClient(app)
            route = "/admin-api/pancha/fill-document"
            headers = {"Authorization": f"Bearer {token}"}
            form_data = {"doc_id": "carta-proyecto", "external_processing_confirmed": "false"}
            with patch.object(
                PanchaOrchestrator,
                "fill_document_variables",
                return_value={"variables": {"cliente_razon_social": "Agro S.A.S."}, "unfilled": []},
            ) as fill_mock:
                rejected = client.post(
                    route,
                    headers=headers,
                    data=form_data,
                    files={"file": ("soporte.txt", b"Cliente: Agro S.A.S.", "text/plain")},
                )
                self.assertEqual(rejected.status_code, 400)
                fill_mock.assert_not_called()

                accepted = client.post(
                    route,
                    headers=headers,
                    data={**form_data, "external_processing_confirmed": "true"},
                    files={"file": ("soporte.txt", b"Cliente: Agro S.A.S.", "text/plain")},
                )
            self.assertEqual(accepted.status_code, 200, accepted.text)
            self.assertEqual(accepted.json()["variables"], {"cliente_razon_social": "Agro S.A.S."})
            self.assertEqual(fill_mock.call_args.kwargs["source_text"], "Cliente: Agro S.A.S.")
            self.assertEqual(fill_mock.call_args.kwargs["document"]["id"], "carta-proyecto")
            denied = client.post(
                route,
                headers={"Authorization": f"Bearer {pf_token}"},
                data={**form_data, "external_processing_confirmed": "true"},
                files={"file": ("soporte.txt", b"Cliente: Agro S.A.S.", "text/plain")},
            )
            self.assertEqual(denied.status_code, 403)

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

    def test_v3_standard_16_legal_templates_carta_proyecto_and_lead_close_zip(self) -> None:
        import io
        import json
        import zipfile
        from fastapi.testclient import TestClient
        from portal.bff.adapters.document_editor_adapter import (
            CATALOG_ORDER,
            DocumentEditorAdapter,
            compute_lead_financials,
        )

        # 1. Exact Colombian billing formula: Base + 10% ReteFuente + 1% ReteICA (+0% IVA <= $54M)
        fin = compute_lead_financials(valor_base_cop=4_000_000, descuento_pct=0, excede_umbral_iva_54m=False)
        self.assertEqual(fin["valor_neto_num"], 4_000_000)
        self.assertEqual(fin["retefuente_10_num"], 400_000)
        self.assertEqual(fin["reteica_1_num"], 40_000)
        self.assertEqual(fin["iva_num"], 0)
        self.assertEqual(fin["valor_total_num"], 4_440_000)

        fin_iva = compute_lead_financials(valor_base_cop=4_000_000, descuento_pct=0, excede_umbral_iva_54m=True)
        self.assertEqual(fin_iva["iva_num"], 760_000)
        self.assertEqual(fin_iva["valor_total_num"], 5_200_000)

        with tempfile.TemporaryDirectory() as tmp:
            storage = Path(tmp) / "docs_v3"
            storage.mkdir(parents=True, exist_ok=True)
            # Simulate stale v2.0 template in storage_dir that should auto-upgrade to v3.0
            (storage / "contrato-b2b.json").write_text(
                json.dumps({"id": "contrato-b2b", "version": "2.0", "title": "Old stub", "sections": []}),
                encoding="utf-8",
            )

            adapter = DocumentEditorAdapter(storage_dir=storage)
            catalog = adapter.list_documents()
            self.assertEqual(len(catalog), 16)
            self.assertEqual(catalog[0]["id"], "carta-proyecto")

            # Verify all 16 templates exist, upgraded to v3.0, include Ley 1581 data protection, zero legacy brand
            for doc_id in CATALOG_ORDER:
                doc = adapter.get_document(doc_id)
                raw = json.dumps(doc, ensure_ascii=False)
                self.assertEqual(doc["version"], "3.0", f"{doc_id} must be v3.0")
                self.assertGreaterEqual(len(doc["sections"]), 3, f"{doc_id} must have detailed sections")
                self.assertIn("1581", raw, f"{doc_id} must reference Ley 1581 de 2012 data protection")
                self.assertNotIn("StatsFirmCo", raw, f"{doc_id} must not reference legacy brand")

            # Verify Carta de Proyecto has 11 sections (Charter + PDCO + RACI + Riesgos + Ley 1581 + Ley 527)
            charter = adapter.get_document("carta-proyecto")
            self.assertEqual(len(charter["sections"]), 11)

            # 2. Test HTTP endpoints for Lead-Closing ZIP bundle and single Charter .docx
            store = HubAuthStore(Path(tmp) / "auth.sqlite", secret_key="z" * 48)
            store.bootstrap_admin(full_name="Adan", email="admin@statsolbi.com", password="Password123!")
            store.create_user(full_name="Comercial DA", email="da@statsolbi.com", password="Password123!", role="DA")
            _, da_token = store.authenticate("da@statsolbi.com", "Password123!")

            app = create_app(
                BffSettings("", "owner/repo", "", "", "", "CRM", "Tarea"),
                auth_store=store,
                doc_editor=adapter,
            )
            client = TestClient(app)
            lead_payload = {
                "codigo_contable": "CRM-4",
                "unidad_negocio": "StatsolBI",
                "cliente_razon_social": "Advanced Gear S.A.S.",
                "cliente_nit": "901.555.888-1",
                "cliente_ciudad": "Bogotá D.C.",
                "cliente_representante": "Carlos Andrés Mejía",
                "cliente_cargo": "Gerente General",
                "cliente_documento_rep": "C.C. 80.111.222",
                "cliente_correo": "gerencia@advancedgear.co",
                "proyecto_nombre": "Plataforma Centralizada ERP & BI Advanced Gear",
                "servicios_codigos": "S6 · Ingeniería de Software a la Medida",
                "plazo_semanas": "10 semanas",
                "valor_base_cop": 4_440_000,
                "descuento_pct": 0,
            }

            # Single Charter .docx endpoint
            single_res = client.post(
                "/admin-api/documents/carta-proyecto/render-lead-docx",
                headers={"Authorization": f"Bearer {da_token}"},
                json=lead_payload,
            )
            self.assertEqual(single_res.status_code, 200)
            self.assertTrue(single_res.content.startswith(b"PK"))
            self.assertIn("01_Carta_de_Proyecto_Project_Charter", single_res.headers.get("Content-Disposition", ""))

            # Complete Lead-Closing ZIP package endpoint
            zip_res = client.post(
                "/admin-api/documents/lead-close-package",
                headers={"Authorization": f"Bearer {da_token}"},
                json=lead_payload,
            )
            self.assertEqual(zip_res.status_code, 200)
            self.assertEqual(zip_res.headers["content-type"], "application/zip")
            self.assertEqual(zip_res.headers.get("X-Documents-Count"), "10")

            with zipfile.ZipFile(io.BytesIO(zip_res.content), "r") as zf:
                names = zf.namelist()
                self.assertIn("00_MANIFIESTO_LEGAL_SHA256.json", names)
                self.assertIn("00_RESUMEN_EXPEDIENTE_CIERRE.txt", names)
                docx_files = [n for n in names if n.endswith(".docx")]
                self.assertEqual(len(docx_files), 10)
                self.assertTrue(any(n.startswith("01_Carta_de_Proyecto_Project_Charter") for n in docx_files))
                manifest_data = json.loads(zf.read("00_MANIFIESTO_LEGAL_SHA256.json").decode("utf-8"))
                self.assertEqual(manifest_data["cliente"]["razon_social"], "Advanced Gear S.A.S.")
                self.assertEqual(manifest_data["liquidacion_tributaria"]["valor_total_facturado"], "$4.928.400 COP")


if __name__ == "__main__":
    unittest.main()
