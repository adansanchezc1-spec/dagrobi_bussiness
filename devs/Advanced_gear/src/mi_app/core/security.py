"""Verificación de credenciales en tiempo constante."""

from __future__ import annotations

import hmac


def verify_bearer_token(provided: str | None, expected: str) -> bool:
    """Compara tokens Bearer evitando ataques de temporización."""
    if not expected:
        return True
    if not provided:
        return False
    return hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8"))
