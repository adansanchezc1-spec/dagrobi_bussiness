"""Esquemas Spark declarativos y definición canónica de columnas."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from pyspark.sql.types import StructType

VENTAS_CANONICAL_COLUMNS: tuple[str, ...] = (
    "venta_id",
    "fecha_venta",
    "cliente_id",
    "producto_id",
    "canal",
    "cantidad",
    "precio_unitario",
    "moneda",
)


def get_ventas_raw_schema() -> StructType:
    """Retorna el esquema StructType explícito para ingesta Bronze (sin inferencia laxa)."""
    from pyspark.sql.types import (
        DoubleType,
        IntegerType,
        StringType,
        StructField,
        StructType,
    )

    return StructType(
        [
            StructField("venta_id", StringType(), nullable=False),
            StructField("fecha_venta", StringType(), nullable=False),
            StructField("cliente_id", StringType(), nullable=True),
            StructField("producto_id", StringType(), nullable=False),
            StructField("canal", StringType(), nullable=True),
            StructField("cantidad", IntegerType(), nullable=False),
            StructField("precio_unitario", DoubleType(), nullable=False),
            StructField("moneda", StringType(), nullable=True),
        ]
    )


def schema_hints_sql() -> str:
    """Sugerencia de esquema para Auto Loader (cloudFiles.schemaHints)."""
    return (
        "venta_id STRING, fecha_venta TIMESTAMP, cliente_id STRING, "
        "producto_id STRING, canal STRING, cantidad INT, precio_unitario DOUBLE, moneda STRING"
    )
