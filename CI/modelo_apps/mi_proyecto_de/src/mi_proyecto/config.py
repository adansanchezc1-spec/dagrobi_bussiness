"""Configuración centralizada de catálogo, esquema, volúmenes y tablas Unity Catalog."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CatalogConfig:
    """Rutas y nombres de 3 partes en Unity Catalog sin hardcoding por entorno."""

    catalog: str = "dev_analytics"
    schema: str = "ventas_etl"
    raw_volume: str = "raw_landing"

    @property
    def raw_volume_root(self) -> str:
        return f"/Volumes/{self.catalog}/{self.schema}/{self.raw_volume}"

    def volume_path(self, subdir: str) -> str:
        clean_sub = subdir.strip("/")
        return f"{self.raw_volume_root}/{clean_sub}"

    def table_fqn(self, table_name: str) -> str:
        return f"{self.catalog}.{self.schema}.{table_name.strip()}"


def get_catalog_config(spark: Any | None = None) -> CatalogConfig:
    """Resuelve catálogo/esquema desde Spark conf (SDP) o variables de entorno."""
    catalog = os.getenv("DATABRICKS_CATALOG", "dev_analytics")
    schema = os.getenv("DATABRICKS_SCHEMA", "ventas_etl")
    raw_volume = os.getenv("DATABRICKS_RAW_VOLUME", "raw_landing")

    if spark is not None:
        conf = getattr(spark, "conf", None)
        if conf is not None:
            catalog = conf.get("etl.catalog", catalog)
            schema = conf.get("etl.schema", schema)
            raw_volume = conf.get("etl.raw_volume", raw_volume)

    return CatalogConfig(catalog=catalog, schema=schema, raw_volume=raw_volume)
