"""Adaptador de sesión PostgreSQL con aislamiento obligatorio por Row-Level Security."""

from __future__ import annotations

import os
from collections.abc import Generator
from typing import Any

from fastapi import Depends, HTTPException, status

from src.api.db.session import database_url
from src.api.dependencies import get_principal
from src.api.security.rbac import Principal
from src.bi_empresarial.domain.tenancy import TenantContext, TenantIsolationError


def bi_database_url() -> str:
    """Retorna la URL de conexión BI (rol restringido bi_app sin BYPASSRLS si está definida)."""
    return os.getenv("BI_DATABASE_URL", "").strip() or database_url()


try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import Session, sessionmaker

    _bi_pool_size = int(os.getenv("BI_DB_POOL_SIZE", "10"))
    _bi_max_overflow = int(os.getenv("BI_DB_MAX_OVERFLOW", "20"))
    bi_engine = create_engine(
        bi_database_url(),
        pool_pre_ping=True,
        pool_size=_bi_pool_size,
        max_overflow=_bi_max_overflow,
        pool_timeout=15,
        pool_recycle=900,
    )
    BiSessionLocal = sessionmaker(bind=bi_engine, autoflush=False, expire_on_commit=False)
except ImportError:  # pragma: no cover
    Session = Any  # type: ignore[assignment,misc]
    text = None  # type: ignore[assignment]
    bi_engine = None  # type: ignore[assignment]

    def BiSessionLocal() -> Any:  # type: ignore[misc]
        raise RuntimeError("SQLAlchemy no está instalado en este entorno.")


def apply_rls_context(session: Any, tenant_id: int, user_id: int | None = None) -> None:
    """Configura variables locales de transacción para PostgreSQL Row-Level Security."""
    if isinstance(tenant_id, bool) or not isinstance(tenant_id, int) or tenant_id <= 0:
        raise TenantIsolationError("Se requiere un tenant_id entero positivo para activar RLS.")
    if text is None:  # pragma: no cover
        raise RuntimeError("SQLAlchemy no está instalado en este entorno.")
    session.execute(
        text("SELECT set_config('app.tenant_id', :tid, true)"),
        {"tid": str(tenant_id)},
    )
    session.execute(
        text("SELECT set_config('app.user_id', :uid, true)"),
        {"uid": str(user_id) if user_id is not None else ""},
    )


def get_bi_tenant_session(
    principal: Principal = Depends(get_principal),  # noqa: B008
) -> Generator[tuple[Session, TenantContext], None, None]:
    """Dependencia FastAPI que entrega una sesión transaccional acotada por RLS al tenant."""
    try:
        context = TenantContext.from_principal(principal)
    except TenantIsolationError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error),
        ) from error

    session = BiSessionLocal()
    try:
        apply_rls_context(session, context.tenant_id, context.user_id)
        yield session, context
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
