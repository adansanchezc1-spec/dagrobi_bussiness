"""Cargador y validador Pydantic v2 del catálogo de KPIs en YAML."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from src.bi_empresarial.domain.ports import DomainKind, ProfileKind

KpiDirection = Literal["higher_is_better", "lower_is_better", "neutral"]
ChartKind = Literal["line", "bar", "table"]

_CATALOG_PATH = Path(__file__).with_name("kpis_v1.yaml")


class KpiDefinition(BaseModel):
    """Definición declarativa de un KPI en el catálogo versionado."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=2, max_length=64)
    name: str = Field(min_length=2, max_length=120)
    domain: DomainKind
    unit: str = Field(min_length=1, max_length=24)
    direction: KpiDirection
    formula_human: str = Field(min_length=4, max_length=240)
    required_fields: list[str] = Field(min_length=1)
    profiles: list[ProfileKind] = Field(min_length=1)
    is_tax_estimate: bool = False
    chart_type: ChartKind = "bar"


class KpiCatalog(BaseModel):
    """Catálogo completo validado contra esquema."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    version: str
    kpis: list[KpiDefinition] = Field(min_length=1)

    def by_id(self, kpi_id: str) -> KpiDefinition | None:
        for item in self.kpis:
            if item.id == kpi_id:
                return item
        return None

    def for_domains(self, domains: list[DomainKind]) -> list[KpiDefinition]:
        allowed = set(domains)
        return [item for item in self.kpis if item.domain in allowed]


@lru_cache(maxsize=1)
def load_kpi_catalog() -> KpiCatalog:
    """Carga y valida el catálogo oficial kpis_v1.yaml."""
    raw = yaml.safe_load(_CATALOG_PATH.read_text(encoding="utf-8"))
    return KpiCatalog.model_validate(raw)
