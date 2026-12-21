"""DagroBI & StatsFirmCo Unified Hub — FastAPI Backend-for-Frontend (BFF).

Serves:
  - /admin-api/health, /admin-api/status
  - /admin-api/crm/*   -> GitHub Issues CRM Adapter
  - /admin-api/jira/*  -> Jira Cloud REST API v3 Adapter
  - /accounting/       -> Embedded Accounting & Invoicing Suite (Same-Origin)
  - /Base/             -> 58 Mermaid Diagrams Viewer
  - / and /portal/     -> Lovable-style Unified Hub Frontend
"""

from __future__ import annotations

import urllib.error
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from portal.bff.adapters.github_crm_adapter import GitHubCrmAdapter
from portal.bff.adapters.jira_cloud_adapter import JiraCloudAdapter
from portal.bff.config import BffSettings, load_settings

REPO_ROOT = Path(__file__).resolve().parents[2]
PORTAL_DIR = REPO_ROOT / "portal"
ACCOUNTING_PUBLIC_DIR = REPO_ROOT / "HR_FIN" / "accounting-suite" / "public"
BASE_DIR = REPO_ROOT / "Base"


class CrmIssueCreateDTO(BaseModel):
    issue_type: str = Field(default="crm:lead")
    unit: str = Field(default="DAGROBI")
    company: str = Field(min_length=1, max_length=160)
    subject: str = Field(min_length=1, max_length=180)
    body: str = Field(default="")
    sync_jira: bool = Field(default=False)


class CrmLabelsDTO(BaseModel):
    labels: list[str] = Field(min_length=1)


class JiraIssueCreateDTO(BaseModel):
    summary: str = Field(min_length=2, max_length=250)
    description: str = Field(default="")
    labels: list[str] = Field(default_factory=list)


class JiraCommentDTO(BaseModel):
    text: str = Field(min_length=1, max_length=3000)


class JiraTransitionDTO(BaseModel):
    transition_id: str = Field(min_length=1, max_length=40)


def create_app(settings: BffSettings | None = None) -> FastAPI:
    cfg = settings or load_settings()
    app = FastAPI(
        title="DagroBI & StatsFirmCo Unified Hub BFF",
        version="2.0.0",
        docs_url="/admin-api/docs",
        openapi_url="/admin-api/openapi.json",
    )

    def _github() -> GitHubCrmAdapter:
        if not cfg.github_configured:
            raise HTTPException(
                status_code=503,
                detail="GITHUB_TOKEN no configurado en el servidor BFF.",
            )
        return GitHubCrmAdapter(cfg.github_token, cfg.github_repo)

    def _jira() -> JiraCloudAdapter:
        if not cfg.jira_configured:
            raise HTTPException(
                status_code=503,
                detail="Credenciales de Jira Cloud no configuradas en el servidor BFF.",
            )
        return JiraCloudAdapter(
            base_url=cfg.jira_base_url,
            user_email=cfg.jira_user_email,
            api_token=cfg.jira_api_token,
            project_key=cfg.jira_project_key,
            issue_type=cfg.jira_issue_type,
        )

    @app.get("/admin-api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "dagrobi-hub-bff"}

    @app.get("/admin-api/status")
    def status() -> dict[str, Any]:
        return {
            "status": "online",
            "github_configured": cfg.github_configured,
            "jira_configured": cfg.jira_configured,
            "github_repo": cfg.github_repo,
            "jira_project_key": cfg.jira_project_key,
        }

    # -------------------- CRM ENDPOINTS --------------------
    @app.get("/admin-api/crm/issues")
    def list_crm_issues() -> dict[str, Any]:
        try:
            items = _github().list_issues()
            return {"items": items, "count": len(items)}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"GitHub API HTTP {err.code}") from err

    @app.post("/admin-api/crm/issues", status_code=201)
    def create_crm_issue(payload: CrmIssueCreateDTO) -> dict[str, Any]:
        try:
            return _github().create_crm_issue(
                issue_type=payload.issue_type,
                unit=payload.unit,
                company=payload.company,
                subject=payload.subject,
                body=payload.body,
                sync_jira=payload.sync_jira,
            )
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"GitHub API HTTP {err.code}") from err

    @app.post("/admin-api/crm/issues/{issue_number}/labels")
    def add_crm_labels(issue_number: int, payload: CrmLabelsDTO) -> dict[str, Any]:
        try:
            return _github().add_labels(issue_number, payload.labels)
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"GitHub API HTTP {err.code}") from err

    # -------------------- JIRA ENDPOINTS --------------------
    @app.get("/admin-api/jira/issues")
    def list_jira_issues() -> dict[str, Any]:
        try:
            items = _jira().list_issues()
            return {"items": items, "count": len(items)}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.post("/admin-api/jira/issues", status_code=201)
    def create_jira_issue(payload: JiraIssueCreateDTO) -> dict[str, Any]:
        try:
            return _jira().create_issue(
                summary=payload.summary,
                description=payload.description,
                labels=payload.labels,
            )
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.post("/admin-api/jira/issues/{issue_key}/comments")
    def comment_jira_issue(issue_key: str, payload: JiraCommentDTO) -> dict[str, Any]:
        try:
            _jira().add_comment(issue_key, payload.text)
            return {"key": issue_key, "status": "commented"}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.get("/admin-api/jira/issues/{issue_key}/transitions")
    def list_jira_transitions(issue_key: str) -> dict[str, Any]:
        try:
            transitions = _jira().get_transitions(issue_key)
            return {"key": issue_key, "transitions": transitions}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.post("/admin-api/jira/issues/{issue_key}/transitions")
    def apply_jira_transition(issue_key: str, payload: JiraTransitionDTO) -> dict[str, Any]:
        try:
            return _jira().transition_issue(issue_key, payload.transition_id)
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    # -------------------- UNIFIED STATIC MOUNTS --------------------
    if ACCOUNTING_PUBLIC_DIR.exists():
        app.mount(
            "/accounting",
            StaticFiles(directory=str(ACCOUNTING_PUBLIC_DIR), html=True),
            name="accounting",
        )
    if BASE_DIR.exists():
        app.mount("/Base", StaticFiles(directory=str(BASE_DIR), html=True), name="base")

    @app.get("/")
    def root_redirect() -> RedirectResponse:
        return RedirectResponse(url="/admin/")

    if PORTAL_DIR.exists():
        app.mount("/admin", StaticFiles(directory=str(PORTAL_DIR), html=True), name="admin")
        app.mount("/portal", StaticFiles(directory=str(PORTAL_DIR), html=True), name="portal")

    return app


app = create_app()
