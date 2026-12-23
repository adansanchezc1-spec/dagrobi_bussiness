"""Capa Bronze (SDP): ingesta incremental con Auto Loader desde Unity Catalog Volume."""

from __future__ import annotations

from pyspark import pipelines as dp  # type: ignore[import-not-found]
from pyspark.sql import SparkSession  # type: ignore[import-not-found]

from mi_proyecto.config import get_catalog_config
from mi_proyecto.schemas import schema_hints_sql


@dp.table(
    name="ventas_raw",
    comment="Ingesta incremental cruda desde JSON/NDJSON en Volume mediante Auto Loader.",
)
def ventas_raw():
    spark = SparkSession.getActiveSession() or SparkSession.builder.getOrCreate()
    cfg = get_catalog_config(spark)
    landing_path = cfg.volume_path("ventas")
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.inferColumnTypes", "true")
        .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
        .option("cloudFiles.schemaHints", schema_hints_sql())
        .load(landing_path)
    )
