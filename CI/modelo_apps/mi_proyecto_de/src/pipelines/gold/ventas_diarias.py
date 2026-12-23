"""Capa Gold (SDP): vista materializada agregada por día, canal y moneda."""

from __future__ import annotations

from pyspark import pipelines as dp  # type: ignore[import-not-found]
from pyspark.sql import SparkSession  # type: ignore[import-not-found]

from mi_proyecto.quality.expectations import VENTAS_GOLD_EXPECTATIONS
from mi_proyecto.transforms.aggregations import aggregate_daily_sales


@dp.materialized_view(
    name="ventas_diarias",
    comment="Agregación diaria de ventas en capa Gold lista para BI y Lakeview.",
)
@dp.expect_all_or_drop(VENTAS_GOLD_EXPECTATIONS)
def ventas_diarias():
    spark = SparkSession.getActiveSession() or SparkSession.builder.getOrCreate()
    silver_df = spark.read.table("ventas_silver")
    return aggregate_daily_sales(silver_df)
