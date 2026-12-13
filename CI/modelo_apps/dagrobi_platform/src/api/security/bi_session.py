"""Almacén de sesiones opacas BI para el gateway Nginx auth_request (ADR-009)."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import secrets
import threading
import time
from dataclasses import dataclass
from typing import Any

from src.api.security.rbac import Principal

logger = logging.getLogger(__name__)

BI_SESSION_COOKIE_NAME = "dagrobi_bi"
_DEFAULT_TTL_SECONDS = 900
_MEMORY_MAX_ENTRIES = 2048


@dataclass(frozen=True)
class BiSessionData:
    """Identidad verificada almacenada tras un token opaco de sesión BI."""

    tenant_id: int
    user_id: int | None
    email: str
    roles: tuple[str, ...]
    is_platform_admin: bool


def bi_session_ttl_seconds() -> int:
    """Lee y acota el TTL deslizante de la sesión BI (60s – 86400s)."""
    raw = os.getenv("BI_SESSION_TTL_SECONDS", str(_DEFAULT_TTL_SECONDS)).strip()
    try:
        ttl = int(raw)
    except ValueError:
        return _DEFAULT_TTL_SECONDS
    return max(60, min(ttl, 86400))


class BiSessionStore:
    """Almacén Redis + respaldo L1 en memoria para tokens opacos BI revocables."""

    def __init__(
        self,
        redis_url: str | None = None,
        key_prefix: str = "dagrobi:v3:bi_sess",
    ) -> None:
        self._redis_url = (
            redis_url if redis_url is not None else os.getenv("REDIS_URL", "")
        ).strip()
        self._key_prefix = key_prefix
        self._lock = threading.Lock()
        self._memory: dict[str, tuple[float, dict[str, Any]]] = {}
        self._redis_client: Any | None = None
        self._redis_retry_after: float = 0.0
        self._init_redis()

    def _init_redis(self) -> None:
        if not self._redis_url:
            return
        try:
            import redis  # type: ignore[import-not-found]

            client = redis.Redis.from_url(
                self._redis_url,
                decode_responses=True,
                socket_connect_timeout=0.35,
                socket_timeout=0.5,
                retry_on_timeout=False,
            )
            client.ping()
            self._redis_client = client
        except Exception as exc:  # pragma: no cover
            logger.warning("bi_session_redis_unavailable error=%s", exc)
            self._redis_client = None
            self._redis_retry_after = time.monotonic() + 15.0

    def _redis_available(self) -> bool:
        if self._redis_client is not None:
            return time.monotonic() >= self._redis_retry_after
        if self._redis_url and time.monotonic() >= self._redis_retry_after:
            self._init_redis()
            return self._redis_client is not None
        return False

    @staticmethod
    def _hash_token(raw_token: str) -> str:
        return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

    def _redis_key(self, token_hash: str) -> str:
        return f"{self._key_prefix}:{token_hash}"

    def create_session(self, principal: Principal) -> tuple[str, int]:
        """Crea un token opaco aleatorio vinculado al Principal autenticado."""
        ttl = bi_session_ttl_seconds()
        raw_token = secrets.token_urlsafe(32)
        token_hash = self._hash_token(raw_token)
        payload: dict[str, Any] = {
            "tenant_id": int(principal.tenant_id),
            "user_id": principal.user_id,
            "email": principal.email,
            "roles": sorted(principal.roles),
            "is_platform_admin": bool(principal.is_platform_admin),
        }

        if self._redis_available():
            try:
                assert self._redis_client is not None
                self._redis_client.set(
                    self._redis_key(token_hash),
                    json.dumps(payload, separators=(",", ":")),
                    ex=ttl,
                )
            except Exception as exc:  # pragma: no cover
                logger.warning("bi_session_redis_set_failed error=%s", exc)
                self._redis_retry_after = time.monotonic() + 15.0

        with self._lock:
            if len(self._memory) >= _MEMORY_MAX_ENTRIES:
                oldest = min(self._memory.items(), key=lambda item: item[1][0])[0]
                self._memory.pop(oldest, None)
            self._memory[token_hash] = (time.monotonic() + ttl, payload)

        return raw_token, ttl

    def introspect(self, raw_token: str) -> BiSessionData | None:
        """Valida un token opaco y renueva su TTL deslizante si sigue activo."""
        cleaned = (raw_token or "").strip()
        if len(cleaned) < 20:
            return None
        token_hash = self._hash_token(cleaned)
        ttl = bi_session_ttl_seconds()
        payload: dict[str, Any] | None = None

        now = time.monotonic()
        with self._lock:
            entry = self._memory.get(token_hash)
            if entry is not None:
                expires_at, stored = entry
                if expires_at > now:
                    payload = dict(stored)
                    self._memory[token_hash] = (now + ttl, stored)
                else:
                    self._memory.pop(token_hash, None)

        if payload is None and self._redis_available():
            try:
                assert self._redis_client is not None
                raw_json = self._redis_client.get(self._redis_key(token_hash))
                if raw_json:
                    payload = json.loads(raw_json)
                    self._redis_client.expire(self._redis_key(token_hash), ttl)
                    with self._lock:
                        self._memory[token_hash] = (now + ttl, payload)
            except Exception as exc:  # pragma: no cover
                logger.warning("bi_session_redis_get_failed error=%s", exc)
                self._redis_retry_after = time.monotonic() + 15.0

        if not payload:
            return None
        return BiSessionData(
            tenant_id=int(payload["tenant_id"]),
            user_id=payload.get("user_id"),
            email=str(payload.get("email") or ""),
            roles=tuple(str(r) for r in payload.get("roles", ())),
            is_platform_admin=bool(payload.get("is_platform_admin", False)),
        )

    def revoke(self, raw_token: str) -> None:
        """Revoca inmediatamente una sesión BI en memoria y en Redis."""
        cleaned = (raw_token or "").strip()
        if not cleaned:
            return
        token_hash = self._hash_token(cleaned)
        with self._lock:
            self._memory.pop(token_hash, None)
        if self._redis_available():
            try:
                assert self._redis_client is not None
                self._redis_client.delete(self._redis_key(token_hash))
            except Exception as exc:  # pragma: no cover
                logger.warning("bi_session_redis_del_failed error=%s", exc)
                self._redis_retry_after = time.monotonic() + 15.0

    def clear_memory(self) -> None:
        """Limpia el estado en memoria (uso exclusivo en pruebas)."""
        with self._lock:
            self._memory.clear()


bi_session_store = BiSessionStore()
