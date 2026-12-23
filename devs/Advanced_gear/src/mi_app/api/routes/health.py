"""Endpoints de salud liveness y readiness."""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health", summary="Liveness check")
def health_check() -> dict[str, str]:
    """Verifica que el proceso FastAPI está operativo."""
    return {"status": "ok"}
