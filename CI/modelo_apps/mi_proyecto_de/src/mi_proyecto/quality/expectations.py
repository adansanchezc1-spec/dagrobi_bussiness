"""Expectations SQL declarativas para tablas Bronze/Silver/Gold en Spark Declarative Pipelines."""

from __future__ import annotations

VENTAS_SILVER_EXPECTATIONS: dict[str, str] = {
    "venta_id_no_nulo": "venta_id IS NOT NULL AND length(venta_id) > 0",
    "fecha_venta_valida": "fecha_venta IS NOT NULL",
    "cantidad_positiva": "cantidad > 0",
    "precio_no_negativo": "precio_unitario >= 0.0",
    "monto_total_valido": "monto_total >= 0.0",
}

VENTAS_GOLD_EXPECTATIONS: dict[str, str] = {
    "fecha_dia_no_nula": "fecha_dia IS NOT NULL",
    "ventas_no_negativas": "ventas_totales >= 0.0",
}
