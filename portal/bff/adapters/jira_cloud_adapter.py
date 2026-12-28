"""Jira Cloud REST API v3 Adapter (GoF Adapter Pattern + Multi-Project DAG/CRM)."""

from __future__ import annotations

import base64
import json
import re
import urllib.parse
import urllib.request
from typing import Any


class JiraCloudAdapter:
    """Encapsulates Jira Cloud REST v3 operations with strict DAG vs. CRM separation."""

    def __init__(
        self,
        *,
        base_url: str,
        user_email: str,
        api_token: str,
        project_key: str,
        issue_type: str = "Tarea",
        engineering_project_key: str = "DAG",
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._project_key = project_key
        self._engineering_project_key = engineering_project_key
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
            lines = ["Creado desde Hub Corporativo DagroBI & StatsolBI."]
        return {
            "type": "doc",
            "version": 1,
            "content": [
                {"type": "paragraph", "content": [{"type": "text", "text": ln[:3000]}]}
                for ln in lines[:40]
            ],
        }

    def list_projects(self) -> list[dict[str, str]]:
        data = self._request("GET", "/rest/api/3/project/search")
        return [
            {
                "key": str(p.get("key", "")),
                "name": str(p.get("name", "")),
                "type": str(p.get("projectTypeKey", "")),
            }
            for p in data.get("values", [])
        ]

    def list_issues(
        self,
        max_results: int = 100,
        project_key: str | None = None,
    ) -> list[dict[str, Any]]:
        selected = (project_key or "ALL").strip().upper()
        if selected == "ALL":
            keys = sorted({self._engineering_project_key, self._project_key})
            jql_raw = f"project in ({', '.join(keys)}) ORDER BY key ASC"
        else:
            safe_proj = re.sub(r"[^A-Z0-9_-]", "", selected) or self._engineering_project_key
            jql_raw = f"project = {safe_proj} ORDER BY key ASC"
        jql = urllib.parse.quote(jql_raw)
        fields_param = "summary,status,labels,updated,issuetype,priority,assignee,project,parent"
        path = f"/rest/api/3/search/jql?jql={jql}&maxResults={max_results}&fields={fields_param}"
        data = self._request("GET", path)
        items: list[dict[str, Any]] = []
        for issue in data.get("issues", []):
            fields = issue.get("fields", {})
            key = str(issue["key"])
            assignee = fields.get("assignee") or {}
            project_obj = fields.get("project") or {}
            parent_obj = fields.get("parent") or {}
            items.append(
                {
                    "key": key,
                    "project_key": str(project_obj.get("key") or key.split("-")[0]),
                    "parent_key": str(parent_obj.get("key", "")),
                    "summary": str(fields.get("summary", "")),
                    "issue_type": str((fields.get("issuetype") or {}).get("name", "Tarea")),
                    "priority": str((fields.get("priority") or {}).get("name", "Medium")),
                    "assignee": str(assignee.get("displayName", "Sin asignar")),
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
        project_key: str | None = None,
        issue_type: str | None = None,
    ) -> dict[str, Any]:
        target_project = (
            re.sub(r"[^A-Z0-9_-]", "", project_key.strip().upper())
            if project_key
            else self._engineering_project_key
        )
        safe_labels = [
            re.sub(r"[^a-zA-Z0-9_-]", "-", lbl)
            for lbl in (labels or [])
            if lbl and lbl.strip()
        ]
        payload = {
            "fields": {
                "project": {"key": target_project},
                "summary": summary[:250],
                "issuetype": {"name": issue_type or self._issue_type},
                "description": self.to_adf(description),
                "labels": sorted(set(safe_labels + ["portal-hub"])),
            }
        }
        created = self._request("POST", "/rest/api/3/issue", payload)
        key = str(created["key"])
        return {"key": key, "project_key": target_project, "url": f"{self._base_url}/browse/{key}"}

    def add_comment(self, issue_key: str, text: str) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/rest/api/3/issue/{issue_key}/comment",
            {"body": self.to_adf(text)},
        )

    def get_transitions(self, issue_key: str) -> list[dict[str, str]]:
        safe_key = re.sub(r"[^A-Z0-9-]", "", str(issue_key or "").strip().upper())
        data = self._request("GET", f"/rest/api/3/issue/{safe_key}/transitions")
        return [
            {
                "id": str(t["id"]),
                "name": str(t["name"]),
                "to_status": str((t.get("to") or {}).get("name", t["name"])),
            }
            for t in data.get("transitions", [])
        ]

    def transition_issue(self, issue_key: str, transition_id: str) -> dict[str, str]:
        safe_key = re.sub(r"[^A-Z0-9-]", "", str(issue_key or "").strip().upper())
        self._request(
            "POST",
            f"/rest/api/3/issue/{safe_key}/transitions",
            {"transition": {"id": str(transition_id).strip()}},
        )
        return {"key": safe_key, "transition_id": str(transition_id).strip(), "status": "transitioned"}
