"""Cliente HTTP fino de bi-studio hacia la API FastAPI (nunca accede a PostgreSQL)."""

from __future__ import annotations

import base64
import os
from dataclasses import dataclass
from typing import Any

import httpx

BI_SESSION_COOKIE_NAME = os.getenv("BI_SESSION_COOKIE_NAME", "dagrobi_bi")


@dataclass(frozen=True)
class StudioAuthContext:
    """Credencial de sesión reenviada hacia la API (cookie opaca o Bearer JWT)."""

    session_cookie: str | None = None
    bearer_token: str | None = None

    def request_kwargs(self) -> dict[str, Any]:
        """Construye cabeceras/cookies seguras para httpx."""
        headers: dict[str, str] = {}
        cookies: dict[str, str] = {}
        if self.bearer_token:
            headers["Authorization"] = f"Bearer {self.bearer_token}"
        if self.session_cookie:
            cookies[BI_SESSION_COOKIE_NAME] = self.session_cookie
        return {"headers": headers, "cookies": cookies}


class BiStudioApiError(RuntimeError):
    """Error propagado desde la API de BI Empresarial."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class BiStudioApiClient:
    """Adaptador HTTP hacia /api/v1/bi/* con soporte de MockTransport para pruebas."""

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

    @staticmethod
    def _parse_response(resp: httpx.Response) -> Any:
        if resp.status_code >= 400:
            detail = f"Error HTTP {resp.status_code}"
            try:
                body = resp.json()
                if isinstance(body, dict) and "detail" in body:
                    detail = str(body["detail"])
            except Exception:
                pass
            raise BiStudioApiError(resp.status_code, detail)
        if resp.status_code == 204:
            return None
        return resp.json()

    def save_spec(self, auth: StudioAuthContext, payload: dict[str, Any]) -> dict[str, Any]:
        with self._client() as client:
            resp = client.post("/bi/specs", json=payload, **auth.request_kwargs())
            return self._parse_response(resp)

    def get_latest_spec(self, auth: StudioAuthContext) -> dict[str, Any]:
        with self._client() as client:
            resp = client.get("/bi/specs/latest", **auth.request_kwargs())
            return self._parse_response(resp)

    def onboarding_chat(
        self,
        auth: StudioAuthContext,
        *,
        message: str,
        current_draft: dict[str, Any],
    ) -> dict[str, Any]:
        with self._client() as client:
            resp = client.post(
                "/bi/onboarding/chat",
                json={"message": message, "current_draft": current_draft},
                **auth.request_kwargs(),
            )
            return self._parse_response(resp)

    def download_template(
        self, auth: StudioAuthContext, *, domain: str, file_format: str = "csv"
    ) -> bytes:
        with self._client() as client:
            resp = client.get(
                f"/bi/templates/{domain}",
                params={"format": file_format},
                **auth.request_kwargs(),
            )
            if resp.status_code >= 400:
                self._parse_response(resp)
            return resp.content

    def get_canonical_fields(self, auth: StudioAuthContext, *, domain: str) -> list[dict[str, Any]]:
        with self._client() as client:
            resp = client.get(f"/bi/canonical/{domain}", **auth.request_kwargs())
            data = self._parse_response(resp)
            return list(data.get("fields", []))

    def upload_file(
        self,
        auth: StudioAuthContext,
        *,
        domain: str,
        filename: str,
        content: bytes,
    ) -> dict[str, Any]:
        with self._client() as client:
            resp = client.post(
                "/bi/sources/upload",
                json={
                    "domain": domain,
                    "filename": filename,
                    "content_base64": base64.b64encode(content).decode("ascii"),
                },
                **auth.request_kwargs(),
            )
            return self._parse_response(resp)

    def register_db_source(
        self,
        auth: StudioAuthContext,
        *,
        name: str,
        domain: str,
        dsn: str,
        table_name: str | None = None,
        custom_sql: str | None = None,
        fetch_now: bool = False,
    ) -> dict[str, Any]:
        with self._client() as client:
            resp = client.post(
                "/bi/sources/db",
                json={
                    "name": name,
                    "domain": domain,
                    "dsn": dsn,
                    "table_name": table_name or None,
                    "custom_sql": custom_sql or None,
                    "fetch_now": fetch_now,
                },
                **auth.request_kwargs(),
            )
            return self._parse_response(resp)

    def confirm_mapping(
        self,
        auth: StudioAuthContext,
        *,
        source_id: int,
        domain: str,
        items: list[dict[str, Any]],
    ) -> dict[str, Any]:
        with self._client() as client:
            resp = client.post(
                f"/bi/mappings/{source_id}/confirm",
                json={"domain": domain, "items": items},
                **auth.request_kwargs(),
            )
            return self._parse_response(resp)

    def get_quality_report(self, auth: StudioAuthContext, *, source_id: int) -> dict[str, Any]:
        with self._client() as client:
            resp = client.get(f"/bi/quality/{source_id}", **auth.request_kwargs())
            return self._parse_response(resp)
