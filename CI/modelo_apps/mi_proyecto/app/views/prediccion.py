"""Vista de inferencia con el Pipeline completo guardado."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.widgets import render_header
from mi_proyecto.config import ProjectConfig
from mi_proyecto.models.predict import predict_batch


def render(cfg: ProjectConfig) -> None:
    """Ejecuta predicciones delegando limpieza + preprocesamiento + modelo a mi_proyecto."""
    render_header("Predicción", "Inferencia directa con el Pipeline entrenado")

    uploaded = st.file_uploader("Sube CSV para inferencia batch", type=["csv"], key="pred_csv")
    if uploaded is None:
        st.info("Sube un CSV con las variables de entrada para generar predicciones.")
        return

    df_in = pd.read_csv(uploaded)
    try:
        preds = predict_batch(df_in, config=cfg)
        st.dataframe(preds, use_container_width=True)
    except FileNotFoundError as exc:
        st.error(str(exc))
