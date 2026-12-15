"""Contratos Pydantic v2 de DashboardSpec y parches declarativos seguros."""

from __future__ import annotations

import copy
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from src.bi_empresarial.domain.client_spec import BrandingConfig, PlatformStage
from src.bi_empresarial.domain.ports import MANAGEMENT_DISCLAIMER, DomainKind, ProfileKind


class KpiCardSpec(BaseModel):
    """Tarjeta KPI declarativa con trazabilidad obligatoria."""

    model_config = ConfigDict(extra="forbid")

    kpi_id: str
    title: str
    domain: DomainKind
    value: float | None = None
    formatted_value: str
    unit: str
    direction: Literal["higher_is_better", "lower_is_better", "neutral"] = "neutral"
    status: Literal["calculable", "no_calculable"]
    non_calculable_reason: str | None = None
    is_estimate: bool = False
    formula: str
    source: str
    period: str
    coverage_pct: float = Field(ge=0.0, le=100.0)
    n: int = Field(default=0, ge=0)


class ChartSpec(BaseModel):
    """Gráfico Plotly declarativo generado a partir de datos determinísticos."""

    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    domain: DomainKind
    chart_type: Literal["line", "bar"]
    x_label: str = "Período"
    y_label: str = "Valor"
    data: list[dict[str, Any]] = Field(default_factory=list)
    formula: str
    source: str
    period: str
    coverage_pct: float = Field(ge=0.0, le=100.0)


class TableSpec(BaseModel):
    """Tabla declarativa paginable con procedencia."""

    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    domain: DomainKind
    columns: list[str]
    rows: list[dict[str, Any]] = Field(default_factory=list)
    formula: str
    source: str
    period: str
    coverage_pct: float = Field(ge=0.0, le=100.0)


class DashboardPageSpec(BaseModel):
    """Página del tablero Streamlit por dominio de negocio."""

    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    domain: DomainKind
    cards: list[KpiCardSpec] = Field(default_factory=list)
    charts: list[ChartSpec] = Field(default_factory=list)
    tables: list[TableSpec] = Field(default_factory=list)


class DashboardSpec(BaseModel):
    """Contrato JSON declarativo completo consumido por el renderer Streamlit (bi-dash)."""

    model_config = ConfigDict(extra="forbid")

    spec_version: str = "1.0.0"
    tenant_id: int = Field(gt=0)
    tenant_slug: str | None = None
    company_name: str
    platform_stage: PlatformStage = "abstract"
    perfil: ProfileKind = "gerencia"
    period: str = "acumulado"
    available_periods: list[str] = Field(default_factory=lambda: ["acumulado"])
    branding: BrandingConfig = Field(default_factory=BrandingConfig)
    custom_modules: list[dict[str, Any]] = Field(default_factory=list)
    pages: list[DashboardPageSpec] = Field(default_factory=list)
    insights: list[dict[str, Any]] = Field(default_factory=list)
    data_science_experiments: list[dict[str, Any]] = Field(default_factory=list)
    disclaimer: str = MANAGEMENT_DISCLAIMER


_ALLOWED_PATCH_PREFIXES = ("/title", "/perfil", "/period", "/branding/", "/pages/")


class SpecPatchOp(BaseModel):
    """Operación individual de parche declarativo sobre rutas permitidas."""

    model_config = ConfigDict(extra="forbid")

    op: Literal["add", "replace", "remove"]
    path: str = Field(min_length=2, max_length=160)
    value: Any = None


class SpecPatch(BaseModel):
    """Parche validado contra esquema (la IA nunca produce código ejecutable)."""

    model_config = ConfigDict(extra="forbid")

    reason: str = Field(min_length=3, max_length=300)
    operations: list[SpecPatchOp] = Field(min_length=1, max_length=20)


def apply_spec_patch(spec: DashboardSpec, patch: SpecPatch) -> DashboardSpec:
    """Aplica un SpecPatch validado sobre una copia del DashboardSpec."""
    doc = copy.deepcopy(spec.model_dump(mode="json"))
    for op in patch.operations:
        if not op.path.startswith(_ALLOWED_PATCH_PREFIXES):
            raise ValueError(f"Ruta de parche no permitida: '{op.path}'.")
        tokens = [t for t in op.path.lstrip("/").split("/") if t]
        target: Any = doc
        for token in tokens[:-1]:
            if isinstance(target, list):
                target = target[int(token)]
            elif isinstance(target, dict):
                target = target[token]
            else:
                raise ValueError(f"Ruta inválida: '{op.path}'.")
        leaf = tokens[-1]
        if op.op == "remove":
            if isinstance(target, list):
                target.pop(int(leaf))
            else:
                target.pop(leaf)
        elif op.op in ("add", "replace"):
            if isinstance(target, list):
                if leaf == "-":
                    target.append(op.value)
                else:
                    idx = int(leaf)
                    if op.op == "add":
                        target.insert(idx, op.value)
                    else:
                        target[idx] = op.value
            elif isinstance(target, dict):
                target[leaf] = op.value
            else:
                raise ValueError(f"Destino inválido en ruta '{op.path}'.")
    return DashboardSpec.model_validate(doc)
