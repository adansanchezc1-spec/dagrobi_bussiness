"""Unit tests for the Unified Hub BFF (Skill 04 - CONTROL)."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from portal.bff.adapters.github_crm_adapter import GitHubCrmAdapter
from portal.bff.adapters.jira_cloud_adapter import JiraCloudAdapter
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
        app = create_app(BffSettings("", "owner/repo", "", "", "", "CRM", "Tarea"))
        paths = {route.path for route in app.routes}
        self.assertIn("/admin-api/health", paths)
        self.assertIn("/admin-api/status", paths)
        self.assertIn("/admin-api/crm/issues", paths)
        self.assertIn("/admin-api/jira/issues", paths)
        self.assertIn("/admin-api/jira/issues/{issue_key}/transitions", paths)


if __name__ == "__main__":
    unittest.main()
