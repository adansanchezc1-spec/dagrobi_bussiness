"""Recetas de Ingeniería de Software (IEEE 830 / PDCO / ISO 25010)."""

from __future__ import annotations

import base64
from typing import Any

from src.solutions.core.contracts import (
    ClientWorkspaceConfig,
    RecipeExecutionInput,
    RecipeMetricCard,
    RecipeResult,
    ServiceRecipeMeta,
)


class RequirementsStudioRecipe:
    """Receta 8: Levantamiento guiado de requerimientos IEEE 830 desde preguntas de negocio."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="requirements_studio",
            service_line="software_engineering",
            title="Levantamiento de Requerimientos (IEEE 830)",
            short_description=(
                "Convierte 5 respuestas claras de negocio en una especificación formal "
                "IEEE 830 con requerimientos funcionales, no funcionales y diagrama de flujo."
            ),
            business_question="¿Qué necesita exactamente mi nueva aplicación o sistema?",
            requires_file=False,
            deliverable_label="Especificación IEEE 830 (.md)",
            keywords=(
                "software",
                "requerimientos",
                "aplicacion",
                "sistema",
                "arquitectura",
                "desarrollo",
                "ieee",
            ),
        )

    def execute(
        self,
        execution_input: RecipeExecutionInput,
        workspace: ClientWorkspaceConfig,
    ) -> RecipeResult:
        p = execution_input.params
        project = str(p.get("project_name") or f"Sistema {workspace.client_name}").strip()
        problem = str(
            p.get("business_problem")
            or workspace.business_goal
            or "Digitalizar y estandarizar procesos críticos del negocio."
        ).strip()
        users = str(p.get("target_users") or "Gerencia, Operaciones y Analistas").strip()
        processes_raw = str(
            p.get("key_processes") or "Registro de información\nValidación\nReportes ejecutivos"
        )
        processes = [line.strip() for line in processes_raw.splitlines() if line.strip()]
        constraints = str(
            p.get("constraints") or "Seguridad por roles, respaldo diario y facilidad de uso."
        ).strip()

        rf_rows: list[dict[str, Any]] = []
        rf_md: list[str] = []
        for idx, proc in enumerate(processes[:10], start=1):
            rf_id = f"RF-{idx:03d}"
            rf_rows.append(
                {
                    "id": rf_id,
                    "descripcion": f"El sistema debe soportar el proceso: {proc}.",
                    "prioridad": "Alta" if idx <= 3 else "Media",
                }
            )
            prio = "Alta" if idx <= 3 else "Media"
            rf_md.append(f"| {rf_id} | El sistema debe soportar: {proc} | {prio} |")

        doc_md = "\n".join(
            [
                f"# Especificación de Requerimientos (IEEE 830) · {project}",
                f"**Cliente**: {workspace.client_name} · **Sector**: {workspace.sector}",
                "",
                "## 1. Problema de Negocio",
                problem,
                "",
                "## 2. Usuarios y Actores",
                users,
                "",
                "## 3. Requerimientos Funcionales",
                "| ID | Descripción | Prioridad |",
                "|---|---|---|",
                *rf_md,
                "",
                "## 4. Requerimientos No Funcionales (ISO/IEC 25010)",
                "- **RNF-001 (Seguridad)**: Autenticación y aislamiento multi-tenant por roles.",
                "- **RNF-002 (Usabilidad IHC)**: Interfaz guiada sin jerga técnica (WCAG 2.1 AA).",
                "- **RNF-003 (Mantenibilidad)**: Arquitectura hexagonal con cobertura >= 85%.",
                "",
                "## 5. Restricciones",
                constraints,
            ]
        )

        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=f"Especificación IEEE 830 generada para '{project}' ({len(rf_rows)} RF).",
            summary_markdown=doc_md,
            metrics=[
                RecipeMetricCard(label="Requerimientos (RF)", value=str(len(rf_rows))),
                RecipeMetricCard(label="Estándar", value="IEEE 830"),
                RecipeMetricCard(label="Calidad", value="ISO 25010"),
            ],
            tables=[{"id": "tbl_rf", "title": "Matriz de Requerimientos", "rows": rf_rows}],
            download_filename="especificacion_requerimientos_ieee830.md",
            download_mime="text/markdown",
            download_base64=base64.b64encode(doc_md.encode("utf-8")).decode("ascii"),
        )


class ProjectDeliveryHubRecipe:
    """Receta 9: Seguimiento PDCO y Checklist de Calidad de Ingeniería de Software."""

    @property
    def meta(self) -> ServiceRecipeMeta:
        return ServiceRecipeMeta(
            recipe_id="project_delivery_hub",
            service_line="software_engineering",
            title="Seguimiento de Proyecto (PDCO / Calidad)",
            short_description=(
                "Tablero transparente para tu cliente con el avance por fase PDCO "
                "(Plan, Desarrollo, Control, Operación) y checklist de calidad ISO 25010."
            ),
            business_question="¿En qué fase va mi proyecto de software y qué está listo?",
            requires_file=False,
            deliverable_label="Reporte de estado PDCO (.md)",
            keywords=("proyecto", "entregas", "pdco", "seguimiento", "calidad", "solid", "avance"),
        )

    def execute(
        self,
        execution_input: RecipeExecutionInput,
        workspace: ClientWorkspaceConfig,
    ) -> RecipeResult:
        p = execution_input.params
        plan_pct = int(p.get("plan_pct", 100))
        dev_pct = int(p.get("dev_pct", 70))
        ctrl_pct = int(p.get("ctrl_pct", 50))
        ops_pct = int(p.get("ops_pct", 20))
        avg_pct = round((plan_pct + dev_pct + ctrl_pct + ops_pct) / 4.0, 1)

        rows = [
            {
                "fase": "1. PLAN (Requerimientos & Diseño)",
                "avance": f"{plan_pct}%",
                "estado": "Completado" if plan_pct >= 100 else "En curso",
            },
            {
                "fase": "2. DEVELOPMENT (Construcción)",
                "avance": f"{dev_pct}%",
                "estado": "Completado" if dev_pct >= 100 else "En curso",
            },
            {
                "fase": "3. CONTROL (Pruebas & QA)",
                "avance": f"{ctrl_pct}%",
                "estado": "Completado" if ctrl_pct >= 100 else "En curso",
            },
            {
                "fase": "4. OPERATIONS (Despliegue & Soporte)",
                "avance": f"{ops_pct}%",
                "estado": "Completado" if ops_pct >= 100 else "Pendiente",
            },
        ]
        md_report = (
            f"# Reporte de Avance PDCO · {workspace.client_name}\n\n"
            f"- **Avance global**: `{avg_pct}%`\n"
            f"- **PLAN**: `{plan_pct}%` · **DEVELOPMENT**: `{dev_pct}%` · "
            f"**CONTROL**: `{ctrl_pct}%` · **OPERATIONS**: `{ops_pct}%`\n"
        )
        return RecipeResult(
            recipe_id=self.meta.recipe_id,
            service_line=self.meta.service_line,
            title=self.meta.title,
            status="completed",
            headline=f"Avance global del proyecto de {workspace.client_name}: {avg_pct}%",
            metrics=[
                RecipeMetricCard(label="Avance Global", value=f"{avg_pct}%"),
                RecipeMetricCard(label="PLAN", value=f"{plan_pct}%"),
                RecipeMetricCard(label="DEVELOPMENT", value=f"{dev_pct}%"),
                RecipeMetricCard(label="CONTROL", value=f"{ctrl_pct}%"),
            ],
            charts=[
                {
                    "id": "chart_pdco_progress",
                    "title": "Avance por Fase PDCO (%)",
                    "chart_type": "bar",
                    "x_label": "Fase",
                    "y_label": "% Avance",
                    "data": [
                        {"period": "PLAN", "value": plan_pct},
                        {"period": "DEVELOPMENT", "value": dev_pct},
                        {"period": "CONTROL", "value": ctrl_pct},
                        {"period": "OPERATIONS", "value": ops_pct},
                    ],
                    "formula": "Porcentaje de completitud por fase PDCO",
                    "source": "Registro de proyecto",
                    "period": "Actual",
                    "coverage_pct": 100.0,
                }
            ],
            tables=[{"id": "tbl_pdco", "title": "Estado de Fases", "rows": rows}],
            download_filename="reporte_avance_pdco.md",
            download_mime="text/markdown",
            download_base64=base64.b64encode(md_report.encode("utf-8")).decode("ascii"),
        )
