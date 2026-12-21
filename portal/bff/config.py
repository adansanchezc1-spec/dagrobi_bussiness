"""Environment configuration loader for the Unified Hub BFF (PEP 8 / DIP)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv_if_present(env_path: Path) -> None:
    """Load key=value pairs from a local .env file without overriding OS env vars."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


@dataclass(frozen=True)
class BffSettings:
    github_token: str
    github_repo: str
    jira_base_url: str
    jira_user_email: str
    jira_api_token: str
    jira_project_key: str
    jira_issue_type: str

    @property
    def github_configured(self) -> bool:
        return bool(self.github_token and self.github_repo)

    @property
    def jira_configured(self) -> bool:
        return bool(
            self.jira_base_url
            and self.jira_user_email
            and self.jira_api_token
            and self.jira_project_key
        )


def load_settings() -> BffSettings:
    """Resolve BFF settings from environment variables or local portal/bff/.env."""
    bff_dir = Path(__file__).resolve().parent
    _load_dotenv_if_present(bff_dir / ".env")
    return BffSettings(
        github_token=os.getenv("GITHUB_TOKEN", "").strip(),
        github_repo=os.getenv("GITHUB_REPO", "adansanchezc1-spec/dagrobi_bussiness").strip(),
        jira_base_url=os.getenv("JIRA_BASE_URL", "https://dagrobi.atlassian.net").strip().rstrip("/"),
        jira_user_email=os.getenv("JIRA_USER_EMAIL", "").strip(),
        jira_api_token=os.getenv("JIRA_API_TOKEN", "").strip(),
        jira_project_key=os.getenv("JIRA_PROJECT_KEY", "CRM").strip(),
        jira_issue_type=os.getenv("JIRA_ISSUE_TYPE", "Tarea").strip() or "Tarea",
    )
