"""Detección automática de esquema tabular para cualquier CSV/Excel sin plantillas rígidas."""

from __future__ import annotations

import re

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

from src.bi_empresarial.domain.ports import TabularDataset

_DATE_NAME_HINTS = (
    "fecha",
    "date",
    "periodo",
    "period",
    "mes",
    "month",
    "ano",
    "anio",
    "year",
    "dia",
    "semana",
)
_METRIC_NAME_HINTS = (
    "venta",
    "ingreso",
    "monto",
    "valor",
    "total",
    "precio",
    "costo",
    "gasto",
    "utilidad",
    "margen",
    "cantidad",
    "unidades",
    "saldo",
    "revenue",
    "sales",
    "amount",
    "profit",
)
_ID_NAME_HINTS = ("id", "codigo", "code", "nit", "cedula", "documento", "sku", "folio")
_YYYY_MM_RE = re.compile(r"^\d{4}[-/]\d{2}([-/]\d{2})?$")


class DetectedSchema(BaseModel):
    """Clasificación semántica automática de columnas de un dataset arbitrario."""

    model_config = ConfigDict(extra="forbid")

    row_count: int
    column_count: int
    date_columns: list[str] = Field(default_factory=list)
    numeric_columns: list[str] = Field(default_factory=list)
    categorical_columns: list[str] = Field(default_factory=list)
    id_columns: list[str] = Field(default_factory=list)
    primary_date: str | None = None
    primary_metric: str | None = None
    primary_category: str | None = None


def dataset_to_clean_df(dataset: TabularDataset) -> pd.DataFrame:
    """Convierte TabularDataset a DataFrame normalizando tipos numéricos sin mutar origen."""
    if not dataset.rows:
        return pd.DataFrame(columns=list(dataset.columns))
    df = pd.DataFrame(dataset.rows)
    for col in df.columns:
        raw_series = df[col]
        cleaned_str = (
            raw_series.astype(str)
            .str.strip()
            .str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False)
        )
        as_num = pd.to_numeric(cleaned_str, errors="coerce")
        non_empty = int(raw_series.notna().sum())
        if non_empty > 0 and int(as_num.notna().sum()) >= max(1, int(0.8 * non_empty)):
            df[col] = as_num
    return df


class AutoSchemaDetector:
    """Adapter puro que infiere fecha, métricas y categorías para cero fricción del cliente."""

    def detect(self, dataset: TabularDataset) -> DetectedSchema:
        df = dataset_to_clean_df(dataset)
        row_count = int(len(df))
        col_count = int(len(df.columns))

        date_cols: list[str] = []
        numeric_cols: list[str] = []
        categorical_cols: list[str] = []
        id_cols: list[str] = []

        for raw_col in df.columns:
            col = str(raw_col)
            low = col.lower()
            series = df[col]

            if self._looks_like_date(low, series):
                date_cols.append(col)
                continue
            if self._looks_like_id(low, series, row_count):
                id_cols.append(col)
                continue
            if pd.api.types.is_numeric_dtype(series):
                numeric_cols.append(col)
            else:
                categorical_cols.append(col)

        primary_date = date_cols[0] if date_cols else None
        primary_metric = self._pick_primary_metric(numeric_cols)
        primary_category = self._pick_primary_category(df, categorical_cols)

        return DetectedSchema(
            row_count=row_count,
            column_count=col_count,
            date_columns=date_cols,
            numeric_columns=numeric_cols,
            categorical_columns=categorical_cols,
            id_columns=id_cols,
            primary_date=primary_date,
            primary_metric=primary_metric,
            primary_category=primary_category,
        )

    @staticmethod
    def _looks_like_date(col_lower: str, series: pd.Series) -> bool:
        if any(hint in col_lower for hint in _DATE_NAME_HINTS):
            sample = series.dropna().astype(str).head(10).tolist()
            if not sample:
                return True
            matches = sum(1 for v in sample if _YYYY_MM_RE.match(v.strip()))
            if matches >= max(1, len(sample) // 2):
                return True
            parsed = pd.to_datetime(series, errors="coerce", format="mixed")
            if int(parsed.notna().sum()) >= max(1, int(0.6 * max(1, len(series.dropna())))):
                return True
        if not pd.api.types.is_numeric_dtype(series):
            sample = series.dropna().astype(str).head(10).tolist()
            if sample and all(_YYYY_MM_RE.match(v.strip()) for v in sample):
                return True
        return False

    @staticmethod
    def _looks_like_id(col_lower: str, series: pd.Series, row_count: int) -> bool:
        if any(
            col_lower == h
            or col_lower.endswith(f"_{h}")
            or col_lower.startswith(f"{h}_")
            for h in _ID_NAME_HINTS
        ):
            return True
        if row_count >= 10 and not pd.api.types.is_numeric_dtype(series):
            unique_ratio = series.nunique(dropna=True) / max(1, row_count)
            if unique_ratio >= 0.98 and any(h in col_lower for h in _ID_NAME_HINTS):
                return True
        return False

    @staticmethod
    def _pick_primary_metric(numeric_cols: list[str]) -> str | None:
        if not numeric_cols:
            return None
        for hint in _METRIC_NAME_HINTS:
            for col in numeric_cols:
                if hint in col.lower():
                    return col
        return numeric_cols[0]

    @staticmethod
    def _pick_primary_category(df: pd.DataFrame, cat_cols: list[str]) -> str | None:
        if not cat_cols:
            return None
        best_col = cat_cols[0]
        best_score = -1
        for col in cat_cols:
            nunique = int(df[col].nunique(dropna=True))
            if 2 <= nunique <= 25:
                score = 100 - abs(8 - nunique)
                if score > best_score:
                    best_score = score
                    best_col = col
        return best_col
