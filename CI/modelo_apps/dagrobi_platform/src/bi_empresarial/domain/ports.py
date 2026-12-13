"""Puertos hexagonales del dominio BI Empresarial (DIP: sin dependencia de frameworks)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

DomainKind = Literal["finanzas", "contabilidad", "talento_humano"]
ProfileKind = Literal["gerencia", "finanzas", "rrhh", "analista"]

MANAGEMENT_DISCLAIMER = (
    "Los indicadores y reportes de BI Empresarial son herramientas de gestión interna y no "
    "constituyen asesoría contable, legal ni tributaria. Los cálculos tributarios son estimaciones."
)


@dataclass(frozen=True)
class TabularDataset:
    """Representación tabular en memoria desacoplada del origen (CSV, XLSX o SQL)."""

    columns: tuple[str, ...]
    rows: list[dict[str, Any]]
    source_name: str
    source_format: Literal["csv", "xlsx", "postgres", "mysql"]
    formula_cells_flagged: int = 0
    truncated: bool = False
    warnings: tuple[str, ...] = field(default_factory=tuple)


class DataSourcePort(Protocol):
    """Puerto para conectores de lectura tabular (archivos o bases de solo lectura)."""

    def read_tabular(self, **kwargs: Any) -> TabularDataset: ...


class KPIEnginePort(Protocol):
    """Puerto para cálculo determinístico de indicadores a partir de datos canónicos."""

    def compute_for_spec(
        self,
        *,
        spec: Any,
        datasets_by_domain: dict[DomainKind, list[dict[str, Any]]],
        period: str | None = None,
        source_names: dict[DomainKind, str] | None = None,
    ) -> list[Any]: ...


class LLMProviderPort(Protocol):
    """Puerto abstracto para asistencia declarativa en onboarding y mapeo de columnas."""

    @property
    def is_available(self) -> bool: ...

    def suggest_column_mappings(
        self,
        *,
        domain: DomainKind,
        sanitized_columns: list[dict[str, str]],
        canonical_fields: list[dict[str, str]],
    ) -> list[dict[str, Any]]: ...


class ReportRendererPort(Protocol):
    """Puerto para renderizado declarativo de tableros o reportes."""

    def render(self, dashboard_spec: Any, **kwargs: Any) -> Any: ...


class SecretCipherPort(Protocol):
    """Puerto de cifrado simétrico para credenciales de fuentes externas."""

    def encrypt(self, plaintext: str) -> str: ...

    def decrypt(self, ciphertext: str) -> str: ...
