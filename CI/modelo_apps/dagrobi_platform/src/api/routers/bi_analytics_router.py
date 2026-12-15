"""Endpoints REST para KPIs determinísticos, DashboardSpec e Insights estadísticos."""

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ConfigDict, Field

from src.api.routers.bi_ingestion_router import get_bi_principal
from src.api.security.rbac import Principal
from src.bi_empresarial.adapters.bi_repository import BiRepositoryProtocol, SqlAlchemyBiRepository
from src.bi_empresarial.adapters.cache import TenantScopedCache
from src.bi_empresarial.adapters.db import apply_rls_context
from src.bi_empresarial.adapters.llm_provider import GeminiInteractionsProvider
from src.bi_empresarial.agents.customization import (
    DashboardCustomizationAgent,
    PatchProposalError,
    apply_approved_patch,
)
from src.bi_empresarial.dashboards.generator import DashboardGenerator
from src.bi_empresarial.dashboards.spec import DashboardSpec, SpecPatch
from src.bi_empresarial.domain.client_spec import ClientSpec
from src.bi_empresarial.domain.ports import DomainKind, ProfileKind
from src.bi_empresarial.domain.tenancy import TenantIsolationError
from src.bi_empresarial.insights.engine import StatisticalInsightsEngine
from src.bi_empresarial.kpi_engine.engine import KPIEngine
from src.bi_empresarial.reporting.renderer import ExecutiveReportRenderer

router = APIRouter(prefix="/bi", tags=["bi-analytics"])
_scoped_cache = TenantScopedCache()
_EDITOR_ROLES = frozenset({"owner", "analyst", "rrhh", "platform_admin"})


def invalidate_tenant_analytics_cache(tenant_id: int) -> None:
    """Invalida caché de KPIs y DashboardSpec del tenant tras cambios de identidad o DS."""
    _scoped_cache.invalidate_namespace(tenant_id=tenant_id, sub_namespace="kpis")
    _scoped_cache.invalidate_namespace(tenant_id=tenant_id, sub_namespace="dash_spec")


class NlPatchRequest(BaseModel):
    """Solicitud de personalización en lenguaje natural (sin código ejecutable)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    instruction: str = Field(min_length=2, max_length=280)
    period: str = "acumulado"
    perfil: ProfileKind | None = None


class ApplyPatchRequest(BaseModel):
    """Aprobación humana explícita para aplicar un SpecPatch al tablero."""

    model_config = ConfigDict(extra="forbid")

    patch: SpecPatch
    approved_by_human: bool = False
    period: str = "acumulado"
    perfil: ProfileKind | None = None


def get_bi_analytics_repo(
    principal: Annotated[Principal, Depends(get_bi_principal)],
) -> Generator[BiRepositoryProtocol, None, None]:
    """Provee repositorio BI aislado por RLS para consultas analíticas."""
    from src.bi_empresarial.adapters.db import BiSessionLocal

    session = BiSessionLocal()
    try:
        apply_rls_context(session, principal.tenant_id, principal.user_id)
        yield SqlAlchemyBiRepository(session)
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
_REPO_DEP = Depends(get_bi_analytics_repo)


def _load_datasets_and_periods(
    repo: BiRepositoryProtocol,
    tenant_id: int,
) -> tuple[dict[DomainKind, list[dict[str, Any]]], list[str], dict[DomainKind, str]]:
    records = repo.list_canonical_records(tenant_id)
    by_domain: dict[DomainKind, list[dict[str, Any]]] = {
        "finanzas": [],
        "contabilidad": [],
        "talento_humano": [],
    }
    periods: set[str] = set()
    for dom, period, payload in records:
        if dom in by_domain:
            by_domain[dom].append(payload)  # type: ignore[index]
        if period:
            periods.add(period)

    source_names: dict[DomainKind, str] = {}
    for src in repo.list_data_sources(tenant_id):
        if src.domain not in source_names:
            source_names[src.domain] = src.name
    return by_domain, ["acumulado", *sorted(periods)], source_names


def _resolve_effective_spec(
    repo: BiRepositoryProtocol,
    principal: Principal,
    perfil_override: ProfileKind | None = None,
) -> ClientSpec:
    spec = repo.get_latest_client_spec(principal.tenant_id)
    if spec is None:
        spec = ClientSpec(
            tenant_id=principal.tenant_id,
            company_name=f"Tenant #{principal.tenant_id}",
            sector="general",
            areas=["finanzas", "contabilidad", "talento_humano"],
            perfil=perfil_override or "gerencia",
        )
    elif perfil_override is not None:
        spec = spec.model_copy(update={"perfil": perfil_override})
    return spec


def _primary_role(principal: Principal) -> str:
    for role in ("owner", "platform_admin", "rrhh", "analyst", "viewer"):
        if role in principal.roles:
            return role
    return "viewer"


@router.get("/kpis", summary="Calcular KPIs determinísticos del tenant")
def get_kpis(
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
    period: Annotated[str, Query()] = "acumulado",
) -> dict[str, Any]:
    spec = _resolve_effective_spec(repo, principal)
    role = _primary_role(principal)
    cache_key = f"kpis:{spec.compute_hash()}:{period}:{role}"

    def _compute() -> dict[str, Any]:
        datasets, periods, src_names = _load_datasets_and_periods(repo, principal.tenant_id)
        engine = KPIEngine()
        results = engine.compute_for_spec(
            spec=spec,
            datasets_by_domain=datasets,
            period=period,
            source_names=src_names,
            viewer_role=role,
        )
        return {
            "tenant_id": principal.tenant_id,
            "period": period,
            "available_periods": periods,
            "kpis": [r.model_dump(mode="json") for r in results],
        }

    return _scoped_cache.get_or_compute(
        tenant_id=principal.tenant_id,
        sub_namespace="kpis",
        key=cache_key,
        ttl_seconds=120.0,
        compute_fn=_compute,
    )


@router.get("/dashboard/spec", summary="Generar DashboardSpec declarativo para bi-dash")
def get_dashboard_spec(
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
    period: Annotated[str, Query()] = "acumulado",
    perfil: Annotated[ProfileKind | None, Query()] = None,
) -> dict[str, Any]:
    spec = _resolve_effective_spec(repo, principal, perfil_override=perfil)
    role = _primary_role(principal)
    cache_key = f"dash:{spec.compute_hash()}:{period}:{role}"

    def _compute() -> dict[str, Any]:
        from src.api.routers.bi_ds_router import list_promoted_ds_experiments

        datasets, periods, src_names = _load_datasets_and_periods(repo, principal.tenant_id)
        kpis = KPIEngine().compute_for_spec(
            spec=spec,
            datasets_by_domain=datasets,
            period=period,
            source_names=src_names,
            viewer_role=role,
        )
        insights = StatisticalInsightsEngine().generate_from_kpis(kpis)
        dash = DashboardGenerator().build(
            spec=spec,
            kpis=kpis,
            insights=insights,
            period=period,
            available_periods=periods,
            data_science_experiments=list_promoted_ds_experiments(principal.tenant_id),
        )
        return dash.model_dump(mode="json")

    return _scoped_cache.get_or_compute(
        tenant_id=principal.tenant_id,
        sub_namespace="dash_spec",
        key=cache_key,
        ttl_seconds=120.0,
        compute_fn=_compute,
    )


@router.get("/insights", summary="Insights estadísticos y proyecciones del tenant")
def get_insights(
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
    period: Annotated[str, Query()] = "acumulado",
) -> dict[str, Any]:
    spec = _resolve_effective_spec(repo, principal)
    role = _primary_role(principal)
    datasets, _periods, src_names = _load_datasets_and_periods(repo, principal.tenant_id)
    kpis = KPIEngine().compute_for_spec(
        spec=spec,
        datasets_by_domain=datasets,
        period=period,
        source_names=src_names,
        viewer_role=role,
    )
    insights = StatisticalInsightsEngine().generate_from_kpis(kpis)
    return {
        "tenant_id": principal.tenant_id,
        "period": period,
        "insights": [item.model_dump(mode="json") for item in insights],
    }


def _build_current_dashboard(
    repo: BiRepositoryProtocol,
    principal: Principal,
    *,
    period: str,
    perfil: ProfileKind | None,
) -> tuple[DashboardSpec, dict[str, Any], str]:
    spec = _resolve_effective_spec(repo, principal, perfil_override=perfil)
    role = _primary_role(principal)
    datasets, periods, src_names = _load_datasets_and_periods(repo, principal.tenant_id)
    all_areas_spec = spec.model_copy(
        update={"areas": ["finanzas", "contabilidad", "talento_humano"]}
    )
    engine = KPIEngine()
    all_kpis = engine.compute_for_spec(
        spec=all_areas_spec,
        datasets_by_domain=datasets,
        period=period,
        source_names=src_names,
        viewer_role=role,
    )
    spec_kpis = [k for k in all_kpis if k.domain in spec.areas]
    insights = StatisticalInsightsEngine().generate_from_kpis(spec_kpis)
    dash = DashboardGenerator().build(
        spec=spec,
        kpis=spec_kpis,
        insights=insights,
        period=period,
        available_periods=periods,
    )
    return dash, {k.kpi_id: k for k in all_kpis}, role


@router.post(
    "/dashboard/nl-patch",
    summary="Propone un SpecPatch declarativo desde lenguaje natural (sin código ejecutable)",
)
def propose_nl_dashboard_patch(
    body: NlPatchRequest,
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
) -> dict[str, Any]:
    if not _EDITOR_ROLES.intersection(principal.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo roles owner, analyst o rrhh pueden personalizar tableros.",
        )
    dash, kpis_by_id, role = _build_current_dashboard(
        repo, principal, period=body.period, perfil=body.perfil
    )
    llm = GeminiInteractionsProvider() if role else None
    agent = DashboardCustomizationAgent(llm_provider=llm)
    try:
        proposal = agent.propose_patch(
            instruction=body.instruction,
            current_spec=dash,
            kpis_by_id=kpis_by_id,
        )
    except PatchProposalError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)) from err

    repo.add_audit_log(
        tenant_id=principal.tenant_id,
        user_id=principal.user_id,
        action="dashboard_nl_patch_proposed",
        resource_type="dashboard_spec",
        resource_id=dash.spec_version,
        details={
            "instruction": proposal.instruction_sanitized,
            "changes": proposal.preview_changes,
            "used_llm": proposal.used_llm,
        },
    )
    return proposal.model_dump(mode="json")


@router.post(
    "/dashboard/patch",
    summary="Aplica un SpecPatch validado tras confirmación humana explícita",
)
def apply_dashboard_patch_endpoint(
    body: ApplyPatchRequest,
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
) -> dict[str, Any]:
    if not _EDITOR_ROLES.intersection(principal.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo roles owner, analyst o rrhh pueden aplicar cambios al tablero.",
        )
    if not body.approved_by_human:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Se requiere confirmación humana explícita (approved_by_human=true).",
        )
    dash, _kpis_by_id, _role = _build_current_dashboard(
        repo, principal, period=body.period, perfil=body.perfil
    )
    try:
        updated = apply_approved_patch(dash, body.patch, approved_by_human=True)
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)) from err

    repo.add_audit_log(
        tenant_id=principal.tenant_id,
        user_id=principal.user_id,
        action="dashboard_patch_applied",
        resource_type="dashboard_spec",
        resource_id=updated.spec_version,
        details={"reason": body.patch.reason, "ops": len(body.patch.operations)},
    )
    return updated.model_dump(mode="json")


@router.get("/reports/export", summary="Exporta reporte ejecutivo HTML o PDF (Matplotlib/Seaborn)")
def export_executive_report(
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
    format: Annotated[Literal["html", "pdf"], Query()] = "html",
    period: Annotated[str, Query()] = "acumulado",
    perfil: Annotated[ProfileKind | None, Query()] = None,
) -> Response:
    dash, _kpis_by_id, role = _build_current_dashboard(
        repo, principal, period=period, perfil=perfil
    )
    renderer = ExecutiveReportRenderer()
    rendered = renderer.render(dash, output_format=format)
    repo.add_audit_log(
        tenant_id=principal.tenant_id,
        user_id=principal.user_id,
        action="report_exported",
        resource_type="report",
        resource_id=f"{period}:{format}",
        details={"format": format, "perfil": dash.perfil, "role": role},
    )
    if format == "pdf":
        assert isinstance(rendered, bytes)
        return Response(
            content=rendered,
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="dagrobi-reporte.pdf"'},
        )
    return HTMLResponse(content=str(rendered), status_code=status.HTTP_200_OK)
