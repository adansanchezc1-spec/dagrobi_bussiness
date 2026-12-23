"""Análisis exploratorio automático (ydata-profiling) y pruebas estadísticas (scipy)."""

from mi_proyecto.analysis.profiling import generate_profiling_report, summarize_dataframe
from mi_proyecto.analysis.stats import compare_two_groups, correlation_summary

__all__ = [
    "compare_two_groups",
    "correlation_summary",
    "generate_profiling_report",
    "summarize_dataframe",
]
