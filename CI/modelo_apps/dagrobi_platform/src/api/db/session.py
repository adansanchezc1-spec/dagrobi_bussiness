"""Fábrica de sesiones SQLAlchemy compartida por API y workers BI."""

from __future__ import annotations

import os
from typing import Any


def database_url() -> str:
    """Retorna la URL de conexión PostgreSQL desde el entorno."""
    return os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://agrostats:agrostats@localhost:5432/agrostats",
    )


try:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import DeclarativeBase, sessionmaker

    class Base(DeclarativeBase):
        """Base declarativa de modelos ORM."""

    _pool_size = int(os.getenv("DB_POOL_SIZE", "20"))
    _max_overflow = int(os.getenv("DB_MAX_OVERFLOW", "30"))
    _pool_timeout = int(os.getenv("DB_POOL_TIMEOUT", "15"))
    _pool_recycle = int(os.getenv("DB_POOL_RECYCLE", "900"))

    engine = create_engine(
        database_url(),
        pool_pre_ping=True,
        pool_size=_pool_size,
        max_overflow=_max_overflow,
        pool_timeout=_pool_timeout,
        pool_recycle=_pool_recycle,
    )
    SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
except ImportError:  # pragma: no cover
    Base = object  # type: ignore[assignment,misc]
    engine = None  # type: ignore[assignment]

    def SessionLocal() -> Any:  # type: ignore[misc]
        raise RuntimeError("SQLAlchemy no está instalado en este entorno.")
