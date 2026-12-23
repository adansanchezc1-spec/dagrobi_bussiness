"""Segmentación determinística de documentos con solapamiento para Vector Search."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from mi_proyecto_ia.config import traced_span


@dataclass(frozen=True)
class DocumentChunk:
    """Fragmento listo para persistirse en tabla Delta de Unity Catalog con CDF."""

    chunk_id: str
    doc_id: str
    chunk_index: int
    content: str
    source_uri: str


@traced_span("chunk_document", span_type="PARSER")
def chunk_document(
    text: str,
    *,
    doc_id: str,
    source_uri: str = "unity_catalog",
    chunk_size: int = 800,
    chunk_overlap: int = 120,
) -> list[DocumentChunk]:
    """Divide texto normalizado en chunks determinísticos con ID reproducible."""
    if chunk_size <= 0:
        raise ValueError("chunk_size debe ser positivo.")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap debe cumplir 0 <= chunk_overlap < chunk_size.")

    cleaned = " ".join(str(text or "").split())
    if not cleaned:
        return []

    step = chunk_size - chunk_overlap
    chunks: list[DocumentChunk] = []
    idx = 0
    for start in range(0, len(cleaned), step):
        segment = cleaned[start : start + chunk_size].strip()
        if not segment:
            continue
        digest = hashlib.sha256(f"{doc_id}:{idx}:{segment}".encode()).hexdigest()[:12]
        chunks.append(
            DocumentChunk(
                chunk_id=f"{doc_id}#c{idx}_{digest}",
                doc_id=doc_id,
                chunk_index=idx,
                content=segment,
                source_uri=source_uri,
            )
        )
        idx += 1
        if start + chunk_size >= len(cleaned):
            break
    return chunks
