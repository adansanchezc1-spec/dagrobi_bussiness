"""Limpieza declarativa sobre Spark DataFrames (sin RDDs para compatibilidad Serverless)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from pyspark.sql import DataFrame


def clean_sales_df(df: DataFrame) -> DataFrame:
    """Normaliza cadenas, castea tipos de venta y elimina duplicados por venta_id."""
    from pyspark.sql import functions as F

    cleaned = (
        df.withColumn("venta_id", F.trim(F.col("venta_id")))
        .withColumn("producto_id", F.upper(F.trim(F.col("producto_id"))))
        .withColumn("canal", F.coalesce(F.lower(F.trim(F.col("canal"))), F.lit("directo")))
        .withColumn("moneda", F.coalesce(F.upper(F.trim(F.col("moneda"))), F.lit("COP")))
        .withColumn("fecha_venta", F.to_timestamp(F.col("fecha_venta")))
        .withColumn("cantidad", F.col("cantidad").cast("int"))
        .withColumn("precio_unitario", F.col("precio_unitario").cast("double"))
    )
    return cleaned.dropDuplicates(["venta_id"])
