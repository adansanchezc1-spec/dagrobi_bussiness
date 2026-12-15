"""FastAPI application composition root for adaptable BI & Data Science platform."""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

import anyio
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routers.auth_router import router as auth_router
from src.api.routers.bi_analytics_router import router as bi_analytics_router
from src.api.routers.bi_ds_router import router as bi_ds_router
from src.api.routers.bi_hr_router import router as bi_hr_router
from src.api.routers.bi_ingestion_router import router as bi_ingestion_router
from src.api.routers.bi_session_router import router as bi_session_router
from src.api.routers.health_router import router as health_router
from src.api.routers.solutions_router import router as solutions_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    limiter = anyio.to_thread.current_default_thread_limiter()
    limiter.total_tokens = int(os.getenv("API_THREADPOOL_TOKENS", "120"))
    yield


app = FastAPI(
    title="DagroBI · Plataforma Adaptable de BI y Ciencia de Datos",
    description=(
        "Plataforma multi-tenant adaptable para Finanzas, Contabilidad y Talento Humano "
        "con trazabilidad explícita (fórmula, fuente, período y cobertura)."
    ),
    version="4.3.0",
    lifespan=_lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost").split(",")
        if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)


@app.exception_handler(Exception)
async def unexpected_error(_: Request, error: Exception) -> JSONResponse:
    logger.exception("unhandled_api_error", exc_info=error)
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno. El incidente quedó registrado."},
    )


app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(bi_session_router, prefix="/api/v1")
app.include_router(bi_ingestion_router, prefix="/api/v1")
app.include_router(bi_analytics_router, prefix="/api/v1")
app.include_router(bi_ds_router, prefix="/api/v1")
app.include_router(bi_hr_router, prefix="/api/v1")
app.include_router(solutions_router, prefix="/api/v1")
