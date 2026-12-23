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


if __name__ == "__main__":
    unittest.main()
