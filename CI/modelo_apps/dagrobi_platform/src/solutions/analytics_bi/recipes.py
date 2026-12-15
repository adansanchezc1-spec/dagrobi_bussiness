"""Recetas de Analítica de Datos y BI (Auto-Discovery + Pareto 80/20 + Reporte HTML)."""

from __future__ import annotations

import base64
import html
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


class InstantExecutiveBiRecipe:
    """Receta 3: Tablero Ejecutivo Instantáneo sobre cualquier CSV/Excel sin plantillas."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="instant_executive_bi",
            service_line="analytics_bi",
            title="Tablero Ejecutivo Instantáneo",
            short_description=(
                "Sube cualquier tabla de ventas, gastos o producción y obtén KPIs clave, "
                "evolución temporal, análisis Pareto 80/20 y reporte ejecutivo descargable."
            ),
            business_question="¿Cómo va mi negocio hoy y qué genera el 80% de mis resultados?",
            requires_file=True,
            deliverable_label="Tablero interactivo + Reporte HTML",
            keywords=(
                "tablero",
                "dashboard",
                "bi",
                "analitica",
                "ventas",
                "kpi",
                "indicador",
                "pareto",
                "reporte",
            ),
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
                headline="Sube un archivo CSV o Excel para generar tu tablero ejecutivo.",
            )

        schema = AutoSchemaDetector().detect(execution_input.dataset)
        df = dataset_to_clean_df(execution_input.dataset)

        metric_col = str(execution_input.params.get("metric_column") or schema.primary_metric or "")
        if not metric_col or metric_col not in df.columns:
            return RecipeResult(
                recipe_id=self.meta.recipe_id,
                service_line=self.meta.service_line,
                title=self.meta.title,
                status="insufficient_data",
                headline="No se encontró una columna numérica para calcular indicadores.",
            )

        date_col = str(execution_input.params.get("date_column") or schema.primary_date or "")
        cat_col = str(
            execution_input.params.get("category_column") or schema.primary_category or ""
        )

        series = pd.to_numeric(df[metric_col], errors="coerce").dropna()
        total_val = float(series.sum())
        avg_val = float(series.mean()) if len(series) else 0.0
        max_val = float(series.max()) if len(series) else 0.0
        growth_str = "N/D"

        charts: list[dict[str, Any]] = []
        tables: list[dict[str, Any]] = []

        # 1. Evolución temporal si existe columna de fecha/período
        if date_col and date_col in df.columns:
            ts = (
                df[[date_col, metric_col]]
                .dropna()
                .groupby(date_col, as_index=False)[metric_col]
                .sum()
                .sort_values(by=date_col)
            )
            if len(ts) >= 2:
                first_v = float(ts[metric_col].iloc[0])
                last_v = float(ts[metric_col].iloc[-1])
                if first_v != 0:
                    growth = ((last_v - first_v) / abs(first_v)) * 100.0
                    growth_str = f"{growth:+.1f}%"
            charts.append(
                {
                    "id": "chart_bi_trend",
                    "title": f"Evolución de {metric_col} por {date_col}",
                    "chart_type": "line",
                    "x_label": date_col,
                    "y_label": metric_col,
                    "data": [
                        {"period": str(r[date_col]), "value": round(float(r[metric_col]), 2)}
                        for _, r in ts.iterrows()
                    ],
                    "formula": f"Suma de {metric_col} agrupada por {date_col}",
                    "source": execution_input.dataset.source_name,
                    "period": f"{len(ts)} períodos",
                    "coverage_pct": 100.0,
                }
            )

        # 2. Análisis Pareto 80/20 si existe categoría
        pareto_insight = ""
        if cat_col and cat_col in df.columns:
            grp = (
                df[[cat_col, metric_col]]
                .dropna()
                .groupby(cat_col, as_index=False)[metric_col]
                .sum()
                .sort_values(by=metric_col, ascending=False)
            )
            grand_total = float(grp[metric_col].sum()) or 1.0
            grp["participacion_pct"] = (grp[metric_col] / grand_total) * 100.0
            grp["acumulado_pct"] = grp["participacion_pct"].cumsum()
            top_80 = int((grp["acumulado_pct"] <= 80.0).sum()) + 1
            pareto_insight = (
                f"Las primeras **{min(top_80, len(grp))}** categorías de `{cat_col}` "
                f"concentran alrededor del **80%** de `{metric_col}`."
            )
            top_grp = grp.head(12)
            charts.append(
                {
                    "id": "chart_bi_pareto",
                    "title": f"Ranking por {cat_col} (Pareto 80/20)",
                    "chart_type": "bar",
                    "x_label": cat_col,
                    "y_label": metric_col,
                    "data": [
                        {"period": str(r[cat_col]), "value": round(float(r[metric_col]), 2)}
                        for _, r in top_grp.iterrows()
                    ],
                    "formula": f"Suma y participación acumulada de {metric_col}",
                    "source": execution_input.dataset.source_name,
                    "period": f"Top {len(top_grp)}",
                    "coverage_pct": 100.0,
                }
            )
            tables.append(
                {
                    "id": "tbl_bi_pareto",
                    "title": f"Detalle por {cat_col}",
                    "rows": [
                        {
                            cat_col: str(r[cat_col]),
                            metric_col: round(float(r[metric_col]), 2),
                            "participacion": f"{round(float(r['participacion_pct']), 1)}%",
                            "acumulado": f"{round(float(r['acumulado_pct']), 1)}%",
                        }
                        for _, r in grp.head(20).iterrows()
                    ],
                }
            )

        accent = workspace.branding.color_principal
        app_hdr = html.escape(workspace.branding.app_title or workspace.client_name)
        src_hdr = html.escape(execution_input.dataset.source_name)
        report_html = (
            "<!doctype html><html lang='es'><head><meta charset='utf-8'/>"
            f"<title>Reporte Ejecutivo · {html.escape(workspace.client_name)}</title>"
            "<style>body{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;"
            "color:#0F172A;background:#F8FAFC;padding:1.5rem;}"
            f".hdr{{background:#fff;border-left:6px solid {html.escape(accent)};"
            "padding:1.25rem;border-radius:10px;border:1px solid #E2E8F0;}}</style></head><body>"
            f"<div class='hdr'><h1>{app_hdr}</h1>"
            f"<p>Reporte Ejecutivo Automático · Fuente: {src_hdr}</p>"
            f"</div><h2>Resumen de {html.escape(metric_col)}</h2>"
            f"<ul><li>Total: <strong>{total_val:,.2f}</strong></li>"
            f"<li>Promedio: <strong>{avg_val:,.2f}</strong></li>"
            f"<li>Máximo: <strong>{max_val:,.2f}</strong></li>"
            f"<li>Variación: <strong>{html.escape(growth_str)}</strong></li></ul>"
            f"<p>{html.escape(pareto_insight)}</p></body></html>"
        ).encode()

        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=f"Resumen de {metric_col}: Total {total_val:,.2f} (Variación: {growth_str})",
            summary_markdown=pareto_insight
            or f"Indicadores calculados sobre **{len(series):,}** registros válidos.",
            metrics=[
                RecipeMetricCard(label=f"Total {metric_col}", value=f"{total_val:,.2f}"),
                RecipeMetricCard(label="Promedio", value=f"{avg_val:,.2f}"),
                RecipeMetricCard(label="Variación", value=growth_str),
                RecipeMetricCard(label="Registros", value=f"{len(series):,}"),
            ],
            charts=charts,
            tables=tables,
            download_filename="reporte_ejecutivo_bi.html",
            download_mime="text/html",
            download_base64=base64.b64encode(report_html).decode("ascii"),
        )


class CorporateBiSuiteRecipe:
    """Receta 4: Acceso al motor BI Corporativo (Finanzas, Contabilidad PUC y Talento Humano)."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="corporate_bi_suite",
            service_line="analytics_bi",
            title="BI Financiero, Contable y RRHH",
            short_description=(
                "Suite especializada con 31 KPIs determinísticos (EBITDA, liquidez, "
                "partida doble PUC y rotación de personal con privacidad n >= 5)."
            ),
            business_question="¿Cómo están mis estados financieros, contabilidad y nómina?",
            requires_file=False,
            deliverable_label="Suite 31 KPIs Corporativos",
            keywords=("finanzas", "contabilidad", "puc", "rrhh", "nomina", "ebitda", "cartera"),
        )

    def execute(
        self,
        execution_input: RecipeExecutionInput,
        workspace: ClientWorkspaceConfig,
    ) -> RecipeResult:
        del execution_input
        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=f"Suite BI Corporativa activa para {workspace.client_name}.",
            summary_markdown=(
                "Esta receta conecta directamente con el motor determinístico de 31 KPIs "
                "(Finanzas, Contabilidad PUC y Talento Humano con k-anonimato `n >= 5`)."
            ),
            metrics=[
                RecipeMetricCard(label="KPIs Financieros", value="17"),
                RecipeMetricCard(label="KPIs Contables", value="6"),
                RecipeMetricCard(label="KPIs Talento Humano", value="8"),
            ],
        )
