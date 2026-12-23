"""Visualizaciones estáticas (Matplotlib/Seaborn) e interactivas (Plotly)."""

from mi_proyecto.visualization.interactive import (
    plot_interactive_distribution,
    plot_interactive_scatter,
)
from mi_proyecto.visualization.static import plot_correlation_heatmap, plot_distribution

__all__ = [
    "plot_correlation_heatmap",
    "plot_distribution",
    "plot_interactive_distribution",
    "plot_interactive_scatter",
]
