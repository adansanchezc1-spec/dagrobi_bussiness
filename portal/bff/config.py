"""Environment configuration loader for the Unified Hub BFF (PEP 8 / DIP)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv_if_present(env_path: Path, override_keys: set[str] | None = None) -> None:
    """Load key=value pairs from a local .env file."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and (key not in os.environ or (override_keys and key in override_keys)):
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
    jira_engineering_project_key: str = "DAG"
    linear_api_key: str = ""
    llm_api_key: str = ""
    llm_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai"
    llm_model: str = "gemini-3-flash-preview"
    llm_fallback_model: str = "gemini-3.5-flash-lite"
    mail_smtp_host: str = ""
    mail_smtp_port: int = 587
    mail_imap_host: str = ""
    mail_user: str = ""
    mail_password: str = ""
    meta_access_token: str = ""
    meta_page_id: str = ""
    meta_ig_business_id: str = ""
    meta_ad_account_id: str = ""
    meta_whatsapp_phone_id: str = ""
    wompi_public_key: str = ""
    wompi_integrity_secret: str = ""
    wompi_redirect_url: str = ""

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

    @property
    def linear_configured(self) -> bool:
        return bool(self.linear_api_key)

    @property
    def llm_configured(self) -> bool:
        return bool(self.llm_api_key and self.llm_base_url)

    @property
    def mail_configured(self) -> bool:
        return bool(self.mail_smtp_host and self.mail_user and self.mail_password)

    @property
    def meta_configured(self) -> bool:
        return bool(self.meta_access_token and self.meta_page_id)

    @property
    def wompi_configured(self) -> bool:
        pub = self.wompi_public_key.strip()
        return bool(
            (pub.startswith("pub_prod_") or pub.startswith("pub_test_"))
            and self.wompi_integrity_secret.strip()
        )


def load_settings(reload_llm: bool = False) -> BffSettings:
    """Resolve BFF settings from environment variables or local portal/bff/.env."""
    bff_dir = Path(__file__).resolve().parent
    override = {
        "PANCHA_LLM_API_KEY",
        "PANCHA_LLM_BASE_URL",
        "PANCHA_LLM_MODEL",
        "PANCHA_LLM_FALLBACK_MODEL",
        "GEMINI_API_KEY",
        "LINEAR_API_KEY",
        "MAIL_SMTP_HOST",
        "MAIL_SMTP_PORT",
        "MAIL_IMAP_HOST",
        "MAIL_USER",
        "MAIL_PASSWORD",
        "SMTP_HOST",
        "SMTP_PORT",
        "SMTP_FROM",
        "SMTP_USERNAME",
        "SMTP_PASSWORD",
        "META_ACCESS_TOKEN",
        "META_PAGE_ID",
        "META_IG_BUSINESS_ID",
        "META_AD_ACCOUNT_ID",
        "META_WHATSAPP_PHONE_ID",
        "WOMPI_PUBLIC_KEY",
        "WOMPI_INTEGRITY_SECRET",
        "WOMPI_REDIRECT_URL",
    } if reload_llm else None
    _load_dotenv_if_present(bff_dir / ".env", override_keys=override)
    return BffSettings(
        github_token=os.getenv("GITHUB_TOKEN", "").strip(),
        github_repo=os.getenv("GITHUB_REPO", "adansanchezc1-spec/dagrobi_bussiness").strip(),
        jira_base_url=os.getenv("JIRA_BASE_URL", "https://dagrobi.atlassian.net").strip().rstrip("/"),
        jira_user_email=os.getenv("JIRA_USER_EMAIL", "").strip(),
        jira_api_token=os.getenv("JIRA_API_TOKEN", "").strip(),
        jira_project_key=os.getenv("JIRA_PROJECT_KEY", "CRM").strip() or "CRM",
        jira_issue_type=os.getenv("JIRA_ISSUE_TYPE", "Tarea").strip() or "Tarea",
        jira_engineering_project_key=os.getenv("JIRA_ENGINEERING_PROJECT_KEY", "DAG").strip() or "DAG",
        linear_api_key=os.getenv("LINEAR_API_KEY", "").strip(),
        llm_api_key=os.getenv("PANCHA_LLM_API_KEY", os.getenv("GEMINI_API_KEY", "")).strip(),
        llm_base_url=os.getenv(
            "PANCHA_LLM_BASE_URL",
            "https://generativelanguage.googleapis.com/v1beta/openai",
        ).strip().rstrip("/"),
        llm_model=os.getenv("PANCHA_LLM_MODEL", "gemini-3-flash-preview").strip() or "gemini-3-flash-preview",
        llm_fallback_model=os.getenv("PANCHA_LLM_FALLBACK_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite",
        mail_smtp_host=(os.getenv("MAIL_SMTP_HOST", "") or os.getenv("SMTP_HOST", "")).strip(),
        mail_smtp_port=int((os.getenv("MAIL_SMTP_PORT", "") or os.getenv("SMTP_PORT", "587")).strip() or "587"),
        mail_imap_host=os.getenv("MAIL_IMAP_HOST", "").strip(),
        mail_user=(os.getenv("MAIL_USER", "") or os.getenv("SMTP_USERNAME", "") or os.getenv("SMTP_FROM", "")).strip(),
        mail_password=(os.getenv("MAIL_PASSWORD", "") or os.getenv("SMTP_PASSWORD", "")).strip(),
        meta_access_token=os.getenv("META_ACCESS_TOKEN", "").strip(),
        meta_page_id=os.getenv("META_PAGE_ID", "").strip(),
        meta_ig_business_id=os.getenv("META_IG_BUSINESS_ID", "").strip(),
        meta_ad_account_id=os.getenv("META_AD_ACCOUNT_ID", "").strip(),
        meta_whatsapp_phone_id=os.getenv("META_WHATSAPP_PHONE_ID", "").strip(),
        wompi_public_key=os.getenv("WOMPI_PUBLIC_KEY", "").strip(),
        wompi_integrity_secret=os.getenv("WOMPI_INTEGRITY_SECRET", "").strip(),
        wompi_redirect_url=os.getenv("WOMPI_REDIRECT_URL", "").strip(),
    )
