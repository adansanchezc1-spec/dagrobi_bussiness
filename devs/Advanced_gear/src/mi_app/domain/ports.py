"""Puertos hexagonales (Protocol) definidos en el dominio."""

from __future__ import annotations

from typing import Protocol

from mi_app.domain.entities import Item


class ItemRepository(Protocol):
    """Contrato abstracto de persistencia para Items."""

    def create(self, item: Item) -> Item: ...

    def get_by_id(self, item_id: str) -> Item | None: ...

    def get_by_sku(self, sku: str) -> Item | None: ...

    def list_all(self, *, limit: int = 50, offset: int = 0) -> list[Item]: ...

    def update(self, item: Item) -> Item: ...

    def delete(self, item_id: str) -> bool: ...


class NotifierPort(Protocol):
    """Puerto para notificaciones de eventos de dominio hacia infraestructura."""

    def notify(self, event: str, payload: dict[str, str]) -> None: ...
