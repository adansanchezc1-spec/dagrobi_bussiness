"""Widgets reutilizables de Streamlit sin lógica de negocio duplicada."""

from __future__ import annotations

from typing import Any

import streamlit as st


def render_header(title: str, subtitle: str) -> None:
    """Renderiza encabezado uniforme entre vistas."""
    st.title(title)
    st.caption(subtitle)


def render_summary_kpis(summary: dict[str, Any]) -> None:
    """Muestra métricas resumen calculadas por mi_proyecto.analysis.summarize_dataframe."""
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Filas", summary.get("rows", 0))
    c2.metric("Columnas", summary.get("columns", 0))
    c3.metric("Duplicados", summary.get("duplicates", 0))
    c4.metric("Celdas nulas", summary.get("missing_cells", 0))
