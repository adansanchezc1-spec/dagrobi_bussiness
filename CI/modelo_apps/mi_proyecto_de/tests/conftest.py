"""Fixtures compartidos de Pytest (incluye sesión local de Spark bajo demanda)."""

from __future__ import annotations

import pytest


@pytest.fixture(scope="session")
def spark():
    """Inicializa una SparkSession local cuando pyspark está disponible."""
    pyspark_sql = pytest.importorskip("pyspark.sql")
    session = (
        pyspark_sql.SparkSession.builder.master("local[1]")
        .appName("mi_proyecto_de_tests")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    yield session
    session.stop()
