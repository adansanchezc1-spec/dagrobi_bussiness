"""Liveness and readiness routes."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from src.api.cache import shared_cache
from src.api.db.session import SessionLocal

router = APIRouter(tags=["health"])


@router.get("/health/live", summary="Liveness")
async def live() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready", summary="Readiness")
def ready() -> dict[str, str]:
    try:
        with SessionLocal() as session:
            session.execute(text("SELECT 1"))
    except Exception as error:
        raise HTTPException(status_code=503, detail="PostgreSQL no está listo.") from error
    cache_info = shared_cache.status()
    return {
        "status": "ready",
        "database": "connected",
        "cache": str(cache_info["backend"]),
        "cache_hit_rate_pct": str(cache_info["hit_rate_pct"]),
        "schema_version": "3.0.0",
    }


@router.get("/health", include_in_schema=False)
async def health_compatibility() -> dict[str, str]:
    return await live()
