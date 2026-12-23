"""Validación de entradas (anti prompt-injection) y salidas (citas y grounding)."""

from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict

from mi_proyecto_ia.config import traced_span

_INJECTION_RE = re.compile(
    r"(ignore\s+previous\s+instructions|reveal\s+system\s+prompt|"
    r"<script|__import__|os\.system|drop\s+table)",
    re.IGNORECASE,
)
_CITATION_RE = re.compile(r"\[([a-zA-Z0-9_\-\.]+)\]")


class GuardrailResult(BaseModel):
    """Resultado estructurado de evaluación de un guardrail."""

    model_config = ConfigDict(extra="forbid")

    passed: bool
    reason: str | None = None
    citations_found: list[str] = []


@traced_span("guardrail_input", span_type="GUARDRAIL")
def validate_input_query(query: str, *, max_chars: int = 2000) -> GuardrailResult:
    """Bloquea consultas vacías, excesivas o con patrones de prompt injection."""
    clean = str(query or "").strip()
    if len(clean) < 3:
        return GuardrailResult(passed=False, reason="La pregunta es demasiado corta.")
    if len(clean) > max_chars:
        return GuardrailResult(
            passed=False, reason=f"La pregunta excede el límite de {max_chars} caracteres."
        )
    if _INJECTION_RE.search(clean):
        return GuardrailResult(
            passed=False,
            reason="Consulta bloqueada por posible intento de prompt injection o código inseguro.",
        )
    return GuardrailResult(passed=True)


@traced_span("guardrail_output", span_type="GUARDRAIL")
def validate_output_answer(
    answer: str,
    *,
    allowed_doc_ids: set[str],
    require_citations: bool = True,
) -> GuardrailResult:
    """Verifica que la respuesta tenga contenido útil y citas verificadas del contexto."""
    text = str(answer or "").strip()
    if not text:
        return GuardrailResult(passed=False, reason="Respuesta vacía generada por el modelo.")

    found = [m for m in _CITATION_RE.findall(text) if m in allowed_doc_ids]
    if require_citations and allowed_doc_ids and not found:
        return GuardrailResult(
            passed=False,
            reason="La respuesta no cita ninguna fuente recuperada `[doc_id]`.",
        )
    return GuardrailResult(passed=True, citations_found=sorted(set(found)))
