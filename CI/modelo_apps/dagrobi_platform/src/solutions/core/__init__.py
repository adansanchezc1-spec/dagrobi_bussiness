"""Núcleo abstracto de la Fábrica de Soluciones: contratos, auto-esquema y registro."""

from src.solutions.core.auto_schema import AutoSchemaDetector, DetectedSchema
from src.solutions.core.contracts import (
    ClientWorkspaceConfig,
    RecipeExecutionInput,
    RecipeMetricCard,
    RecipeResult,
    ServiceLine,
    ServiceRecipe,
    ServiceRecipeMeta,
)
from src.solutions.core.registry import SolutionRegistry, get_default_registry

__all__ = [
    "AutoSchemaDetector",
    "ClientWorkspaceConfig",
    "DetectedSchema",
    "RecipeExecutionInput",
    "RecipeMetricCard",
    "RecipeResult",
    "ServiceLine",
    "ServiceRecipe",
    "ServiceRecipeMeta",
    "SolutionRegistry",
    "get_default_registry",
]
