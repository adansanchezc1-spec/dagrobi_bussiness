"""Pruebas unitarias del subpaquete mi_proyecto.data y configuración."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from mi_proyecto.config import load_config
from mi_proyecto.data.clean import clean_dataframe
from mi_proyecto.data.load import load_csv, save_dataframe
from mi_proyecto.data.validate import validate_dataframe


def test_load_clean_validate_and_config(tmp_path: Path) -> None:
    cfg = load_config()
    assert cfg.mlflow.tracking_uri.endswith("mlflow.db")

    raw_csv = tmp_path / "sample.csv"
    df_in = pd.DataFrame(
        {
            " Feature Num 1 ": [10.0, 20.0, 20.0],
            "Feature Cat 1": [" A ", " B ", " B "],
            "target": [0, 1, 1],
        }
    )
    save_dataframe(df_in, raw_csv)
    loaded = load_csv(raw_csv)
    cleaned = clean_dataframe(loaded)

    assert list(cleaned.columns) == ["feature_num_1", "feature_cat_1", "target"]
    assert len(cleaned) == 2  # duplicado eliminado
    assert cleaned["feature_cat_1"].tolist() == ["A", "B"]

    report = validate_dataframe(
        cleaned,
        required_columns=["feature_num_1", "target"],
        numeric_ranges={"feature_num_1": (0.0, 100.0)},
    )
    assert report.is_valid is True
    assert report.errors == []

    bad_report = validate_dataframe(
        cleaned,
        required_columns=["missing_col"],
        numeric_ranges={"feature_num_1": (0.0, 15.0)},
    )
    assert bad_report.is_valid is False
    assert len(bad_report.errors) == 2
