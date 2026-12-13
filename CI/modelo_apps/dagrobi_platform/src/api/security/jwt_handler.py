"""JWT creation for authenticated company sessions."""

import base64
import hashlib
import hmac
import json
import os
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status

try:
    import jwt  # type: ignore[import-not-found]
    _HAS_PYJWT = True
except ImportError:  # pragma: no cover
    jwt = None  # type: ignore[assignment]
    _HAS_PYJWT = False


class _FallbackInvalidTokenError(Exception):
    """Fallback exception when PyJWT is not installed in host environment."""


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    pad = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + pad)


def _hs256_encode(claims: dict[str, Any], secret: str) -> str:
    if _HAS_PYJWT:
        return jwt.encode(claims, secret, algorithm="HS256")
    payload = dict(claims)
    for k in ("iat", "exp"):
        if isinstance(payload.get(k), datetime):
            payload[k] = int(payload[k].timestamp())
    header_seg = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    payload_seg = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_seg}.{payload_seg}".encode("ascii")
    sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{header_seg}.{payload_seg}.{_b64url_encode(sig)}"


def _hs256_decode(token: str, secret: str, expected_audience: str | None = None) -> dict[str, Any]:
    if _HAS_PYJWT:
        options: dict[str, Any] = {"require": ["exp", "iat", "sub", "iss"]}
        decode_kwargs: dict[str, Any] = {
            "algorithms": ["HS256"],
            "issuer": "agrostats-api",
        }
        if expected_audience is not None:
            decode_kwargs["audience"] = expected_audience
            options["require"] = ["exp", "iat", "sub", "iss", "aud"]
        else:
            options["verify_aud"] = False
        decode_kwargs["options"] = options
        return jwt.decode(token, secret, **decode_kwargs)
    parts = token.split(".")
    if len(parts) != 3:
        raise _FallbackInvalidTokenError("Malformed JWT.")
    header_seg, payload_seg, sig_seg = parts
    signing_input = f"{header_seg}.{payload_seg}".encode("ascii")
    expected_sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    if not hmac.compare_digest(_b64url_decode(sig_seg), expected_sig):
        raise _FallbackInvalidTokenError("Invalid signature.")
    claims = json.loads(_b64url_decode(payload_seg).decode("utf-8"))
    for req in ("exp", "iat", "sub", "iss"):
        if req not in claims:
            raise _FallbackInvalidTokenError(f"Missing claim {req}.")
    if claims.get("iss") != "agrostats-api":
        raise _FallbackInvalidTokenError("Invalid issuer.")
    if expected_audience is not None:
        aud_val = claims.get("aud")
        aud_match = aud_val == expected_audience or (isinstance(aud_val, list) and expected_audience in aud_val)
        if not aud_match:
            raise _FallbackInvalidTokenError("Invalid audience.")
    if int(claims["exp"]) <= int(datetime.now(timezone.utc).timestamp()):
        raise _FallbackInvalidTokenError("Token expired.")
    return claims


def token_lifetime_seconds() -> int:
    """Validate deployment token configuration and return the token lifetime."""
    secret = os.getenv("JWT_SECRET_KEY", "")
    if len(secret.encode("utf-8")) < 32 or secret.startswith("replace-with-"):
        raise RuntimeError("Set JWT_SECRET_KEY to a random secret of at least 32 bytes.")
    try:
        ttl_minutes = int(os.getenv("JWT_TTL_MINUTES", "60"))
    except ValueError as error:
        raise RuntimeError("JWT_TTL_MINUTES must be an integer.") from error
    if ttl_minutes < 1 or ttl_minutes > 1440:
        raise RuntimeError("JWT_TTL_MINUTES must be between 1 and 1440.")
    return ttl_minutes * 60


def create_access_token(
    company_id: int,
    email: str,
    *,
    user_id: int | None = None,
    tenant_id: int | None = None,
    roles: list[str] | tuple[str, ...] | None = None,
    audience: str | None = "dagrobi-api",
) -> tuple[str, int]:
    """Create an HS256 token using a deployment-provided secret and expiry."""
    lifetime_seconds = token_lifetime_seconds()
    secret = os.environ["JWT_SECRET_KEY"]
    now = datetime.now(timezone.utc)
    expires = now + timedelta(seconds=lifetime_seconds)
    active_tenant = int(tenant_id if tenant_id is not None else company_id)
    claims: dict[str, Any] = {
        "sub": str(company_id),
        "tid": active_tenant,
        "email": email,
        "roles": list(roles) if roles is not None else ["owner"],
        "iat": now,
        "exp": expires,
        "iss": "agrostats-api",
    }
    if user_id is not None:
        claims["uid"] = int(user_id)
    if audience:
        claims["aud"] = audience
    return _hs256_encode(claims, secret), lifetime_seconds


def decode_access_token(token: str, *, expected_audience: str | None = None) -> dict:
    """Validate token signature, issuer and expiry, returning its claims."""
    try:
        token_lifetime_seconds()
    except RuntimeError as error:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="JWT no está configurado.") from error
    invalid_exc = (jwt.InvalidTokenError, _FallbackInvalidTokenError) if _HAS_PYJWT else (_FallbackInvalidTokenError, ValueError, KeyError)
    try:
        return _hs256_decode(token, os.environ["JWT_SECRET_KEY"], expected_audience=expected_audience)
    except invalid_exc as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no es válida o venció.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error
