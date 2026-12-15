"""Recetas de Ciencia de Datos traducidas a preguntas de negocio (cero jerga ML)."""

from __future__ import annotations

from src.bi_empresarial.domain.ports import TabularDataset
from src.bi_empresarial.insights.data_science_lab import (
    DataScienceExperimentRequest,
    DataScienceLabService,
)
from src.solutions.core.auto_schema import AutoSchemaDetector, dataset_to_clean_df
from src.solutions.core.contracts import (
    ClientWorkspaceConfig,
    RecipeExecutionInput,
    RecipeMetricCard,
    RecipeResult,
    ServiceRecipeMeta,
)


def _clean_tabular(dataset: TabularDataset) -> TabularDataset:
    """Normaliza montos con '$' o comas antes de pasar el dataset al motor SciPy/Sklearn."""
    df = dataset_to_clean_df(dataset)
    return TabularDataset(
        columns=tuple(str(c) for c in df.columns),
        rows=df.to_dict(orient="records"),
        source_name=dataset.source_name,
        source_format=dataset.source_format,
    )


class BusinessForecastRecipe:
    """Receta 5: Pronóstico de demanda / ventas sin pedir parámetros técnicos."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="business_forecast",
            service_line="data_science",
            title="Pronóstico de Demanda y Ventas",
            short_description=(
                "Proyecta automáticamente tus próximos meses con bandas de confianza "
                "a partir de tu historial, sin configurar algoritmos."
            ),
            business_question="¿Cuánto venderé o necesitaré en los próximos meses?",
            requires_file=True,
            deliverable_label="Curva de pronóstico + Tabla proyectada",
            keywords=(
                "pronostic",
                "proyect",
                "predec",
                "futur",
                "demanda",
                "ventas futuras",
                "forecast",
                "ciencia de datos",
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
                headline="Sube un archivo histórico (mínimo 8 períodos) para proyectar.",
            )

        schema = AutoSchemaDetector().detect(execution_input.dataset)
        target = str(execution_input.params.get("target_column") or schema.primary_metric or "")
        time_col = str(execution_input.params.get("time_column") or schema.primary_date or "")
        horizon = int(execution_input.params.get("horizon") or 3)

        res = DataScienceLabService().run_experiment(
            _clean_tabular(execution_input.dataset),
            DataScienceExperimentRequest(
                dataset_name=execution_input.dataset.source_name,
                task="forecast",
                target_column=target or None,
                time_column=time_col or None,
                forecast_horizon=max(1, min(12, horizon)),
            ),
        )
        if res.status != "completed":
            return RecipeResult(
                recipe_id=self.meta.recipe_id,
                service_line=self.meta.service_line,
                title=self.meta.title,
                status="insufficient_data",
                headline=res.reason or "No hay suficientes datos históricos para proyectar.",
            )

        slope = res.metrics.get("slope", 0.0)
        trend_txt = "al alza" if slope > 0 else ("a la baja" if slope < 0 else "estable")
        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=(
                f"Proyección de {res.target_column} ({horizon} períodos): tendencia {trend_txt}."
            ),
            summary_markdown=(
                f"Se analizaron **{res.sample_size}** observaciones históricas. "
                f"{res.methodology_notes}"
            ),
            metrics=[
                RecipeMetricCard(label="Tendencia", value=trend_txt.title()),
                RecipeMetricCard(label="Ajuste (R²)", value=f"{res.metrics.get('r2_fit', 0):.2f}"),
                RecipeMetricCard(
                    label="Error medio", value=f"{res.metrics.get('mae_fit', 0):,.2f}"
                ),
                RecipeMetricCard(label="Horizonte", value=f"+{horizon} períodos"),
            ],
            charts=[res.chart_spec] if res.chart_spec else [],
            tables=[
                {"id": "tbl_forecast", "title": "Valores Proyectados", "rows": res.summary_table}
            ],
        )


class SmartSegmentationRecipe:
    """Receta 6: Segmentación automática de clientes o productos."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="smart_segmentation",
            service_line="data_science",
            title="Segmentación Inteligente de Perfiles",
            short_description=(
                "Descubre grupos naturales de clientes, productos o sucursales "
                "y muestra el perfil promedio de cada segmento."
            ),
            business_question="¿Qué grupos o perfiles existen en mis clientes o productos?",
            requires_file=True,
            deliverable_label="Mapa de segmentos + Perfiles",
            keywords=("segmentar", "segmentacion", "grupos", "clientes", "perfiles", "cluster"),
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
                headline="Sube un archivo con al menos 8 registros para descubrir segmentos.",
            )

        schema = AutoSchemaDetector().detect(execution_input.dataset)
        n_groups = int(execution_input.params.get("n_groups") or 3)
        res = DataScienceLabService().run_experiment(
            _clean_tabular(execution_input.dataset),
            DataScienceExperimentRequest(
                dataset_name=execution_input.dataset.source_name,
                task="clustering",
                feature_columns=schema.numeric_columns[:8],
                n_clusters=max(2, min(8, n_groups)),
            ),
        )
        if res.status != "completed":
            return RecipeResult(
                recipe_id=self.meta.recipe_id,
                service_line=self.meta.service_line,
                title=self.meta.title,
                status="insufficient_data",
                headline=res.reason or "Datos insuficientes para segmentar.",
            )

        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=(
                f"Se identificaron {n_groups} perfiles diferenciados "
                f"en {res.sample_size:,} registros."
            ),
            summary_markdown=res.methodology_notes,
            metrics=[
                RecipeMetricCard(label="Segmentos", value=str(n_groups)),
                RecipeMetricCard(label="Registros", value=f"{res.sample_size:,}"),
                RecipeMetricCard(
                    label="Separación (Silhouette)",
                    value=f"{res.metrics.get('silhouette_score', 0):.2f}",
                ),
            ],
            charts=[res.chart_spec] if res.chart_spec else [],
            tables=[
                {
                    "id": "tbl_seg",
                    "title": "Perfil Promedio por Segmento",
                    "rows": res.summary_table,
                }
            ],
        )


class KeyDriversRecipe:
    """Receta 7: Análisis de factores que explican un resultado de negocio."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="key_drivers",
            service_line="data_science",
            title="Factores Clave de Resultados",
            short_description=(
                "Identifica qué variables explican más tus ventas, costos o fuga de clientes "
                "mediante un torneo automático de modelos."
            ),
            business_question="¿Qué factores influyen más en mis resultados?",
            requires_file=True,
            deliverable_label="Ranking de variables clave",
            keywords=("factores", "causas", "explica", "impacto", "variables", "modelo", "ml"),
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
                headline="Sube un archivo (mínimo 12 filas) para identificar factores clave.",
            )

        schema = AutoSchemaDetector().detect(execution_input.dataset)
        target = str(execution_input.params.get("target_column") or schema.primary_metric or "")
        is_numeric_target = target in schema.numeric_columns
        task = "regression" if is_numeric_target else "classification"
        features = [c for c in schema.numeric_columns if c != target]

        res = DataScienceLabService().run_experiment(
            _clean_tabular(execution_input.dataset),
            DataScienceExperimentRequest(
                dataset_name=execution_input.dataset.source_name,
                task=task,
                target_column=target or None,
                feature_columns=features,
            ),
        )
        if res.status != "completed":
            return RecipeResult(
                recipe_id=self.meta.recipe_id,
                service_line=self.meta.service_line,
                title=self.meta.title,
                status="insufficient_data",
                headline=res.reason or "Datos insuficientes para analizar factores clave.",
            )

        top_driver = res.feature_importances[0]["feature"] if res.feature_importances else "N/D"
        driver_chart = {
            "id": "chart_key_drivers",
            "title": f"Peso de cada factor sobre '{target}'",
            "chart_type": "bar",
            "x_label": "Factor",
            "y_label": "Importancia relativa",
            "data": [
                {"period": item["feature"], "value": round(float(item["importance"]) * 100.0, 1)}
                for item in res.feature_importances[:10]
            ],
            "formula": f"Torneo automático ({res.winner_model})",
            "source": execution_input.dataset.source_name,
            "period": f"n={res.sample_size}",
            "coverage_pct": 100.0,
        }
        score_label = "Capacidad explicativa (R²)" if task == "regression" else "Exactitud"
        score_val = (
            f"{res.metrics.get('r2', 0):.2f}"
            if task == "regression"
            else f"{res.metrics.get('accuracy', 0) * 100:.1f}%"
        )
        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=f"Principal factor sobre '{target}': {top_driver}",
            summary_markdown=res.methodology_notes,
            metrics=[
                RecipeMetricCard(label="Factor #1", value=str(top_driver)),
                RecipeMetricCard(label=score_label, value=score_val),
                RecipeMetricCard(label="Registros evaluados", value=f"{res.sample_size:,}"),
            ],
            charts=[driver_chart],
            tables=[
                {
                    "id": "tbl_drivers",
                    "title": "Ranking de Factores",
                    "rows": res.feature_importances,
                }
            ],
        )
