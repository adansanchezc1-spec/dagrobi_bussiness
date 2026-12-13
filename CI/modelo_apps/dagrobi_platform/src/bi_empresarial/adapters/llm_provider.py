"""Adaptador LLM desacoplado sobre Google GenAI Interactions API."""

from __future__ import annotations

import logging
import os
import time
from dataclasses import dataclass, field
from typing import Any, Protocol

logger = logging.getLogger(__name__)
DEFAULT_BI_LLM_MODEL = "gemini-3.1-flash-lite"


@dataclass
class LLMUsage:
    """Telemetría de tokens reportada por el proveedor LLM."""

    input_tokens: int = 0
    output_tokens: int = 0
    thinking_tokens: int = 0
    cached_tokens: int = 0
    total_tokens: int = 0


@dataclass
class LLMResponse:
    """Respuesta normalizada de cualquier proveedor LLM."""

    text: str
    model_id: str
    usage: LLMUsage = field(default_factory=LLMUsage)
    latency_ms: int = 0


class LLMProviderProtocol(Protocol):
    """Interfaz abstracta (DIP) para proveedores de lenguaje."""

    @property
    def is_available(self) -> bool: ...

    def generate_text(
        self,
        *,
        prompt: str,
        system_instruction: str,
        model_id: str,
        max_output_tokens: int = 500,
    ) -> LLMResponse: ...


class GeminiInteractionsProvider:
    """Proveedor opcional sobre google-genai sin almacenar conversaciones en el servidor."""

    def __init__(self, api_key: str | None = None, timeout_seconds: float = 25.0) -> None:
        self._api_key = (
            api_key if api_key is not None else os.getenv("GEMINI_API_KEY", "")
        ).strip()
        self._timeout_seconds = timeout_seconds
        self._client: Any | None = None

    @property
    def is_available(self) -> bool:
        if not self._api_key:
            return False
        if self._client is not None:
            return True
        try:
            from google import genai  # type: ignore[import-not-found]

            self._client = genai.Client(api_key=self._api_key)
            return True
        except Exception as exc:  # pragma: no cover
            logger.warning("gemini_client_init_failed error=%s", exc)
            return False

    def generate_text(
        self,
        *,
        prompt: str,
        system_instruction: str,
        model_id: str,
        max_output_tokens: int = 500,
    ) -> LLMResponse:
        if not self.is_available or self._client is None:
            raise RuntimeError("Proveedor Gemini no disponible.")
        t0 = time.monotonic()
        interaction = self._client.interactions.create(
            model=model_id or DEFAULT_BI_LLM_MODEL,
            input=prompt,
            system_instruction=system_instruction,
            store=False,
            generation_config={"max_output_tokens": max_output_tokens, "temperature": 0.1},
        )
        text = str(getattr(interaction, "output_text", "") or "").strip()
        latency_ms = int((time.monotonic() - t0) * 1000)
        return LLMResponse(text=text, model_id=model_id, latency_ms=latency_ms)
