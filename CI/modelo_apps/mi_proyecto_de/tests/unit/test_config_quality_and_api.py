"""Pruebas unitarias de configuración, calidad, esquemas y cliente HTTP de ingesta."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mi_proyecto.config import CatalogConfig, get_catalog_config
from mi_proyecto.ingestion.api_client import ApiIngestionClient
from mi_proyecto.quality.expectations import VENTAS_GOLD_EXPECTATIONS, VENTAS_SILVER_EXPECTATIONS
from mi_proyecto.schemas import VENTAS_CANONICAL_COLUMNS, schema_hints_sql


def test_catalog_config_and_expectations() -> None:
    cfg = CatalogConfig(catalog="prod_analytics", schema="ventas_etl", raw_volume="raw_landing")
    assert cfg.volume_path("ventas") == "/Volumes/prod_analytics/ventas_etl/raw_landing/ventas"
    assert cfg.table_fqn("ventas_diarias") == "prod_analytics.ventas_etl.ventas_diarias"

    env_cfg = get_catalog_config()
    assert env_cfg.catalog == "dev_analytics"

    assert "venta_id" in VENTAS_CANONICAL_COLUMNS
    assert "venta_id STRING" in schema_hints_sql()
    assert "cantidad > 0" in VENTAS_SILVER_EXPECTATIONS["cantidad_positiva"]
    assert "ventas_totales >= 0.0" in VENTAS_GOLD_EXPECTATIONS["ventas_no_negativas"]


def test_api_ingestion_client_pagination_and_ndjson(tmp_path: Path) -> None:
    pages = {
        1: {"items": [{"venta_id": "V-1", "cantidad": 2}], "has_next": True},
        2: {"items": [{"venta_id": "V-2", "cantidad": 3}], "has_next": False},
    }

    class _FakeResp:
        def __init__(self, data: dict[str, Any]) -> None:
            self._data = data

        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, Any]:
            return self._data

    class _FakeSession:
        def get(self, url: str, *, headers: dict, params: dict, timeout: float):
            del url, headers, timeout
            return _FakeResp(pages[params["page"]])

    client = ApiIngestionClient("https://api.ejemplo.internal/v1", session=_FakeSession())  # type: ignore[arg-type]
    rows = client.fetch_paginated("/ventas")
    assert [r["venta_id"] for r in rows] == ["V-1", "V-2"]

    ndjson_file = client.write_ndjson_landing(rows, tmp_path / "landing", prefix="ventas")
    lines = ndjson_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["venta_id"] == "V-1"
