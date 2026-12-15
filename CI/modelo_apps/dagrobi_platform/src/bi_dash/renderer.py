"""Lógica pura del renderizador genérico DashboardSpec (Plotly, paginación y procedencia)."""

from __future__ import annotations

import html
from typing import Any

import plotly.graph_objects as go


def build_brand_css(branding: dict[str, Any]) -> str:
    """Genera CSS seguro para adaptar Streamlit a la paleta del cliente."""
    primary = html.escape(str(branding.get("color_principal") or "#0B6B4F"))
    secondary = html.escape(str(branding.get("color_secundario") or "#0F172A"))
    bg = html.escape(str(branding.get("color_fondo") or "#F8FAFC"))
    mode = str(branding.get("theme_mode") or "light").lower()
    bg_rule = f"background-color: {bg};" if mode == "light" else ""
    return (
        "<style>"
        f":root {{ --brand-primary: {primary}; --brand-secondary: {secondary}; "
        f"--brand-bg: {bg}; }}"
        f".stApp {{ {bg_rule} color: #0F172A; }}"
        "div[data-testid='stMetric'] { background: #FFFFFF; border: 1px solid #E2E8F0; "
        "border-radius: 12px; padding: 14px 16px; box-shadow: 0 1px 2px rgba(15,23,42,0.05); }"
        f"div[data-testid='stMetricValue'] {{ color: {primary}; font-weight: 700; }}"
        f"button[data-baseweb='tab'][aria-selected='true'] {{ "
        f"border-bottom-color: {primary} !important; color: {primary} !important; }}"
        "</style>"
    )


def build_brand_header_html(spec: dict[str, Any]) -> str:
    """Renderiza encabezado corporativo seguro (logo real en data URI + título + etapa)."""
    branding = spec.get("branding") or {}
    primary = html.escape(str(branding.get("color_principal") or "#0B6B4F"))
    secondary = html.escape(str(branding.get("color_secundario") or "#0F172A"))
    app_title = html.escape(
        str(branding.get("app_title") or spec.get("company_name") or "Plataforma BI & DS")
    )
    tagline = html.escape(
        str(branding.get("tagline") or f"Perfil {spec.get('perfil', 'gerencia')}")
    )
    stage = html.escape(str(spec.get("platform_stage") or "bi").upper())
    logo_uri = branding.get("logo_data_uri")
    logo_html = (
        f"<img src='{html.escape(str(logo_uri))}' alt='Logo' "
        "style='height:52px;width:auto;border-radius:8px;background:#ffffff;padding:4px;' />"
        if logo_uri
        else ""
    )
    return (
        f"<div style='display:flex;align-items:center;gap:16px;padding:16px 20px;"
        f"border-radius:12px;background:{secondary};color:#ffffff;"
        f"border-left:8px solid {primary};margin-bottom:14px;'>"
        f"{logo_html}"
        f"<div><div style='font-size:1.45rem;font-weight:700;'>{app_title} "
        f"<span style='font-size:0.75rem;background:{primary};padding:3px 10px;"
        f"border-radius:999px;margin-left:8px;vertical-align:middle;'>{stage}</span></div>"
        f"<div style='font-size:0.95rem;opacity:0.9;'>{tagline}</div></div></div>"
    )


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
    theme_mode: str = "dark",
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

    plotly_tpl = "plotly_white" if str(theme_mode).lower() == "light" else "plotly_dark"
    fig.update_layout(
        title=str(chart_spec.get("title", "")),
        xaxis_title=str(chart_spec.get("x_label", "Período")),
        yaxis_title=str(chart_spec.get("y_label", "Valor")),
        template=plotly_tpl,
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
