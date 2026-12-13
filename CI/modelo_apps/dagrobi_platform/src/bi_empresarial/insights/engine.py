"""Análisis estadístico de variaciones, detección de anomalías y proyecciones con línea base."""

from __future__ import annotations

from typing import Any, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import Ridge

from src.bi_empresarial.domain.ports import MANAGEMENT_DISCLAIMER
from src.bi_empresarial.kpi_engine.contracts import KpiResult

InsightKind = Literal["variation", "anomaly", "forecast"]
ConfidenceLevel = Literal["alta", "media", "baja"]


class InsightItem(BaseModel):
    """Insight cuantitativo auditable con supuestos, evidencia y confianza."""

    model_config = ConfigDict(extra="forbid")

    id: str
    kind: InsightKind
    metric: str
    title: str
    summary: str
    confidence_level: ConfidenceLevel
    evidence: dict[str, Any] = Field(default_factory=dict)
    method_assumptions: str
    disclaimer: str = MANAGEMENT_DISCLAIMER


class StatisticalInsightsEngine:
    """Motor determinístico basado en SciPy y scikit-learn (ningún número proviene del LLM)."""

    def analyze_variation(
        self,
        series_prev: list[float],
        series_curr: list[float],
        *,
        metric_name: str,
        prev_label: str = "Período previo",
        curr_label: str = "Período actual",
    ) -> InsightItem:
        """Evalúa si el cambio entre dos muestras es estadísticamente significativo."""
        a = np.asarray([float(x) for x in series_prev if np.isfinite(x)], dtype=float)
        b = np.asarray([float(x) for x in series_curr if np.isfinite(x)], dtype=float)
        if len(a) < 3 or len(b) < 3:
            return InsightItem(
                id=f"var_{metric_name}",
                kind="variation",
                metric=metric_name,
                title=f"Variación insuficiente en {metric_name}",
                summary=(
                    f"Se requieren al menos n >= 3 observaciones por grupo para inferencia "
                    f"(actual: {len(a)} vs {len(b)})."
                ),
                confidence_level="baja",
                evidence={"n_prev": int(len(a)), "n_curr": int(len(b))},
                method_assumptions="Muestreo insuficiente para prueba de hipótesis.",
            )

        # Verificación de supuestos: Shapiro-Wilk (normalidad) + Levene (homocedasticidad).
        _, p_shapiro_a = stats.shapiro(a[:5000])
        _, p_shapiro_b = stats.shapiro(b[:5000])
        _, p_levene = stats.levene(a, b)
        normal_both = bool(p_shapiro_a >= 0.05 and p_shapiro_b >= 0.05)

        if normal_both:
            stat_val, p_val = stats.ttest_ind(b, a, equal_var=bool(p_levene >= 0.05))
            test_name = "Student t-test" if p_levene >= 0.05 else "Welch t-test"
            pooled_std = float(np.sqrt((np.var(a, ddof=1) + np.var(b, ddof=1)) / 2.0))
            effect = float((np.mean(b) - np.mean(a)) / pooled_std) if pooled_std > 0 else 0.0
        else:
            stat_val, p_val = stats.mannwhitneyu(b, a, alternative="two-sided")
            test_name = "Mann-Whitney U"
            effect = float((2.0 * float(stat_val)) / (len(a) * len(b)) - 1.0)

        p_float = float(p_val) if np.isfinite(p_val) else 1.0
        mean_prev = float(np.mean(a))
        mean_curr = float(np.mean(b))
        delta_pct = ((mean_curr - mean_prev) / abs(mean_prev) * 100.0) if mean_prev != 0 else 0.0

        if p_float < 0.01:
            conf: ConfidenceLevel = "alta"
        elif p_float < 0.05:
            conf = "media"
        else:
            conf = "baja"

        sig_txt = "estadísticamente significativa" if p_float < 0.05 else "no significativa"
        direction = "al alza" if mean_curr >= mean_prev else "a la baja"
        return InsightItem(
            id=f"var_{metric_name}",
            kind="variation",
            metric=metric_name,
            title=f"Variación {sig_txt} en {metric_name}",
            summary=(
                f"{curr_label} vs {prev_label}: cambio {direction} de {delta_pct:+.2f}% "
                f"({mean_prev:,.2f} → {mean_curr:,.2f}), p={p_float:.4f} ({test_name})."
            ),
            confidence_level=conf,
            evidence={
                "test_used": test_name,
                "statistic": round(float(stat_val), 4),
                "p_value": round(p_float, 6),
                "effect_size": round(effect, 4),
                "shapiro_p_prev": round(float(p_shapiro_a), 4),
                "shapiro_p_curr": round(float(p_shapiro_b), 4),
                "levene_p": round(float(p_levene), 4),
                "delta_pct": round(delta_pct, 2),
                "n_prev": int(len(a)),
                "n_curr": int(len(b)),
            },
            method_assumptions=(
                f"Shapiro-Wilk (p={p_shapiro_a:.3f}, {p_shapiro_b:.3f}) y "
                f"Levene (p={p_levene:.3f}) -> selección automática {test_name}."
            ),
        )

    def detect_anomalies(
        self,
        values: list[float],
        labels: list[str],
        *,
        metric_name: str,
    ) -> InsightItem:
        """Detecta anomalías mediante IQR / z-score robusto (MAD) e IsolationForest."""
        clean = [(lbl, float(v)) for lbl, v in zip(labels, values, strict=False) if np.isfinite(v)]
        if len(clean) < 4:
            return InsightItem(
                id=f"anom_{metric_name}",
                kind="anomaly",
                metric=metric_name,
                title=f"Sin análisis de anomalías en {metric_name}",
                summary=(
                    f"Se requieren al menos 4 períodos para detección robusta (n={len(clean)})."
                ),
                confidence_level="baja",
                evidence={"n": len(clean)},
                method_assumptions="Muestreo insuficiente (n < 4).",
            )

        arr = np.asarray([v for _, v in clean], dtype=float)
        q1, q3 = np.percentile(arr, [25.0, 75.0])
        iqr = float(q3 - q1)
        lower_iqr = float(q1 - 1.5 * iqr)
        upper_iqr = float(q3 + 1.5 * iqr)

        median = float(np.median(arr))
        mad = float(np.median(np.abs(arr - median)))
        robust_z = (
            0.6745 * (arr - median) / mad
            if mad > 0
            else np.zeros_like(arr)
        )

        if_flags = np.zeros(len(arr), dtype=bool)
        if len(arr) >= 12 and np.std(arr) > 0:
            iso = IsolationForest(contamination="auto", random_state=42)
            preds = iso.fit_predict(arr.reshape(-1, 1))
            if_flags = preds == -1

        flagged: list[dict[str, Any]] = []
        for idx, (lbl, val) in enumerate(clean):
            is_iqr = bool(iqr > 0 and (val < lower_iqr or val > upper_iqr))
            is_mad = bool(abs(float(robust_z[idx])) > 3.0)
            is_if = bool(if_flags[idx])
            if is_iqr or is_mad or (is_if and abs(float(robust_z[idx])) >= 2.9):
                flagged.append(
                    {
                        "period": lbl,
                        "value": round(val, 2),
                        "robust_z": round(float(robust_z[idx]), 2),
                        "iqr_outlier": is_iqr,
                        "isolation_forest": is_if,
                    }
                )
        flagged.sort(
            key=lambda f: (
                sum([f["iqr_outlier"], abs(f["robust_z"]) > 3.0, f["isolation_forest"]]),
                abs(float(f["robust_z"])),
            ),
            reverse=True,
        )

        if flagged:
            high_agree = any(
                sum([f["iqr_outlier"], abs(f["robust_z"]) > 3.0, f["isolation_forest"]]) >= 2
                for f in flagged
            )
            conf: ConfidenceLevel = "alta" if high_agree else "media"
            summary = (
                f"Se detectaron {len(flagged)} anomalía(s) en {metric_name}: "
                + ", ".join(f"{f['period']} ({f['value']:,.2f})" for f in flagged[:4])
            )
        else:
            conf = "alta"
            summary = f"No se detectaron valores atípicos en {metric_name} (n={len(clean)})."

        return InsightItem(
            id=f"anom_{metric_name}",
            kind="anomaly",
            metric=metric_name,
            title=f"Detección de anomalías · {metric_name}",
            summary=summary,
            confidence_level=conf,
            evidence={
                "n": len(clean),
                "iqr_bounds": [round(lower_iqr, 2), round(upper_iqr, 2)],
                "median": round(median, 2),
                "anomalies": flagged,
            },
            method_assumptions=(
                "Regla IQR (1.5×IQR) + Z-score robusto (MAD > 3.0)"
                + (" + IsolationForest (n >= 12)." if len(arr) >= 12 else ".")
            ),
        )

    def forecast_with_baseline(
        self,
        values: list[float],
        labels: list[str],
        *,
        metric_name: str,
        horizon: int = 3,
    ) -> InsightItem:
        """Proyecta tendencia Ridge frente a línea base ingenua con intervalos 95%."""
        clean = [(lbl, float(v)) for lbl, v in zip(labels, values, strict=False) if np.isfinite(v)]
        if len(clean) < 6:
            return InsightItem(
                id=f"fc_{metric_name}",
                kind="forecast",
                metric=metric_name,
                title=f"Proyección no disponible para {metric_name}",
                summary=(
                    f"Se requieren al menos 6 períodos históricos para proyectar (n={len(clean)})."
                ),
                confidence_level="baja",
                evidence={"n": len(clean)},
                method_assumptions="Suficiencia muestral mínima n >= 6 no alcanzada.",
            )

        arr = np.asarray([v for _, v in clean], dtype=float)
        x_idx = np.arange(len(arr), dtype=float).reshape(-1, 1)

        split = max(4, len(arr) - max(2, len(arr) // 4))
        x_train, x_test = x_idx[:split], x_idx[split:]
        y_train, y_test = arr[:split], arr[split:]

        model = Ridge(alpha=1.0)
        model.fit(x_train, y_train)
        test_pred = model.predict(x_test)
        model_mae = float(np.mean(np.abs(y_test - test_pred)))

        # Línea base simple: último valor observado de entrenamiento (persistencia ingenua).
        naive_pred = np.full_like(y_test, fill_value=float(y_train[-1]))
        baseline_mae = float(np.mean(np.abs(y_test - naive_pred)))

        full_model = Ridge(alpha=1.0)
        full_model.fit(x_idx, arr)
        residuals = arr - full_model.predict(x_idx)
        resid_std = float(np.std(residuals, ddof=1)) if len(residuals) > 1 else 0.0

        future_x = np.arange(len(arr), len(arr) + horizon, dtype=float).reshape(-1, 1)
        future_y = full_model.predict(future_x)
        forecast_points = [
            {
                "step": i + 1,
                "point": round(float(y_hat), 2),
                "lower_95": round(float(y_hat - 1.96 * resid_std), 2),
                "upper_95": round(float(y_hat + 1.96 * resid_std), 2),
            }
            for i, y_hat in enumerate(future_y)
        ]
        beats_baseline = bool(model_mae <= baseline_mae)
        conf: ConfidenceLevel = "alta" if (beats_baseline and len(arr) >= 10) else (
            "media" if beats_baseline else "baja"
        )
        return InsightItem(
            id=f"fc_{metric_name}",
            kind="forecast",
            metric=metric_name,
            title=f"Proyección {horizon} períodos · {metric_name}",
            summary=(
                f"Próximo período estimado: {forecast_points[0]['point']:,.2f} "
                f"[IC95%: {forecast_points[0]['lower_95']:,.2f}"
                f" – {forecast_points[0]['upper_95']:,.2f}]. "
                f"MAE modelo={model_mae:,.2f} vs línea base={baseline_mae:,.2f}."
            ),
            confidence_level=conf,
            evidence={
                "n": len(arr),
                "model": "Ridge(alpha=1.0)",
                "baseline": "NaivePersistence(last_value)",
                "model_mae": round(model_mae, 4),
                "baseline_mae": round(baseline_mae, 4),
                "beats_baseline": beats_baseline,
                "forecast": forecast_points,
            },
            method_assumptions=(
                "Validación temporal holdout frente a persistencia ingenua; "
                "intervalo normal 95% sobre residuos."
            ),
        )

    def generate_from_kpis(self, kpis: list[KpiResult]) -> list[InsightItem]:
        """Genera insights automáticos a partir de los KPIs con serie temporal."""
        insights: list[InsightItem] = []
        for kpi in kpis:
            if kpi.status != "calculable" or len(kpi.series) < 4:
                continue
            labels = [str(pt.get("period", idx)) for idx, pt in enumerate(kpi.series)]
            vals = [float(pt["value"]) for pt in kpi.series if pt.get("value") is not None]
            if len(vals) != len(labels):
                continue
            insights.append(self.detect_anomalies(vals, labels, metric_name=kpi.kpi_id))
            if len(vals) >= 6:
                mid = len(vals) // 2
                insights.append(
                    self.analyze_variation(
                        vals[:mid],
                        vals[mid:],
                        metric_name=kpi.kpi_id,
                        prev_label="Primera mitad",
                        curr_label="Segunda mitad",
                    )
                )
                insights.append(
                    self.forecast_with_baseline(vals, labels, metric_name=kpi.kpi_id)
                )
        return insights
