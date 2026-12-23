"""Configuración centralizada de logging estructurado."""

from __future__ import annotations

import logging


def configure_logging(level: str = "INFO") -> None:
    """Inicializa formato uniforme para API, servicios e infraestructura."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
