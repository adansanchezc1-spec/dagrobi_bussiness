"""FastAPI dependency providers: request-scoped Unit of Work, auth, and RBAC."""

from __future__ import annotations

from collections.abc import Callable, Generator
from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

try:
    from sqlalchemy.orm import Session
except ImportError:  # pragma: no cover
    Session = Any  # type: ignore[assignment,misc]

from src.api.db.session import SessionLocal
from src.api.security.jwt_handler import decode_access_token
from src.api.security.rbac import Principal, resolve_principal

bearer = HTTPBearer(auto_error=True)


def get_database_session() -> Generator[Session, None, None]:
    """Provide one SQLAlchemy session for the request transaction boundary."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_current_claims(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),  # noqa: B008
) -> dict:
    """Validate and decode the bearer JWT shared by private API routes."""
    return decode_access_token(credentials.credentials)


def get_principal(claims: dict = Depends(get_current_claims)) -> Principal:  # noqa: B008
    """Resolve the active tenant, user, and RBAC roles from validated JWT claims."""
    return resolve_principal(claims)


def require_platform_admin(claims: dict = Depends(get_current_claims)) -> Principal:  # noqa: B008
    """Restrict an endpoint to authorized platform administrators."""
    principal = resolve_principal(claims)
    if not principal.is_platform_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso restringido a administradores de la plataforma.",
        )
    return principal


def require_role(*allowed_roles: str) -> Callable[..., Principal]:
    """Dependency factory requiring one of the specified tenant roles or platform_admin."""

    def _checker(principal: Principal = Depends(get_principal)) -> Principal:  # noqa: B008
        if not principal.has_role(*allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos suficientes para esta operación en el espacio cliente.",
            )
        return principal

    return _checker
