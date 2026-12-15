"""Laboratorio abstracto de Ciencia de Datos (EDA + ML declarativo sin código IA).

Opera sobre cualquier TabularDataset arbitrario (CSV/XLSX) independientemente del dominio:
1. Análisis exploratorio automático (EDA): tipos, nulos, estadísticas, correlaciones Pearson.
2. Experimentos deterministas con scikit-learn / scipy:
   - regression (LinearRegression vs RandomForestRegressor)
   - classification (LogisticRegression vs RandomForestClassifier)
   - clustering (StandardScaler + KMeans + Silhouette)
   - forecast (tendencia OLS con bandas de confianza)
3. Cero datos ficticios: si la muestra es insuficiente retorna status='insufficient_data'.
"""

from __future__ import annotations

import hashlib
from typing import Any, Literal

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    r2_score,
    root_mean_squared_error,
    silhouette_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.bi_empresarial.domain.ports import TabularDataset

DsTaskKind = Literal["regression", "classification", "clustering", "forecast"]
MIN_SUPERVISED_ROWS = 12
MIN_UNSUPERVISED_ROWS = 8


class NumericColumnProfile(BaseModel):
    """Perfil estadístico de una columna numérica."""

    model_config = ConfigDict(extra="forbid")

    column: str
    non_null: int
    missing: int
    mean: float
    std: float
    min: float
    p25: float
    median: float
    p75: float
    max: float


class CategoricalColumnProfile(BaseModel):
    """Perfil de cardinalidad y categorías dominantes."""

    model_config = ConfigDict(extra="forbid")

    column: str
    non_null: int
    missing: int
    unique_values: int
    top_values: list[dict[str, Any]] = Field(default_factory=list)


class CorrelationPair(BaseModel):
    """Par de variables numéricas con correlación lineal significativa."""

    model_config = ConfigDict(extra="forbid")

    column_a: str
    column_b: str
    pearson_r: float
    p_value: float
    n: int


class DataScienceEdaReport(BaseModel):
    """Resultado completo del análisis exploratorio automático (EDA)."""

    model_config = ConfigDict(extra="forbid")

    dataset_name: str
    row_count: int
    column_count: int
    duplicate_rows: int
    missing_pct: float
    numeric_columns: list[str] = Field(default_factory=list)
    categorical_columns: list[str] = Field(default_factory=list)
    numeric_summary: list[NumericColumnProfile] = Field(default_factory=list)
    categorical_summary: list[CategoricalColumnProfile] = Field(default_factory=list)
    top_correlations: list[CorrelationPair] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class DataScienceExperimentRequest(BaseModel):
    """Configuración declarativa de un experimento de Ciencia de Datos."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    dataset_name: str = Field(min_length=1, max_length=160)
    task: DsTaskKind
    target_column: str | None = Field(default=None, max_length=120)
    feature_columns: list[str] = Field(default_factory=list, max_length=40)
    time_column: str | None = Field(default=None, max_length=120)
    n_clusters: int = Field(default=3, ge=2, le=10)
    forecast_horizon: int = Field(default=3, ge=1, le=24)
    test_size: float = Field(default=0.25, ge=0.1, le=0.4)


class DataScienceExperimentResult(BaseModel):
    """Salida trazable y promocionable a tablero Streamlit de un experimento DS."""

    model_config = ConfigDict(extra="forbid")

    experiment_id: str
    dataset_name: str
    task: DsTaskKind
    status: Literal["completed", "insufficient_data"]
    reason: str | None = None
    target_column: str | None = None
    feature_columns: list[str] = Field(default_factory=list)
    sample_size: int = 0
    winner_model: str | None = None
    metrics: dict[str, float] = Field(default_factory=dict)
    feature_importances: list[dict[str, Any]] = Field(default_factory=list)
    chart_spec: dict[str, Any] | None = None
    summary_table: list[dict[str, Any]] = Field(default_factory=list)
    methodology_notes: str = ""


def _dataset_to_dataframe(dataset: TabularDataset) -> pd.DataFrame:
    if not dataset.rows:
        return pd.DataFrame(columns=list(dataset.columns))
    df = pd.DataFrame(dataset.rows)
    for col in df.columns:
        converted = pd.to_numeric(df[col], errors="coerce")
        non_empty = int(df[col].notna().sum())
        if non_empty > 0 and int(converted.notna().sum()) >= max(1, int(0.8 * non_empty)):
            df[col] = converted
    return df


def _make_experiment_id(req: DataScienceExperimentRequest, n_rows: int) -> str:
    raw = f"{req.dataset_name}|{req.task}|{req.target_column}|{req.feature_columns}|{n_rows}"
    return f"ds_{hashlib.sha256(raw.encode('utf-8')).hexdigest()[:10]}"


class DataScienceLabService:
    """Motor puro de EDA y modelado ML determinista para datasets arbitrarios."""

    def analyze_dataset(self, dataset: TabularDataset) -> DataScienceEdaReport:
        df = _dataset_to_dataframe(dataset)
        row_count = int(len(df))
        col_count = int(len(df.columns))
        duplicate_rows = int(df.duplicated().sum()) if row_count > 0 else 0
        total_cells = row_count * col_count
        missing_cells = int(df.isna().sum().sum()) if total_cells > 0 else 0
        missing_pct = round((missing_cells / total_cells) * 100.0, 2) if total_cells > 0 else 0.0

        numeric_cols = [
            str(c) for c in df.columns if pd.api.types.is_numeric_dtype(df[c])
        ]
        categorical_cols = [str(c) for c in df.columns if str(c) not in numeric_cols]

        warnings: list[str] = []
        if row_count == 0:
            warnings.append("El dataset no contiene registros; no se generan métricas.")
        elif row_count < MIN_SUPERVISED_ROWS:
            warnings.append(
                f"Muestra pequeña (n={row_count}): los modelos supervisados requieren "
                f"al menos {MIN_SUPERVISED_ROWS} filas."
            )
        if missing_pct > 20.0:
            warnings.append(f"Alta proporción de valores faltantes ({missing_pct}%).")

        num_profiles: list[NumericColumnProfile] = []
        for col in numeric_cols:
            series = pd.to_numeric(df[col], errors="coerce").dropna()
            if series.empty:
                continue
            num_profiles.append(
                NumericColumnProfile(
                    column=col,
                    non_null=int(len(series)),
                    missing=int(row_count - len(series)),
                    mean=round(float(series.mean()), 4),
                    std=round(float(series.std(ddof=1)) if len(series) > 1 else 0.0, 4),
                    min=round(float(series.min()), 4),
                    p25=round(float(series.quantile(0.25)), 4),
                    median=round(float(series.median()), 4),
                    p75=round(float(series.quantile(0.75)), 4),
                    max=round(float(series.max()), 4),
                )
            )

        cat_profiles: list[CategoricalColumnProfile] = []
        for col in categorical_cols:
            series = df[col].dropna().astype(str)
            counts = series.value_counts().head(5)
            cat_profiles.append(
                CategoricalColumnProfile(
                    column=col,
                    non_null=int(len(series)),
                    missing=int(row_count - len(series)),
                    unique_values=int(series.nunique()),
                    top_values=[
                        {"value": str(k), "count": int(v)} for k, v in counts.items()
                    ],
                )
            )

        correlations: list[CorrelationPair] = []
        if row_count >= 5 and len(numeric_cols) >= 2:
            for idx, col_a in enumerate(numeric_cols):
                for col_b in numeric_cols[idx + 1 :]:
                    pair = df[[col_a, col_b]].dropna()
                    if len(pair) < 5:
                        continue
                    if pair[col_a].nunique() < 2 or pair[col_b].nunique() < 2:
                        continue
                    r_val, p_val = stats.pearsonr(pair[col_a], pair[col_b])
                    if np.isfinite(r_val) and abs(float(r_val)) >= 0.3:
                        correlations.append(
                            CorrelationPair(
                                column_a=col_a,
                                column_b=col_b,
                                pearson_r=round(float(r_val), 4),
                                p_value=round(float(p_val), 6),
                                n=int(len(pair)),
                            )
                        )
            correlations.sort(key=lambda c: abs(c.pearson_r), reverse=True)

        return DataScienceEdaReport(
            dataset_name=dataset.source_name,
            row_count=row_count,
            column_count=col_count,
            duplicate_rows=duplicate_rows,
            missing_pct=missing_pct,
            numeric_columns=numeric_cols,
            categorical_columns=categorical_cols,
            numeric_summary=num_profiles,
            categorical_summary=cat_profiles,
            top_correlations=correlations[:10],
            warnings=warnings,
        )

    def run_experiment(
        self,
        dataset: TabularDataset,
        request: DataScienceExperimentRequest,
    ) -> DataScienceExperimentResult:
        df = _dataset_to_dataframe(dataset)
        exp_id = _make_experiment_id(request, len(df))

        if request.task == "regression":
            return self._run_regression(df, request, exp_id)
        if request.task == "classification":
            return self._run_classification(df, request, exp_id)
        if request.task == "clustering":
            return self._run_clustering(df, request, exp_id)
        return self._run_forecast(df, request, exp_id)

    def _resolve_numeric_features(
        self, df: pd.DataFrame, requested: list[str], exclude: set[str]
    ) -> list[str]:
        candidates = [c for c in requested if c in df.columns and c not in exclude]
        if not candidates:
            candidates = [
                str(c)
                for c in df.columns
                if str(c) not in exclude and pd.api.types.is_numeric_dtype(df[c])
            ]
        return [c for c in candidates if pd.api.types.is_numeric_dtype(df[c])]

    def _run_regression(
        self, df: pd.DataFrame, req: DataScienceExperimentRequest, exp_id: str
    ) -> DataScienceExperimentResult:
        target = req.target_column
        if not target or target not in df.columns:
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="regression",
                status="insufficient_data",
                reason="Debes especificar una columna objetivo numérica válida.",
            )
        features = self._resolve_numeric_features(df, req.feature_columns, {target})
        if not features:
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="regression",
                status="insufficient_data",
                reason="No hay variables predictoras numéricas disponibles.",
                target_column=target,
            )

        sub = df[[*features, target]].copy()
        sub[target] = pd.to_numeric(sub[target], errors="coerce")
        sub = sub.dropna(subset=[target])
        if len(sub) < MIN_SUPERVISED_ROWS:
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="regression",
                status="insufficient_data",
                reason=(
                    f"Se requieren al menos {MIN_SUPERVISED_ROWS} registros válidos "
                    f"(disponibles: {len(sub)})."
                ),
                target_column=target,
                feature_columns=features,
                sample_size=int(len(sub)),
            )

        x_mat = sub[features]
        y_vec = sub[target].to_numpy(dtype=float)
        x_tr, x_te, y_tr, y_te = train_test_split(
            x_mat, y_vec, test_size=req.test_size, random_state=42
        )

        lin_pipe = Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("model", LinearRegression()),
            ]
        )
        rf_pipe = Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("model", RandomForestRegressor(n_estimators=60, random_state=42, max_depth=6)),
            ]
        )

        lin_pipe.fit(x_tr, y_tr)
        rf_pipe.fit(x_tr, y_tr)
        lin_pred = lin_pipe.predict(x_te)
        rf_pred = rf_pipe.predict(x_te)

        lin_r2 = float(r2_score(y_te, lin_pred))
        rf_r2 = float(r2_score(y_te, rf_pred))
        if rf_r2 >= lin_r2:
            winner = "RandomForestRegressor"
            preds = rf_pred
            r2_val = rf_r2
            importances_raw = rf_pipe.named_steps["model"].feature_importances_
        else:
            winner = "LinearRegression"
            preds = lin_pred
            r2_val = lin_r2
            coefs = np.abs(lin_pipe.named_steps["model"].coef_)
            total_c = float(np.sum(coefs)) or 1.0
            importances_raw = coefs / total_c

        mae_val = float(mean_absolute_error(y_te, preds))
        rmse_val = float(root_mean_squared_error(y_te, preds))

        importances = sorted(
            [
                {"feature": f, "importance": round(float(imp), 4)}
                for f, imp in zip(features, importances_raw, strict=True)
            ],
            key=lambda item: item["importance"],
            reverse=True,
        )
        chart_data = [
            {"period": f"Obs {idx + 1}", "value": round(float(p), 4)}
            for idx, p in enumerate(preds[:20])
        ]
        summary_rows = [
            {
                "observacion": idx + 1,
                "real": round(float(real), 4),
                "predicho": round(float(pred), 4),
                "error_abs": round(abs(float(real) - float(pred)), 4),
            }
            for idx, (real, pred) in enumerate(zip(y_te[:15], preds[:15], strict=True))
        ]
        return DataScienceExperimentResult(
            experiment_id=exp_id,
            dataset_name=req.dataset_name,
            task="regression",
            status="completed",
            target_column=target,
            feature_columns=features,
            sample_size=int(len(sub)),
            winner_model=winner,
            metrics={
                "r2": round(r2_val, 4),
                "mae": round(mae_val, 4),
                "rmse": round(rmse_val, 4),
            },
            feature_importances=importances,
            chart_spec={
                "id": f"chart_{exp_id}",
                "title": f"Predicción ({winner}) · {target}",
                "chart_type": "line",
                "x_label": "Muestra de evaluación",
                "y_label": target,
                "data": chart_data,
                "formula": f"Torneo Regresión (R2={round(r2_val, 3)}, MAE={round(mae_val, 3)})",
                "source": req.dataset_name,
                "period": f"n={len(sub)}",
                "coverage_pct": 100.0,
            },
            summary_table=summary_rows,
            methodology_notes=(
                f"Torneo determinista LinearRegression vs RandomForestRegressor "
                f"(split test={int(req.test_size * 100)}%, semilla=42, imputación mediana)."
            ),
        )

    def _run_classification(
        self, df: pd.DataFrame, req: DataScienceExperimentRequest, exp_id: str
    ) -> DataScienceExperimentResult:
        target = req.target_column
        if not target or target not in df.columns:
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="classification",
                status="insufficient_data",
                reason="Debes especificar una columna objetivo categórica o binaria válida.",
            )
        features = self._resolve_numeric_features(df, req.feature_columns, {target})
        if not features:
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="classification",
                status="insufficient_data",
                reason="No hay variables predictoras numéricas disponibles.",
                target_column=target,
            )

        sub = df[[*features, target]].dropna(subset=[target]).copy()
        y_series = sub[target].astype(str)
        class_counts = y_series.value_counts()
        if len(sub) < MIN_SUPERVISED_ROWS or len(class_counts) < 2 or int(class_counts.min()) < 2:
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="classification",
                status="insufficient_data",
                reason=(
                    f"Se requieren al menos {MIN_SUPERVISED_ROWS} filas y >=2 clases con "
                    f">=2 ejemplos cada una (n={len(sub)}, clases={len(class_counts)})."
                ),
                target_column=target,
                feature_columns=features,
                sample_size=int(len(sub)),
            )

        x_mat = sub[features]
        stratify_y = y_series if int(class_counts.min()) >= 2 else None
        x_tr, x_te, y_tr, y_te = train_test_split(
            x_mat, y_series, test_size=req.test_size, random_state=42, stratify=stratify_y
        )

        log_pipe = Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("model", LogisticRegression(max_iter=500, random_state=42)),
            ]
        )
        rf_pipe = Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("model", RandomForestClassifier(n_estimators=60, random_state=42, max_depth=6)),
            ]
        )
        log_pipe.fit(x_tr, y_tr)
        rf_pipe.fit(x_tr, y_tr)
        log_pred = log_pipe.predict(x_te)
        rf_pred = rf_pipe.predict(x_te)

        log_f1 = float(f1_score(y_te, log_pred, average="weighted", zero_division=0))
        rf_f1 = float(f1_score(y_te, rf_pred, average="weighted", zero_division=0))
        if rf_f1 >= log_f1:
            winner = "RandomForestClassifier"
            preds = rf_pred
            f1_val = rf_f1
            importances_raw = rf_pipe.named_steps["model"].feature_importances_
        else:
            winner = "LogisticRegression"
            preds = log_pred
            f1_val = log_f1
            coefs = np.mean(np.abs(log_pipe.named_steps["model"].coef_), axis=0)
            total_c = float(np.sum(coefs)) or 1.0
            importances_raw = coefs / total_c

        acc_val = float(accuracy_score(y_te, preds))
        importances = sorted(
            [
                {"feature": f, "importance": round(float(imp), 4)}
                for f, imp in zip(features, importances_raw, strict=True)
            ],
            key=lambda item: item["importance"],
            reverse=True,
        )
        chart_data = [
            {"period": str(cls_name), "value": int(cnt)}
            for cls_name, cnt in class_counts.items()
        ]
        summary_rows = [
            {"clase": str(cls_name), "registros": int(cnt)}
            for cls_name, cnt in class_counts.items()
        ]
        return DataScienceExperimentResult(
            experiment_id=exp_id,
            dataset_name=req.dataset_name,
            task="classification",
            status="completed",
            target_column=target,
            feature_columns=features,
            sample_size=int(len(sub)),
            winner_model=winner,
            metrics={"accuracy": round(acc_val, 4), "f1_weighted": round(f1_val, 4)},
            feature_importances=importances,
            chart_spec={
                "id": f"chart_{exp_id}",
                "title": f"Distribución de Clases ({winner}) · {target}",
                "chart_type": "bar",
                "x_label": target,
                "y_label": "Registros",
                "data": chart_data,
                "formula": f"Torneo Clasificación (Acc={round(acc_val, 3)}, F1={round(f1_val, 3)})",
                "source": req.dataset_name,
                "period": f"n={len(sub)}",
                "coverage_pct": 100.0,
            },
            summary_table=summary_rows,
            methodology_notes=(
                f"Torneo determinista LogisticRegression vs RandomForestClassifier "
                f"(split estratificado={int(req.test_size * 100)}%, semilla=42)."
            ),
        )

    def _run_clustering(
        self, df: pd.DataFrame, req: DataScienceExperimentRequest, exp_id: str
    ) -> DataScienceExperimentResult:
        features = self._resolve_numeric_features(df, req.feature_columns, set())
        if len(df) < MIN_UNSUPERVISED_ROWS or not features:
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="clustering",
                status="insufficient_data",
                reason=(
                    f"Se requieren al menos {MIN_UNSUPERVISED_ROWS} filas y >=1 columna numérica "
                    f"(n={len(df)}, features={len(features)})."
                ),
                feature_columns=features,
                sample_size=int(len(df)),
            )

        k_eff = min(req.n_clusters, max(2, len(df) - 1))
        pipe = Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]
        )
        x_scaled = pipe.fit_transform(df[features])
        km = KMeans(n_clusters=k_eff, random_state=42, n_init="auto")
        labels = km.fit_predict(x_scaled)

        sil = float(silhouette_score(x_scaled, labels)) if len(set(labels)) > 1 else 0.0
        counts = pd.Series(labels).value_counts().sort_index()
        chart_data = [
            {"period": f"Cluster {int(cid) + 1}", "value": int(cnt)}
            for cid, cnt in counts.items()
        ]
        summary_rows: list[dict[str, Any]] = []
        imputed_df = pd.DataFrame(
            pipe.named_steps["imputer"].transform(df[features]), columns=features
        )
        imputed_df["_cluster"] = labels
        for cid in sorted(counts.index):
            grp = imputed_df[imputed_df["_cluster"] == cid]
            row: dict[str, Any] = {"cluster": f"Cluster {int(cid) + 1}", "registros": int(len(grp))}
            for col in features[:5]:
                row[f"media_{col}"] = round(float(grp[col].mean()), 3)
            summary_rows.append(row)

        return DataScienceExperimentResult(
            experiment_id=exp_id,
            dataset_name=req.dataset_name,
            task="clustering",
            status="completed",
            feature_columns=features,
            sample_size=int(len(df)),
            winner_model=f"KMeans(k={k_eff})",
            metrics={"silhouette_score": round(sil, 4), "clusters": float(k_eff)},
            chart_spec={
                "id": f"chart_{exp_id}",
                "title": f"Segmentación K-Means (k={k_eff})",
                "chart_type": "bar",
                "x_label": "Segmento",
                "y_label": "Registros",
                "data": chart_data,
                "formula": f"KMeans + StandardScaler (Silhouette={round(sil, 3)})",
                "source": req.dataset_name,
                "period": f"n={len(df)}",
                "coverage_pct": 100.0,
            },
            summary_table=summary_rows,
            methodology_notes=(
                "Imputación mediana + estandarización Z-score + KMeans determinista (semilla=42)."
            ),
        )

    def _run_forecast(
        self, df: pd.DataFrame, req: DataScienceExperimentRequest, exp_id: str
    ) -> DataScienceExperimentResult:
        target = req.target_column
        if not target or target not in df.columns:
            num_cols = [str(c) for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
            target = num_cols[0] if num_cols else None
        if not target or not pd.api.types.is_numeric_dtype(df[target]):
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="forecast",
                status="insufficient_data",
                reason="Debes especificar una serie numérica válida para pronóstico.",
            )

        work = df.copy()
        time_col = req.time_column if req.time_column and req.time_column in df.columns else None
        if time_col:
            work = work.sort_values(by=time_col)
        work[target] = pd.to_numeric(work[target], errors="coerce")
        work = work.dropna(subset=[target])
        if len(work) < MIN_UNSUPERVISED_ROWS:
            return DataScienceExperimentResult(
                experiment_id=exp_id,
                dataset_name=req.dataset_name,
                task="forecast",
                status="insufficient_data",
                reason=(
                    f"Se requieren al menos {MIN_UNSUPERVISED_ROWS} observaciones "
                    f"(disponibles: {len(work)})."
                ),
                target_column=target,
                sample_size=int(len(work)),
            )

        y_vals = work[target].to_numpy(dtype=float)
        x_idx = np.arange(len(y_vals), dtype=float).reshape(-1, 1)
        model = LinearRegression()
        model.fit(x_idx, y_vals)
        fitted = model.predict(x_idx)
        r2_val = float(r2_score(y_vals, fitted))
        mae_val = float(mean_absolute_error(y_vals, fitted))
        resid_std = float(np.std(y_vals - fitted, ddof=1)) if len(y_vals) > 2 else 0.0

        future_idx = np.arange(len(y_vals), len(y_vals) + req.forecast_horizon, dtype=float)
        future_preds = model.predict(future_idx.reshape(-1, 1))

        labels = (
            [str(v) for v in work[time_col].tolist()]
            if time_col
            else [f"T{i + 1}" for i in range(len(y_vals))]
        )
        chart_data = [
            {"period": lbl, "value": round(float(val), 4)}
            for lbl, val in zip(labels[-24:], y_vals[-24:], strict=True)
        ]
        summary_rows: list[dict[str, Any]] = []
        for step, pred in enumerate(future_preds, start=1):
            label = f"Pronóstico +{step}"
            chart_data.append({"period": label, "value": round(float(pred), 4)})
            summary_rows.append(
                {
                    "horizonte": label,
                    "valor_proyectado": round(float(pred), 4),
                    "ic_inferior_95": round(float(pred - 1.96 * resid_std), 4),
                    "ic_superior_95": round(float(pred + 1.96 * resid_std), 4),
                }
            )

        return DataScienceExperimentResult(
            experiment_id=exp_id,
            dataset_name=req.dataset_name,
            task="forecast",
            status="completed",
            target_column=target,
            feature_columns=[time_col] if time_col else ["indice_temporal"],
            sample_size=int(len(y_vals)),
            winner_model="OLS_Trend_Forecast",
            metrics={
                "r2_fit": round(r2_val, 4),
                "mae_fit": round(mae_val, 4),
                "slope": round(float(model.coef_[0]), 4),
            },
            chart_spec={
                "id": f"chart_{exp_id}",
                "title": f"Serie Histórica y Pronóstico (+{req.forecast_horizon}) · {target}",
                "chart_type": "line",
                "x_label": time_col or "Período",
                "y_label": target,
                "data": chart_data,
                "formula": (
                    f"Tendencia OLS (R2={round(r2_val, 3)}, "
                    f"pendiente={round(float(model.coef_[0]), 3)})"
                ),
                "source": req.dataset_name,
                "period": f"n={len(y_vals)}+{req.forecast_horizon}",
                "coverage_pct": 100.0,
            },
            summary_table=summary_rows,
            methodology_notes=(
                "Proyección lineal OLS con banda de incertidumbre empírica ±1.96·σ residual "
                "sobre serie ordenada. Estimación estadística con fines de planeación."
            ),
        )
