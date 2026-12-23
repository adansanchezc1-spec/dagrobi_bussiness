"""Pruebas unitarias de Pipeline scikit-learn, evaluación e inferencia."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pandas as pd

from mi_proyecto.config import load_config
from mi_proyecto.models.predict import predict_batch
from mi_proyecto.models.train import train_and_log


def test_train_pipeline_and_predict_end_to_end(tmp_path: Path) -> None:
    rows = []
    for i in range(40):
        is_pos = i >= 20
        rows.append(
            {
                "feature_num_1": float(80 + i) if is_pos else float(10 + i),
                "feature_num_2": float(5 + (i % 4)),
                "feature_cat_1": "norte" if is_pos else "sur",
                "target": 1 if is_pos else 0,
            }
        )
    df = pd.DataFrame(rows)

    base_cfg = load_config()
    test_cfg = replace(base_cfg, paths=replace(base_cfg.paths, models_dir=tmp_path / "models"))

    result = train_and_log(df, config=test_cfg, enable_mlflow=False)
    assert result.model_path.exists()
    assert result.metrics["accuracy"] >= 0.9

    new_batch = df.drop(columns=["target"]).head(5)
    preds = predict_batch(new_batch, model_path=result.model_path)
    assert "prediction" in preds.columns
    assert "probability" in preds.columns
    assert len(preds) == 5
