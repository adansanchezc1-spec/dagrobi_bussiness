"""Endpoints REST de onboarding, plantillas, carga segura, mapeo y calidad BI."""

from __future__ import annotations

import base64
import binascii
from collections.abc import Generator
from typing import Annotated, Any

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Request,
    Response,
    status,
)
from pydantic import BaseModel, ConfigDict, Field

from src.api.security.bi_session import BI_SESSION_COOKIE_NAME, bi_session_store
from src.api.security.jwt_handler import decode_access_token
from src.api.security.rbac import Principal, resolve_principal
from src.bi_empresarial.adapters.bi_repository import SqlAlchemyBiRepository
from src.bi_empresarial.adapters.db import apply_rls_context
from src.bi_empresarial.adapters.llm_mapping import BiMappingLLMAdapter
from src.bi_empresarial.adapters.secrets import FernetCipherAdapter, SecretConfigurationError
from src.bi_empresarial.domain.canonical import CANONICAL_SCHEMAS
from src.bi_empresarial.domain.client_spec import (
    BrandingConfig,
    ClientSpecInput,
    CustomModuleSpec,
    PlatformStage,
)
from src.bi_empresarial.domain.mapping import MappingConfirmationRequest
from src.bi_empresarial.domain.ports import DomainKind
from src.bi_empresarial.domain.tenancy import TenantIsolationError
from src.bi_empresarial.ingestion.connectors import (
    export_domain_template_csv,
    export_domain_template_xlsx,
)
from src.bi_empresarial.ingestion.mapper import ColumnMappingAgent
from src.bi_empresarial.ingestion.security import IngestionSecurityError, max_upload_bytes
from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService

router = APIRouter(prefix="/bi", tags=["bi-empresarial"])


class BrandingControlDTO(BaseModel):
    """Actualización declarativa de identidad visual, etapa y módulos del sistema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    company_name: str | None = Field(default=None, min_length=2, max_length=180)
    sector: str | None = Field(default=None, min_length=2, max_length=80)
    platform_stage: PlatformStage | None = None
    enabled_modules: list[str] | None = Field(default=None, max_length=20)
    custom_modules: list[CustomModuleSpec] | None = Field(default=None, max_length=12)
    branding: BrandingConfig


class OnboardingChatDTO(BaseModel):
    """Turno de conversación estructurada del Estudio de configuración."""

    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=600)
    current_draft: dict[str, Any] = Field(default_factory=dict)


class ReadOnlyDbSourceDTO(BaseModel):
    """Registro de fuente SQL externa de solo lectura (el DSN se cifra y nunca se retorna)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=120)
    domain: DomainKind
    dsn: str = Field(min_length=10, max_length=600)
    table_name: str | None = Field(default=None, max_length=120)
    custom_sql: str | None = Field(default=None, max_length=2000)
    fetch_now: bool = False


def get_bi_principal(request: Request) -> Principal:
    """Autentica vía Bearer JWT o cookie opaca dagrobi_bi (compatibilidad Portal y bi-studio)."""
    auth_header = (request.headers.get("authorization") or "").strip()
    if auth_header.lower().startswith("bearer "):
        token = auth_header[7:].strip()
        claims = decode_access_token(token)
        principal = resolve_principal(claims)
    else:
        raw_cookie = request.cookies.get(BI_SESSION_COOKIE_NAME) or request.headers.get(
            "X-BI-Session-Token", ""
        )
        session_data = bi_session_store.introspect(raw_cookie)
        if session_data is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Se requiere Bearer JWT o sesión BI activa.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        principal = Principal(
            tenant_id=session_data.tenant_id,
            user_id=session_data.user_id,
            email=session_data.email,
            roles=frozenset(session_data.roles),
            is_platform_admin=session_data.is_platform_admin,
            account_key=str(session_data.tenant_id),
        )

    if principal.tenant_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El usuario autenticado no tiene un tenant_id válido.",
        )
    return principal


def require_bi_writer(
    principal: Annotated[Principal, Depends(get_bi_principal)],
) -> Principal:
    """Permite mutaciones BI solo a roles owner, analyst o platform_admin."""
    if not principal.has_role("owner", "analyst"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo roles owner o analyst pueden modificar configuraciones o fuentes.",
        )
    return principal


def get_bi_service(
    principal: Annotated[Principal, Depends(get_bi_principal)],
) -> Generator[BiOnboardingIngestionService, None, None]:
    """Provee BiOnboardingIngestionService respaldado por sesión RLS en PostgreSQL."""
    from src.bi_empresarial.adapters.db import BiSessionLocal

    session = BiSessionLocal()
    try:
        apply_rls_context(session, principal.tenant_id, principal.user_id)
        try:
            cipher = FernetCipherAdapter()
        except SecretConfigurationError:
            cipher = None
        mapper = ColumnMappingAgent(llm_provider=BiMappingLLMAdapter())
        svc = BiOnboardingIngestionService(
            SqlAlchemyBiRepository(session),
            mapper=mapper,
            cipher=cipher,
        )
        yield svc
        session.commit()
    except TenantIsolationError as error:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from error
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


_READER_DEP = Depends(get_bi_principal)
_WRITER_DEP = Depends(require_bi_writer)
_SVC_DEP = Depends(get_bi_service)


@router.get("/templates/{domain}", summary="Descargar plantilla CSV o XLSX por dominio")
def download_domain_template(
    domain: DomainKind,
    _principal: Annotated[Principal, _READER_DEP],
    file_format: str = Query("csv", alias="format", pattern="^(csv|xlsx)$"),
) -> Response:
    if file_format == "xlsx":
        content = export_domain_template_xlsx(domain)
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f'attachment; filename="plantilla_{domain}.xlsx"',
                "Cache-Control": "no-store",
            },
        )
    content = export_domain_template_csv(domain)
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="plantilla_{domain}.csv"',
            "Cache-Control": "no-store",
        },
    )


@router.get("/canonical/{domain}", summary="Campos del modelo canónico por dominio")
def get_canonical_schema(
    domain: DomainKind,
    _principal: Annotated[Principal, _READER_DEP],
) -> dict[str, Any]:
    return {
        "domain": domain,
        "fields": [
            {
                "name": spec.name,
                "dtype": spec.dtype,
                "required": spec.required,
                "pii": spec.pii,
                "description": spec.description,
                "allowed_values": list(spec.allowed_values),
            }
            for spec in CANONICAL_SCHEMAS[domain]
        ],
    }


@router.post(
    "/specs",
    status_code=status.HTTP_201_CREATED,
    summary="Guardar y versionar ClientSpec",
)
def create_client_spec(
    payload: ClientSpecInput,
    principal: Annotated[Principal, _WRITER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    saved = svc.save_client_spec(principal.tenant_id, principal.user_id, payload)
    from src.api.routers.bi_analytics_router import invalidate_tenant_analytics_cache

    invalidate_tenant_analytics_cache(principal.tenant_id)
    return {
        "spec": saved.model_dump(mode="json"),
        "spec_hash": saved.compute_hash(),
    }


@router.post(
    "/branding",
    status_code=status.HTTP_200_OK,
    summary="Configurar identidad visual, modo abstracto/BI/DS y módulos del cliente",
)
def update_client_branding(
    payload: BrandingControlDTO,
    principal: Annotated[Principal, _WRITER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    current = svc.get_latest_client_spec(principal.tenant_id)
    if current is None:
        spec_input = ClientSpecInput(
            company_name=payload.company_name
            or payload.branding.app_title
            or f"Workspace #{principal.tenant_id}",
            sector=payload.sector or "general",
            platform_stage=payload.platform_stage or "abstract",
            enabled_modules=payload.enabled_modules
            or ["identity", "data_studio", "bi_dashboards", "data_science_lab"],
            custom_modules=payload.custom_modules or [],
            areas=[],
            branding=payload.branding,
        )
    else:
        spec_input = ClientSpecInput(
            tenant_slug=current.tenant_slug,
            company_name=payload.company_name or current.company_name,
            sector=payload.sector or current.sector,
            company_size=current.company_size,
            country=current.country,
            platform_stage=payload.platform_stage or current.platform_stage,
            enabled_modules=(
                payload.enabled_modules
                if payload.enabled_modules is not None
                else current.enabled_modules
            ),
            custom_modules=(
                payload.custom_modules
                if payload.custom_modules is not None
                else current.custom_modules
            ),
            areas=current.areas,
            perfil=current.perfil,
            objectives=current.objectives,
            priority_kpis=current.priority_kpis,
            periodicidad=current.periodicidad,
            ano_fiscal_inicio=current.ano_fiscal_inicio,
            data_sources=current.data_sources,
            currency=current.currency,
            llm_enabled=current.llm_enabled,
            min_aggregation_n=current.min_aggregation_n,
            privacidad=current.privacidad,
            branding=payload.branding,
            limites=current.limites,
        )
    saved = svc.save_client_spec(principal.tenant_id, principal.user_id, spec_input)
    from src.api.routers.bi_analytics_router import invalidate_tenant_analytics_cache

    invalidate_tenant_analytics_cache(principal.tenant_id)
    return {
        "spec": saved.model_dump(mode="json"),
        "spec_hash": saved.compute_hash(),
    }


@router.get("/specs/latest", summary="Obtener la última ficha ClientSpec del tenant")
def get_latest_client_spec(
    principal: Annotated[Principal, _READER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    spec = svc.get_latest_client_spec(principal.tenant_id)
    if spec is None:
        return {"spec": None}
    return {"spec": spec.model_dump(mode="json"), "spec_hash": spec.compute_hash()}


@router.post(
    "/onboarding/chat",
    summary="Asistente guiado/conversacional para construir ClientSpec",
)
def onboarding_chat(
    payload: OnboardingChatDTO,
    principal: Annotated[Principal, _WRITER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    return svc.guided_onboarding_turn(
        tenant_id=principal.tenant_id,
        message=payload.message,
        current_draft=payload.current_draft,
    )


@router.get("/sources", summary="Listar fuentes de datos del tenant")
def list_sources(
    principal: Annotated[Principal, _READER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> list[dict[str, Any]]:
    return [
        {
            "id": src.id,
            "name": src.name,
            "source_type": src.source_type,
            "domain": src.domain,
            "has_credentials": src.has_credentials,
            "row_count": src.config.get("row_count"),
        }
        for src in svc.list_sources(principal.tenant_id)
    ]


class JsonUploadDTO(BaseModel):
    """Carga JSON acotada (base64) alternativa a multipart/form-data."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    domain: DomainKind
    filename: str = Field(min_length=3, max_length=160)
    content_base64: str = Field(min_length=4)
    sheet_name: str | None = Field(default=None, max_length=80)
    llm_enabled: bool | None = None


@router.post("/sources/upload", status_code=status.HTTP_201_CREATED, summary="Subir CSV o XLSX")
async def upload_data_source(
    request: Request,
    principal: Annotated[Principal, _WRITER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    limit = max_upload_bytes()
    content_type = (request.headers.get("content-type") or "").lower()

    if "application/json" in content_type:
        raw_body = await request.body()
        if len(raw_body) > int(limit * 1.4) + 4096:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"El archivo supera el máximo permitido ({limit // (1024 * 1024)} MB).",
            )
        dto = JsonUploadDTO.model_validate_json(raw_body)
        try:
            raw_bytes = base64.b64decode(dto.content_base64, validate=True)
        except (binascii.Error, ValueError) as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Contenido base64 inválido.",
            ) from error
        if len(raw_bytes) > limit:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"El archivo supera el máximo permitido ({limit // (1024 * 1024)} MB).",
            )
        domain: DomainKind = dto.domain
        filename = dto.filename
        sheet_name = dto.sheet_name
        llm_enabled = dto.llm_enabled
    else:
        try:
            form = await request.form()
        except RuntimeError as error:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=(
                    "Carga multipart requiere python-multipart; "
                    "usa JSON base64 o instala bi-core."
                ),
            ) from error
        domain_val = str(form.get("domain") or "").strip()
        if domain_val not in ("finanzas", "contabilidad", "talento_humano"):
            raise HTTPException(status_code=422, detail="Dominio inválido.")
        domain = domain_val  # type: ignore[assignment]
        upload = form.get("file")
        if upload is None or not hasattr(upload, "read"):
            raise HTTPException(status_code=422, detail="Falta el archivo en el formulario.")
        raw_bytes = await upload.read(limit + 1)
        if len(raw_bytes) > limit:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"El archivo supera el máximo permitido ({limit // (1024 * 1024)} MB).",
            )
        filename = str(getattr(upload, "filename", None) or "upload.csv")
        raw_sheet = form.get("sheet_name")
        sheet_name = str(raw_sheet).strip() if raw_sheet else None
        raw_llm = form.get("llm_enabled")
        llm_enabled = (
            str(raw_llm).strip().lower() in {"1", "true", "yes"}
            if raw_llm is not None
            else None
        )

    try:
        return svc.ingest_uploaded_file(
            principal.tenant_id,
            principal.user_id,
            domain=domain,
            filename=filename,
            payload=raw_bytes,
            sheet_name=sheet_name,
            llm_enabled=llm_enabled,
        )
    except IngestionSecurityError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.post(
    "/sources/db",
    status_code=status.HTTP_201_CREATED,
    summary="Registrar fuente SQL externa de solo lectura",
)
def register_db_source(
    payload: ReadOnlyDbSourceDTO,
    principal: Annotated[Principal, _WRITER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    try:
        return svc.register_readonly_db_source(
            principal.tenant_id,
            principal.user_id,
            name=payload.name,
            domain=payload.domain,
            dsn=payload.dsn,
            table_name=payload.table_name,
            custom_sql=payload.custom_sql,
            fetch_now=payload.fetch_now,
        )
    except IngestionSecurityError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(error)
        ) from error


@router.get("/mappings/{source_id}/proposal", summary="Consultar propuesta de mapeo de una fuente")
def get_mapping_proposal(
    source_id: int,
    principal: Annotated[Principal, _READER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    proposal = svc.get_mapping_proposal(principal.tenant_id, source_id)
    if proposal is None:
        raise HTTPException(status_code=404, detail="Propuesta de mapeo no encontrada.")
    return proposal.model_dump(mode="json")


@router.post(
    "/mappings/{source_id}/confirm",
    summary="Confirmar mapeo de columnas y ejecutar validación de calidad",
)
def confirm_mapping(
    source_id: int,
    payload: MappingConfirmationRequest,
    principal: Annotated[Principal, _WRITER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    try:
        return svc.confirm_mapping_and_validate(
            principal.tenant_id,
            principal.user_id,
            source_id=source_id,
            confirmation=payload,
        )
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/quality/{source_id}", summary="Consultar último reporte de calidad de datos")
def get_quality_report(
    source_id: int,
    principal: Annotated[Principal, _READER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    report = svc.get_quality_report(principal.tenant_id, source_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Reporte de calidad no encontrado.")
    return report.model_dump(mode="json")
