"""Cliente HTTP resiliente con paginación para extracción desde APIs externas."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class ApiIngestionClient:
    """Extrae registros JSON paginados con reintentos y los escribe como NDJSON."""

    def __init__(
        self,
        base_url: str,
        *,
        token: str | None = None,
        timeout_seconds: float = 20.0,
        session: requests.Session | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds
        self._session = session or self._build_retry_session()
        self._headers: dict[str, str] = {"Accept": "application/json"}
        if token:
            self._headers["Authorization"] = f"Bearer {token}"

    @staticmethod
    def _build_retry_session() -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
        )
        session.mount("https://", HTTPAdapter(max_retries=retry))
        session.mount("http://", HTTPAdapter(max_retries=retry))
        return session

    def fetch_paginated(
        self,
        endpoint: str,
        *,
        max_pages: int = 20,
        page_size: int = 100,
    ) -> list[dict[str, Any]]:
        """Obtiene registros de un endpoint paginado (`items` + `next_page`)."""
        items: list[dict[str, Any]] = []
        path = endpoint.lstrip("/")
        for page in range(1, max_pages + 1):
            resp = self._session.get(
                f"{self._base_url}/{path}",
                headers=self._headers,
                params={"page": page, "page_size": page_size},
                timeout=self._timeout,
            )
            resp.raise_for_status()
            payload = resp.json()
            if isinstance(payload, list):
                items.extend(payload)
                break
            batch = list(payload.get("items", []))
            items.extend(batch)
            if not payload.get("has_next") or not batch:
                break
        return items

    @staticmethod
    def write_ndjson_landing(
        records: list[dict[str, Any]],
        output_dir: str | Path,
        *,
        prefix: str = "ventas",
    ) -> Path:
        """Escribe registros crudos en formato NDJSON ideal para Auto Loader."""
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        target = out_dir / f"{prefix}_{stamp}.ndjson"
        lines = [json.dumps(row, ensure_ascii=False) for row in records]
        target.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        return target
