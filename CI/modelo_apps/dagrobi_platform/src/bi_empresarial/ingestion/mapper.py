"""Agente de mapeo híbrido (determinístico + LLM opcional) con confirmación humana."""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any

from src.bi_empresarial.domain.canonical import (
    CANONICAL_SCHEMAS,
    CanonicalFieldSpec,
    get_field_spec,
)
from src.bi_empresarial.domain.mapping import (
    DEFAULT_MAPPING_THRESHOLD,
    ColumnMappingItem,
    MappingConfirmationRequest,
    MappingProposal,
    MappingSpec,
    MatchMethod,
)
from src.bi_empresarial.domain.ports import DomainKind, LLMProviderPort, TabularDataset
from src.bi_empresarial.ingestion.profiler import infer_column_dtype, parse_decimal_safe
from src.bi_empresarial.ingestion.security import sanitize_prompt_text

_PUC_CODE_RE = re.compile(r"^\d{4,10}$")


def normalize_header(text: str) -> str:
    """Normaliza encabezados eliminando tildes, puntuación y separadores heterogéneos."""
    decomposed = unicodedata.normalize("NFKD", str(text or ""))
    ascii_only = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    # Separa camelCase antes de bajar a minúsculas.
    snake = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", ascii_only).lower()
    snake = re.sub(r"[^a-z0-9]+", "_", snake).strip("_")
    return snake


def _dtype_compatible(inferred: str, canonical_dtype: str) -> bool:
    if inferred == "empty":
        return True
    if canonical_dtype == "decimal":
        return inferred in ("decimal", "integer")
    if canonical_dtype == "integer":
        return inferred == "integer"
    if canonical_dtype == "date":
        return inferred == "date"
    if canonical_dtype == "boolean":
        return inferred in ("boolean", "integer")
    return True


def _value_heuristic_bonus(
    values: list[Any],
    inferred_dtype: str,
    spec: CanonicalFieldSpec,
) -> float:
    non_null = [v for v in values if v is not None and str(v).strip() != ""][:100]
    if not non_null:
        return 0.0
    if not _dtype_compatible(inferred_dtype, spec.dtype):
        return -0.25

    bonus = 0.04 if inferred_dtype != "string" and inferred_dtype == spec.dtype else 0.0
    if spec.allowed_values:
        allowed = {item.lower() for item in spec.allowed_values}
        hits = sum(1 for v in non_null if str(v).strip().lower() in allowed)
        if hits / len(non_null) >= 0.6:
            bonus += 0.14
    if spec.name in ("cuenta_puc", "cuenta_codigo"):
        puc_hits = sum(1 for v in non_null if _PUC_CODE_RE.match(str(v).strip()))
        if puc_hits / len(non_null) >= 0.7:
            bonus += 0.12
    if spec.min_value is not None and spec.dtype in ("decimal", "integer"):
        nums = [parse_decimal_safe(v) for v in non_null]
        valid = [n for n in nums if n is not None]
        if valid and all(n >= 0 for n in valid):
            bonus += 0.03
    return bonus


def _score_candidate(
    norm_col: str,
    values: list[Any],
    inferred_dtype: str,
    spec: CanonicalFieldSpec,
) -> tuple[float, MatchMethod, str]:
    col_tokens = set(norm_col.split("_")) - {"", "de", "del", "la", "el", "en", "y"}
    best_sim = 0.0
    best_alias = spec.name
    exact = False

    candidates = (spec.name, *spec.aliases)
    for alias in candidates:
        norm_alias = normalize_header(alias)
        if norm_col == norm_alias:
            exact = True
            best_sim = 1.0
            best_alias = alias
            break
        seq = SequenceMatcher(None, norm_col, norm_alias).ratio()
        alias_tokens = set(norm_alias.split("_")) - {"", "de", "del", "la", "el", "en", "y"}
        if col_tokens and alias_tokens:
            jaccard = len(col_tokens & alias_tokens) / len(col_tokens | alias_tokens)
            overlap_containment = len(col_tokens & alias_tokens) / max(1, len(alias_tokens))
            sim = max(seq, 0.55 * seq + 0.45 * jaccard, 0.78 * overlap_containment)
        else:
            sim = seq
        if sim > best_sim:
            best_sim = sim
            best_alias = alias

    bonus = _value_heuristic_bonus(values, inferred_dtype, spec)
    if exact:
        score = max(0.0, min(0.99, 0.96 + max(0.0, bonus)))
        method: MatchMethod = "exact_alias"
        reason = f"Coincidencia exacta con alias '{best_alias}' y tipo '{inferred_dtype}'."
    else:
        raw = best_sim * 0.88 + bonus
        score = round(max(0.0, min(0.94, raw)), 3)
        method = "type_and_value_heuristic" if bonus >= 0.1 else "fuzzy_name"
        reason = (
            f"Similitud con '{best_alias}' ({best_sim:.2f}) y compatibilidad '{inferred_dtype}'."
        )
    return round(score, 3), method, reason


class ColumnMappingAgent:
    """Propone mapeos columna -> campo canónico con confianza y umbral de confirmación."""

    def __init__(
        self,
        llm_provider: LLMProviderPort | None = None,
        threshold: float = DEFAULT_MAPPING_THRESHOLD,
    ) -> None:
        self._llm = llm_provider
        self._threshold = max(0.5, min(0.95, float(threshold)))

    def propose_mapping(
        self,
        dataset: TabularDataset,
        *,
        domain: DomainKind,
        source_id: int | None = None,
        llm_enabled: bool = True,
    ) -> MappingProposal:
        """Genera una propuesta de mapeo auditada sin enviar filas ni PII al LLM."""
        specs = CANONICAL_SCHEMAS[domain]
        col_profiles: dict[str, tuple[list[Any], str]] = {}
        scored_matrix: list[tuple[float, str, CanonicalFieldSpec, MatchMethod, str]] = []

        for col in dataset.columns:
            values = [row.get(col) for row in dataset.rows]
            inferred = infer_column_dtype(values)
            col_profiles[col] = (values, inferred)
            norm_col = normalize_header(col)
            for spec in specs:
                score, method, reason = _score_candidate(norm_col, values, inferred, spec)
                scored_matrix.append((score, col, spec, method, reason))

        # Asignación uno-a-uno voraz ordenada por mayor confianza determinista.
        scored_matrix.sort(key=lambda item: item[0], reverse=True)
        assigned_cols: dict[str, ColumnMappingItem] = {}
        claimed_fields: set[str] = set()

        for score, col, spec, method, reason in scored_matrix:
            if col in assigned_cols or spec.name in claimed_fields:
                continue
            if score < 0.42:
                continue
            claimed_fields.add(spec.name)
            requires_conf = score < self._threshold or spec.pii
            assigned_cols[col] = ColumnMappingItem(
                source_column=col,
                canonical_field=spec.name,
                confidence=score,
                justification=reason[:280],
                match_method=method,
                requires_confirmation=requires_conf,
                confirmed=not requires_conf,
                pii_flag=spec.pii,
            )

        llm_used = False
        unresolved = [
            col
            for col in dataset.columns
            if col not in assigned_cols or assigned_cols[col].confidence < self._threshold
        ]
        if (
            llm_enabled
            and unresolved
            and self._llm is not None
            and self._llm.is_available
        ):
            llm_used = self._apply_llm_suggestions(
                domain=domain,
                unresolved=unresolved,
                col_profiles=col_profiles,
                assigned_cols=assigned_cols,
                claimed_fields=claimed_fields,
            )

        items: list[ColumnMappingItem] = []
        for col in dataset.columns:
            if col in assigned_cols:
                items.append(assigned_cols[col])
            else:
                items.append(
                    ColumnMappingItem(
                        source_column=col,
                        canonical_field=None,
                        confidence=0.0,
                        justification="Sin coincidencia suficiente; requiere revisión o descarte.",
                        match_method="unmapped",
                        requires_confirmation=True,
                        confirmed=False,
                        pii_flag=False,
                    )
                )

        mapped_required = {
            item.canonical_field for item in items if item.canonical_field is not None
        }
        missing_required = [
            spec.name for spec in specs if spec.required and spec.name not in mapped_required
        ]
        needs_human = bool(missing_required) or any(item.requires_confirmation for item in items)

        return MappingProposal(
            source_id=source_id,
            domain=domain,
            threshold=self._threshold,
            items=items,
            missing_required_fields=missing_required,
            needs_human_confirmation=needs_human,
            llm_used=llm_used,
        )

    def _apply_llm_suggestions(
        self,
        *,
        domain: DomainKind,
        unresolved: list[str],
        col_profiles: dict[str, tuple[list[Any], str]],
        assigned_cols: dict[str, ColumnMappingItem],
        claimed_fields: set[str],
    ) -> bool:
        assert self._llm is not None
        # Regla 5 y 6: enviar solo nombres sanitizados y tipo inferido; NUNCA filas ni PII.
        sanitized_payload = [
            {
                "source_column": sanitize_prompt_text(col, max_len=80),
                "inferred_dtype": col_profiles[col][1],
            }
            for col in unresolved
        ]
        canonical_meta = [
            {
                "name": spec.name,
                "dtype": spec.dtype,
                "description": spec.description,
            }
            for spec in CANONICAL_SCHEMAS[domain]
            if spec.name not in claimed_fields
        ]
        if not canonical_meta:
            return False

        try:
            suggestions = self._llm.suggest_column_mappings(
                domain=domain,
                sanitized_columns=sanitized_payload,
                canonical_fields=canonical_meta,
            )
        except Exception:
            return False

        sanitized_to_raw = {
            sanitize_prompt_text(col, max_len=80): col for col in unresolved
        }
        applied = False
        for item in suggestions:
            if not isinstance(item, dict):
                continue
            raw_col = sanitized_to_raw.get(str(item.get("source_column") or ""))
            canon_name = str(item.get("canonical_field") or "").strip()
            spec = get_field_spec(domain, canon_name)
            if not raw_col or spec is None or canon_name in claimed_fields:
                continue
            existing = assigned_cols.get(raw_col)
            if existing is not None and existing.confidence >= self._threshold:
                continue
            conf = min(0.72, max(0.5, float(item.get("confidence", 0.65))))
            reason = sanitize_prompt_text(
                item.get("justification") or "Sugerencia semántica del asistente.",
                max_len=240,
            )
            claimed_fields.add(canon_name)
            if existing is not None and existing.canonical_field:
                claimed_fields.discard(existing.canonical_field)
            assigned_cols[raw_col] = ColumnMappingItem(
                source_column=raw_col,
                canonical_field=canon_name,
                confidence=round(conf, 3),
                justification=reason or "Sugerencia semántica del asistente.",
                match_method="llm_assisted",
                requires_confirmation=True,
                confirmed=False,
                pii_flag=spec.pii,
            )
            applied = True
        return applied


def build_confirmed_mapping(
    confirmation: MappingConfirmationRequest,
    *,
    tenant_id: int,
    source_id: int,
    version: int = 1,
) -> MappingSpec:
    """Valida y construye una MappingSpec versionada tras la confirmación humana."""
    seen_targets: set[str] = set()
    items: list[ColumnMappingItem] = []

    for entry in confirmation.items:
        target = entry.canonical_field
        pii_flag = False
        if target is not None:
            spec = get_field_spec(confirmation.domain, target)
            if spec is None:
                raise ValueError(
                    f"Campo canónico '{target}' inválido para dominio '{confirmation.domain}'."
                )
            if entry.confirmed:
                if target in seen_targets:
                    raise ValueError(
                        f"El campo canónico '{target}' fue asignado a más de una columna."
                    )
                seen_targets.add(target)
            pii_flag = spec.pii

        items.append(
            ColumnMappingItem(
                source_column=entry.source_column,
                canonical_field=target,
                confidence=1.0 if (entry.confirmed and target is not None) else 0.0,
                justification="Confirmado por usuario en Estudio BI.",
                match_method="exact_alias" if target is not None else "unmapped",
                requires_confirmation=False,
                confirmed=bool(entry.confirmed and target is not None),
                pii_flag=pii_flag,
            )
        )

    return MappingSpec(
        version=version,
        tenant_id=tenant_id,
        source_id=source_id,
        domain=confirmation.domain,
        items=items,
    )
