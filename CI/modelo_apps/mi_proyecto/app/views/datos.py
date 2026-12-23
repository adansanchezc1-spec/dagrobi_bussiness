"""Vista de carga, limpieza y validación de datos."""

from __future__ import annotations

import streamlit as st

from app.components.widgets import render_header, render_summary_kpis
from mi_proyecto.analysis.profiling import summarize_dataframe
from mi_proyecto.config import ProjectConfig
from mi_proyecto.data.clean import clean_dataframe
from mi_proyecto.data.load import load_dataframe, save_dataframe
from mi_proyecto.data.validate import validate_dataframe


def render(cfg: ProjectConfig) -> None:
    """Orquesta la pestaña de datos invocando funciones puras de mi_proyecto.data."""
    render_header("Datos", "Carga desde data/raw o CSV subido, limpieza y validación")

    uploaded = st.file_uploader("Subir CSV o Parquet", type=["csv", "parquet"])
    raw_default = cfg.paths.raw_dir / str(cfg.data.get("raw_file", "dataset.csv"))

    df = None
    if uploaded is not None:
        if uploaded.name.endswith(".parquet"):
            import pandas as pd

            df = pd.read_parquet(uploaded)
        else:
            import pandas as pd

            df = pd.read_csv(uploaded)
    elif raw_default.exists():
        df = load_dataframe(raw_default)

    if df is None:
        st.info(f"Carga un archivo o coloca un dataset en `{raw_default}`.")
        return

    cleaned = clean_dataframe(df)
    summary = summarize_dataframe(cleaned)
    render_summary_kpis(summary)

    report = validate_dataframe(
        cleaned,
        max_null_ratio=float(cfg.data.get("validation", {}).get("max_null_ratio", 0.30)),
    )
    if report.is_valid:
        st.success("Validación superada sin errores.")
    else:
        for err in report.errors:
            st.error(err)

    st.dataframe(cleaned.head(50), use_container_width=True)
    if st.button("Guardar en data/processed/"):
        out = save_dataframe(
            cleaned, cfg.paths.processed_dir / str(cfg.data.get("processed_file", "clean.parquet"))
        )
        st.success(f"Guardado en `{out}`.")
