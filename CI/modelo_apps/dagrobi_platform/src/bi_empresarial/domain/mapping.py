"""Contratos Pydantic v2 para propuesta, confirmación humana y versionado de mapeos."""

from __future__ import annotations

import hashlib
import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from src.bi_empresarial.domain.ports import DomainKind

DEFAULT_MAPPING_THRESHOLD = 0.75
MatchMethod = Literal[
    "exact_alias",
    "fuzzy_name",
    "type_and_value_heuristic",
    "llm_assisted",
    "unmapped",
]


class ColumnMappingItem(BaseModel):
    """Propuesta o confirmación de mapeo de una columna origen a un campo canónico."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    source_column: str = Field(min_length=1, max_length=120)
    canonical_field: str | None = Field(default=None, max_length=80)
    confidence: float = Field(ge=0.0, le=1.0)
    justification: str = Field(min_length=2, max_length=280)
    match_method: MatchMethod = "exact_alias"
    requires_confirmation: bool = False
    confirmed: bool = False
    pii_flag: bool = False


class MappingProposal(BaseModel):
    """Resultado completo del agente de mapeo antes de la confirmación humana."""

    model_config = ConfigDict(extra="forbid")

    source_id: int | None = None
    domain: DomainKind
    threshold: float = Field(default=DEFAULT_MAPPING_THRESHOLD, ge=0.0, le=1.0)
    items: list[ColumnMappingItem]
    missing_required_fields: list[str] = Field(default_factory=list)
    needs_human_confirmation: bool = False
    llm_used: bool = False


class MappingConfirmationItem(BaseModel):
    """Decisión humana confirmando o corrigiendo el destino canónico de una columna."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    source_column: str = Field(min_length=1, max_length=120)
    canonical_field: str | None = Field(default=None, max_length=80)
    confirmed: bool = True


class MappingConfirmationRequest(BaseModel):
    """Solicitud de confirmación de mapeo enviada desde Estudio Gradio o cliente API."""

    model_config = ConfigDict(extra="forbid")

    domain: DomainKind
    items: list[MappingConfirmationItem] = Field(min_length=1, max_length=120)


class MappingSpec(BaseModel):
    """Mapeo confirmado y versionado por fuente de datos y tenant."""

    model_config = ConfigDict(extra="forbid")

    version: int = Field(default=1, ge=1)
    tenant_id: int = Field(gt=0)
    source_id: int = Field(gt=0)
    domain: DomainKind
    items: list[ColumnMappingItem]

    def column_map(self) -> dict[str, str]:
        """Retorna diccionario source_column -> canonical_field para columnas confirmadas."""
        return {
            item.source_column: item.canonical_field
            for item in self.items
            if item.canonical_field is not None and item.confirmed
        }

    def compute_hash(self) -> str:
        """Hash determinista del mapeo versionado para auditoría."""
        raw = json.dumps(
            self.model_dump(mode="json"),
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
        )
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()
