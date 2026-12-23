"""Contratos Pydantic v2 y puertos hexagonales para la Fábrica de Soluciones v5.0."""

from __future__ import annotations

from typing import Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from src.bi_empresarial.domain.client_spec import BrandingConfig
from src.bi_empresarial.domain.ports import TabularDataset

ServiceLine = Literal[
    "data_engineering",
    "analytics_bi",
    "data_science",
    "software_engineering",
]
RoleCode = Literal["DIR", "DA", "PF", "DS", "DO", "CI", "BI", "HR-FIN"]

SERVICE_LINE_LABELS: dict[ServiceLine, str] = {
    "data_engineering": "Ingeniería de Datos",
    "analytics_bi": "Analítica de Datos (BI)",
    "data_science": "Ciencia de Datos",
    "software_engineering": "Ingeniería de Software",
}

DEFAULT_ACTIVE_RECIPES: list[str] = [
    "data_health_cleaner",
    "instant_executive_bi",
    "business_forecast",
    "requirements_studio",
]


class ServiceRecipeMeta(BaseModel):
    """Metadatos declarativos de una Receta de Servicio en lenguaje de negocio."""

    model_config = ConfigDict(extra="forbid")

    recipe_id: str = Field(min_length=3, max_length=64)
    service_line: ServiceLine
    title: str = Field(min_length=3, max_length=100)
    short_description: str = Field(min_length=5, max_length=240)
    business_question: str = Field(min_length=5, max_length=220)
    requires_file: bool = True
    deliverable_label: str = Field(default="Reporte y gráficos", max_length=100)
    keywords: tuple[str, ...] = Field(default_factory=tuple)


class RoleStackProfile(BaseModel):
    """Catálogo declarativo del stack y recetas recomendadas para un cargo DagroBI."""

    model_config = ConfigDict(extra="forbid")

    role_code: RoleCode
    title: str = Field(min_length=2, max_length=160)
    purpose: str = Field(min_length=5, max_length=400)
    frontend: tuple[str, ...] = Field(default_factory=tuple)
    backend: tuple[str, ...] = Field(default_factory=tuple)
    data_and_analytics: tuple[str, ...] = Field(default_factory=tuple)
    business_tools: tuple[str, ...] = Field(default_factory=tuple)
    service_lines: tuple[ServiceLine, ...] = Field(default_factory=tuple)
    recipe_ids: tuple[str, ...] = Field(default_factory=tuple)


class RecipeMetricCard(BaseModel):
    """Tarjeta ejecutiva de resultado (sin jerga técnica)."""

    model_config = ConfigDict(extra="forbid")

    label: str
    value: str
    help_text: str = ""


class RecipeResult(BaseModel):
    """Resultado estandarizado que renderiza Streamlit para cualquier receta."""

    model_config = ConfigDict(extra="forbid")

    recipe_id: str
    service_line: ServiceLine
    title: str
    status: Literal["completed", "insufficient_data", "error"] = "completed"
    headline: str
    summary_markdown: str = ""
    metrics: list[RecipeMetricCard] = Field(default_factory=list)
    charts: list[dict[str, Any]] = Field(default_factory=list)
    tables: list[dict[str, Any]] = Field(default_factory=list)
    download_filename: str | None = None
    download_mime: str | None = None
    download_base64: str | None = None
    warnings: list[str] = Field(default_factory=list)


class RecipeExecutionInput(BaseModel):
    """Entrada flexible para ejecutar una receta (archivo tabular o formulario de negocio)."""

    model_config = ConfigDict(extra="forbid", arbitrary_types_allowed=True)

    dataset: TabularDataset | None = None
    params: dict[str, Any] = Field(default_factory=dict)


class ClientWorkspaceConfig(BaseModel):
    """Configuración declarativa por cliente: marca + recetas activadas (sin código)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    tenant_id: int = Field(gt=0)
    client_name: str = Field(min_length=2, max_length=160)
    sector: str = Field(default="general", min_length=2, max_length=80)
    business_goal: str = Field(default="", max_length=400)
    branding: BrandingConfig = Field(default_factory=BrandingConfig)
    active_recipes: list[str] = Field(
        default_factory=lambda: list(DEFAULT_ACTIVE_RECIPES),
        max_length=24,
    )


class ServiceRecipe(Protocol):
    """Puerto OCP/DIP: toda receta de servicio implementa únicamente meta y execute."""

    @property
    def meta(self) -> ServiceRecipeMeta: ...

    def execute(
        self,
        execution_input: RecipeExecutionInput,
        workspace: ClientWorkspaceConfig,
    ) -> RecipeResult: ...
