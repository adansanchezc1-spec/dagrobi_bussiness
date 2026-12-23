"""Capa Silver (SDP): limpieza, enriquecimiento y reglas de calidad declarativas."""

from __future__ import annotations

from pyspark import pipelines as dp  # type: ignore[import-not-found]
from pyspark.sql import SparkSession  # type: ignore[import-not-found]

from mi_proyecto.quality.expectations import VENTAS_SILVER_EXPECTATIONS
from mi_proyecto.transforms.cleaning import clean_sales_df
from mi_proyecto.transforms.enrichment import enrich_sales_df


@dp.table(
    name="ventas_silver",
    comment="Ventas limpias, enriquecidas y validadas con expectativas DAMA/SDP.",
)
@dp.expect_all_or_drop(VENTAS_SILVER_EXPECTATIONS)
def ventas_silver():
    spark = SparkSession.getActiveSession() or SparkSession.builder.getOrCreate()
    raw_stream = spark.readStream.table("ventas_raw")
    return enrich_sales_df(clean_sales_df(raw_stream))
