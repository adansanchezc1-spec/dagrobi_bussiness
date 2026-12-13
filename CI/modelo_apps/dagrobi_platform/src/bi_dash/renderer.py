"""Lógica pura del renderizador genérico DashboardSpec (Plotly, paginación y procedencia)."""

from __future__ import annotations

from typing import Any

import plotly.graph_objects as go


def format_provenance_caption(item: dict[str, Any]) -> str:
    """Genera el pie de procedencia obligatorio (fuente, fórmula, período, cobertura)."""
    badge = " · **ESTIMACIÓN**" if item.get("is_estimate") else ""
    return (
        f"Fuente: `{item.get('source', '-')}` | "
        f"Fórmula: `{item.get('formula', '-')}` | "
        f"Período: `{item.get('period', '-')}` | "
        f"Cobertura: `{item.get('coverage_pct', 0)}%`{badge}"
    )


def paginate_rows(
    rows: list[dict[str, Any]],
    *,
    page: int = 1,
    page_size: int = 15,
) -> tuple[list[dict[str, Any]], int, int]:
    """Pagina listas de registros de forma determinista (1-indexed)."""
    safe_size = max(1, min(int(page_size), 100))
    total = len(rows)
    total_pages = max(1, (total + safe_size - 1) // safe_size)
    safe_page = max(1, min(int(page), total_pages))
    start = (safe_page - 1) * safe_size
    end = start + safe_size
    return rows[start:end], safe_page, total_pages


def build_plotly_figure(
    chart_spec: dict[str, Any],
    *,
    accent_color: str = "#0B6B4F",
) -> go.Figure:
    """Construye una figura Plotly interactiva exclusivamente desde un ChartSpec JSON."""
    data = list(chart_spec.get("data") or [])
    x_vals = [str(pt.get("period", "")) for pt in data]
    y_vals = [float(pt.get("value", 0.0)) for pt in data]
    chart_type = chart_spec.get("chart_type", "bar")

    fig = go.Figure()
    if chart_type == "line":
        fig.add_trace(
            go.Scatter(
                x=x_vals,
                y=y_vals,
                mode="lines+markers",
                name=str(chart_spec.get("title", "")),
                line={"color": accent_color, "width": 3},
            )
        )
    else:
        fig.add_trace(
            go.Bar(
                x=x_vals,
                y=y_vals,
                name=str(chart_spec.get("title", "")),
                marker_color=accent_color,
            )
        )

    fig.update_layout(
        title=str(chart_spec.get("title", "")),
        xaxis_title=str(chart_spec.get("x_label", "Período")),
        yaxis_title=str(chart_spec.get("y_label", "Valor")),
        template="plotly_dark",
        margin={"l": 30, "r": 20, "t": 45, "b": 40},
        height=340,
    )
    return fig


class DashRenderController:
    """Controlador puro para cargar y preparar vistas desde DashboardSpec."""

    def __init__(self, api_client: Any) -> None:
        self._api = api_client

    def load_spec(
        self,
        auth: Any,
        *,
        period: str = "acumulado",
        perfil: str | None = None,
    ) -> dict[str, Any]:
        return self._api.fetch_dashboard_spec(auth, period=period, perfil=perfil)
