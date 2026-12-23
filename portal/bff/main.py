"""DagroBI & StatsFirmCo Unified Hub — FastAPI Backend-for-Frontend (BFF) with RBAC Auth.

Serves:
  - /admin-api/auth/*  -> PBKDF2 + HMAC-SHA256 Auth & RBAC User Management
  - /admin-api/crm/*   -> Protected GitHub Issues CRM Adapter
  - /admin-api/jira/*  -> Protected Jira Cloud REST API v3 Adapter
  - /accounting/       -> Embedded Accounting & Invoicing Suite (Same-Origin)
  - /Base/             -> 58 Mermaid Diagrams Viewer
  - /admin/ & /portal/ -> Lovable-style Unified Hub Frontend
"""

from __future__ import annotations

import os
import sqlite3
import urllib.error
from pathlib import Path
from typing import Any, Callable

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from portal.bff.adapters.github_crm_adapter import GitHubCrmAdapter
from portal.bff.adapters.jira_cloud_adapter import JiraCloudAdapter
from portal.bff.auth import AuthenticatedUser, HubAuthStore
from portal.bff.config import BffSettings, load_settings

REPO_ROOT = Path(__file__).resolve().parents[2]
PORTAL_DIR = REPO_ROOT / "portal"
ACCOUNTING_PUBLIC_DIR = REPO_ROOT / "HR_FIN" / "accounting-suite" / "public"
BASE_DIR = REPO_ROOT / "Base"
DEFAULT_AUTH_DB = PORTAL_DIR / "bff" / "hub_users.sqlite"


class BootstrapAdminDTO(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=160)
    password: str = Field(min_length=8, max_length=128)


class LoginDTO(BaseModel):
    email: str = Field(min_length=5, max_length=160)
    password: str = Field(min_length=1, max_length=128)


class CreateUserDTO(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=160)
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="COMERCIAL")


class ToggleUserDTO(BaseModel):
    is_active: bool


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


def _resolve_auth_db_path() -> Path:
    custom_path = os.getenv("HUB_AUTH_DB_PATH", "").strip()
    if custom_path:
        return Path(custom_path)
    return DEFAULT_AUTH_DB


def create_app(
    settings: BffSettings | None = None,
    auth_store: HubAuthStore | None = None,
) -> FastAPI:
    cfg = settings or load_settings()
    auth = auth_store or HubAuthStore(_resolve_auth_db_path())

    app = FastAPI(
        title="DagroBI & StatsFirmCo Unified Hub BFF",
        version="2.1.0",
        docs_url="/admin-api/docs",
        openapi_url="/admin-api/openapi.json",
    )

    def get_current_user(
        authorization: str | None = Header(default=None),
    ) -> AuthenticatedUser:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Autenticación requerida. Inicia sesión en el portal corporativo.",
            )
        token = authorization.removeprefix("Bearer ").strip()
        user = auth.verify_token(token)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sesión inválida o expirada.",
            )
        return user

    def require_permission(permission: str) -> Callable[..., AuthenticatedUser]:
        def _checker(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
            if not user.has_permission(permission):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Acceso denegado: tu rol {user.role} no tiene permiso '{permission}'.",
                )
            return user

        return _checker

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

    # -------------------- AUTH & RBAC ENDPOINTS --------------------
    @app.get("/admin-api/auth/bootstrap-status")
    def bootstrap_status() -> dict[str, bool]:
        return {"needs_bootstrap": not auth.has_any_users()}

    @app.post("/admin-api/auth/bootstrap", status_code=201)
    def bootstrap_admin(payload: BootstrapAdminDTO) -> dict[str, Any]:
        try:
            auth.bootstrap_admin(
                full_name=payload.full_name,
                email=payload.email,
                password=payload.password,
            )
            user, token = auth.authenticate(payload.email, payload.password)
            return {
                "access_token": token,
                "user": {
                    "id": user.id,
                    "full_name": user.full_name,
                    "email": user.email,
                    "role": user.role,
                    "permissions": list(user.permissions),
                },
            }
        except PermissionError as err:
            raise HTTPException(status_code=409, detail=str(err)) from err
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err

    @app.post("/admin-api/auth/login")
    def login(payload: LoginDTO) -> dict[str, Any]:
        try:
            user, token = auth.authenticate(payload.email, payload.password)
        except PermissionError as err:
            raise HTTPException(status_code=401, detail=str(err)) from err
        return {
            "access_token": token,
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role,
                "permissions": list(user.permissions),
            },
        }

    @app.get("/admin-api/auth/me")
    def me(user: AuthenticatedUser = Depends(get_current_user)) -> dict[str, Any]:
        return {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role,
            "permissions": list(user.permissions),
        }

    @app.get("/admin-api/auth/users")
    def list_users(
        _admin: AuthenticatedUser = Depends(require_permission("users:manage")),
    ) -> dict[str, Any]:
        users = auth.list_users()
        return {"items": users, "count": len(users)}

    @app.post("/admin-api/auth/users", status_code=201)
    def create_user(
        payload: CreateUserDTO,
        _admin: AuthenticatedUser = Depends(require_permission("users:manage")),
    ) -> dict[str, Any]:
        try:
            return auth.create_user(
                full_name=payload.full_name,
                email=payload.email,
                password=payload.password,
                role=payload.role,
            )
        except sqlite3.IntegrityError as err:
            raise HTTPException(status_code=409, detail="Ya existe un usuario con ese correo.") from err
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err

    @app.patch("/admin-api/auth/users/{user_id}")
    def toggle_user(
        user_id: int,
        payload: ToggleUserDTO,
        admin: AuthenticatedUser = Depends(require_permission("users:manage")),
    ) -> dict[str, Any]:
        if user_id == admin.id and not payload.is_active:
            raise HTTPException(status_code=400, detail="No puedes desactivar tu propia cuenta ADMIN.")
        auth.set_user_active(user_id, payload.is_active)
        return {"id": user_id, "is_active": payload.is_active}

    # -------------------- STATUS (PROTECTED) --------------------
    @app.get("/admin-api/status")
    def bff_status(
        user: AuthenticatedUser = Depends(require_permission("hub:read")),
    ) -> dict[str, Any]:
        return {
            "status": "online",
            "user_role": user.role,
            "github_configured": cfg.github_configured,
            "jira_configured": cfg.jira_configured,
            "github_repo": cfg.github_repo,
            "jira_project_key": cfg.jira_project_key,
        }

    # -------------------- CRM ENDPOINTS (PROTECTED) --------------------
    @app.get("/admin-api/crm/issues")
    def list_crm_issues(
        _user: AuthenticatedUser = Depends(require_permission("crm:read")),
    ) -> dict[str, Any]:
        try:
            items = _github().list_issues()
            return {"items": items, "count": len(items)}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"GitHub API HTTP {err.code}") from err

    @app.post("/admin-api/crm/issues", status_code=201)
    def create_crm_issue(
        payload: CrmIssueCreateDTO,
        _user: AuthenticatedUser = Depends(require_permission("crm:write")),
    ) -> dict[str, Any]:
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
    def add_crm_labels(
        issue_number: int,
        payload: CrmLabelsDTO,
        _user: AuthenticatedUser = Depends(require_permission("crm:write")),
    ) -> dict[str, Any]:
        try:
            return _github().add_labels(issue_number, payload.labels)
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"GitHub API HTTP {err.code}") from err

    # -------------------- JIRA ENDPOINTS (PROTECTED) --------------------
    @app.get("/admin-api/jira/issues")
    def list_jira_issues(
        _user: AuthenticatedUser = Depends(require_permission("jira:read")),
    ) -> dict[str, Any]:
        try:
            items = _jira().list_issues()
            return {"items": items, "count": len(items)}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.post("/admin-api/jira/issues", status_code=201)
    def create_jira_issue(
        payload: JiraIssueCreateDTO,
        _user: AuthenticatedUser = Depends(require_permission("jira:write")),
    ) -> dict[str, Any]:
        try:
            return _jira().create_issue(
                summary=payload.summary,
                description=payload.description,
                labels=payload.labels,
            )
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.post("/admin-api/jira/issues/{issue_key}/comments")
    def comment_jira_issue(
        issue_key: str,
        payload: JiraCommentDTO,
        _user: AuthenticatedUser = Depends(require_permission("jira:write")),
    ) -> dict[str, Any]:
        try:
            _jira().add_comment(issue_key, payload.text)
            return {"key": issue_key, "status": "commented"}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.get("/admin-api/jira/issues/{issue_key}/transitions")
    def list_jira_transitions(
        issue_key: str,
        _user: AuthenticatedUser = Depends(require_permission("jira:write")),
    ) -> dict[str, Any]:
        try:
            transitions = _jira().get_transitions(issue_key)
            return {"key": issue_key, "transitions": transitions}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.post("/admin-api/jira/issues/{issue_key}/transitions")
    def apply_jira_transition(
        issue_key: str,
        payload: JiraTransitionDTO,
        _user: AuthenticatedUser = Depends(require_permission("jira:write")),
    ) -> dict[str, Any]:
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
