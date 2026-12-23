"""Pruebas unitarias de reglas de dominio, servicio y aislamiento sin frameworks."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from mi_app.domain.entities import Item
from mi_app.domain.exceptions import DuplicateSkuError, ItemNotFoundError
from mi_app.repositories.in_memory import InMemoryItemRepository
from mi_app.services.item_service import ItemService

_DOMAIN_DIR = Path(__file__).resolve().parents[2] / "src" / "mi_app" / "domain"


def test_domain_has_zero_framework_imports() -> None:
    forbidden = ("fastapi", "sqlalchemy", "pydantic", "alembic")
    for py_file in _DOMAIN_DIR.glob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(forbidden), (
                        f"{py_file.name} importa '{alias.name}'"
                    )
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(forbidden), (
                    f"{py_file.name} importa '{node.module}'"
                )


def test_item_domain_invariants_and_service_crud() -> None:
    with pytest.raises(ValueError, match="negativo"):
        Item(sku="sku-1", name="Producto", price_cents=-10)

    events: list[tuple[str, dict[str, str]]] = []

    class _SpyNotifier:
        def notify(self, event: str, payload: dict[str, str]) -> None:
            events.append((event, payload))

    service = ItemService(repository=InMemoryItemRepository(), notifier=_SpyNotifier())
    created = service.create_item(sku="ab-10", name="Sensor Humedad", price_cents=25000)
    assert created.sku == "AB-10"
    assert events and events[0][0] == "item_created"

    with pytest.raises(DuplicateSkuError):
        service.create_item(sku="ab-10", name="Duplicado", price_cents=1000)

    updated = service.update_item(created.id, price_cents=30000)
    assert updated.price_cents == 30000

    service.delete_item(created.id)
    with pytest.raises(ItemNotFoundError):
        service.get_item(created.id)
