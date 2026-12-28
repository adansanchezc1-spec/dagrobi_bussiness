"""Linear GraphQL API Adapter (GoF Adapter Pattern + SRP)."""

from __future__ import annotations

import json
import urllib.request
from typing import Any

LINEAR_GRAPHQL_URL = "https://api.linear.app/graphql"


class LinearGraphQLAdapter:
    """Encapsulates full CRUD operations against Linear GraphQL API."""

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def _graphql(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = {"query": query, "variables": variables or {}}
        req = urllib.request.Request(
            LINEAR_GRAPHQL_URL,
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": self._api_key,
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        if body.get("errors"):
            msg = "; ".join(str(e.get("message", "")) for e in body["errors"])
            raise RuntimeError(f"Linear GraphQL error: {msg}")
        return body.get("data", {})

    def list_teams(self) -> list[dict[str, Any]]:
        query = """
        query {
          teams {
            nodes {
              id
              key
              name
              states { nodes { id name type } }
            }
          }
        }
        """
        data = self._graphql(query)
        return [
            {
                "id": t["id"],
                "key": t["key"],
                "name": t["name"],
                "states": (t.get("states") or {}).get("nodes", []),
            }
            for t in (data.get("teams") or {}).get("nodes", [])
        ]

    def list_issues(self, limit: int = 35, team_key: str | None = None) -> list[dict[str, Any]]:
        query = """
        query($first: Int!) {
          issues(first: $first, orderBy: updatedAt) {
            nodes {
              id
              identifier
              title
              priority
              url
              updatedAt
              team { id key name }
              state { id name type }
              assignee { name email }
            }
          }
        }
        """
        data = self._graphql(query, {"first": limit})
        nodes = (data.get("issues") or {}).get("nodes", [])
        result: list[dict[str, Any]] = []
        for item in nodes:
            team = item.get("team") or {}
            if team_key and str(team.get("key", "")).upper() != team_key.upper():
                continue
            state = item.get("state") or {}
            assignee = item.get("assignee") or {}
            result.append(
                {
                    "id": item["id"],
                    "identifier": item["identifier"],
                    "title": item["title"],
                    "priority": item.get("priority", 0),
                    "team_key": team.get("key", ""),
                    "team_id": team.get("id", ""),
                    "state_id": state.get("id", ""),
                    "state": state.get("name", "Backlog"),
                    "assignee": assignee.get("name", "Sin asignar"),
                    "updated_at": item.get("updatedAt", ""),
                    "url": item.get("url", ""),
                }
            )
        return result

    def create_issue(
        self,
        *,
        team_id: str,
        title: str,
        description: str = "",
        priority: int = 2,
    ) -> dict[str, Any]:
        mutation = """
        mutation($input: IssueCreateInput!) {
          issueCreate(input: $input) {
            success
            issue { id identifier title url }
          }
        }
        """
        data = self._graphql(
            mutation,
            {
                "input": {
                    "teamId": team_id,
                    "title": title[:250],
                    "description": description,
                    "priority": int(priority),
                }
            },
        )
        created = (data.get("issueCreate") or {}).get("issue") or {}
        return {
            "id": created.get("id", ""),
            "identifier": created.get("identifier", ""),
            "title": created.get("title", title),
            "url": created.get("url", ""),
        }

    def add_comment(self, issue_id: str, body: str) -> dict[str, Any]:
        mutation = """
        mutation($input: CommentCreateInput!) {
          commentCreate(input: $input) {
            success
            comment { id }
          }
        }
        """
        data = self._graphql(mutation, {"input": {"issueId": issue_id, "body": body}})
        return {"issue_id": issue_id, "success": bool((data.get("commentCreate") or {}).get("success"))}

    def update_issue_state(self, issue_id: str, state_id: str) -> dict[str, Any]:
        mutation = """
        mutation($id: String!, $input: IssueUpdateInput!) {
          issueUpdate(id: $id, input: $input) {
            success
            issue { id identifier state { name } }
          }
        }
        """
        data = self._graphql(mutation, {"id": issue_id, "input": {"stateId": state_id}})
        issue = (data.get("issueUpdate") or {}).get("issue") or {}
        return {
            "id": issue.get("id", issue_id),
            "identifier": issue.get("identifier", ""),
            "state": (issue.get("state") or {}).get("name", ""),
        }
