"""Pruebas de integración sobre transformaciones Spark Bronze -> Silver -> Gold."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from mi_proyecto.schemas import get_ventas_raw_schema
from mi_proyecto.transforms.aggregations import aggregate_daily_sales
from mi_proyecto.transforms.cleaning import clean_sales_df
from mi_proyecto.transforms.enrichment import enrich_sales_df

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "ventas_sample.json"


@pytest.mark.integration
def test_medallion_spark_transforms_end_to_end(spark) -> None:
    rows = json.loads(_FIXTURE.read_text(encoding="utf-8"))
    raw_df = spark.createDataFrame(rows, schema=get_ventas_raw_schema())

    silver_df = enrich_sales_df(clean_sales_df(raw_df))
    assert silver_df.count() == 2  # V-001 deduplicado
    gold_df = aggregate_daily_sales(silver_df)
    totals = {r["canal"]: r["ventas_totales"] for r in gold_df.collect()}
    assert totals["web"] == 100000.0
    assert totals["directo"] == 80000.0
