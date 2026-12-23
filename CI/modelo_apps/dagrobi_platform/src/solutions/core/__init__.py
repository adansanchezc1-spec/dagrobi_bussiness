"""Núcleo abstracto de la Fábrica de Soluciones: contratos, auto-esquema y registro."""

from src.solutions.core.auto_schema import AutoSchemaDetector, DetectedSchema
from src.solutions.core.contracts import (
    ClientWorkspaceConfig,
    RecipeExecutionInput,
    RecipeMetricCard,
    RecipeResult,
    RoleCode,
    RoleStackProfile,
    ServiceLine,
    ServiceRecipe,
    ServiceRecipeMeta,
)
from src.solutions.core.registry import SolutionRegistry, get_default_registry
from src.solutions.core.role_stacks import (
    FRONTEND_DESIGN_TOOLS,
    get_role_stack,
    list_role_stacks,
    recipes_for_role,
)

__all__ = [
    "AutoSchemaDetector",
    "ClientWorkspaceConfig",
    "DetectedSchema",
    "RecipeExecutionInput",
    "RecipeMetricCard",
    "RecipeResult",
    "RoleCode",
    "RoleStackProfile",
    "ServiceLine",
    "ServiceRecipe",
    "ServiceRecipeMeta",
    "SolutionRegistry",
    "FRONTEND_DESIGN_TOOLS",
    "get_role_stack",
    "get_default_registry",
    "list_role_stacks",
    "recipes_for_role",
]
