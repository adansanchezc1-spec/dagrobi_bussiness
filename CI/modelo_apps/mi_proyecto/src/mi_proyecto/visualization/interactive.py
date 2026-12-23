"""Gráficos interactivos con Plotly para notebooks y Streamlit."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plot_interactive_distribution(
    df: pd.DataFrame,
    column: str,
    *,
    color: str | None = None,
    title: str | None = None,
) -> go.Figure:
    """Histograma interactivo Plotly."""
    return px.histogram(
        df,
        x=column,
        color=color,
        marginal="box",
        title=title or f"Distribución interactiva · {column}",
        template="plotly_white",
    )


def plot_interactive_scatter(
    df: pd.DataFrame,
    x: str,
    y: str,
    *,
    color: str | None = None,
    title: str | None = None,
) -> go.Figure:
    """Gráfico de dispersión interactivo Plotly."""
    return px.scatter(
        df,
        x=x,
        y=y,
        color=color,
        title=title or f"{y} vs {x}",
        template="plotly_white",
    )
