"""Proactive AI Compliance Monitor for Jira BPMN SLAs & GitHub Engineering Standards."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def _hours_since(iso_ts: str) -> float:
    if not iso_ts:
        return 0.0
    try:
        clean = iso_ts.replace("Z", "+00:00")
        # Normalize Jira timezone format like -0500 -> -05:00
        if len(clean) >= 5 and clean[-5] in ("+", "-") and ":" not in clean[-5:]:
            clean = f"{clean[:-2]}:{clean[-2:]}"
        dt = datetime.fromisoformat(clean)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        delta = datetime.now(timezone.utc) - dt.astimezone(timezone.utc)
        return max(0.0, delta.total_seconds() / 3600.0)
    except Exception:
        return 0.0


class ComplianceMonitor:
    """Evaluates BPMN compliance rules over Jira tasks and GitHub PRs."""

    @staticmethod
    def evaluate_jira_issues(issues: list[dict[str, Any]]) -> list[dict[str, Any]]:
        alerts: list[dict[str, Any]] = []
        done_statuses = {"listo", "done", "cerrado", "closed", "finalizado"}
        for issue in issues:
            status_low = str(issue.get("status", "")).strip().lower()
            if status_low in done_statuses:
                continue
            key = str(issue.get("key", ""))
            project_key = str(issue.get("project_key") or key.split("-")[0])
            assignee = str(issue.get("assignee", "Sin asignar"))
            stale_hours = _hours_since(str(issue.get("updated", "")))
            bpmn = "P-MIS-01" if project_key == "CRM" else "P-MIS-03"

            if assignee == "Sin asignar":
                alerts.append(
                    {
                        "id": f"JIRA-UNASSIGNED-{key}",
                        "source": "JIRA",
                        "severity": "MEDIUM",
                        "code": key,
                        "bpmn_process": bpmn,
                        "title": f"Tarea {key} sin responsable asignado",
                        "detail": f"'{issue.get('summary', '')}' requiere asignación de rol BPMN en proyecto {project_key}.",
                        "url": issue.get("url", ""),
                    }
                )
            if stale_hours >= 72.0:
                alerts.append(
                    {
                        "id": f"JIRA-STALE-{key}",
                        "source": "JIRA",
                        "severity": "HIGH",
                        "code": key,
                        "bpmn_process": bpmn,
                        "title": f"Incumplimiento SLA en {key} ({int(stale_hours)}h sin actualización)",
                        "detail": f"'{issue.get('summary', '')}' supera el umbral BPMN de 72h en estado '{issue.get('status', '')}'.",
                        "url": issue.get("url", ""),
                    }
                )
        return alerts

    @staticmethod
    def evaluate_github_prs(prs: list[dict[str, Any]]) -> list[dict[str, Any]]:
        alerts: list[dict[str, Any]] = []
        for pr in prs:
            num = pr.get("number")
            stale_hours = _hours_since(str(pr.get("updated_at", "")))
            reviewers = pr.get("requested_reviewers") or []
            if not reviewers and not pr.get("draft"):
                alerts.append(
                    {
                        "id": f"GH-NOREVIEW-{num}",
                        "source": "GITHUB",
                        "severity": "MEDIUM",
                        "code": f"PR #{num}",
                        "bpmn_process": "P-MIS-03",
                        "title": f"PR #{num} sin revisor asignado (Segregación SoD)",
                        "detail": f"'{pr.get('title', '')}' por @{pr.get('user', '')} requiere revisión independiente antes de merge.",
                        "url": pr.get("html_url", ""),
                    }
                )
            if stale_hours >= 48.0:
                alerts.append(
                    {
                        "id": f"GH-STALE-{num}",
                        "source": "GITHUB",
                        "severity": "HIGH",
                        "code": f"PR #{num}",
                        "bpmn_process": "P-MIS-03",
                        "title": f"PR #{num} estancado hace {int(stale_hours)}h",
                        "detail": f"'{pr.get('title', '')}' supera el SLA de integración continua (48h).",
                        "url": pr.get("html_url", ""),
                    }
                )
        return alerts
