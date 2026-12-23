"""Contratos Pydantic v2 para el servicio HTTP del agente IA."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class AskRequest(BaseModel):
    """Petición de pregunta hacia el agente RAG."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    question: str = Field(min_length=1, max_length=2500)


class AskResponse(BaseModel):
    """Respuesta estructurada con citas y estado de guardrails."""

    model_config = ConfigDict(extra="forbid")

    answer: str
    citations: list[str] = Field(default_factory=list)
    model: str
    blocked: bool = False
    guardrail_passed: bool = True
    retrieved_count: int = 0
