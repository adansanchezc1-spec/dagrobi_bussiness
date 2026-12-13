"""Gateway de sesión BI por cookie opaca + introspección para Nginx auth_request."""

from __future__ import annotations

import os
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from src.api.dependencies import get_principal
from src.api.security.bi_session import BI_SESSION_COOKIE_NAME, bi_session_store
from src.api.security.rbac import Principal

router = APIRouter(prefix="/bi/session", tags=["bi-session"])


def _is_cookie_secure() -> bool:
    flag = os.getenv("BI_COOKIE_SECURE", "").strip().lower()
    if flag in {"true", "1", "yes"}:
        return True
    if flag in {"false", "0", "no"}:
        return False
    return os.getenv("PUBLIC_BASE_URL", "").strip().lower().startswith("https://")


def _validate_origin(request: Request) -> None:
    origin = (request.headers.get("origin") or "").strip().rstrip("/")
    if not origin:
        return
    allowed = {
        item.strip().rstrip("/")
        for item in os.getenv("CORS_ORIGINS", "http://localhost,http://localhost:8080").split(",")
        if item.strip()
    }
    if allowed and origin not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Origen no autorizado para emitir sesión BI.",
        )


@router.post("", summary="Intercambiar Bearer JWT por cookie opaca de sesión BI")
def create_bi_session(
    request: Request,
    response: Response,
    principal: Principal = Depends(get_principal),  # noqa: B008
) -> dict[str, Any]:
    """Emite una cookie HttpOnly/SameSite=Strict para bi-studio (Gradio) y bi-dash (Streamlit)."""
    _validate_origin(request)
    if principal.tenant_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La cuenta autenticada no tiene un tenant_id válido.",
        )
    raw_token, ttl = bi_session_store.create_session(principal)
    response.set_cookie(
        key=BI_SESSION_COOKIE_NAME,
        value=raw_token,
        max_age=ttl,
        path="/bi",
        httponly=True,
        secure=_is_cookie_secure(),
        samesite="strict",
    )
    response.headers["Cache-Control"] = "no-store"
    return {
        "status": "active",
        "expires_in": ttl,
        "tenant_id": principal.tenant_id,
        "roles": sorted(principal.roles),
    }


@router.get("/introspect", summary="Introspección de sesión BI para Nginx auth_request")
def introspect_bi_session(request: Request, response: Response) -> Response:
    """Valida la cookie opaca BI y expone cabeceras de identidad hacia servicios internos."""
    raw_token = request.cookies.get(BI_SESSION_COOKIE_NAME) or request.headers.get(
        "X-BI-Session-Token", ""
    )
    data = bi_session_store.introspect(raw_token)
    if data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión BI ausente, expirada o revocada.",
            headers={"Cache-Control": "no-store"},
        )
    response.status_code = status.HTTP_200_OK
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-BI-Tenant"] = str(data.tenant_id)
    response.headers["X-BI-User"] = str(data.user_id or 0)
    response.headers["X-BI-Email"] = data.email
    response.headers["X-BI-Roles"] = ",".join(sorted(data.roles))
    response.headers["X-BI-Platform-Admin"] = "true" if data.is_platform_admin else "false"
    return response


@router.delete("", status_code=status.HTTP_204_NO_CONTENT, summary="Revocar sesión BI")
@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, summary="Revocar sesión BI (POST)")
def revoke_bi_session(request: Request, response: Response) -> Response:
    """Revoca el token opaco en Redis/memoria y expira la cookie en el navegador."""
    raw_token = request.cookies.get(BI_SESSION_COOKIE_NAME) or request.headers.get(
        "X-BI-Session-Token", ""
    )
    if raw_token:
        bi_session_store.revoke(raw_token)
    response.status_code = status.HTTP_204_NO_CONTENT
    response.delete_cookie(
        key=BI_SESSION_COOKIE_NAME,
        path="/bi",
        httponly=True,
        secure=_is_cookie_secure(),
        samesite="strict",
    )
    response.headers["Cache-Control"] = "no-store"
    return response
