"""Cliente HTTP hacia endpoints OpenAI-compatibles de Databricks Model Serving."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol

import httpx

from mi_proyecto_ia.config import ModelsConfig, traced_span


@dataclass(frozen=True)
class LLMCompletion:
    """Respuesta normalizada de inferencia LLM."""

    content: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0


class LLMClientProtocol(Protocol):
    """Puerto abstracto para intercambiar Databricks Model Serving y mocks locales."""

    def complete(self, *, system_prompt: str, user_prompt: str) -> LLMCompletion: ...


class DatabricksModelServingClient:
    """Invoca Foundation Model APIs o Serving Endpoints vía REST con Bearer token."""

    def __init__(
        self,
        cfg: ModelsConfig,
        *,
        host: str | None = None,
        token: str | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._cfg = cfg
        self._host = (host or os.getenv("DATABRICKS_HOST", "")).rstrip("/")
        self._token = (token or os.getenv("DATABRICKS_TOKEN", "")).strip()
        self._transport = transport

    @traced_span("llm_complete", span_type="LLM")
    def complete(self, *, system_prompt: str, user_prompt: str) -> LLMCompletion:
        if not self._host or not self._token:
            raise RuntimeError(
                "Configura DATABRICKS_HOST y DATABRICKS_TOKEN para invocar Model Serving."
            )
        endpoint = self._cfg.llm.serving_endpoint
        url = f"{self._host}/serving-endpoints/{endpoint}/invocations"
        payload = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self._cfg.llm.temperature,
            "max_tokens": self._cfg.llm.max_tokens,
        }
        with httpx.Client(
            timeout=self._cfg.llm.timeout_seconds, transport=self._transport
        ) as client:
            resp = client.post(
                url,
                headers={"Authorization": f"Bearer {self._token}"},
                json=payload,
            )
            resp.raise_for_status()
            body = resp.json()

        choices = body.get("choices") or [{}]
        msg = choices[0].get("message") or {}
        usage = body.get("usage") or {}
        return LLMCompletion(
            content=str(msg.get("content", "")).strip(),
            model=endpoint,
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            completion_tokens=int(usage.get("completion_tokens", 0)),
        )
