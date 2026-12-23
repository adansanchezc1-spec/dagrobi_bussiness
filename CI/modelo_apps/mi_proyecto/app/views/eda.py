"""Vista de Análisis Exploratorio de Datos (EDA) y pruebas estadísticas."""

from __future__ import annotations

import streamlit as st

from app.components.widgets import render_header
from mi_proyecto.analysis.profiling import generate_profiling_report
from mi_proyecto.analysis.stats import correlation_summary
from mi_proyecto.config import ProjectConfig
from mi_proyecto.data.load import load_dataframe
from mi_proyecto.visualization.interactive import plot_interactive_distribution
from mi_proyecto.visualization.static import plot_correlation_heatmap


def render(cfg: ProjectConfig) -> None:
    """Renderiza EDA interactivo y estadístico delegando todo cálculo a mi_proyecto."""
    render_header("Análisis Exploratorio (EDA)", "Gráficos Plotly, Seaborn y contrastes SciPy")

    processed_path = cfg.paths.processed_dir / str(
        cfg.data.get("processed_file", "dataset_clean.parquet")
    )
    if not processed_path.exists():
        st.info(f"Primero procesa los datos en la pestaña Datos (`{processed_path}`).")
        return

    df = load_dataframe(processed_path)
    num_cols = list(df.select_dtypes(include="number").columns)
    if not num_cols:
        st.warning("No se detectaron columnas numéricas.")
        return

    col_sel = st.selectbox("Variable numérica", options=num_cols)
    st.plotly_chart(plot_interactive_distribution(df, col_sel), use_container_width=True)

    if len(num_cols) >= 2:
        st.pyplot(plot_correlation_heatmap(df))
        c1, c2 = st.columns(2)
        x_col = c1.selectbox("Eje X correlación", options=num_cols, index=0)
        y_col = c2.selectbox("Eje Y correlación", options=num_cols, index=1)
        st.json(correlation_summary(df, x_col, y_col))

    if st.button("Generar reporte HTML (ydata-profiling)"):
        try:
            html_path = generate_profiling_report(df, cfg.paths.profiling_dir / "eda_report.html")
            st.success(f"Reporte guardado en `{html_path}`.")
        except ImportError as exc:
            st.warning(str(exc))
