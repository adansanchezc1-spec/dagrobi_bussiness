"""Vista de comparación de experimentos MLflow y reentrenamiento."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.widgets import render_header
from mi_proyecto.config import ProjectConfig
from mi_proyecto.data.load import load_dataframe
from mi_proyecto.models.evaluate import list_experiments_runs
from mi_proyecto.models.train import train_and_log


def render(cfg: ProjectConfig) -> None:
    """Compara corridas en MLflow usando la misma URI fija de entrenamiento."""
    render_header(
        "Modelos y Experimentos",
        f"URI: `{cfg.mlflow.tracking_uri}` · Experimento: `{cfg.mlflow.experiment_name}`",
    )

    processed_path = cfg.paths.processed_dir / str(
        cfg.data.get("processed_file", "dataset_clean.parquet")
    )
    if st.button("Entrenar Pipeline scikit-learn y registrar en MLflow"):
        if not processed_path.exists():
            st.warning(f"No existe `{processed_path}`. Procesa primero el dataset.")
        else:
            df = load_dataframe(processed_path)
            result = train_and_log(df, config=cfg, enable_mlflow=True)
            st.success(f"Pipeline guardado en `{result.model_path}`")
            st.json(result.metrics)

    runs = list_experiments_runs(cfg.mlflow.tracking_uri, cfg.mlflow.experiment_name)
    if runs:
        st.dataframe(pd.DataFrame(runs), use_container_width=True)
    else:
        st.info("Sin corridas registradas en MLflow todavía.")
