"""Punto de arranque de FastAPI (composition root)."""

from __future__ import annotations

from fastapi import FastAPI

from mi_app.api.routes.health import router as health_router
from mi_app.api.routes.items import router as items_router
from mi_app.core.config import get_settings
from mi_app.core.logging import configure_logging


def create_app() -> FastAPI:
    """Construye la aplicación FastAPI configurando logging y routers."""
    settings = get_settings()
    configure_logging(settings.log_level)

    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="API REST desacoplada con FastAPI, SQLAlchemy, Alembic y PostgreSQL.",
    )
    application.include_router(health_router)
    application.include_router(items_router)
    return application


app = create_app()
