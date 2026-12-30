"""DagroBI & StatsolBI Unified Hub — FastAPI Backend-for-Frontend (BFF) v3.1.

Hexagonal Architecture (Ports & Adapters) serving:
  - /admin-api/auth/*        -> PBKDF2 + HMAC-SHA256 Auth & 8-Role BPMN RBAC
  - /admin-api/dashboard/*   -> Deliverables Progress & Executive KPIs
  - /admin-api/crm/*         -> Strictly Isolated GitHub CRM Adapter (crm:* only)
  - /admin-api/jira/*        -> Multi-Project Jira Cloud Adapter (DAG vs CRM)
  - /admin-api/linear/*      -> Full CRUD Linear GraphQL Adapter
  - /admin-api/mail/*        -> Corporate Email Adapter (EmailProviderPort)
  - /admin-api/alerts/*      -> Proactive AI Compliance Monitor (Jira & GitHub)
  - /admin-api/pancha/*      -> Pancha AI Business (DeepSeek/Qwen + HITL ISO 42001)
  - /accounting/             -> Dual Accounting & Invoicing Suite (Same-Origin)
  - /Base/                   -> Brand Assets, BPMN Processes & Legal Index
  - /admin/ & /portal/       -> Glassmorphism Unified Hub Frontend
"""

from __future__ import annotations

import os
import re
import sqlite3
import urllib.error
from pathlib import Path
from typing import Any, Callable

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Query, Response, UploadFile, status
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from portal.bff.corporate_operations import CorporateOperations
from portal.bff.corporate_routes import make_corporate_router
from scripts.corporate_document_catalog import DOCUMENT_FIELDS, DOCUMENT_TITLES
from portal.bff.adapters.compliance_monitor import ComplianceMonitor
from portal.bff.adapters.document_editor_adapter import DocumentEditorAdapter
from portal.bff.adapters.email_adapter import CorporateEmailAdapter
from portal.bff.adapters.github_crm_adapter import GitHubCrmAdapter
from portal.bff.adapters.jira_cloud_adapter import JiraCloudAdapter
from portal.bff.adapters.linear_adapter import LinearGraphQLAdapter
from portal.bff.adapters.meta_business_adapter import MetaBusinessAdapter
from portal.bff.adapters.pancha_ai_adapter import (
    DeepSeekLlmAdapter,
    PanchaOrchestrator,
    extract_document_text,
)
from portal.bff.adapters.wompi_checkout_adapter import WompiCheckoutAdapter
from portal.bff.auth import AuthenticatedUser, HubAuthStore
from portal.bff.config import BffSettings, load_settings

REPO_ROOT = Path(__file__).resolve().parents[2]
PORTAL_DIR = REPO_ROOT / "portal"
ACCOUNTING_PUBLIC_DIR = REPO_ROOT / "HR_FIN" / "accounting-suite" / "public"
BASE_DIR = REPO_ROOT / "Base"
DEFAULT_AUTH_DB = PORTAL_DIR / "bff" / "hub_users.sqlite"
MAX_PANCHA_UPLOAD_BYTES = 10 * 1024 * 1024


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
    role: str = Field(default="DA")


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
    project_key: str = Field(default="DAG")
    issue_type: str | None = Field(default=None)


class JiraCommentDTO(BaseModel):
    text: str = Field(min_length=1, max_length=3000)


class JiraTransitionDTO(BaseModel):
    transition_id: str = Field(min_length=1, max_length=40)


class LinearIssueCreateDTO(BaseModel):
    team_id: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=2, max_length=250)
    description: str = Field(default="")
    priority: int = Field(default=2, ge=0, le=4)


class LinearCommentDTO(BaseModel):
    body: str = Field(min_length=1, max_length=3000)


class LinearStateDTO(BaseModel):
    state_id: str = Field(min_length=1, max_length=120)


class SendEmailDTO(BaseModel):
    to_email: str = Field(min_length=5, max_length=180)
    subject: str = Field(min_length=2, max_length=200)
    body: str = Field(min_length=1, max_length=10000)


class PanchaChatDTO(BaseModel):
    message: str = Field(min_length=1, max_length=3000)
    history: list[dict[str, str]] = Field(default_factory=list)


class MetaPostCreateDTO(BaseModel):
    message: str = Field(min_length=2, max_length=5000)
    link: str = Field(default="")


class MetaWhatsAppSendDTO(BaseModel):
    to_phone: str = Field(min_length=10, max_length=20)
    text: str = Field(min_length=1, max_length=2000)


class DocumentSectionDTO(BaseModel):
    heading: str = Field(default="", max_length=200)
    body: str = Field(default="", max_length=15000)
    bullets: list[str] = Field(default_factory=list)
    table: dict[str, Any] | None = None
    callout: dict[str, Any] | None = None


class DocumentSaveDTO(BaseModel):
    code: str = Field(default="", max_length=40)
    title: str = Field(min_length=2, max_length=200)
    subtitle: str = Field(default="", max_length=240)
    version: str = Field(default="3.0", max_length=20)
    date: str = Field(default="{{fecha_emision}}", max_length=40)
    standards: str = Field(default="", max_length=240)
    include_wompi: bool = Field(default=False)
    include_signatures: bool = Field(default=True)
    left_party: str = Field(default="POR STATSOLBI & DAGROBI", max_length=120)
    right_party: str = Field(default="POR EL CLIENTE", max_length=120)
    variables: dict[str, str] = Field(default_factory=dict)
    sections: list[DocumentSectionDTO] = Field(default_factory=list)


class LeadClosingPackageDTO(BaseModel):
    fecha_emision: str = Field(default="", max_length=40)
    codigo_contable: str = Field(default="", max_length=64)
    deal_ref: str = Field(default="", max_length=64)
    unidad_negocio: str = Field(default="StatsolBI", max_length=64)
    cliente_razon_social: str = Field(min_length=2, max_length=180)
    cliente_nit: str = Field(default="", max_length=60)
    cliente_ciudad: str = Field(default="Bogotá D.C.", max_length=100)
    cliente_direccion: str = Field(default="", max_length=200)
    cliente_representante: str = Field(default="", max_length=160)
    cliente_cargo: str = Field(default="Representante Legal", max_length=120)
    cliente_documento_rep: str = Field(default="", max_length=60)
    cliente_correo: str = Field(default="", max_length=160)
    cliente_telefono: str = Field(default="", max_length=60)
    proyecto_nombre: str = Field(default="", max_length=200)
    servicios_codigos: str = Field(default="", max_length=240)
    alcance_resumen: str = Field(default="", max_length=3000)
    plazo_semanas: str = Field(default="6 semanas", max_length=80)
    valor_base_cop: float = Field(default=0, ge=0, le=99_999_999_999)
    descuento_pct: float = Field(default=0, ge=0, le=35)
    excede_umbral_iva_54m: bool = Field(default=False)
    emisor_nombre: str = Field(default="", max_length=180)
    emisor_nit: str = Field(default="", max_length=60)
    emisor_firmante: str = Field(default="", max_length=160)
    emisor_contacto: str = Field(default="", max_length=160)
    terceros_referencia: str = Field(default="", max_length=120)
    entregable_1: str = Field(default="", max_length=400)
    entregable_2: str = Field(default="", max_length=400)
    entregable_3: str = Field(default="", max_length=400)
    plan_contratado: str = Field(default="", max_length=200)
    doc_ids: list[str] = Field(default_factory=list)
    persist_to_editor: bool = Field(default=False)


class WompiCheckoutSessionDTO(BaseModel):
    reference: str = Field(min_length=2, max_length=64)
    amount_in_cents: int = Field(gt=0, le=99_999_999_999)
    currency: str = Field(default="COP", max_length=6)
    redirect_url: str = Field(default="", max_length=400)
    customer_email: str = Field(default="", max_length=160)
    customer_name: str = Field(default="", max_length=160)
    customer_nit: str = Field(default="", max_length=40)
    customer_phone: str = Field(default="", max_length=40)


class WompiConfigUpdateDTO(BaseModel):
    public_key: str = Field(min_length=10, max_length=160)
    integrity_secret: str = Field(min_length=10, max_length=200)
    redirect_url: str = Field(default="", max_length=400)


def _resolve_auth_db_path() -> Path:
    custom_path = os.getenv("HUB_AUTH_DB_PATH", "").strip()
    if custom_path:
        return Path(custom_path)
    return DEFAULT_AUTH_DB


def _serialize_user(user: AuthenticatedUser) -> dict[str, Any]:
    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "area": user.area,
        "team": user.team,
        "allowed_modules": list(user.allowed_modules),
        "bpmn_processes": list(user.bpmn_processes),
        "permissions": list(user.permissions),
    }


def create_app(
    settings: BffSettings | None = None,
    auth_store: HubAuthStore | None = None,
    doc_editor: DocumentEditorAdapter | None = None,
) -> FastAPI:
    cfg = settings or load_settings()
    auth = auth_store or HubAuthStore(_resolve_auth_db_path())
    docs_adapter = doc_editor or DocumentEditorAdapter()
    mail_adapter = CorporateEmailAdapter(
        smtp_host=cfg.mail_smtp_host,
        smtp_port=cfg.mail_smtp_port,
        user=cfg.mail_user,
        password=cfg.mail_password,
    )
    pancha = PanchaOrchestrator(
        DeepSeekLlmAdapter(
            api_key=cfg.llm_api_key,
            base_url=cfg.llm_base_url,
            model=cfg.llm_model,
            fallback_model=cfg.llm_fallback_model,
        )
    )

    app = FastAPI(
        title="DagroBI & StatsolBI Unified Hub BFF",
        version="3.1.0",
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

    app.router.routes.extend(make_corporate_router(require_permission, lambda: _jira()).routes)

    def _corporate_store() -> CorporateOperations:
        default_db = REPO_ROOT / ".corporate-data" / "operations.sqlite"
        return CorporateOperations(os.getenv("HUB_CORPORATE_DB") or default_db)

    def _github() -> GitHubCrmAdapter:
        if not cfg.github_configured:
            raise HTTPException(
                status_code=503,
                detail="GITHUB_TOKEN no configurado en el servidor BFF.",
            )
        return GitHubCrmAdapter(cfg.github_token, cfg.github_repo)

    def _jira() -> JiraCloudAdapter:
        fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
        if not fresh_cfg.jira_configured:
            raise HTTPException(
                status_code=503,
                detail="Credenciales de Jira Cloud no configuradas en el servidor BFF.",
            )
        return JiraCloudAdapter(
            base_url=fresh_cfg.jira_base_url,
            user_email=fresh_cfg.jira_user_email,
            api_token=fresh_cfg.jira_api_token,
            project_key=fresh_cfg.jira_project_key,
            issue_type=fresh_cfg.jira_issue_type,
            engineering_project_key=fresh_cfg.jira_engineering_project_key,
        )

    def _linear() -> LinearGraphQLAdapter:
        fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
        if not fresh_cfg.linear_configured:
            raise HTTPException(
                status_code=503,
                detail="LINEAR_API_KEY no configurado en portal/bff/.env.",
            )
        return LinearGraphQLAdapter(fresh_cfg.linear_api_key)

    def _wompi() -> WompiCheckoutAdapter:
        fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
        return WompiCheckoutAdapter(
            public_key=fresh_cfg.wompi_public_key,
            integrity_secret=fresh_cfg.wompi_integrity_secret,
            default_redirect_url=fresh_cfg.wompi_redirect_url,
        )

    @app.get("/admin-api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "dagrobi-hub-bff", "version": "3.1.0"}

    # -------------------- AUTH & BPMN RBAC ENDPOINTS --------------------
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
            return {"access_token": token, "user": _serialize_user(user)}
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
        return {"access_token": token, "user": _serialize_user(user)}

    @app.get("/admin-api/auth/me")
    def me(user: AuthenticatedUser = Depends(get_current_user)) -> dict[str, Any]:
        return _serialize_user(user)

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

    # -------------------- STATUS & DELIVERABLES DASHBOARD --------------------
    @app.get("/admin-api/status")
    def bff_status(
        user: AuthenticatedUser = Depends(require_permission("hub:read")),
    ) -> dict[str, Any]:
        return {
            "status": "online",
            "version": "3.1.0",
            "user_role": user.role,
            "user_area": user.area,
            "github_configured": cfg.github_configured,
            "jira_configured": cfg.jira_configured,
            "linear_configured": cfg.linear_configured,
            "llm_configured": cfg.llm_configured,
            "mail_configured": cfg.mail_configured,
            "github_repo": cfg.github_repo,
            "jira_project_key": cfg.jira_project_key,
            "jira_engineering_project_key": cfg.jira_engineering_project_key,
        }

    @app.get("/admin-api/dashboard/deliverables")
    def deliverables_dashboard(
        user: AuthenticatedUser = Depends(require_permission("dashboard:read")),
    ) -> dict[str, Any]:
        jira_items: list[dict[str, Any]] = []
        crm_items: list[dict[str, Any]] = []
        linear_items: list[dict[str, Any]] = []
        if cfg.jira_configured:
            try:
                jira_items = _jira().list_issues(max_results=50, project_key="ALL")
            except Exception:
                jira_items = []
        if cfg.github_configured:
            try:
                crm_items = _github().list_issues(crm_only=True)
            except Exception:
                crm_items = []
        if cfg.linear_configured:
            try:
                linear_items = _linear().list_issues(limit=30)
            except Exception:
                linear_items = []

        done_names = {"listo", "done", "cerrado", "closed", "finalizado", "completed"}
        jira_done = sum(1 for i in jira_items if str(i.get("status", "")).lower() in done_names)
        dag_items = [i for i in jira_items if i.get("project_key") == cfg.jira_engineering_project_key]
        crm_jira = [i for i in jira_items if i.get("project_key") == cfg.jira_project_key]
        progress_pct = round((jira_done / len(jira_items)) * 100, 1) if jira_items else 0.0

        return {
            "role": user.role,
            "area": user.area,
            "summary": {
                "total_jira": len(jira_items),
                "jira_dag_count": len(dag_items),
                "jira_crm_count": len(crm_jira),
                "jira_done_count": jira_done,
                "deliverables_progress_pct": progress_pct,
                "github_crm_open": len(crm_items),
                "linear_open": len(linear_items),
            },
            "recent_dag": dag_items[:8],
        }

    # -------------------- CRM ENDPOINTS (STRICT crm:* ISOLATION) --------------------
    @app.get("/admin-api/crm/issues")
    def list_crm_issues(
        _user: AuthenticatedUser = Depends(require_permission("crm:read")),
    ) -> dict[str, Any]:
        try:
            items = _github().list_issues(crm_only=True)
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

    # -------------------- JIRA MULTI-PROJECT ENDPOINTS (DAG vs CRM) --------------------
    @app.get("/admin-api/jira/projects")
    def list_jira_projects(
        _user: AuthenticatedUser = Depends(require_permission("jira:read")),
    ) -> dict[str, Any]:
        try:
            items = _jira().list_projects()
            return {"items": items, "count": len(items)}
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}") from err

    @app.get("/admin-api/jira/issues")
    def list_jira_issues(
        project_key: str = Query(default="ALL"),
        _user: AuthenticatedUser = Depends(require_permission("jira:read")),
    ) -> dict[str, Any]:
        try:
            items = _jira().list_issues(project_key=project_key)
            return {"items": items, "count": len(items), "project_key": project_key}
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
                project_key=payload.project_key,
                issue_type=payload.issue_type,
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
        _user: AuthenticatedUser = Depends(require_permission("jira:read")),
    ) -> dict[str, Any]:
        try:
            transitions = _jira().get_transitions(issue_key)
            return {"key": issue_key, "transitions": transitions}
        except urllib.error.HTTPError as err:
            err_body = err.read().decode("utf-8", errors="replace")[:300]
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}: {err_body}") from err

    @app.post("/admin-api/jira/issues/{issue_key}/transitions")
    def apply_jira_transition(
        issue_key: str,
        payload: JiraTransitionDTO,
        _user: AuthenticatedUser = Depends(require_permission("jira:write")),
    ) -> dict[str, Any]:
        try:
            return _jira().transition_issue(issue_key, payload.transition_id)
        except urllib.error.HTTPError as err:
            err_body = err.read().decode("utf-8", errors="replace")[:300]
            raise HTTPException(status_code=502, detail=f"Jira API HTTP {err.code}: {err_body}") from err

    # -------------------- LINEAR FULL CRUD ENDPOINTS --------------------
    @app.get("/admin-api/linear/teams")
    def list_linear_teams(
        _user: AuthenticatedUser = Depends(require_permission("linear:read")),
    ) -> dict[str, Any]:
        try:
            items = _linear().list_teams()
            return {"items": items, "count": len(items)}
        except Exception as err:
            raise HTTPException(status_code=502, detail=str(err)) from err

    @app.get("/admin-api/linear/issues")
    def list_linear_issues(
        team_key: str | None = Query(default=None),
        _user: AuthenticatedUser = Depends(require_permission("linear:read")),
    ) -> dict[str, Any]:
        try:
            items = _linear().list_issues(team_key=team_key)
            return {"items": items, "count": len(items)}
        except Exception as err:
            raise HTTPException(status_code=502, detail=str(err)) from err

    @app.post("/admin-api/linear/issues", status_code=201)
    def create_linear_issue(
        payload: LinearIssueCreateDTO,
        _user: AuthenticatedUser = Depends(require_permission("linear:write")),
    ) -> dict[str, Any]:
        try:
            return _linear().create_issue(
                team_id=payload.team_id,
                title=payload.title,
                description=payload.description,
                priority=payload.priority,
            )
        except Exception as err:
            raise HTTPException(status_code=502, detail=str(err)) from err

    @app.post("/admin-api/linear/issues/{issue_id}/comments")
    def comment_linear_issue(
        issue_id: str,
        payload: LinearCommentDTO,
        _user: AuthenticatedUser = Depends(require_permission("linear:write")),
    ) -> dict[str, Any]:
        try:
            return _linear().add_comment(issue_id, payload.body)
        except Exception as err:
            raise HTTPException(status_code=502, detail=str(err)) from err

    @app.patch("/admin-api/linear/issues/{issue_id}/state")
    def update_linear_state(
        issue_id: str,
        payload: LinearStateDTO,
        _user: AuthenticatedUser = Depends(require_permission("linear:write")),
    ) -> dict[str, Any]:
        try:
            return _linear().update_issue_state(issue_id, payload.state_id)
        except Exception as err:
            raise HTTPException(status_code=502, detail=str(err)) from err

    def _meta() -> MetaBusinessAdapter:
        fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
        if not fresh_cfg.meta_configured:
            raise HTTPException(
                status_code=503,
                detail="META_ACCESS_TOKEN y META_PAGE_ID no configurados en portal/bff/.env.",
            )
        return MetaBusinessAdapter(
            access_token=fresh_cfg.meta_access_token,
            page_id=fresh_cfg.meta_page_id,
            ig_business_id=fresh_cfg.meta_ig_business_id,
            ad_account_id=fresh_cfg.meta_ad_account_id,
            whatsapp_phone_id=fresh_cfg.meta_whatsapp_phone_id,
        )

    @app.get("/admin-api/meta/overview")
    def meta_overview(
        _user: AuthenticatedUser = Depends(require_permission("meta:read")),
    ) -> dict[str, Any]:
        adapter = _meta()
        try:
            page = adapter.get_page_profile()
            ig = adapter.get_instagram_profile()
            posts = adapter.list_posts(limit=10)
            campaigns = adapter.list_ad_campaigns(limit=12)
            return {
                "configured": True,
                "page": page,
                "instagram": ig,
                "posts": posts,
                "campaigns": campaigns,
            }
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Meta Graph API HTTP {err.code}") from err

    @app.post("/admin-api/meta/posts", status_code=201)
    def meta_publish_post(
        payload: MetaPostCreateDTO,
        _user: AuthenticatedUser = Depends(require_permission("meta:write")),
    ) -> dict[str, Any]:
        try:
            return _meta().publish_post(message=payload.message, link=payload.link)
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"Meta Graph API HTTP {err.code}") from err

    @app.post("/admin-api/meta/whatsapp", status_code=201)
    def meta_send_whatsapp(
        payload: MetaWhatsAppSendDTO,
        _user: AuthenticatedUser = Depends(require_permission("meta:write")),
    ) -> dict[str, Any]:
        try:
            return _meta().send_whatsapp_text(to_phone=payload.to_phone, text=payload.text)
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except urllib.error.HTTPError as err:
            raise HTTPException(status_code=502, detail=f"WhatsApp Cloud API HTTP {err.code}") from err

    # -------------------- CORPORATE EMAIL & PROACTIVE AI ALERTS --------------------
    def _mail() -> CorporateEmailAdapter:
        fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
        mail_adapter.reconfigure(
            smtp_host=fresh_cfg.mail_smtp_host,
            smtp_port=fresh_cfg.mail_smtp_port,
            user=fresh_cfg.mail_user,
            password=fresh_cfg.mail_password,
        )
        return mail_adapter

    @app.get("/admin-api/mail/messages")
    def list_mail_messages(
        _user: AuthenticatedUser = Depends(require_permission("mail:access")),
    ) -> dict[str, Any]:
        adapter = _mail()
        items = adapter.list_messages()
        return {
            "configured": adapter.is_configured,
            "items": items,
            "count": len(items),
        }

    @app.post("/admin-api/mail/send", status_code=201)
    def send_corporate_email(
        payload: SendEmailDTO,
        user: AuthenticatedUser = Depends(require_permission("mail:access")),
    ) -> dict[str, Any]:
        try:
            return _mail().send_email(
                sender_name=user.full_name,
                to_email=payload.to_email,
                subject=payload.subject,
                body=payload.body,
            )
        except Exception as err:
            raise HTTPException(status_code=502, detail=f"Error enviando correo: {err}") from err

    @app.get("/admin-api/alerts/compliance")
    def get_compliance_alerts(
        _user: AuthenticatedUser = Depends(require_permission("alerts:read")),
    ) -> dict[str, Any]:
        alerts: list[dict[str, Any]] = []
        if cfg.jira_configured:
            try:
                alerts.extend(ComplianceMonitor.evaluate_jira_issues(_jira().list_issues(project_key="ALL")))
            except Exception:
                pass
        if cfg.github_configured:
            try:
                alerts.extend(ComplianceMonitor.evaluate_github_prs(_github().list_dev_pull_requests()))
            except Exception:
                pass
        return {"items": alerts, "count": len(alerts)}

    # -------------------- PANCHA AI BUSINESS (DEEPSEEK/QWEN + HITL) --------------------
    @app.post("/admin-api/pancha/chat")
    def pancha_chat(
        payload: PanchaChatDTO,
        user: AuthenticatedUser = Depends(require_permission("pancha:use")),
    ) -> dict[str, Any]:
        # Hot-reload LLM credentials from .env if updated while server is running
        fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
        pancha.update_llm(
            DeepSeekLlmAdapter(
                api_key=fresh_cfg.llm_api_key,
                base_url=fresh_cfg.llm_base_url,
                model=fresh_cfg.llm_model,
                fallback_model=fresh_cfg.llm_fallback_model,
            )
        )

        # Gather real-time authorized operational context (Jira DAG/CRM, GitHub CRM, Corporate Cases, Templates, Alerts)
        jira_lines: list[str] = []
        crm_lines: list[str] = []
        alert_lines: list[str] = []
        case_lines: list[str] = []
        doc_lines: list[str] = []
        if fresh_cfg.jira_configured and user.has_permission("jira:read"):
            try:
                j_items = _jira().list_issues(max_results=15, project_key="ALL")
                jira_lines = [
                    f"- {i['key']} [{i['status']}] ({i['assignee']}): {i['summary']}"
                    for i in j_items[:12]
                ]
                alert_lines.extend(
                    f"- [{a['severity']}] {a['title']}"
                    for a in ComplianceMonitor.evaluate_jira_issues(j_items)[:6]
                )
            except Exception:
                pass
        if fresh_cfg.github_configured and user.has_permission("crm:read"):
            try:
                c_items = _github().list_issues(crm_only=True, limit=10)
                crm_lines = [f"- #{c['number']} {c['title']}" for c in c_items[:8]]
            except Exception:
                pass
        if user.has_permission("legal:read"):
            try:
                cases_list = _corporate_store().list_cases()
                case_lines = [
                    f"- ID {c['id'][:8]} | Cliente: {c['client']} | Unidad: {c['units']} | Fase: {c['phase']} | Pendientes: {', '.join(c['missing']) or 'Ninguno'}"
                    for c in cases_list[:10]
                ]
                doc_lines = [
                    f"- {d['id']} ({d['code']}): {d['title']}"
                    for d in docs_adapter.list_documents()
                ]
            except Exception:
                pass

        context_parts = [
            f"Expedientes Corporativos activos ({len(case_lines)}):\n" + ("\n".join(case_lines) if case_lines else "Ninguno"),
            f"Plantillas del Editor de Documentos ({len(doc_lines)}):\n" + ("\n".join(doc_lines) if doc_lines else "Sin acceso"),
            f"Tareas Jira activas ({len(jira_lines)}):\n" + ("\n".join(jira_lines) if jira_lines else "Ninguna"),
            f"Leads/CRM GitHub ({len(crm_lines)}):\n" + ("\n".join(crm_lines) if crm_lines else "Ninguno"),
            f"Alertas de cumplimiento ({len(alert_lines)}):\n" + ("\n".join(alert_lines) if alert_lines else "Sin alertas"),
        ]
        live_context = "\n\n".join(context_parts)
        local_fallback = PanchaOrchestrator.build_smart_local_reply(
            message=payload.message,
            user_name=user.full_name,
            user_role=user.role,
            live_data={
                "jira_lines": jira_lines,
                "crm_lines": crm_lines,
                "alert_lines": alert_lines,
                "case_lines": case_lines,
            },
        )
        return pancha.handle_prompt(
            user_email=user.email,
            user_role=user.role,
            user_area=user.area,
            message=payload.message,
            context_summary=live_context,
            local_fallback=local_fallback,
            history=payload.history,
        )

    @app.post("/admin-api/pancha/chat-upload")
    def pancha_chat_with_document(
        message: str = Form(default="Analiza este documento y rellena los campos correspondientes."),
        history_json: str = Form(default="[]"),
        external_processing_confirmed: bool = Form(default=False),
        file: UploadFile = File(...),
        user: AuthenticatedUser = Depends(require_permission("pancha:use")),
    ) -> dict[str, Any]:
        if not user.has_permission("legal:read"):
            raise HTTPException(status_code=403, detail="Tu rol no tiene permiso para gestionar documentos.")
        if not external_processing_confirmed:
            raise HTTPException(
                status_code=400,
                detail="Marca la casilla de autorización para procesar el archivo adjunto con Gemini.",
            )
        raw_bytes = file.file.read(MAX_PANCHA_UPLOAD_BYTES + 1)
        if len(raw_bytes) > MAX_PANCHA_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="El archivo supera el límite de 10 MB.")
        if not file.filename:
            raise HTTPException(status_code=400, detail="Selecciona un archivo válido (PDF, DOCX, TXT o MD).")

        fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
        if not fresh_cfg.llm_configured:
            raise HTTPException(
                status_code=503,
                detail="Gemini no está configurado. Revisa GEMINI_API_KEY o PANCHA_LLM_API_KEY.",
            )
        pancha.update_llm(
            DeepSeekLlmAdapter(
                api_key=fresh_cfg.llm_api_key,
                base_url=fresh_cfg.llm_base_url,
                model=fresh_cfg.llm_model,
                fallback_model=fresh_cfg.llm_fallback_model,
            )
        )

        try:
            source_text = extract_document_text(file.filename, raw_bytes)
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err

        low = message.lower()
        clean_fname = Path(file.filename).name
        catalog_items = docs_adapter.list_documents()
        available_ids = [d["id"] for d in catalog_items]

        try:
            # Mode 1: User asks to create or open a Corporate Expediente in Operación Corporativa
            if any(k in low for k in ("expediente", "operacion corporativa", "operación corporativa", "caso corporativo")):
                case_keys = [
                    "client", "third_party", "crm_reference", "units", "service_type",
                    "contract_value", "issuer_name", "issuer_nit", "signer_name",
                    "client_signer", "client_signer_role",
                ]
                extracted = pancha.fill_structured_fields(
                    title="Nuevo Expediente Corporativo",
                    field_names=case_keys,
                    source_text=source_text,
                    instructions=message,
                )["fields"]
                raw_unit = (extracted.get("units") or "").upper()
                units = "DAGROBI" if "DAGROBI" in raw_unit and "STATSOLBI" not in raw_unit else (
                    "STATSOLBI & DAGROBI" if ("DAGROBI" in raw_unit and "STATSOLBI" in raw_unit) else "STATSOLBI"
                )
                raw_svc = (extracted.get("service_type") or "").lower()
                svc = "datos" if "dato" in raw_svc or "bi" in raw_svc else (
                    "empresarial" if "empres" in raw_svc or "consult" in raw_svc else "software"
                )
                raw_val = re.sub(r"[^0-9.]", "", extracted.get("contract_value", "")) or "0"
                case_payload = {
                    "client": extracted.get("client") or f"Cliente ({clean_fname})",
                    "third_party": extracted.get("third_party") or f"TER-{clean_fname[:10].upper()}",
                    "crm_reference": extracted.get("crm_reference", ""),
                    "units": units,
                    "service_type": svc,
                    "contract_value": raw_val,
                    "issuer_name": extracted.get("issuer_name", ""),
                    "issuer_nit": extracted.get("issuer_nit", ""),
                    "signer_name": extracted.get("signer_name", ""),
                    "client_signer": extracted.get("client_signer", ""),
                    "client_signer_role": extracted.get("client_signer_role", ""),
                }
                res = pancha.propose_pending_action(
                    user_email=user.email,
                    user_role=user.role,
                    action_type="create_corporate_case",
                    target=f"Expediente Corporativo · {case_payload['client']} ({units})",
                    payload=case_payload,
                    reply_prefix=(
                        f"Extraje los datos desde **{clean_fname}** y rellené el formulario de **Expedientes y operación corporativa** "
                        f"para **{case_payload['client']}**."
                    ),
                )
                res["ui_action"] = {"type": "open_and_fill_corporate_case", "fields": case_payload}
                return res

            # Mode 2: User asks to fill the full Lead-Closing Package Modal (10+ docs ZIP)
            if any(k in low for k in ("paquete", "cierre", "todos los documentos", "todo el paquete", "zip")):
                lead_keys = [
                    "cliente_razon_social", "cliente_nit", "cliente_representante", "cliente_cargo",
                    "cliente_documento_rep", "cliente_correo", "cliente_ciudad", "cliente_telefono",
                    "emisor_nombre", "emisor_nit", "emisor_firmante", "terceros_referencia",
                    "codigo_contable", "unidad_negocio", "proyecto_nombre", "servicios_codigos",
                    "plazo_semanas", "alcance_resumen", "entregable_1", "entregable_2",
                    "entregable_3", "valor_base_cop",
                ]
                extracted = pancha.fill_structured_fields(
                    title="Expediente Completo de Cierre de Lead y Carta de Proyecto",
                    field_names=lead_keys,
                    source_text=source_text,
                    instructions=message,
                )
                filled = extracted["fields"]
                return {
                    "reply": (
                        f"Listo: analicé **{clean_fname}** y completé **{len(filled)} campos** en el **Generador de Carta de Proyecto y Expediente de Cierre** "
                        f"({len(extracted['unfilled'])} campos no figuraban en el archivo y quedaron para revisión humana)."
                    ),
                    "llm_connected": True,
                    "requires_approval": False,
                    "pending_action": None,
                    "ui_action": {"type": "open_and_fill_lead_close", "fields": filled},
                }

            # Mode 3 (Default when uploading a document): Fill the matching Legal/Project Template in Document Editor!
            target_doc_id = PanchaOrchestrator.resolve_template_id_from_text(message, available_ids)
            template = docs_adapter.get_document(target_doc_id)
            filled_res = pancha.fill_document_variables(
                document=template,
                source_text=source_text,
                instructions=message,
            )
            filled_count = len(filled_res["variables"])
            missing_count = len(filled_res["unfilled"])
            return {
                "reply": (
                    f"Analicé **{clean_fname}** y rellené **{filled_count} campo(s)** en la plantilla **{template.get('title')}** (`{target_doc_id}`). "
                    f"Ya la abrí en el **Editor de Documentos** para tu revisión ({missing_count} campo(s) sin dato explícito en el archivo)."
                ),
                "llm_connected": True,
                "requires_approval": False,
                "pending_action": None,
                "ui_action": {
                    "type": "open_and_fill_template",
                    "doc_id": target_doc_id,
                    "filename": clean_fname,
                    "variables": filled_res["variables"],
                    "unfilled": filled_res["unfilled"],
                },
            }
        except RuntimeError as err:
            raise HTTPException(status_code=502, detail=str(err)) from err

    @app.post("/admin-api/pancha/fill-corporate-fields")
    def fill_pancha_corporate_fields(
        target_mode: str = Form(default="draft"),
        draft_kind: str = Form(default="project_charter"),
        service_type: str = Form(default="software"),
        instructions: str = Form(default="", max_length=3000),
        external_processing_confirmed: bool = Form(default=False),
        file: UploadFile = File(...),
        user: AuthenticatedUser = Depends(require_permission("pancha:use")),
    ) -> dict[str, Any]:
        if not user.has_permission("legal:read"):
            raise HTTPException(status_code=403, detail="Tu rol no tiene permiso para gestionar documentos.")
        if not external_processing_confirmed:
            raise HTTPException(
                status_code=400,
                detail="Confirma que autorizas el procesamiento del documento con Gemini.",
            )
        raw_bytes = file.file.read(MAX_PANCHA_UPLOAD_BYTES + 1)
        if len(raw_bytes) > MAX_PANCHA_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="El archivo supera el límite de 10 MB.")
        if not file.filename:
            raise HTTPException(status_code=400, detail="Selecciona un archivo válido.")

        fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
        if not fresh_cfg.llm_configured:
            raise HTTPException(
                status_code=503,
                detail="Gemini no está configurado. Revisa GEMINI_API_KEY o PANCHA_LLM_API_KEY.",
            )
        pancha.update_llm(
            DeepSeekLlmAdapter(
                api_key=fresh_cfg.llm_api_key,
                base_url=fresh_cfg.llm_base_url,
                model=fresh_cfg.llm_model,
                fallback_model=fresh_cfg.llm_fallback_model,
            )
        )

        try:
            source_text = extract_document_text(file.filename, raw_bytes)
            if target_mode == "case":
                title = "Nuevo Expediente Corporativo"
                field_names = [
                    "client", "third_party", "crm_reference", "units", "service_type",
                    "contract_value", "issuer_name", "issuer_nit", "signer_name",
                    "client_signer", "client_signer_role",
                ]
            elif target_mode == "lead_close":
                title = "Expediente de Cierre de Lead y Carta de Proyecto"
                field_names = [
                    "cliente_razon_social", "cliente_nit", "cliente_representante", "cliente_cargo",
                    "cliente_documento_rep", "cliente_correo", "cliente_ciudad", "cliente_telefono",
                    "emisor_nombre", "emisor_nit", "emisor_firmante", "terceros_referencia",
                    "codigo_contable", "unidad_negocio", "proyecto_nombre", "servicios_codigos",
                    "plazo_semanas", "alcance_resumen", "entregable_1", "entregable_2",
                    "entregable_3", "valor_base_cop",
                ]
            else:
                if draft_kind not in DOCUMENT_FIELDS:
                    raise ValueError(f"Tipo de borrador '{draft_kind}' no registrado en el catálogo corporativo.")
                fields_tuple = DOCUMENT_FIELDS[draft_kind]
                if service_type == "empresarial" and draft_kind in ("plan_sprint", "control_desarrollo"):
                    fields_tuple = ("Objetivo del servicio", "Actividades", "Entregables", "Seguimiento")
                field_names = list(fields_tuple)
                title = DOCUMENT_TITLES.get(draft_kind, draft_kind)

            result = pancha.fill_structured_fields(
                title=title,
                field_names=field_names,
                source_text=source_text,
                instructions=instructions,
            )
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except RuntimeError as err:
            raise HTTPException(status_code=502, detail=str(err)) from err

        return {
            "target_mode": target_mode,
            "draft_kind": draft_kind,
            "filename": Path(file.filename).name,
            **result,
        }

    @app.post("/admin-api/pancha/fill-document")
    def fill_pancha_document(
        doc_id: str = Form(min_length=2, max_length=65),
        instructions: str = Form(default="", max_length=3000),
        external_processing_confirmed: bool = Form(default=False),
        file: UploadFile = File(...),
        user: AuthenticatedUser = Depends(require_permission("pancha:use")),
    ) -> dict[str, Any]:
        if not user.has_permission("legal:read"):
            raise HTTPException(status_code=403, detail="Tu rol no tiene permiso para gestionar documentos.")
        if not external_processing_confirmed:
            raise HTTPException(
                status_code=400,
                detail="Confirma que autorizas el procesamiento del documento con Gemini.",
            )
        raw_bytes = file.file.read(MAX_PANCHA_UPLOAD_BYTES + 1)
        if len(raw_bytes) > MAX_PANCHA_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="El archivo supera el límite de 10 MB.")
        if not file.filename:
            raise HTTPException(status_code=400, detail="Selecciona un archivo para rellenar el documento.")
        try:
            source_text = extract_document_text(file.filename, raw_bytes)
            template = docs_adapter.get_document(doc_id)
            fresh_cfg = load_settings(reload_llm=True) if settings is None else cfg
            if not fresh_cfg.llm_configured:
                raise HTTPException(
                    status_code=503,
                    detail="Gemini no está configurado. Revisa GEMINI_API_KEY o PANCHA_LLM_API_KEY.",
                )
            pancha.update_llm(
                DeepSeekLlmAdapter(
                    api_key=fresh_cfg.llm_api_key,
                    base_url=fresh_cfg.llm_base_url,
                    model=fresh_cfg.llm_model,
                    fallback_model=fresh_cfg.llm_fallback_model,
                )
            )
            result = pancha.fill_document_variables(
                document=template,
                source_text=source_text,
                instructions=instructions,
            )
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except FileNotFoundError as err:
            raise HTTPException(status_code=404, detail=str(err)) from err
        except RuntimeError as err:
            raise HTTPException(status_code=502, detail=str(err)) from err
        return {
            "doc_id": doc_id,
            "filename": Path(file.filename).name,
            **result,
        }

    @app.post("/admin-api/pancha/actions/{action_id}/approve")
    def approve_pancha_action(
        action_id: str,
        user: AuthenticatedUser = Depends(require_permission("pancha:use")),
    ) -> dict[str, Any]:
        def _execute(action: dict[str, Any]) -> dict[str, Any]:
            atype = action["action_type"]
            data = action["payload"]
            if atype == "create_jira_issue":
                if not user.has_permission("jira:write"):
                    raise PermissionError("Tu rol no tiene permiso jira:write.")
                return _jira().create_issue(
                    summary=data["summary"],
                    description=data["description"],
                    labels=data.get("labels", ["pancha-ai"]),
                    project_key=data.get("project_key", cfg.jira_engineering_project_key),
                )
            if atype == "create_corporate_case":
                if not user.has_permission("crm:write"):
                    raise PermissionError("Tu rol no tiene permiso crm:write para crear expedientes.")
                created_case = _corporate_store().create_case(data)
                return {"case_id": created_case["id"], "client": created_case["client"], "phase": created_case["phase"]}
            if atype == "generate_corporate_draft":
                if not user.has_permission("crm:write"):
                    raise PermissionError("Tu rol no tiene permiso crm:write para generar borradores.")
                draft_id = _corporate_store().generate_draft(
                    data["case_id"],
                    data["kind"],
                    user.email,
                    data.get("values") or {},
                    int(data.get("sprint") or 0),
                )
                return {"case_id": data["case_id"], "draft_id": draft_id, "kind": data["kind"]}
            if atype == "create_linear_issue":
                if not user.has_permission("linear:write"):
                    raise PermissionError("Tu rol no tiene permiso linear:write.")
                teams = _linear().list_teams()
                if not teams:
                    raise ValueError("No hay equipos Linear disponibles.")
                return _linear().create_issue(
                    team_id=teams[0]["id"],
                    title=data["title"],
                    description=data.get("description", ""),
                )
            if atype == "send_corporate_email":
                if not user.has_permission("mail:access"):
                    raise PermissionError("Tu rol no tiene permiso mail:access.")
                return mail_adapter.send_email(
                    sender_name=user.full_name,
                    to_email=data["to_email"],
                    subject=data["subject"],
                    body=data["body"],
                )
            return {"status": "acknowledged", "action_type": atype}

        try:
            return pancha.approve_action(
                action_id=action_id,
                approver_email=user.email,
                executor=_execute,
            )
        except KeyError as err:
            raise HTTPException(status_code=404, detail=str(err)) from err
        except PermissionError as err:
            raise HTTPException(status_code=403, detail=str(err)) from err
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err

    @app.post("/admin-api/pancha/actions/{action_id}/reject")
    def reject_pancha_action(
        action_id: str,
        user: AuthenticatedUser = Depends(require_permission("pancha:use")),
    ) -> dict[str, Any]:
        try:
            return pancha.reject_action(action_id=action_id, approver_email=user.email)
        except KeyError as err:
            raise HTTPException(status_code=404, detail=str(err)) from err
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err

    @app.get("/admin-api/pancha/audit")
    def pancha_audit(
        _user: AuthenticatedUser = Depends(require_permission("pancha:use")),
    ) -> dict[str, Any]:
        logs = pancha.list_audit_log()
        return {"items": logs, "count": len(logs)}

    # -------------------- DOCUMENT EDITOR & WORD (.DOCX) ENDPOINTS --------------------
    @app.get("/admin-api/documents")
    def list_editable_documents(
        _user: AuthenticatedUser = Depends(require_permission("legal:read")),
    ) -> dict[str, Any]:
        items = docs_adapter.list_documents()
        return {"items": items, "count": len(items)}

    @app.post("/admin-api/documents/lead-close-package")
    def generate_lead_close_package(
        payload: LeadClosingPackageDTO,
        user: AuthenticatedUser = Depends(require_permission("legal:read")),
    ) -> Response:
        if user.role not in {"ADMIN", "DIR", "HR-FIN", "DA", "COMERCIAL", "FINANZAS"}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"El rol {user.role} no tiene permisos para emitir expedientes formales de cierre.",
            )
        try:
            zip_filename, zip_bytes, manifest = docs_adapter.generate_lead_closing_package(
                payload=payload.model_dump(),
                generated_by=user.email,
            )
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except FileNotFoundError as err:
            raise HTTPException(status_code=404, detail=str(err)) from err
        return Response(
            content=zip_bytes,
            media_type="application/zip",
            headers={
                "Content-Disposition": f'attachment; filename="{zip_filename}"',
                "X-Expediente-Id": str(manifest.get("expediente_id", "")),
                "X-Documents-Count": str(manifest.get("total_documents", 0)),
            },
        )

    @app.post("/admin-api/documents/{doc_id}/render-lead-docx")
    def render_single_lead_document_docx(
        doc_id: str,
        payload: LeadClosingPackageDTO,
        user: AuthenticatedUser = Depends(require_permission("legal:read")),
    ) -> Response:
        can_persist = False
        try:
            lead_vars = docs_adapter.build_lead_variables(payload.model_dump())
            filename, raw_bytes, meta = docs_adapter.render_docx_with_variables(
                doc_id=doc_id,
                variables=lead_vars,
                persist_variables=can_persist,
                updated_by=user.email,
            )
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except FileNotFoundError as err:
            raise HTTPException(status_code=404, detail=str(err)) from err
        return Response(
            content=raw_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "X-Document-Sha256": str(meta.get("sha256", "")),
            },
        )

    @app.get("/admin-api/documents/{doc_id}")
    def get_editable_document(
        doc_id: str,
        _user: AuthenticatedUser = Depends(require_permission("legal:read")),
    ) -> dict[str, Any]:
        try:
            return docs_adapter.get_document(doc_id)
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except FileNotFoundError as err:
            raise HTTPException(status_code=404, detail=str(err)) from err

    @app.put("/admin-api/documents/{doc_id}")
    def save_editable_document(
        doc_id: str,
        payload: DocumentSaveDTO,
        user: AuthenticatedUser = Depends(require_permission("legal:read")),
    ) -> dict[str, Any]:
        if user.role not in {"ADMIN", "DIR", "HR-FIN", "DA", "COMERCIAL", "FINANZAS"}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"El rol {user.role} tiene acceso de solo lectura en el Editor de Documentos.",
            )
        try:
            return docs_adapter.save_document(
                doc_id=doc_id,
                payload=payload.model_dump(),
                updated_by=user.email,
            )
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except FileNotFoundError as err:
            raise HTTPException(status_code=404, detail=str(err)) from err

    @app.post("/admin-api/documents/{doc_id}/export-docx")
    def export_editable_document_docx(
        doc_id: str,
        _user: AuthenticatedUser = Depends(require_permission("legal:read")),
    ) -> Response:
        try:
            filename, raw_bytes = docs_adapter.render_docx(doc_id)
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err
        except FileNotFoundError as err:
            raise HTTPException(status_code=404, detail=str(err)) from err
        return Response(
            content=raw_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    # -------------------- WOMPI EXACT-AMOUNT WEB CHECKOUT & WIDGET --------------------
    @app.get("/admin-api/wompi/config")
    def wompi_config_status() -> dict[str, Any]:
        adapter = _wompi()
        return {
            "configured": adapter.configured,
            "environment": adapter.environment,
            "public_key": adapter.public_key if adapter.configured else "",
            "redirect_url": adapter.default_redirect_url,
        }

    @app.post("/admin-api/wompi/checkout-session")
    def create_wompi_checkout_session(payload: WompiCheckoutSessionDTO) -> dict[str, Any]:
        adapter = _wompi()
        if not adapter.configured:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Configura WOMPI_PUBLIC_KEY (pub_prod_... o pub_test_...) y "
                    "WOMPI_INTEGRITY_SECRET (prod_integrity_... o test_integrity_...) "
                    "para habilitar pagos con monto exacto en Wompi."
                ),
            )
        try:
            return adapter.create_checkout_session(
                reference=payload.reference,
                amount_in_cents=payload.amount_in_cents,
                currency=payload.currency,
                redirect_url=payload.redirect_url,
                customer_email=payload.customer_email,
                customer_name=payload.customer_name,
                customer_nit=payload.customer_nit,
                customer_phone=payload.customer_phone,
            )
        except ValueError as err:
            raise HTTPException(status_code=400, detail=str(err)) from err

    @app.put("/admin-api/wompi/config")
    def update_wompi_config(
        payload: WompiConfigUpdateDTO,
        user: AuthenticatedUser = Depends(require_permission("accounting:access")),
    ) -> dict[str, Any]:
        if user.role not in {"ADMIN", "DIR", "HR-FIN"}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Solo ADMIN, DIR o HR-FIN pueden configurar las llaves de Wompi.",
            )
        pub = payload.public_key.strip()
        sec = payload.integrity_secret.strip()
        red = payload.redirect_url.strip()
        if not (pub.startswith("pub_prod_") or pub.startswith("pub_test_")):
            raise HTTPException(
                status_code=400,
                detail="La Llave Pública de Wompi debe iniciar con 'pub_prod_' o 'pub_test_'.",
            )
        env_path = PORTAL_DIR / "bff" / ".env"
        existing_lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
        updates = {
            "WOMPI_PUBLIC_KEY": pub,
            "WOMPI_INTEGRITY_SECRET": sec,
            "WOMPI_REDIRECT_URL": red,
        }
        new_lines: list[str] = []
        seen: set[str] = set()
        for line in existing_lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "=" in stripped:
                k = stripped.split("=", 1)[0].strip()
                if k in updates:
                    new_lines.append(f"{k}={updates[k]}")
                    seen.add(k)
                    continue
            new_lines.append(line)
        for k, v in updates.items():
            if k not in seen:
                new_lines.append(f"{k}={v}")
        env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        os.environ["WOMPI_PUBLIC_KEY"] = pub
        os.environ["WOMPI_INTEGRITY_SECRET"] = sec
        os.environ["WOMPI_REDIRECT_URL"] = red
        return {
            "configured": True,
            "environment": "production" if pub.startswith("pub_prod_") else "sandbox",
            "public_key": pub,
        }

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
