"""Caché L1+Redis aislado obligatoriamente por tenant_id."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol, TypeVar

from src.api.cache import shared_cache
from src.bi_empresarial.domain.tenancy import TenantIsolationError

T = TypeVar("T")


class CacheBackendProtocol(Protocol):
    """Contrato mínimo compatible con SharedCache."""

    def get_or_compute(
        self,
        namespace: str,
        key: str,
        ttl_seconds: float,
        compute_fn: Callable[[], T],
        should_cache: Callable[[T], bool] | None = None,
    ) -> T: ...

    def clear(self, namespace: str | None = None) -> None: ...


class TenantScopedCache:
    """Envoltorio que garantiza partición estricta de claves por tenant_id."""

    def __init__(self, backend: CacheBackendProtocol | None = None) -> None:
        self._backend: CacheBackendProtocol = backend or shared_cache

    @staticmethod
    def _validate_tenant_id(tenant_id: int) -> int:
        if isinstance(tenant_id, bool) or not isinstance(tenant_id, int) or tenant_id <= 0:
            raise TenantIsolationError("TenantScopedCache requiere tenant_id entero positivo.")
        return tenant_id

    @classmethod
    def scoped_namespace(cls, tenant_id: int, sub_namespace: str) -> str:
        """Genera un namespace particionado por tenant sin posibilidad de colisión cruzada."""
        valid_tid = cls._validate_tenant_id(tenant_id)
        cleaned = (sub_namespace or "").strip().strip(":")
        if not cleaned:
            raise ValueError("sub_namespace no puede estar vacío.")
        return f"bi:t{valid_tid}:{cleaned}"

    def get_or_compute(
        self,
        *,
        tenant_id: int,
        sub_namespace: str,
        key: str,
        ttl_seconds: float,
        compute_fn: Callable[[], T],
        should_cache: Callable[[T], bool] | None = None,
    ) -> T:
        """Obtiene o calcula un valor bajo el namespace exclusivo del tenant."""
        namespace = self.scoped_namespace(tenant_id, sub_namespace)
        return self._backend.get_or_compute(
            namespace=namespace,
            key=key,
            ttl_seconds=ttl_seconds,
            compute_fn=compute_fn,
            should_cache=should_cache,
        )

    def invalidate_namespace(self, *, tenant_id: int, sub_namespace: str) -> None:
        """Invalida un sub-namespace específico de un tenant."""
        namespace = self.scoped_namespace(tenant_id, sub_namespace)
        self._backend.clear(namespace)

    def invalidate_tenant(self, tenant_id: int) -> None:
        """Invalida todas las entradas de caché del tenant indicado."""
        valid_tid = self._validate_tenant_id(tenant_id)
        self._backend.clear(f"bi:t{valid_tid}")
