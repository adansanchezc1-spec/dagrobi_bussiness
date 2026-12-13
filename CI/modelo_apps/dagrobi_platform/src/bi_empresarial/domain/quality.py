"""Contratos Pydantic v2 del reporte de calidad DAMA-BOK y validación contable."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from src.bi_empresarial.domain.ports import MANAGEMENT_DISCLAIMER, DomainKind

IssueSeverity = Literal["critical", "warning", "info"]
DamaDimension = Literal["completeness", "validity", "uniqueness", "consistency", "timeliness"]
QualityStatus = Literal["passed", "warning", "blocked"]


class QualityIssue(BaseModel):
    """Hallazgo individual de calidad de datos con severidad y dimensión DAMA."""

    model_config = ConfigDict(extra="forbid")

    severity: IssueSeverity
    dimension: DamaDimension
    column: str | None = None
    message: str = Field(min_length=3, max_length=400)
    affected_rows: int = Field(default=0, ge=0)


class ColumnProfile(BaseModel):
    """Perfil estadístico descriptivo de una columna sin exponer filas PII completas."""

    model_config = ConfigDict(extra="forbid")

    name: str
    inferred_dtype: str
    null_count: int = Field(ge=0)
    null_pct: float = Field(ge=0.0, le=100.0)
    distinct_count: int = Field(ge=0)
    min_value: str | None = None
    max_value: str | None = None
    pii_masked: bool = False


class AccountingCheckResult(BaseModel):
    """Resultado de invariantes contables (partida doble y ecuación patrimonial)."""

    model_config = ConfigDict(extra="forbid")

    checked: bool = False
    double_entry_balanced: bool | None = None
    total_debits_cop: str | None = None
    total_credits_cop: str | None = None
    accounting_equation_balanced: bool | None = None
    equation_diff_cop: str | None = None


class DataQualityReport(BaseModel):
    """Reporte completo de calidad DAMA-BOK con puntaje 0-100 y bloqueo ante errores críticos."""

    model_config = ConfigDict(extra="forbid")

    domain: DomainKind
    source_id: int | None = None
    mapping_version: int | None = None
    row_count: int = Field(ge=0)
    column_count: int = Field(ge=0)
    duplicate_rows: int = Field(default=0, ge=0)
    score: float = Field(ge=0.0, le=100.0)
    status: QualityStatus
    blocked_reason: str | None = None
    dimension_scores: dict[str, float] = Field(default_factory=dict)
    accounting_check: AccountingCheckResult = Field(default_factory=AccountingCheckResult)
    issues: list[QualityIssue] = Field(default_factory=list)
    column_profiles: list[ColumnProfile] = Field(default_factory=list)
    disclaimer: str = MANAGEMENT_DISCLAIMER
