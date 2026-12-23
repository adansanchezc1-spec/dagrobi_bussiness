"""Excepciones de dominio independientes de códigos HTTP."""

from __future__ import annotations


class DomainError(Exception):
    """Error base de reglas de negocio."""


class ItemNotFoundError(DomainError):
    """El recurso solicitado no existe."""


class DuplicateSkuError(DomainError):
    """Ya existe un registro con el mismo SKU."""
