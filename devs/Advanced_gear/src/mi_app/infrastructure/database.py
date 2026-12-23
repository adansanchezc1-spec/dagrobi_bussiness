"""Gestión de motor y sesiones SQLAlchemy hacia PostgreSQL."""

from __future__ import annotations

from collections.abc import Generator
from functools import lru_cache
from typing import Any

from mi_app.core.config import get_settings


@lru_cache(maxsize=1)
def get_session_factory() -> Any:
    """Construye sessionmaker SQLAlchemy bajo demanda."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    settings = get_settings()
    engine = create_engine(settings.database_url, pool_pre_ping=True, future=True)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db_session() -> Generator[Any, None, None]:
    """Provee sesión transaccional para inyección de dependencias."""
    factory = get_session_factory()
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
