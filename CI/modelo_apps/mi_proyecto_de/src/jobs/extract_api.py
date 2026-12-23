"""Tarea de extracción previa al pipeline (Lakeflow Job task fuera de SDP)."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from mi_proyecto.config import CatalogConfig
from mi_proyecto.ingestion.api_client import ApiIngestionClient


def run_extraction(
    *,
    catalog: str,
    schema: str,
    volume: str,
    base_url: str,
    endpoint: str = "ventas",
) -> Path:
    """Extrae registros desde la API externa y los aterriza en el Volume Unity Catalog."""
    cfg = CatalogConfig(catalog=catalog, schema=schema, raw_volume=volume)
    token = os.getenv("EXTERNAL_API_TOKEN")
    client = ApiIngestionClient(base_url=base_url, token=token)
    records = client.fetch_paginated(endpoint)
    return client.write_ndjson_landing(records, cfg.volume_path("ventas"), prefix="ventas")


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extrae ventas desde API hacia Volume UC.")
    parser.add_argument("--catalog", default="dev_analytics")
    parser.add_argument("--schema", default="ventas_etl")
    parser.add_argument("--volume", default="raw_landing")
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--endpoint", default="ventas")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    out = run_extraction(
        catalog=args.catalog,
        schema=args.schema,
        volume=args.volume,
        base_url=args.base_url,
        endpoint=args.endpoint,
    )
    print(f"Aterrizaje completado en {out}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
