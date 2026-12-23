"""Búsqueda híbrida sobre Databricks Vector Search y reranking determinístico."""

from __future__ import annotations

import re
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field

from mi_proyecto_ia.config import ModelsConfig, traced_span

_WORD_RE = re.compile(r"[a-zA-ZáéíóúñÁÉÍÓÚÑ0-9]+")


class RetrievedChunk(BaseModel):
    """Fragmento recuperado desde Unity Catalog Vector Search."""

    model_config = ConfigDict(extra="forbid")

    doc_id: str
    chunk_id: str
    content: str
    score: float = Field(ge=0.0)


class RetrieverProtocol(Protocol):
    """Puerto abstracto de recuperación documental."""

    def retrieve(self, query: str, *, top_k: int = 5) -> list[RetrievedChunk]: ...


def _tokenize(text: str) -> set[str]:
    return {tok.lower() for tok in _WORD_RE.findall(text) if len(tok) >= 2}


def rerank_chunks(
    query: str,
    chunks: list[RetrievedChunk],
    *,
    top_k: int = 5,
) -> list[RetrievedChunk]:
    """Combina similitud original del índice con solapamiento léxico exacto."""
    q_tokens = _tokenize(query)
    scored: list[tuple[float, RetrievedChunk]] = []
    for chunk in chunks:
        c_tokens = _tokenize(chunk.content)
        overlap = (len(q_tokens.intersection(c_tokens)) / len(q_tokens)) if q_tokens else 0.0
        combined = round((0.7 * float(chunk.score)) + (0.3 * overlap), 6)
        scored.append((combined, chunk.model_copy(update={"score": combined})))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[:top_k]]


class InMemoryVectorRetriever:
    """Retriever en memoria para pruebas unitarias y evaluaciones locales rápidas."""

    def __init__(self, corpus: list[RetrievedChunk]) -> None:
        self._corpus = list(corpus)

    @traced_span("in_memory_retrieve", span_type="RETRIEVER")
    def retrieve(self, query: str, *, top_k: int = 5) -> list[RetrievedChunk]:
        q_tokens = _tokenize(query)
        candidates: list[RetrievedChunk] = []
        for chunk in self._corpus:
            c_tokens = _tokenize(chunk.content)
            jaccard = (
                len(q_tokens.intersection(c_tokens)) / len(q_tokens.union(c_tokens))
                if q_tokens and c_tokens
                else 0.0
            )
            candidates.append(chunk.model_copy(update={"score": round(jaccard, 6)}))
        return rerank_chunks(query, candidates, top_k=top_k)


class UnityCatalogVectorRetriever:
    """Consulta índices gestionados de Databricks Vector Search."""

    def __init__(self, cfg: ModelsConfig) -> None:
        self._cfg = cfg

    @traced_span("uc_vector_search_retrieve", span_type="RETRIEVER")
    def retrieve(self, query: str, *, top_k: int | None = None) -> list[RetrievedChunk]:
        from databricks.vector_search.client import (  # type: ignore[import-not-found]
            VectorSearchClient,
        )

        k = top_k or self._cfg.unity_catalog.top_k
        vsc = VectorSearchClient(disable_notice=True)
        index = vsc.get_index(
            endpoint_name=self._cfg.unity_catalog.vector_search_endpoint,
            index_name=self._cfg.unity_catalog.full_index_name,
        )
        raw = index.similarity_search(
            query_text=query,
            columns=["doc_id", "chunk_id", "content"],
            num_results=k,
        )
        cols = [c["name"] for c in raw.get("manifest", {}).get("columns", [])]
        rows = raw.get("result", {}).get("data_array", [])
        chunks: list[RetrievedChunk] = []
        for row in rows:
            mapped = dict(zip(cols, row, strict=False))
            score = float(row[-1]) if row else 0.0
            chunks.append(
                RetrievedChunk(
                    doc_id=str(mapped.get("doc_id", "")),
                    chunk_id=str(mapped.get("chunk_id", "")),
                    content=str(mapped.get("content", "")),
                    score=max(0.0, score),
                )
            )
        return rerank_chunks(query, chunks, top_k=k)
