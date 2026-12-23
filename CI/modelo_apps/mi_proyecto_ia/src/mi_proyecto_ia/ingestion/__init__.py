"""Ingesta documental, chunking y preparación de embeddings hacia Unity Catalog."""

from mi_proyecto_ia.ingestion.chunker import DocumentChunk, chunk_document

__all__ = ["DocumentChunk", "chunk_document"]
