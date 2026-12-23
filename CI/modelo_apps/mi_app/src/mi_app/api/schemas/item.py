"""Esquemas Pydantic v2 para recursos Item."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ItemCreate(BaseModel):
    """Payload validado para crear un Item."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    sku: str = Field(min_length=2, max_length=64)
    name: str = Field(min_length=2, max_length=160)
    price_cents: int = Field(ge=0)
    active: bool = True


class ItemUpdate(BaseModel):
    """Payload validado para actualización parcial."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=2, max_length=160)
    price_cents: int | None = Field(default=None, ge=0)
    active: bool | None = None


class ItemOut(BaseModel):
    """Representación HTTP pública de un Item."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    sku: str
    name: str
    price_cents: int
    active: bool
    created_at: datetime
