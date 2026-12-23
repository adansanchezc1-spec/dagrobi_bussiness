"""Gráficos estáticos reproducibles con Matplotlib y Seaborn."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def plot_distribution(
    df: pd.DataFrame,
    column: str,
    *,
    output_path: str | Path | None = None,
    title: str | None = None,
) -> plt.Figure:
    """Genera histograma + KDE con Seaborn y opcionalmente lo guarda en reports/figures/."""
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(7, 4), dpi=120)
    sns.histplot(data=df, x=column, kde=True, ax=ax)
    ax.set_title(title or f"Distribución de {column}")
    fig.tight_layout()
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=140)
    return fig


def plot_correlation_heatmap(
    df: pd.DataFrame,
    *,
    output_path: str | Path | None = None,
    title: str = "Matriz de correlación",
) -> plt.Figure:
    """Genera mapa de calor de correlaciones numéricas."""
    sns.set_theme(style="white")
    num_df = df.select_dtypes(include="number")
    corr = num_df.corr()
    fig, ax = plt.subplots(figsize=(7, 5), dpi=120)
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="crest", ax=ax)
    ax.set_title(title)
    fig.tight_layout()
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=140)
    return fig
