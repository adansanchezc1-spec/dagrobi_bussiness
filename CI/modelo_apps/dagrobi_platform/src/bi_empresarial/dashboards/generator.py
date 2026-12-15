"""Generador declarativo de DashboardSpec desde ClientSpec, KPIs e Insights."""

from __future__ import annotations

from src.bi_empresarial.catalog.registry import load_kpi_catalog
from src.bi_empresarial.dashboards.spec import (
    ChartSpec,
    DashboardPageSpec,
    DashboardSpec,
    KpiCardSpec,
    TableSpec,
)
from src.bi_empresarial.domain.client_spec import ClientSpec
from src.bi_empresarial.domain.ports import DomainKind
from src.bi_empresarial.insights.engine import InsightItem
from src.bi_empresarial.kpi_engine.contracts import KpiResult

_AREA_TITLES: dict[DomainKind, str] = {
    "finanzas": "Finanzas",
    "contabilidad": "Contabilidad",
    "talento_humano": "Talento Humano",
}


class DashboardGenerator:
    """Builder declarativo que ensambla páginas, tarjetas, gráficos y tablas sin código ad-hoc."""

    def build(
        self,
        *,
        spec: ClientSpec,
        kpis: list[KpiResult],
        insights: list[InsightItem] | None = None,
        period: str = "acumulado",
        available_periods: list[str] | None = None,
        data_science_experiments: list[dict[str, object]] | None = None,
    ) -> DashboardSpec:
        catalog = load_kpi_catalog()
        priority_order = {kid: idx for idx, kid in enumerate(spec.priority_kpis)}

        pages: list[DashboardPageSpec] = []
        for domain in spec.areas:
            domain_kpis = [k for k in kpis if k.domain == domain]
            # Ordenar por prioridad declarada en ClientSpec y perfil del usuario.
            domain_kpis.sort(
                key=lambda k: (
                    0 if k.kpi_id in priority_order else 1,
                    priority_order.get(k.kpi_id, 999),
                    0
                    if (
                        (meta := catalog.by_id(k.kpi_id)) is not None
                        and spec.perfil in meta.profiles
                    )
                    else 1,
                )
            )

            cards: list[KpiCardSpec] = []
            charts: list[ChartSpec] = []
            tables: list[TableSpec] = []

            for kpi in domain_kpis:
                cards.append(
                    KpiCardSpec(
                        kpi_id=kpi.kpi_id,
                        title=kpi.name,
                        domain=kpi.domain,
                        value=kpi.value,
                        formatted_value=kpi.formatted_value,
                        unit=kpi.unit,
                        direction=kpi.direction,
                        status=kpi.status,
                        non_calculable_reason=kpi.non_calculable_reason,
                        is_estimate=kpi.is_estimate,
                        formula=kpi.formula,
                        source=kpi.source,
                        period=kpi.period,
                        coverage_pct=kpi.coverage_pct,
                        n=kpi.n,
                    )
                )
                if kpi.status == "calculable" and kpi.series:
                    meta = catalog.by_id(kpi.kpi_id)
                    c_type = "line" if (meta and meta.chart_type == "line") else "bar"
                    charts.append(
                        ChartSpec(
                            id=f"chart_{kpi.kpi_id}",
                            title=kpi.name,
                            domain=kpi.domain,
                            chart_type=c_type,
                            x_label="Período / Grupo",
                            y_label=kpi.unit,
                            data=kpi.series,
                            formula=kpi.formula,
                            source=kpi.source,
                            period=kpi.period,
                            coverage_pct=kpi.coverage_pct,
                        )
                    )
                if kpi.status == "calculable" and kpi.breakdown:
                    cols = list(kpi.breakdown[0].keys())
                    tables.append(
                        TableSpec(
                            id=f"tbl_{kpi.kpi_id}",
                            title=f"Detalle · {kpi.name}",
                            domain=kpi.domain,
                            columns=cols,
                            rows=kpi.breakdown,
                            formula=kpi.formula,
                            source=kpi.source,
                            period=kpi.period,
                            coverage_pct=kpi.coverage_pct,
                        )
                    )

            pages.append(
                DashboardPageSpec(
                    id=f"page_{domain}",
                    title=_AREA_TITLES.get(domain, domain.title()),
                    domain=domain,
                    cards=cards,
                    charts=charts,
                    tables=tables,
                )
            )

        return DashboardSpec(
            tenant_id=spec.tenant_id,
            tenant_slug=spec.tenant_slug,
            company_name=spec.company_name,
            platform_stage=spec.platform_stage,
            perfil=spec.perfil,
            period=period,
            available_periods=available_periods or ["acumulado"],
            branding=spec.branding,
            custom_modules=[
                m.model_dump(mode="json") for m in spec.custom_modules if m.enabled
            ],
            pages=pages,
            insights=[item.model_dump(mode="json") for item in (insights or [])],
            data_science_experiments=list(data_science_experiments or []),
        )
