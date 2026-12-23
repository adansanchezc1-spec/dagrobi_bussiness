"""Perfilado exploratorio con ydata-profiling y exportación a reports/profiling/."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


def summarize_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    """Resumen compacto reutilizable en CLI, tests y Streamlit."""
    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "duplicates": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum()),
        "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
    }


def generate_profiling_report(
    df: pd.DataFrame,
    output_path: str | Path,
    *,
    title: str = "Perfilado Exploratorio · mi_proyecto",
    minimal: bool = True,
) -> Path:
    """Genera reporte HTML en reports/profiling usando ydata-profiling."""
    try:
        from ydata_profiling import ProfileReport  # type: ignore[import-not-found]
    except ImportError as err:
        raise ImportError(
            "Instala 'ydata-profiling' (pip install -e .) para generar reportes HTML completos."
        ) from err

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    profile = ProfileReport(df, title=title, minimal=minimal)
    profile.to_file(out)
    return out
