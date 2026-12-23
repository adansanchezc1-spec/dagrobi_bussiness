"""Pruebas estadísticas con SciPy y verificación automática de supuestos."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats


@dataclass(frozen=True)
class GroupComparisonResult:
    """Resultado trazable de contraste de hipótesis entre dos muestras."""

    test_name: str
    statistic: float
    p_value: float
    significant_alpha_05: bool
    normality_p_values: tuple[float, float]


def compare_two_groups(group_a: pd.Series, group_b: pd.Series) -> GroupComparisonResult:
    """Verifica normalidad (Shapiro-Wilk) y aplica t-test/Welch o Mann-Whitney U."""
    a = pd.to_numeric(group_a, errors="coerce").dropna().to_numpy(dtype=float)
    b = pd.to_numeric(group_b, errors="coerce").dropna().to_numpy(dtype=float)
    if len(a) < 3 or len(b) < 3:
        raise ValueError("Se requieren al menos 3 observaciones válidas por grupo.")

    _, p_norm_a = stats.shapiro(a[:5000])
    _, p_norm_b = stats.shapiro(b[:5000])
    if p_norm_a >= 0.05 and p_norm_b >= 0.05:
        _, p_lev = stats.levene(a, b)
        equal_var = bool(p_lev >= 0.05)
        stat_val, p_val = stats.ttest_ind(a, b, equal_var=equal_var)
        test_name = "Student t-test" if equal_var else "Welch t-test"
    else:
        stat_val, p_val = stats.mannwhitneyu(a, b, alternative="two-sided")
        test_name = "Mann-Whitney U"

    p_f = float(p_val)
    return GroupComparisonResult(
        test_name=test_name,
        statistic=round(float(stat_val), 6),
        p_value=round(p_f, 6),
        significant_alpha_05=bool(np.isfinite(p_f) and p_f < 0.05),
        normality_p_values=(round(float(p_norm_a), 6), round(float(p_norm_b), 6)),
    )


def correlation_summary(
    df: pd.DataFrame,
    col_x: str,
    col_y: str,
    *,
    method: str = "pearson",
) -> dict[str, float | str]:
    """Calcula correlación bivariada (Pearson o Spearman) con p-valor."""
    pair = df[[col_x, col_y]].apply(pd.to_numeric, errors="coerce").dropna()
    if len(pair) < 3:
        raise ValueError("Se requieren al menos 3 pares válidos para correlación.")

    x = pair[col_x].to_numpy(dtype=float)
    y = pair[col_y].to_numpy(dtype=float)
    if method.lower() == "spearman":
        corr, p_val = stats.spearmanr(x, y)
    else:
        corr, p_val = stats.pearsonr(x, y)
    return {
        "method": method.lower(),
        "correlation": round(float(corr), 6),
        "p_value": round(float(p_val), 6),
        "n": int(len(pair)),
    }
