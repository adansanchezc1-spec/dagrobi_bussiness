"""Endpoints REST de la Fábrica de Soluciones por Recetas (/api/v1/solutions/*)."""

from __future__ import annotations

import base64
import binascii
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from src.api.routers.bi_ingestion_router import (
    get_bi_principal,
    get_bi_service,
    require_bi_writer,
)
from src.api.security.rbac import Principal
from src.bi_empresarial.domain.client_spec import BrandingConfig, ClientSpecInput
from src.bi_empresarial.ingestion.connectors import CsvXlsxConnector
from src.bi_empresarial.ingestion.security import IngestionSecurityError, max_upload_bytes
from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService
from src.solutions.core.contracts import (
    DEFAULT_ACTIVE_RECIPES,
    RoleCode,
    SERVICE_LINE_LABELS,
    ClientWorkspaceConfig,
    RecipeExecutionInput,
)
from src.solutions.core.registry import get_default_registry
from src.solutions.core.role_stacks import FRONTEND_DESIGN_TOOLS, list_role_stacks

router = APIRouter(prefix="/solutions", tags=["solutions-factory"])

_READER_DEP = Depends(get_bi_principal)
_WRITER_DEP = Depends(require_bi_writer)
_SVC_DEP = Depends(get_bi_service)


class WorkspaceUpdateDTO(BaseModel):
    """Payload simple desde el Taller del Consultor (Gradio) para configurar un cliente."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    client_name: str = Field(min_length=2, max_length=160)
    sector: str = Field(default="general", min_length=2, max_length=80)
    business_goal: str = Field(default="", max_length=400)
    branding: BrandingConfig = Field(default_factory=BrandingConfig)
    active_recipes: list[str] = Field(min_length=1, max_length=20)


class NeedRecommendDTO(BaseModel):
    """Descripción de necesidad del cliente en lenguaje humano."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    need_text: str = Field(min_length=2, max_length=600)
    role_code: RoleCode | None = None


class RecipeExecuteDTO(BaseModel):
    """Ejecución de cualquier receta desde Streamlit (archivo opcional + parámetros)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    recipe_id: str = Field(min_length=3, max_length=64)
    filename: str | None = Field(default=None, max_length=180)
    content_base64: str | None = Field(default=None)
    params: dict[str, Any] = Field(default_factory=dict)


def _spec_to_workspace(tenant_id: int, svc: BiOnboardingIngestionService) -> ClientWorkspaceConfig:
    reg = get_default_registry()
    valid_ids = set(reg.list_ids())
    spec = svc.get_latest_client_spec(tenant_id)
    if spec is None:
        return ClientWorkspaceConfig(
            tenant_id=tenant_id,
            client_name=f"Cliente #{tenant_id}",
            sector="general",
            business_goal="",
            branding=BrandingConfig(
                app_title="Mi Espacio de Soluciones",
                tagline="Ingeniería de Datos, Analítica BI, Ciencia de Datos y Software",
            ),
            active_recipes=list(DEFAULT_ACTIVE_RECIPES),
        )
    recipes = [rid for rid in spec.enabled_modules if rid in valid_ids]
    if not recipes:
        recipes = list(DEFAULT_ACTIVE_RECIPES)
    return ClientWorkspaceConfig(
        tenant_id=tenant_id,
        client_name=spec.company_name,
        sector=spec.sector,
        business_goal=spec.objectives[0] if spec.objectives else "",
        branding=spec.branding,
        active_recipes=recipes,
    )


@router.get("/roles", summary="Listar perfiles tecnológicos DagroBI por rol")
def get_role_stack_catalog(_principal: Annotated[Principal, _READER_DEP]) -> dict[str, Any]:
    return {
        "frontend_design_tools": list(FRONTEND_DESIGN_TOOLS),
        "roles": [profile.model_dump(mode="json") for profile in list_role_stacks()],
    }


@router.get("/catalog", summary="Listar catálogo de recetas disponibles por servicio o rol")
def get_solutions_catalog(
    _principal: Annotated[Principal, _READER_DEP],
    role_code: RoleCode | None = None,
) -> dict[str, Any]:
    reg = get_default_registry()
    profiles = list_role_stacks()
    recipes = reg.list_meta(role_code=role_code)
    return {
        "service_lines": SERVICE_LINE_LABELS,
        "role_code": role_code,
        "recipes": [m.model_dump(mode="json") for m in recipes],
        "recommended_roles_by_recipe": {
            recipe.recipe_id: [
                profile.role_code
                for profile in profiles
                if recipe.recipe_id in profile.recipe_ids
            ]
            for recipe in recipes
        },
    }


@router.post("/recommend", summary="Recomendar recetas a partir de una necesidad de negocio")
def recommend_solutions(
    payload: NeedRecommendDTO,
    _principal: Annotated[Principal, _READER_DEP],
) -> dict[str, Any]:
    reg = get_default_registry()
    recommended = reg.recommend_for_need(payload.need_text, role_code=payload.role_code)
    return {
        "role_code": payload.role_code,
        "recommended_ids": [m.recipe_id for m in recommended],
        "recipes": [m.model_dump(mode="json") for m in recommended],
    }


@router.get("/workspace", summary="Obtener configuración activa (marca + recetas) del cliente")
def get_client_workspace(
    principal: Annotated[Principal, _READER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    ws = _spec_to_workspace(principal.tenant_id, svc)
    reg = get_default_registry()
    active_meta = [
        r.meta.model_dump(mode="json")
        for rid in ws.active_recipes
        if (r := reg.get(rid)) is not None
    ]
    return {
        "workspace": ws.model_dump(mode="json"),
        "active_recipes_meta": active_meta,
        "service_lines": SERVICE_LINE_LABELS,
    }


@router.post("/workspace", summary="Guardar identidad y recetas activas del cliente")
def save_client_workspace(
    payload: WorkspaceUpdateDTO,
    principal: Annotated[Principal, _WRITER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    reg = get_default_registry()
    valid_ids = set(reg.list_ids())
    clean_recipes = [rid for rid in dict.fromkeys(payload.active_recipes) if rid in valid_ids]
    if not clean_recipes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debes activar al menos una receta válida del catálogo.",
        )

    current = svc.get_latest_client_spec(principal.tenant_id)
    objectives = [payload.business_goal] if payload.business_goal else (
        current.objectives if current else []
    )
    areas = current.areas if current else []
    if "corporate_bi_suite" in clean_recipes and not areas:
        areas = ["finanzas", "contabilidad", "talento_humano"]

    spec_input = ClientSpecInput(
        tenant_slug=current.tenant_slug if current else None,
        company_name=payload.client_name,
        sector=payload.sector,
        company_size=current.company_size if current else "mediana",
        country=current.country if current else "CO",
        platform_stage="full",
        enabled_modules=clean_recipes,
        custom_modules=current.custom_modules if current else [],
        areas=areas,
        perfil=current.perfil if current else "gerencia",
        objectives=objectives,
        priority_kpis=current.priority_kpis if current else [],
        branding=payload.branding,
    )
    svc.save_client_spec(principal.tenant_id, principal.user_id, spec_input)

    from src.api.routers.bi_analytics_router import invalidate_tenant_analytics_cache

    invalidate_tenant_analytics_cache(principal.tenant_id)
    return get_client_workspace(principal, svc)


@router.post("/execute", summary="Ejecutar una receta activada para el cliente")
def execute_solution_recipe(
    payload: RecipeExecuteDTO,
    principal: Annotated[Principal, _READER_DEP],
    svc: Annotated[BiOnboardingIngestionService, _SVC_DEP],
) -> dict[str, Any]:
    reg = get_default_registry()
    recipe = reg.get(payload.recipe_id)
    if recipe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Receta '{payload.recipe_id}' no encontrada.",
        )

    ws = _spec_to_workspace(principal.tenant_id, svc)
    dataset = None
    if payload.content_base64:
        try:
            raw = base64.b64decode(payload.content_base64, validate=True)
        except (binascii.Error, ValueError) as err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Archivo base64 inválido.",
            ) from err
        if len(raw) > max_upload_bytes():
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="El archivo supera el tamaño máximo permitido.",
            )
        try:
            dataset = CsvXlsxConnector().read_tabular(
                filename=payload.filename or "datos.csv",
                payload=raw,
            )
        except IngestionSecurityError as err:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)) from err

    result = recipe.execute(
        RecipeExecutionInput(dataset=dataset, params=payload.params),
        ws,
    )
    return result.model_dump(mode="json")
