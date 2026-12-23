"""Agregaciones de negocio para capa Gold."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from pyspark.sql import DataFrame


def aggregate_daily_sales(df: DataFrame) -> DataFrame:
    """Agrega ventas diarias por canal y moneda para consumo analítico y BI."""
    from pyspark.sql import functions as F

    return df.groupBy("fecha_dia", "canal", "moneda").agg(
        F.countDistinct("venta_id").alias("total_ordenes"),
        F.sum("cantidad").alias("unidades_vendidas"),
        F.round(F.sum("monto_total"), 2).alias("ventas_totales"),
        F.round(F.avg("monto_total"), 2).alias("ticket_promedio"),
    )
