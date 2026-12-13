"""Endpoints REST para KPIs determinísticos, DashboardSpec e Insights estadísticos."""

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.routers.bi_ingestion_router import get_bi_principal
from src.api.security.rbac import Principal
from src.bi_empresarial.adapters.bi_repository import BiRepositoryProtocol, SqlAlchemyBiRepository
from src.bi_empresarial.adapters.cache import TenantScopedCache
from src.bi_empresarial.adapters.db import apply_rls_context
from src.bi_empresarial.dashboards.generator import DashboardGenerator
from src.bi_empresarial.domain.client_spec import ClientSpec
from src.bi_empresarial.domain.ports import DomainKind, ProfileKind
from src.bi_empresarial.domain.tenancy import TenantIsolationError
from src.bi_empresarial.insights.engine import StatisticalInsightsEngine
from src.bi_empresarial.kpi_engine.engine import KPIEngine

router = APIRouter(prefix="/bi", tags=["bi-analytics"])
_scoped_cache = TenantScopedCache()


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
    period: str = Query("acumulado"),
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
