"""Contratos Pydantic v2 para resultados de KPI con procedencia obligatoria."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from src.bi_empresarial.domain.ports import MANAGEMENT_DISCLAIMER, DomainKind

KpiStatus = Literal["calculable", "no_calculable"]


class KpiResult(BaseModel):
    """Resultado trazable y auditable de un KPI calculado de forma determinística."""

    model_config = ConfigDict(extra="forbid")

    kpi_id: str
    name: str
    domain: DomainKind
    value: float | None = None
    formatted_value: str = "No calculable"
    unit: str
    direction: Literal["higher_is_better", "lower_is_better", "neutral"] = "neutral"
    formula: str
    source: str
    period: str
    coverage_pct: float = Field(ge=0.0, le=100.0)
    n: int = Field(default=0, ge=0)
    status: KpiStatus = "calculable"
    non_calculable_reason: str | None = None
    is_estimate: bool = False
    disclaimer: str = MANAGEMENT_DISCLAIMER
    series: list[dict[str, Any]] = Field(default_factory=list)
    breakdown: list[dict[str, Any]] = Field(default_factory=list)


def non_calculable_kpi(
    *,
    kpi_id: str,
    name: str,
    domain: DomainKind,
    unit: str,
    formula: str,
    source: str,
    period: str,
    reason: str,
    coverage_pct: float = 0.0,
    n: int = 0,
    direction: Literal["higher_is_better", "lower_is_better", "neutral"] = "neutral",
    is_estimate: bool = False,
) -> KpiResult:
    """Construye resultado explícito cuando faltan datos suficientes para calcular un KPI."""
    return KpiResult(
        kpi_id=kpi_id,
        name=name,
        domain=domain,
        value=None,
        formatted_value="No calculable",
        unit=unit,
        direction=direction,
        formula=formula,
        source=source,
        period=period,
        coverage_pct=round(max(0.0, min(100.0, coverage_pct)), 2),
        n=max(0, int(n)),
        status="no_calculable",
        non_calculable_reason=reason,
        is_estimate=is_estimate,
    )


def format_kpi_value(value: float, unit: str, *, is_estimate: bool = False) -> str:
    """Formatea un valor numérico para tarjetas UI manteniendo trazabilidad."""
    if unit == "COP":
        rendered = f"$ {value:,.2f} COP"
    elif unit == "%":
        rendered = f"{value:.2f} %"
    elif unit == "x":
        rendered = f"{value:.2f}x"
    else:
        rendered = f"{value:,.2f} {unit}".strip()
    return f"{rendered} (ESTIMACIÓN)" if is_estimate else rendered
