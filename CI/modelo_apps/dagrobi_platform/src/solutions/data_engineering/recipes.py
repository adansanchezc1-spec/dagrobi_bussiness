"""Recetas de Ingeniería de Datos (Chain of Responsibility + Perfilado DAMA-BOK)."""

from __future__ import annotations

import base64
import io
from typing import Any

import pandas as pd

from src.solutions.core.auto_schema import AutoSchemaDetector, dataset_to_clean_df
from src.solutions.core.contracts import (
    ClientWorkspaceConfig,
    RecipeExecutionInput,
    RecipeMetricCard,
    RecipeResult,
    ServiceRecipeMeta,
)


class DataHealthCleanerRecipe:
    """Receta 1: Diagnóstico de salud DAMA-BOK, limpieza automática y descarga limpia."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="data_health_cleaner",
            service_line="data_engineering",
            title="Salud y Limpieza de Datos",
            short_description=(
                "Detecta duplicados, vacíos y valores atípicos en cualquier Excel o CSV, "
                "calcula un puntaje de salud y entrega un archivo limpio listo para usar."
            ),
            business_question="¿Están sanos mis datos y cómo puedo limpiarlos rápido?",
            requires_file=True,
            deliverable_label="Archivo CSV limpio + Reporte de salud",
            keywords=(
                "limpiar",
                "limpieza",
                "sucio",
                "duplicado",
                "calidad",
                "datos",
                "etl",
                "ingenieria de datos",
                "excel",
            ),
        )

    def execute(
        self,
        execution_input: RecipeExecutionInput,
        workspace: ClientWorkspaceConfig,
    ) -> RecipeResult:
        del workspace
        if execution_input.dataset is None or not execution_input.dataset.rows:
            return RecipeResult(
                recipe_id=self.meta.recipe_id,
                service_line=self.meta.service_line,
                title=self.meta.title,
                status="insufficient_data",
                headline="Sube un archivo CSV o Excel para diagnosticar y limpiar tus datos.",
            )

        raw_df = dataset_to_clean_df(execution_input.dataset)
        orig_rows = int(len(raw_df))
        orig_cols = int(len(raw_df.columns))

        # Paso 1: Normalizar encabezados y espacios en texto
        clean_df = raw_df.copy()
        clean_df.columns = [str(c).strip() for c in clean_df.columns]
        for col in clean_df.columns:
            if not pd.api.types.is_numeric_dtype(clean_df[col]):
                clean_df[col] = clean_df[col].map(lambda v: v.strip() if isinstance(v, str) else v)
                clean_df[col] = clean_df[col].replace({"": None, "N/A": None, "null": None})

        # Paso 2: Eliminar duplicados exactos y filas completamente vacías
        dups_removed = int(clean_df.duplicated().sum())
        clean_df = clean_df.drop_duplicates()
        empty_rows_removed = int(clean_df.isna().all(axis=1).sum())
        clean_df = clean_df.dropna(how="all")

        # Paso 3: Calcular completitud y outliers IQR
        total_cells = max(1, int(len(clean_df)) * max(1, orig_cols))
        missing_cells = int(clean_df.isna().sum().sum())
        completeness_pct = round(100.0 * (1.0 - missing_cells / total_cells), 1)

        outlier_count = 0
        col_missing_chart: list[dict[str, Any]] = []
        col_audit_rows: list[dict[str, Any]] = []
        for col in clean_df.columns:
            miss = int(clean_df[col].isna().sum())
            miss_pct = round((miss / max(1, len(clean_df))) * 100.0, 1)
            col_missing_chart.append({"period": col, "value": miss_pct})
            col_outliers = 0
            if pd.api.types.is_numeric_dtype(clean_df[col]):
                s = clean_df[col].dropna()
                if len(s) >= 8:
                    q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
                    iqr = q3 - q1
                    if iqr > 0:
                        col_outliers = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
                        outlier_count += col_outliers
            col_audit_rows.append(
                {
                    "columna": col,
                    "tipo": "Numérica" if pd.api.types.is_numeric_dtype(clean_df[col]) else "Texto",
                    "vacios": miss,
                    "vacios_pct": f"{miss_pct}%",
                    "atipicos_iqr": col_outliers,
                }
            )

        dup_penalty = min(20.0, (dups_removed / max(1, orig_rows)) * 100.0)
        outlier_penalty = min(15.0, (outlier_count / max(1, orig_rows)) * 50.0)
        health_score = round(
            max(0.0, min(100.0, completeness_pct - dup_penalty - outlier_penalty)), 1
        )

        csv_buf = io.StringIO()
        clean_df.to_csv(csv_buf, index=False)
        csv_b64 = base64.b64encode(csv_buf.getvalue().encode("utf-8-sig")).decode("ascii")
        base_name = execution_input.dataset.source_name.rsplit(".", 1)[0]

        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=(
                f"Salud de datos: {health_score}/100 · "
                f"Se limpiaron {dups_removed + empty_rows_removed} filas problemáticas."
            ),
            summary_markdown=(
                f"Tu archivo **`{execution_input.dataset.source_name}`** pasó de "
                f"**{orig_rows}** a **{len(clean_df)}** registros limpios "
                f"(`{completeness_pct}%` de completitud y `{outlier_count}` valores atípicos "
                "detectados)."
            ),
            metrics=[
                RecipeMetricCard(label="Salud DAMA-BOK", value=f"{health_score}/100"),
                RecipeMetricCard(label="Filas limpias", value=f"{len(clean_df):,}"),
                RecipeMetricCard(label="Duplicados removidos", value=f"{dups_removed:,}"),
                RecipeMetricCard(label="Completitud", value=f"{completeness_pct}%"),
            ],
            charts=[
                {
                    "id": "chart_missing_by_col",
                    "title": "Porcentaje de datos faltantes por columna (%)",
                    "chart_type": "bar",
                    "x_label": "Columna",
                    "y_label": "% Faltante",
                    "data": col_missing_chart,
                    "formula": "Conteo de nulos / total filas * 100",
                    "source": execution_input.dataset.source_name,
                    "period": f"n={len(clean_df)}",
                    "coverage_pct": completeness_pct,
                }
            ],
            tables=[
                {
                    "id": "tbl_col_health",
                    "title": "Diagnóstico por columna",
                    "rows": col_audit_rows,
                }
            ],
            download_filename=f"{base_name}_limpio.csv",
            download_mime="text/csv",
            download_base64=csv_b64,
        )


class DataDictionaryRecipe:
    """Receta 2: Generador automático de Diccionario de Datos documentado."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="data_dictionary_builder",
            service_line="data_engineering",
            title="Diccionario de Datos Automático",
            short_description=(
                "Documenta automáticamente las columnas, roles (fecha, métrica, categoría), "
                "rangos y completitud de cualquier tabla para gobierno de datos."
            ),
            business_question="¿Qué significa cada columna y qué calidad tiene mi base?",
            requires_file=True,
            deliverable_label="Diccionario en Markdown",
            keywords=("diccionario", "esquema", "catalogo", "gobierno", "metadatos", "columnas"),
        )

    def execute(
        self,
        execution_input: RecipeExecutionInput,
        workspace: ClientWorkspaceConfig,
    ) -> RecipeResult:
        if execution_input.dataset is None or not execution_input.dataset.rows:
            return RecipeResult(
                recipe_id=self.meta.recipe_id,
                service_line=self.meta.service_line,
                title=self.meta.title,
                status="insufficient_data",
                headline="Sube un archivo CSV o Excel para construir el diccionario de datos.",
            )

        schema = AutoSchemaDetector().detect(execution_input.dataset)
        df = dataset_to_clean_df(execution_input.dataset)

        rows: list[dict[str, Any]] = []
        src_name = execution_input.dataset.source_name
        md_lines = [
            f"# Diccionario de Datos · {workspace.client_name}",
            f"**Fuente**: `{src_name}` · **Filas**: `{schema.row_count}`",
            "",
            "| Columna | Rol Detectado | Valores Únicos | Completitud |",
            "|---|---|---|---|",
        ]
        for col in df.columns:
            col_s = str(col)
            if col_s in schema.date_columns:
                role = "Fecha / Período"
            elif col_s in schema.id_columns:
                role = "Identificador"
            elif col_s in schema.numeric_columns:
                role = "Métrica Numérica"
            else:
                role = "Categoría / Dimensión"
            non_null = int(df[col_s].notna().sum())
            comp = round((non_null / max(1, len(df))) * 100.0, 1)
            uniq = int(df[col_s].nunique(dropna=True))
            rows.append(
                {
                    "columna": col_s,
                    "rol_detectado": role,
                    "valores_unicos": uniq,
                    "completitud": f"{comp}%",
                }
            )
            md_lines.append(f"| `{col_s}` | {role} | {uniq} | {comp}% |")

        md_bytes = "\n".join(md_lines).encode("utf-8")
        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=(
                f"Diccionario generado: {schema.column_count} columnas clasificadas "
                f"en {schema.row_count:,} registros."
            ),
            metrics=[
                RecipeMetricCard(label="Columnas", value=str(schema.column_count)),
                RecipeMetricCard(label="Métricas", value=str(len(schema.numeric_columns))),
                RecipeMetricCard(label="Categorías", value=str(len(schema.categorical_columns))),
                RecipeMetricCard(label="Fechas", value=str(len(schema.date_columns))),
            ],
            tables=[{"id": "tbl_dict", "title": "Estructura Detectada", "rows": rows}],
            download_filename="diccionario_datos.md",
            download_mime="text/markdown",
            download_base64=base64.b64encode(md_bytes).decode("ascii"),
        )
