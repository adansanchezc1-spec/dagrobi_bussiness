"""Unit tests for GitHub CRM <-> Jira Cloud sync adapter (Skill 04 - CONTROL)."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from scripts.jira_sync import JiraClient, extract_jira_key, load_jira_config


class JiraSyncUnitTests(unittest.TestCase):
    def test_extract_jira_key_present(self) -> None:
        self.assertEqual(extract_jira_key("[AGRO-42] [DEAL] Corabastos"), "AGRO-42")
        self.assertEqual(extract_jira_key("Prefix [CRM2-109] Deal"), "CRM2-109")

    def test_extract_jira_key_absent(self) -> None:
        self.assertIsNone(extract_jira_key("[DEAL] Empresa sin ticket"))

    def test_load_jira_config_returns_none_when_incomplete(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(load_jira_config())

    def test_load_jira_config_parses_values(self) -> None:
        env = {
            "JIRA_BASE_URL": "https://dagrobi.atlassian.net",
            "JIRA_USER_EMAIL": "admin@dagrobi.com",
            "JIRA_API_TOKEN": "token-test",
            "JIRA_PROJECT_KEY": "AGRO",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = load_jira_config()
            self.assertIsNotNone(cfg)
            assert cfg is not None
            self.assertEqual(cfg.project_key, "AGRO")
            self.assertEqual(cfg.issue_type, "Task")
            self.assertTrue(cfg.auth_header.startswith("Basic "))

    def test_to_adf_formats_multiline_description(self) -> None:
        adf = JiraClient._to_adf("Linea 1\n\nLinea 2")
        self.assertEqual(adf["type"], "doc")
        self.assertEqual(adf["version"], 1)
        self.assertEqual(len(adf["content"]), 2)
        self.assertEqual(adf["content"][0]["content"][0]["text"], "Linea 1")


if __name__ == "__main__":
    unittest.main()
