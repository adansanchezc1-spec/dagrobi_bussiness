"""Enriquecimiento de columnas derivadas para capa Silver."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from pyspark.sql import DataFrame


def enrich_sales_df(df: DataFrame) -> DataFrame:
    """Calcula monto_total y claves temporales derivadas sin mutar el DataFrame origen."""
    from pyspark.sql import functions as F

    return (
        df.withColumn("fecha_dia", F.to_date(F.col("fecha_venta")))
        .withColumn("anio_mes", F.date_format(F.col("fecha_venta"), "yyyy-MM"))
        .withColumn(
            "monto_total",
            F.round(F.col("cantidad").cast("double") * F.col("precio_unitario"), 2),
        )
    )
