"""Definición de estado compartido del grafo LangGraph."""

from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    """Estado tipado que fluye entre nodos del grafo RAG."""

    question: str
    blocked: bool
    block_reason: str | None
    retrieved_chunks: list[dict[str, Any]]
    context_text: str
    answer: str
    citations: list[str]
    model: str
    guardrail_passed: bool
