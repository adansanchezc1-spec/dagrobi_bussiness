"""Contratos e invariantes de aislamiento multi-tenant para BI Empresarial."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TenantIsolationError(PermissionError):
    """Error lanzado cuando falta contexto válido de tenant o se viola el aislamiento."""


class TenantContext(BaseModel):
    """Contexto inmutable de ejecución aislado estrictamente a un único tenant."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tenant_id: int = Field(gt=0)
    user_id: int | None = Field(default=None, gt=0)
    roles: tuple[str, ...] = ("owner",)
    is_platform_admin: bool = False

    @classmethod
    def from_principal(cls, principal: Any) -> TenantContext:
        """Construye un TenantContext validado a partir de un Principal autenticado."""
        tenant_id = getattr(principal, "tenant_id", 0)
        if not isinstance(tenant_id, int) or tenant_id <= 0:
            raise TenantIsolationError("Se requiere un tenant_id válido para acceder a BI.")
        raw_roles = getattr(principal, "roles", ("owner",))
        return cls(
            tenant_id=tenant_id,
            user_id=getattr(principal, "user_id", None),
            roles=tuple(sorted(str(role) for role in raw_roles)),
            is_platform_admin=bool(getattr(principal, "is_platform_admin", False)),
        )
