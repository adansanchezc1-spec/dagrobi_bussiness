"""Pruebas End-to-End de la API FastAPI sobre TestClient."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from mi_app.api.dependencies import get_item_repository
from mi_app.core.config import get_settings
from mi_app.main import create_app
from mi_app.repositories.in_memory import InMemoryItemRepository


def test_items_api_e2e_crud_and_bearer_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("API_SECRET_TOKEN", "mi-token-e2e-seguro")
    get_settings.cache_clear()
    try:
        repo = InMemoryItemRepository()
        app = create_app()
        app.dependency_overrides[get_item_repository] = lambda: repo
        client = TestClient(app)

        assert client.get("/health").status_code == 200
        assert client.get("/api/v1/items").status_code == 401

        headers = {"Authorization": "Bearer mi-token-e2e-seguro"}
        r_create = client.post(
            "/api/v1/items",
            json={"sku": "itm-1", "name": "Báscula Digital", "price_cents": 150000},
            headers=headers,
        )
        assert r_create.status_code == 201
        created = r_create.json()
        assert created["sku"] == "ITM-1"

        # SKU duplicado retorna 409 Conflict.
        r_dup = client.post(
            "/api/v1/items",
            json={"sku": "ITM-1", "name": "Otro", "price_cents": 5000},
            headers=headers,
        )
        assert r_dup.status_code == 409

        r_get = client.get(f"/api/v1/items/{created['id']}", headers=headers)
        assert r_get.status_code == 200 and r_get.json()["name"] == "Báscula Digital"

        r_patch = client.patch(
            f"/api/v1/items/{created['id']}",
            json={"price_cents": 175000},
            headers=headers,
        )
        assert r_patch.status_code == 200 and r_patch.json()["price_cents"] == 175000

        r_del = client.delete(f"/api/v1/items/{created['id']}", headers=headers)
        assert r_del.status_code == 204
        assert client.get(f"/api/v1/items/{created['id']}", headers=headers).status_code == 404
    finally:
        get_settings.cache_clear()
