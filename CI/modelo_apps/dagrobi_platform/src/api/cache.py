"""Caché compartido L1 (en memoria) + L2 (Redis comprimido) con coalescencia single-flight.

Fase PDCO: DEVELOPMENT -> OPERATIONS | Active Skill: 05-maintenance
Principios SOLID: SRP, OCP, DIP (fallback transparente cuando Redis no está disponible).
"""

from __future__ import annotations

import copy
import hashlib
import json
import logging
import os
import threading
import time
import zlib
from collections.abc import Callable
from typing import Any, TypeVar

try:
    import redis  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover
    redis = None  # type: ignore[assignment]

logger = logging.getLogger(__name__)

T = TypeVar("T")

_ZLIB_MAGIC = b"ZL1:"
_JSON_MAGIC = b"JS1:"
_COMPRESS_THRESHOLD_BYTES = 2048


class SharedCache:
    """Caché multinivel seguro para concurrencia entre múltiples workers Uvicorn.

    - L1: diccionario acotado en memoria por proceso (evita sobrecarga de red en micro-ráfagas).
    - L2: Redis compartido con compresión `zlib` para payloads grandes (ej. D6 ~715 KB -> ~65 KB).
    - Single-Flight: locks por clave con conteo de referencias para evitar estampidas de consultas.
    - Circuit Breaker: si Redis falla, degrada automáticamente a L1 por 15s sin bloquear peticiones.
    """

    def __init__(
        self,
        redis_url: str | None = None,
        l1_max_entries: int = 256,
        l1_cap_seconds: float = 30.0,
        key_prefix: str = "dagrobi:v3",
    ) -> None:
        self._redis_url = (redis_url if redis_url is not None else os.getenv("REDIS_URL", "")).strip()
        self._l1_max_entries = max(16, int(l1_max_entries))
        self._l1_cap_seconds = max(1.0, float(l1_cap_seconds))
        self._key_prefix = key_prefix
        self._lock = threading.Lock()
        self._l1: dict[str, tuple[float, Any]] = {}
        self._inflight: dict[str, tuple[threading.Lock, int]] = {}
        self._redis_client: Any | None = None
        self._redis_retry_after: float = 0.0
        self._l1_hits: int = 0
        self._l2_hits: int = 0
        self._misses: int = 0
        self._init_redis()

    def _init_redis(self) -> None:
        if not self._redis_url or redis is None:
            self._redis_client = None
            return
        try:
            self._redis_client = redis.Redis.from_url(
                self._redis_url,
                decode_responses=False,
                socket_connect_timeout=0.5,
                socket_timeout=0.75,
                max_connections=64,
                retry_on_timeout=False,
            )
        except Exception as exc:  # pragma: no cover
            logger.warning("No se pudo inicializar cliente Redis (%s); usando caché L1 local.", exc)
            self._redis_client = None

    def _full_key(self, namespace: str, key: str) -> str:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return f"{self._key_prefix}:{namespace}:{digest}"

    def _redis_available(self) -> bool:
        return self._redis_client is not None and time.monotonic() >= self._redis_retry_after

    def _trip_circuit_breaker(self, exc: Exception) -> None:
        self._redis_retry_after = time.monotonic() + 15.0
        logger.warning("Redis temporalmente inaccesible (%s); fallback a L1 por 15s.", exc)

    @staticmethod
    def _encode(value: Any) -> bytes:
        raw = json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str).encode("utf-8")
        if len(raw) >= _COMPRESS_THRESHOLD_BYTES:
            return _ZLIB_MAGIC + zlib.compress(raw, level=1)
        return _JSON_MAGIC + raw

    @staticmethod
    def _decode(blob: bytes) -> Any:
        if blob.startswith(_ZLIB_MAGIC):
            raw = zlib.decompress(blob[len(_ZLIB_MAGIC) :])
            return json.loads(raw.decode("utf-8"))
        if blob.startswith(_JSON_MAGIC):
            return json.loads(blob[len(_JSON_MAGIC) :].decode("utf-8"))
        return json.loads(blob.decode("utf-8"))

    def _l1_get(self, full_key: str) -> tuple[bool, Any]:
        now = time.monotonic()
        with self._lock:
            entry = self._l1.get(full_key)
            if entry is not None and entry[0] > now:
                return True, copy.deepcopy(entry[1])
            if entry is not None:
                self._l1.pop(full_key, None)
        return False, None

    def _l1_set(self, full_key: str, value: Any, ttl_seconds: float) -> None:
        effective_ttl = min(ttl_seconds, self._l1_cap_seconds) if self._redis_available() else ttl_seconds
        expires_at = time.monotonic() + max(1.0, effective_ttl)
        with self._lock:
            if len(self._l1) >= self._l1_max_entries:
                now = time.monotonic()
                expired = [k for k, (exp, _) in self._l1.items() if exp <= now]
                for k in expired:
                    self._l1.pop(k, None)
                if len(self._l1) >= self._l1_max_entries:
                    oldest_key = min(self._l1.items(), key=lambda kv: kv[1][0])[0]
                    self._l1.pop(oldest_key, None)
            self._l1[full_key] = (expires_at, copy.deepcopy(value))

    def _l2_get(self, full_key: str) -> tuple[bool, Any]:
        if not self._redis_available():
            return False, None
        try:
            blob = self._redis_client.get(full_key)
            if blob is None:
                return False, None
            return True, self._decode(blob)
        except Exception as exc:
            self._trip_circuit_breaker(exc)
            return False, None

    def _l2_set(self, full_key: str, value: Any, ttl_seconds: float) -> None:
        if not self._redis_available():
            return
        try:
            blob = self._encode(value)
            self._redis_client.set(full_key, blob, ex=max(1, int(ttl_seconds)))
        except Exception as exc:
            self._trip_circuit_breaker(exc)

    def _acquire_inflight(self, full_key: str) -> threading.Lock:
        with self._lock:
            entry = self._inflight.get(full_key)
            if entry is None:
                lock = threading.Lock()
                self._inflight[full_key] = (lock, 1)
            else:
                lock, count = entry
                self._inflight[full_key] = (lock, count + 1)
            return lock

    def _release_inflight(self, full_key: str) -> None:
        with self._lock:
            entry = self._inflight.get(full_key)
            if entry is None:
                return
            lock, count = entry
            if count <= 1:
                self._inflight.pop(full_key, None)
            else:
                self._inflight[full_key] = (lock, count - 1)

    def get_or_compute(
        self,
        namespace: str,
        key: str,
        ttl_seconds: float,
        compute_fn: Callable[[], T],
        should_cache: Callable[[T], bool] | None = None,
    ) -> T:
        """Retorna el valor desde L1/L2 o lo calcula una sola vez (single-flight).

        Si `should_cache` está definido y retorna False para el resultado calculado,
        se devuelve sin escribir en L1/L2 para prevenir envenenamiento de caché.
        """
        if ttl_seconds <= 0:
            return compute_fn()

        full_key = self._full_key(namespace, key)
        hit, val = self._l1_get(full_key)
        if hit:
            with self._lock:
                self._l1_hits += 1
            return val

        hit, val = self._l2_get(full_key)
        if hit:
            with self._lock:
                self._l2_hits += 1
            self._l1_set(full_key, val, ttl_seconds)
            return val

        inflight_lock = self._acquire_inflight(full_key)
        try:
            with inflight_lock:
                hit, val = self._l1_get(full_key)
                if hit:
                    with self._lock:
                        self._l1_hits += 1
                    return val
                hit, val = self._l2_get(full_key)
                if hit:
                    with self._lock:
                        self._l2_hits += 1
                    self._l1_set(full_key, val, ttl_seconds)
                    return val

                with self._lock:
                    self._misses += 1
                computed = compute_fn()
                if should_cache is None or should_cache(computed):
                    self._l2_set(full_key, computed, ttl_seconds)
                    self._l1_set(full_key, computed, ttl_seconds)
                return computed
        finally:
            self._release_inflight(full_key)

    def clear(self, namespace: str | None = None) -> None:
        """Limpia las entradas locales L1 (y el namespace en Redis si está activo)."""
        prefix = f"{self._key_prefix}:{namespace}:" if namespace else f"{self._key_prefix}:"
        with self._lock:
            if namespace is None:
                self._l1.clear()
            else:
                for k in [k for k in self._l1 if k.startswith(prefix)]:
                    self._l1.pop(k, None)
        if self._redis_available():
            try:
                keys = list(self._redis_client.scan_iter(match=f"{prefix}*", count=200))
                if keys:
                    self._redis_client.delete(*keys)
            except Exception as exc:
                self._trip_circuit_breaker(exc)

    def status(self) -> dict[str, Any]:
        """Retorna telemetría ligera del subsistema de caché."""
        backend = "memory-l1"
        redis_ok = False
        if self._redis_available():
            try:
                redis_ok = bool(self._redis_client.ping())
                if redis_ok:
                    backend = "redis-l2+memory-l1"
            except Exception as exc:
                self._trip_circuit_breaker(exc)
        with self._lock:
            l1_entries = len(self._l1)
            l1_hits = self._l1_hits
            l2_hits = self._l2_hits
            misses = self._misses
        total = l1_hits + l2_hits + misses
        hit_rate_pct = round(((l1_hits + l2_hits) / total) * 100.0, 2) if total > 0 else 0.0
        return {
            "backend": backend,
            "redis_connected": redis_ok,
            "l1_entries": l1_entries,
            "l1_hits": l1_hits,
            "l2_hits": l2_hits,
            "misses": misses,
            "hit_rate_pct": hit_rate_pct,
        }


shared_cache = SharedCache(
    l1_max_entries=int(os.getenv("CACHE_L1_MAX_ENTRIES", "256")),
    l1_cap_seconds=float(os.getenv("CACHE_L1_CAP_SECONDS", "300")),
)
