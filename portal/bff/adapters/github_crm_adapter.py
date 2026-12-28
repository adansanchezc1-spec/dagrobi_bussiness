"""GitHub Issues CRM Adapter (GoF Adapter Pattern + SRP).

Strict CRM isolation (ADR-002):
- list_issues(..., crm_only=True) returns ONLY issues carrying a `crm:*` label.
- Technical issues and pull requests are queried separately for engineering compliance.
"""

from __future__ import annotations

import json
import urllib.request
from typing import Any

TYPE_PREFIX_MAP: dict[str, str] = {
    "crm:lead": "[DEAL]",
    "crm:account": "[ACCOUNT]",
    "crm:activity": "[ACT]",
    "crm:support": "[SUPPORT]",
}


class GitHubCrmAdapter:
    """Encapsulates GitHub REST API v3 operations for DagroBI & StatsolBI CRM."""

    def __init__(self, token: str, repo: str) -> None:
        self._token = token
        self._repo = repo

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        url = f"https://api.github.com/repos/{self._repo}{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": f"Bearer {self._token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "Content-Type": "application/json",
                "User-Agent": "DagroBI-Hub-BFF/3.1",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    @staticmethod
    def _is_crm_issue(labels: list[str]) -> bool:
        return any(lbl.lower().startswith("crm:") for lbl in labels)

    def list_issues(
        self,
        state: str = "open",
        limit: int = 50,
        crm_only: bool = True,
    ) -> list[dict[str, Any]]:
        raw_items = self._request("GET", f"/issues?state={state}&per_page={limit}")
        result: list[dict[str, Any]] = []
        for item in raw_items:
            if "pull_request" in item:
                continue
            labels = [str(lbl.get("name", "")) for lbl in item.get("labels", [])]
            if crm_only and not self._is_crm_issue(labels):
                continue
            result.append(
                {
                    "number": item["number"],
                    "title": item["title"],
                    "state": item["state"],
                    "labels": labels,
                    "is_crm": self._is_crm_issue(labels),
                    "html_url": item["html_url"],
                    "updated_at": item.get("updated_at", ""),
                }
            )
        return result

    def list_dev_pull_requests(self, state: str = "open", limit: int = 20) -> list[dict[str, Any]]:
        """List open pull requests for AI compliance monitoring (kept strictly separate from CRM)."""
        raw_prs = self._request("GET", f"/pulls?state={state}&per_page={limit}")
        return [
            {
                "number": pr["number"],
                "title": pr["title"],
                "state": pr["state"],
                "draft": bool(pr.get("draft", False)),
                "user": (pr.get("user") or {}).get("login", "desconocido"),
                "requested_reviewers": [
                    r.get("login", "") for r in (pr.get("requested_reviewers") or [])
                ],
                "html_url": pr["html_url"],
                "updated_at": pr.get("updated_at", ""),
            }
            for pr in raw_prs
        ]

    def create_crm_issue(
        self,
        *,
        issue_type: str,
        unit: str,
        company: str,
        subject: str,
        body: str,
        sync_jira: bool = False,
    ) -> dict[str, Any]:
        prefix = TYPE_PREFIX_MAP.get(issue_type, "[DEAL]")
        clean_unit = "STATSOLBI" if str(unit).upper() == "STATSOLBI" else "DAGROBI"
        title = f"{prefix} [{clean_unit}] {company} — {subject}"

        labels = [issue_type]
        if issue_type == "crm:lead":
            labels.append("stage:new")
        if sync_jira or issue_type == "crm:support":
            labels.append("sync:jira")

        markdown_body = (
            f"### Registro CRM — [{clean_unit}]\n"
            f"- **Empresa / Cliente:** {company}\n"
            f"- **Asunto / Servicio:** {subject}\n"
            f"- **Origen:** Hub Corporativo DagroBI & StatsolBI\n\n"
            f"{body or '_Sin notas adicionales._'}"
        )
        created = self._request(
            "POST",
            "/issues",
            {"title": title, "body": markdown_body, "labels": sorted(set(labels))},
        )
        return {
            "number": created["number"],
            "title": created["title"],
            "html_url": created["html_url"],
            "labels": sorted(set(labels)),
        }

    def add_labels(self, issue_number: int, labels: list[str]) -> dict[str, Any]:
        clean = [lbl.strip() for lbl in labels if lbl.strip()]
        if not clean:
            raise ValueError("Debe especificar al menos una etiqueta.")
        updated = self._request("POST", f"/issues/{issue_number}/labels", {"labels": clean})
        return {"number": issue_number, "labels": [lbl.get("name", "") for lbl in updated]}
