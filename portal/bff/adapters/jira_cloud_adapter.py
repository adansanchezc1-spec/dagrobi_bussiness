"""Jira Cloud REST API v3 Adapter (GoF Adapter Pattern + ADF formatting)."""

from __future__ import annotations

import base64
import json
import re
import urllib.parse
import urllib.request
from typing import Any


class JiraCloudAdapter:
    """Encapsulates Jira Cloud REST v3 operations for the Unified Hub."""

    def __init__(
        self,
        *,
        base_url: str,
        user_email: str,
        api_token: str,
        project_key: str,
        issue_type: str = "Tarea",
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._project_key = project_key
        self._issue_type = issue_type
        raw_auth = f"{user_email}:{api_token}".encode("utf-8")
        self._auth_header = f"Basic {base64.b64encode(raw_auth).decode('ascii')}"

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self._base_url}{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": self._auth_header,
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    @staticmethod
    def to_adf(text: str) -> dict[str, Any]:
        lines = [ln.strip() for ln in str(text or "").splitlines() if ln.strip()]
        if not lines:
            lines = ["Creado desde Hub Corporativo DagroBI & StatsFirmCo."]
        return {
            "type": "doc",
            "version": 1,
            "content": [
                {"type": "paragraph", "content": [{"type": "text", "text": ln[:3000]}]}
                for ln in lines[:40]
            ],
        }

    def list_issues(self, max_results: int = 30) -> list[dict[str, Any]]:
        jql = urllib.parse.quote(f"project = {self._project_key} ORDER BY updated DESC")
        path = f"/rest/api/3/search/jql?jql={jql}&maxResults={max_results}&fields=summary,status,labels,updated"
        data = self._request("GET", path)
        items: list[dict[str, Any]] = []
        for issue in data.get("issues", []):
            fields = issue.get("fields", {})
            key = str(issue["key"])
            items.append(
                {
                    "key": key,
                    "summary": str(fields.get("summary", "")),
                    "status": str((fields.get("status") or {}).get("name", "Por hacer")),
                    "labels": list(fields.get("labels") or []),
                    "updated": str(fields.get("updated", "")),
                    "url": f"{self._base_url}/browse/{key}",
                }
            )
        return items

    def create_issue(
        self,
        *,
        summary: str,
        description: str,
        labels: list[str] | None = None,
    ) -> dict[str, Any]:
        safe_labels = [
            re.sub(r"[^a-zA-Z0-9_-]", "-", lbl)
            for lbl in (labels or [])
            if lbl and lbl.strip()
        ]
        payload = {
            "fields": {
                "project": {"key": self._project_key},
                "summary": summary[:250],
                "issuetype": {"name": self._issue_type},
                "description": self.to_adf(description),
                "labels": sorted(set(safe_labels + ["portal-hub"])),
            }
        }
        created = self._request("POST", "/rest/api/3/issue", payload)
        key = str(created["key"])
        return {"key": key, "url": f"{self._base_url}/browse/{key}"}

    def add_comment(self, issue_key: str, text: str) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/rest/api/3/issue/{issue_key}/comment",
            {"body": self.to_adf(text)},
        )

    def get_transitions(self, issue_key: str) -> list[dict[str, str]]:
        data = self._request("GET", f"/rest/api/3/issue/{issue_key}/transitions")
        return [
            {"id": str(t["id"]), "name": str(t["name"])}
            for t in data.get("transitions", [])
        ]

    def transition_issue(self, issue_key: str, transition_id: str) -> dict[str, str]:
        self._request(
            "POST",
            f"/rest/api/3/issue/{issue_key}/transitions",
            {"transition": {"id": str(transition_id)}},
        )
        return {"key": issue_key, "transition_id": str(transition_id), "status": "transitioned"}
