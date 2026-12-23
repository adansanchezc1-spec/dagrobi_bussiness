"""Casos de uso desacoplados: dependen únicamente del dominio."""

from __future__ import annotations

from mi_app.domain.entities import Item
from mi_app.domain.exceptions import DuplicateSkuError, ItemNotFoundError
from mi_app.domain.ports import ItemRepository, NotifierPort


class ItemService:
    """Orquesta operaciones CRUD sobre Items aplicando reglas de negocio."""

    def __init__(
        self,
        repository: ItemRepository,
        notifier: NotifierPort | None = None,
    ) -> None:
        self._repo = repository
        self._notifier = notifier

    def create_item(
        self,
        *,
        sku: str,
        name: str,
        price_cents: int,
        active: bool = True,
    ) -> Item:
        normalized_sku = sku.strip().upper()
        if self._repo.get_by_sku(normalized_sku) is not None:
            raise DuplicateSkuError(f"El SKU '{normalized_sku}' ya existe.")
        item = Item(sku=normalized_sku, name=name, price_cents=price_cents, active=active)
        created = self._repo.create(item)
        if self._notifier is not None:
            self._notifier.notify("item_created", {"id": created.id, "sku": created.sku})
        return created

    def get_item(self, item_id: str) -> Item:
        item = self._repo.get_by_id(item_id)
        if item is None:
            raise ItemNotFoundError(f"Item '{item_id}' no encontrado.")
        return item

    def list_items(self, *, limit: int = 50, offset: int = 0) -> list[Item]:
        return self._repo.list_all(limit=limit, offset=offset)

    def update_item(
        self,
        item_id: str,
        *,
        name: str | None = None,
        price_cents: int | None = None,
        active: bool | None = None,
    ) -> Item:
        item = self.get_item(item_id)
        item.update_details(name=name, price_cents=price_cents, active=active)
        return self._repo.update(item)

    def delete_item(self, item_id: str) -> None:
        if not self._repo.delete(item_id):
            raise ItemNotFoundError(f"Item '{item_id}' no encontrado.")
