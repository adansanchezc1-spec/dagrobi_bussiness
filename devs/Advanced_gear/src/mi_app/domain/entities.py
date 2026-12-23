"""Entidades e invariantes de negocio puras en Python estándar."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import uuid4


@dataclass
class Item:
    """Entidad de dominio Item con validación de reglas de negocio."""

    sku: str
    name: str
    price_cents: int
    active: bool = True
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.sku = self.sku.strip().upper()
        self.name = self.name.strip()
        if len(self.sku) < 2:
            raise ValueError("El SKU debe tener al menos 2 caracteres.")
        if len(self.name) < 2:
            raise ValueError("El nombre debe tener al menos 2 caracteres.")
        if self.price_cents < 0:
            raise ValueError("El precio en centavos no puede ser negativo.")

    def update_details(
        self,
        *,
        name: str | None = None,
        price_cents: int | None = None,
        active: bool | None = None,
    ) -> None:
        """Aplica cambios validando invariantes del dominio."""
        if name is not None:
            cleaned = name.strip()
            if len(cleaned) < 2:
                raise ValueError("El nombre debe tener al menos 2 caracteres.")
            self.name = cleaned
        if price_cents is not None:
            if price_cents < 0:
                raise ValueError("El precio en centavos no puede ser negativo.")
            self.price_cents = price_cents
        if active is not None:
            self.active = active
