"""Herramienta de recuperación documental para el agente."""

from __future__ import annotations

from mi_proyecto_ia.retrieval.vector_search import RetrievedChunk, RetrieverProtocol


def search_knowledge_tool(
    query: str,
    *,
    retriever: RetrieverProtocol,
    top_k: int = 5,
) -> tuple[list[RetrievedChunk], str]:
    """Ejecuta recuperación vectorial y formatea contexto con `[doc_id]`."""
    chunks = retriever.retrieve(query, top_k=top_k)
    context_blocks = [
        f"[{chunk.doc_id}] (score={chunk.score:.3f}): {chunk.content}"
        for chunk in chunks
    ]
    return chunks, "\n".join(context_blocks)
