"""Configuración tipada desde variables de entorno (sin secretos embebidos)."""

from __future__ import annotations

import os
from functools import lru_cache

from pydantic import BaseModel, Field


class Settings(BaseModel):
    """Ajustes globales de ejecución de mi_app."""

    app_name: str = Field(default_factory=lambda: os.getenv("APP_NAME", "mi_app"))
    app_env: str = Field(default_factory=lambda: os.getenv("APP_ENV", "development"))
    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    api_secret_token: str = Field(
        default_factory=lambda: os.getenv("API_SECRET_TOKEN", "")
    )
    database_url: str = Field(
        default_factory=lambda: os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://app_user:app_password@localhost:5432/mi_app_db",
        )
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Devuelve instancia cacheada de Settings."""
    return Settings()
