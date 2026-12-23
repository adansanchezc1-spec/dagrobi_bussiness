"""Inyección de dependencias FastAPI conectando infraestructura con servicios."""

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from mi_app.core.config import get_settings
from mi_app.core.security import verify_bearer_token
from mi_app.domain.ports import ItemRepository
from mi_app.infrastructure.database import get_db_session
from mi_app.infrastructure.external_notifier import LoggingNotifier
from mi_app.repositories.sqlalchemy_repo import SqlAlchemyItemRepository
from mi_app.services.item_service import ItemService


def get_item_repository(
    session: Annotated[object, Depends(get_db_session)],
) -> Generator[ItemRepository, None, None]:
    """Provee SqlAlchemyItemRepository en runtime (sobreescribible en tests E2E)."""
    yield SqlAlchemyItemRepository(session)  # type: ignore[arg-type]


def get_item_service(
    repo: Annotated[ItemRepository, Depends(get_item_repository)],
) -> ItemService:
    """Construye ItemService inyectando repositorio y notificador."""
    return ItemService(repository=repo, notifier=LoggingNotifier())


def require_api_token(
    authorization: Annotated[str | None, Header()] = None,
) -> None:
    """Protege rutas cuando API_SECRET_TOKEN está configurado."""
    expected = get_settings().api_secret_token
    if not expected:
        return
    token = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
    if not verify_bearer_token(token, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token Bearer inválido o ausente.",
            headers={"WWW-Authenticate": "Bearer"},
        )
