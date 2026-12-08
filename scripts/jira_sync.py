"""Bidirectional GitHub CRM <-> Jira Cloud REST API v3 synchronization adapter.

Follows PEP 8 and SOLID (SRP / DIP): isolates Jira ADF formatting, HTTP transport,
and GitHub Issue linking from workflow YAML orchestration.
"""

from __future__ import annotations

import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

JIRA_KEY_PATTERN = re.compile(r"\[([A-Z][A-Z0-9]+-\d+)\]")
BOT_SIGNATURE = "<!-- dagrobi-crm-jira-sync -->"


@dataclass(frozen=True)
class JiraConfig:
    base_url: str
    user_email: str
    api_token: str
    project_key: str
    issue_type: str = "Task"

    @property
    def auth_header(self) -> str:
        raw = f"{self.user_email}:{self.api_token}".encode("utf-8")
        return f"Basic {base64.b64encode(raw).decode('ascii')}"


class JiraClient:
    """Thin HTTP client for Jira Cloud REST API v3."""

    def __init__(self, config: JiraConfig) -> None:
        self._config = config

    def _request(self, method: str, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self._config.base_url.rstrip('/')}{path}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": self._config.auth_header,
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as response:
            raw_body = response.read().decode("utf-8")
            return json.loads(raw_body) if raw_body else {}

    @staticmethod
    def _to_adf(text: str) -> dict[str, Any]:
        paragraphs = [line.strip() for line in text.splitlines() if line.strip()]
        if not paragraphs:
            paragraphs = ["Sin descripción adicional."]
        return {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [{"type": "text", "text": paragraph[:3000]}],
                }
                for paragraph in paragraphs[:40]
            ],
        }

    def create_issue(
        self,
        summary: str,
        description: str,
        labels: list[str],
    ) -> dict[str, Any]:
        sanitized_labels = [
            re.sub(r"[^a-zA-Z0-9_-]", "-", label) for label in labels if label
        ]
        payload = {
            "fields": {
                "project": {"key": self._config.project_key},
                "summary": summary[:250],
                "issuetype": {"name": self._config.issue_type},
                "description": self._to_adf(description),
                "labels": sorted(set(sanitized_labels + ["github-crm", "dagrobi"])),
            }
        }
        return self._request("POST", "/rest/api/3/issue", payload)

    def add_comment(self, jira_key: str, text: str) -> dict[str, Any]:
        payload = {"body": self._to_adf(text)}
        return self._request("POST", f"/rest/api/3/issue/{jira_key}/comment", payload)


class GitHubClient:
    """Thin HTTP client for GitHub Issues REST API."""

    def __init__(self, token: str, repo: str) -> None:
        self._token = token
        self._repo = repo

    def _request(self, method: str, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"https://api.github.com/repos/{self._repo}{path}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": f"Bearer {self._token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as response:
            raw_body = response.read().decode("utf-8")
            return json.loads(raw_body) if raw_body else {}

    def update_issue_title(self, issue_number: int, new_title: str) -> None:
        self._request("PATCH", f"/issues/{issue_number}", {"title": new_title})

    def create_comment(self, issue_number: int, body: str) -> None:
        self._request("POST", f"/issues/{issue_number}/comments", {"body": body})


def load_jira_config() -> JiraConfig | None:
    base_url = os.getenv("JIRA_BASE_URL", "").strip()
    user_email = os.getenv("JIRA_USER_EMAIL", "").strip()
    api_token = os.getenv("JIRA_API_TOKEN", "").strip()
    project_key = os.getenv("JIRA_PROJECT_KEY", "").strip()
    issue_type = os.getenv("JIRA_ISSUE_TYPE", "Task").strip() or "Task"

    if not all([base_url, user_email, api_token, project_key]):
        return None
    return JiraConfig(
        base_url=base_url,
        user_email=user_email,
        api_token=api_token,
        project_key=project_key,
        issue_type=issue_type,
    )


def extract_jira_key(title: str) -> str | None:
    match = JIRA_KEY_PATTERN.search(title)
    return match.group(1) if match else None


def main() -> int:
    jira_config = load_jira_config()
    if jira_config is None:
        print(
            "INFO: Secrets de Jira (JIRA_BASE_URL, JIRA_USER_EMAIL, JIRA_API_TOKEN, "
            "JIRA_PROJECT_KEY) no configurados aún. Sincronización omitida de forma segura."
        )
        return 0

    event_name = os.getenv("GITHUB_EVENT_NAME", "")
    event_path = os.getenv("GITHUB_EVENT_PATH", "")
    gh_token = os.getenv("GITHUB_TOKEN", "")
    gh_repo = os.getenv("GITHUB_REPOSITORY", "")

    if not event_path or not os.path.exists(event_path):
        print("ERROR: GITHUB_EVENT_PATH no disponible.", file=sys.stderr)
        return 1

    with open(event_path, "r", encoding="utf-8") as handle:
        event = json.load(handle)

    issue = event.get("issue")
    if not issue:
        return 0

    issue_number = int(issue["number"])
    issue_title = str(issue.get("title", ""))
    issue_body = str(issue.get("body") or "")
    issue_url = str(issue.get("html_url", ""))
    labels = [str(lbl.get("name", "")) for lbl in issue.get("labels", [])]

    jira = JiraClient(jira_config)
    github = GitHubClient(gh_token, gh_repo)
    existing_key = extract_jira_key(issue_title)

    try:
        if event_name == "issues":
            action = event.get("action")
            should_create = any(lbl in {"sync:jira", "stage:won"} for lbl in labels)

            if action in {"opened", "labeled"} and should_create and not existing_key:
                description = (
                    f"Origen: GitHub CRM Issue #{issue_number}\n"
                    f"Enlace: {issue_url}\n\n"
                    f"{issue_body}"
                )
                created = jira.create_issue(
                    summary=issue_title,
                    description=description,
                    labels=labels,
                )
                jira_key = str(created["key"])
                jira_browse_url = f"{jira_config.base_url.rstrip('/')}/browse/{jira_key}"
                github.update_issue_title(issue_number, f"[{jira_key}] {issue_title}")
                github.create_comment(
                    issue_number,
                    (
                        f"{BOT_SIGNATURE}\n"
                        f"### Sincronizado con Jira Cloud\n"
                        f"- **Ticket Jira:** [{jira_key}]({jira_browse_url})\n"
                        f"- **Trazabilidad:** El título fue actualizado con `[{jira_key}]` "
                        f"para enlazar automáticamente ramas, commits y PRs vía *GitHub for Jira*."
                    ),
                )
                print(f"OK: Issue #{issue_number} sincronizado con Jira {jira_key}.")

            elif action == "closed" and existing_key:
                jira.add_comment(
                    existing_key,
                    f"El Issue CRM #{issue_number} fue CERRADO en GitHub ({issue_url}).",
                )
                print(f"OK: Cierre de #{issue_number} notificado a Jira {existing_key}.")

        elif event_name == "issue_comment" and existing_key:
            comment = event.get("comment", {})
            comment_body = str(comment.get("body") or "")
            author = str(comment.get("user", {}).get("login", "unknown"))
            if BOT_SIGNATURE in comment_body:
                return 0
            jira.add_comment(
                existing_key,
                f"Comentario en GitHub CRM (#{issue_number}) por @{author}:\n\n{comment_body}\n\nVer: {issue_url}",
            )
            print(f"OK: Comentario de @{author} replicado a Jira {existing_key}.")

    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", errors="replace")
        print(f"ERROR HTTP {err.code} sincronizando con Jira/GitHub: {detail}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
