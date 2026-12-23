"""Repositorio en memoria para pruebas unitarias y E2E rápidas."""

from __future__ import annotations

from mi_app.domain.entities import Item


class InMemoryItemRepository:
    """Implementación en memoria de ItemRepository."""

    def __init__(self) -> None:
        self._items: dict[str, Item] = {}

    def create(self, item: Item) -> Item:
        self._items[item.id] = item
        return item

    def get_by_id(self, item_id: str) -> Item | None:
        return self._items.get(item_id)

    def get_by_sku(self, sku: str) -> Item | None:
        norm = sku.strip().upper()
        return next((it for it in self._items.values() if it.sku == norm), None)

    def list_all(self, *, limit: int = 50, offset: int = 0) -> list[Item]:
        ordered = sorted(self._items.values(), key=lambda it: it.created_at)
        return ordered[offset : offset + limit]

    def update(self, item: Item) -> Item:
        self._items[item.id] = item
        return item

    def delete(self, item_id: str) -> bool:
        return self._items.pop(item_id, None) is not None
