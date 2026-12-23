"""Transformaciones determinísticas y preprocesador scikit-learn anti-leakage."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def add_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega features derivadas fila a fila (seguro frente a fuga de datos)."""
    enriched = df.copy()
    num_cols = list(enriched.select_dtypes(include=[np.number]).columns)
    if len(num_cols) >= 2:
        c1, c2 = num_cols[0], num_cols[1]
        denom = enriched[c2].replace(0, np.nan)
        enriched[f"ratio_{c1}_{c2}"] = (enriched[c1] / denom).fillna(0.0)
    return enriched


def build_preprocessor(
    numeric_features: list[str],
    categorical_features: list[str],
) -> ColumnTransformer:
    """Construye ColumnTransformer para incrustar dentro de un Pipeline scikit-learn."""
    transformers: list[tuple[str, Pipeline, list[str]]] = []

    if numeric_features:
        num_pipe = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]
        )
        transformers.append(("num", num_pipe, list(numeric_features)))

    if categorical_features:
        cat_pipe = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore")),
            ]
        )
        transformers.append(("cat", cat_pipe, list(categorical_features)))

    return ColumnTransformer(transformers=transformers, remainder="drop")
