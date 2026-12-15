"""Cliente HTTP fino de bi-dash hacia /api/v1/bi/* (nunca accede directamente a PostgreSQL)."""

from __future__ import annotations

import base64
import os
from dataclasses import dataclass
from typing import Any

import httpx

BI_SESSION_COOKIE_NAME = os.getenv("BI_SESSION_COOKIE_NAME", "dagrobi_bi")


@dataclass(frozen=True)
class DashAuthContext:
    """Credencial reenviada desde Streamlit hacia la API FastAPI."""

    session_cookie: str | None = None
    bearer_token: str | None = None

    def request_kwargs(self) -> dict[str, Any]:
        headers: dict[str, str] = {}
        cookies: dict[str, str] = {}
        if self.bearer_token:
            headers["Authorization"] = f"Bearer {self.bearer_token}"
        if self.session_cookie:
            cookies[BI_SESSION_COOKIE_NAME] = self.session_cookie
        return {"headers": headers, "cookies": cookies}


class BiDashApiError(RuntimeError):
    """Error retornado por la API analítica de BI Empresarial."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class BiDashApiClient:
    """Cliente httpx hacia /api/v1/bi/dashboard/spec y /api/v1/bi/insights."""

    def __init__(
        self,
        base_url: str | None = None,
        *,
        transport: httpx.BaseTransport | None = None,
        timeout_seconds: float = 20.0,
    ) -> None:
        resolved = (
            base_url
            if base_url is not None
            else os.getenv("DAGROBI_API_INTERNAL_URL", "http://api:8000/api/v1")
        ).rstrip("/")
        self._base_url = resolved
        self._transport = transport
        self._timeout = timeout_seconds

    def _client(self) -> httpx.Client:
        return httpx.Client(
            base_url=self._base_url,
            timeout=self._timeout,
            transport=self._transport,
        )

    def fetch_dashboard_spec(
        self,
        auth: DashAuthContext,
        *,
        period: str = "acumulado",
        perfil: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, str] = {"period": period}
        if perfil:
            params["perfil"] = perfil
        with self._client() as client:
            resp = client.get("/bi/dashboard/spec", params=params, **auth.request_kwargs())
        if resp.status_code >= 400:
            raise BiDashApiError(resp.status_code, resp.text)
        return resp.json()

    def fetch_client_workspace(self, auth: DashAuthContext) -> dict[str, Any]:
        with self._client() as client:
            resp = client.get("/solutions/workspace", **auth.request_kwargs())
        if resp.status_code >= 400:
            raise BiDashApiError(resp.status_code, resp.text)
        return resp.json()

    def execute_recipe(
        self,
        auth: DashAuthContext,
        *,
        recipe_id: str,
        filename: str | None = None,
        content: bytes | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "recipe_id": recipe_id,
            "filename": filename,
            "content_base64": base64.b64encode(content).decode("ascii") if content else None,
            "params": dict(params or {}),
        }
        with self._client() as client:
            resp = client.post("/solutions/execute", json=body, **auth.request_kwargs())
        if resp.status_code >= 400:
            raise BiDashApiError(resp.status_code, resp.text)
        return resp.json()
