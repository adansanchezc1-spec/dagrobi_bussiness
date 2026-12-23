"""Registro central de Recetas de Servicio (Patrón Registry + Factory + Recomendador)."""

from __future__ import annotations

import unicodedata

from src.solutions.core.contracts import (
    RoleCode,
    ServiceLine,
    ServiceRecipe,
    ServiceRecipeMeta,
)
from src.solutions.core.role_stacks import recipes_for_role


def _fold_accents(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in norm if not unicodedata.combining(ch))


class SolutionRegistry:
    """Administra el catálogo plug-and-play de soluciones sin acoplar UI ni API."""

    def __init__(self) -> None:
        self._recipes: dict[str, ServiceRecipe] = {}

    def register(self, recipe: ServiceRecipe) -> None:
        self._recipes[recipe.meta.recipe_id] = recipe

    def get(self, recipe_id: str) -> ServiceRecipe | None:
        return self._recipes.get(recipe_id)

    def list_meta(
        self,
        service_line: ServiceLine | None = None,
        role_code: RoleCode | None = None,
    ) -> list[ServiceRecipeMeta]:
        metas = [r.meta for r in self._recipes.values()]
        if service_line is not None:
            metas = [m for m in metas if m.service_line == service_line]
        if role_code is not None:
            compatible_ids = set(recipes_for_role(role_code))
            metas = [m for m in metas if m.recipe_id in compatible_ids]
        return metas

    def list_ids(self) -> list[str]:
        return list(self._recipes.keys())

    def recommend_for_need(
        self,
        need_text: str,
        role_code: RoleCode | None = None,
    ) -> list[ServiceRecipeMeta]:
        """Recomienda recetas concretas a partir de una necesidad expresada en lenguaje humano."""
        available = self.list_meta(role_code=role_code)
        cleaned = _fold_accents((need_text or "").strip())
        if not cleaned:
            return available

        scored: list[tuple[int, ServiceRecipeMeta]] = []
        for meta in available:
            hits = sum(1 for kw in meta.keywords if kw in cleaned)
            if hits > 0:
                scored.append((hits, meta))

        if not scored:
            # Si la necesidad es amplia, recomendar el paquete inicial transversal (1 por vertical).
            starter = recipes_for_role(role_code) if role_code is not None else (
                "data_health_cleaner",
                "instant_executive_bi",
                "business_forecast",
                "requirements_studio",
            )
            return [self._recipes[rid].meta for rid in starter if rid in self._recipes]

        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [meta for _hits, meta in scored]


_DEFAULT_REGISTRY: SolutionRegistry | None = None


def get_default_registry() -> SolutionRegistry:
    """Construye y cachea el registro estándar con las 8 recetas de los 4 servicios."""
    global _DEFAULT_REGISTRY
    if _DEFAULT_REGISTRY is not None:
        return _DEFAULT_REGISTRY

    from src.solutions.analytics_bi.recipes import (
        CorporateBiSuiteRecipe,
        InstantExecutiveBiRecipe,
    )
    from src.solutions.data_engineering.recipes import (
        DataDictionaryRecipe,
        DataHealthCleanerRecipe,
    )
    from src.solutions.data_science.recipes import (
        BusinessForecastRecipe,
        KeyDriversRecipe,
        SmartSegmentationRecipe,
    )
    from src.solutions.software_engineering.recipes import (
        ProjectDeliveryHubRecipe,
        RequirementsStudioRecipe,
    )

    reg = SolutionRegistry()
    for recipe in (
        DataHealthCleanerRecipe(),
        DataDictionaryRecipe(),
        InstantExecutiveBiRecipe(),
        CorporateBiSuiteRecipe(),
        BusinessForecastRecipe(),
        SmartSegmentationRecipe(),
        KeyDriversRecipe(),
        RequirementsStudioRecipe(),
        ProjectDeliveryHubRecipe(),
    ):
        reg.register(recipe)
    _DEFAULT_REGISTRY = reg
    return reg
