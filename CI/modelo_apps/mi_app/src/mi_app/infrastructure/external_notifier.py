"""Adaptador externo de notificaciones desacoplado mediante NotifierPort."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class LoggingNotifier:
    """Adaptador por defecto que registra eventos de dominio en logs estructurados."""

    def notify(self, event: str, payload: dict[str, str]) -> None:
        logger.info("domain_event=%s payload=%s", event, payload)
