"""Aplicación Streamlit genérica (bi-dash): renderiza únicamente desde DashboardSpec."""

from __future__ import annotations

import os
from typing import Any

from src.bi_dash.api_client import BI_SESSION_COOKIE_NAME, BiDashApiClient, DashAuthContext
from src.bi_dash.renderer import build_plotly_figure, format_provenance_caption, paginate_rows


def _auth_from_streamlit(st_module: Any) -> DashAuthContext:
    ctx = getattr(st_module, "context", None)
    cookies = dict(getattr(ctx, "cookies", {}) or {}) if ctx else {}
    headers = dict(getattr(ctx, "headers", {}) or {}) if ctx else {}
    cookie_val = cookies.get(BI_SESSION_COOKIE_NAME)
    auth_hdr = headers.get("authorization") or headers.get("Authorization") or ""
    bearer = auth_hdr[7:].strip() if auth_hdr.lower().startswith("bearer ") else None
    return DashAuthContext(session_cookie=cookie_val, bearer_token=bearer)


def run_streamlit_app() -> None:  # pragma: no cover
    """Renderiza el tablero multi-tenant a partir de /api/v1/bi/dashboard/spec."""
    import streamlit as st  # type: ignore[import-not-found]

    st.set_page_config(page_title="DagroBI · Tableros Ejecutivos", layout="wide")
    client = BiDashApiClient()
    auth = _auth_from_streamlit(st)

    @st.cache_data(ttl=120, show_spinner=False)
    def _cached_spec(
        cookie: str | None,
        bearer: str | None,
        period: str,
        perfil: str | None,
    ) -> dict[str, Any]:
        return client.fetch_dashboard_spec(
            DashAuthContext(session_cookie=cookie, bearer_token=bearer),
            period=period,
            perfil=perfil,
        )

    period_sel = st.sidebar.text_input("Período (YYYY-MM o acumulado)", value="acumulado")
    perfil_sel = st.sidebar.selectbox(
        "Vista de perfil",
        options=["gerencia", "finanzas", "rrhh", "analista"],
        index=0,
    )

    try:
        spec = _cached_spec(auth.session_cookie, auth.bearer_token, period_sel, perfil_sel)
    except Exception as exc:
        st.error(f"No fue posible cargar el tablero desde la API: {exc}")
        return

    branding = spec.get("branding") or {}
    accent = branding.get("color_principal", "#0B6B4F")
    st.markdown(
        f"<h1 style='border-left: 6px solid {accent}; padding-left: 12px;'>"
        f"{spec.get('company_name', 'BI Empresarial')} · Perfil {spec.get('perfil')}</h1>",
        unsafe_allow_html=True,
    )
    if branding.get("logo"):
        st.caption(f"Identidad configurada: `{branding['logo']}` · Color `{accent}`")

    periods = spec.get("available_periods") or ["acumulado"]
    chosen_period = st.sidebar.selectbox("Períodos disponibles", options=periods, index=0)
    if chosen_period != period_sel:
        spec = _cached_spec(auth.session_cookie, auth.bearer_token, chosen_period, perfil_sel)

    pages = spec.get("pages") or []
    if not pages:
        st.info("No hay páginas configuradas todavía. Sube datos en /bi/studio/.")
        return

    tabs = st.tabs([p.get("title", p.get("domain", "Área")) for p in pages])
    for tab, page in zip(tabs, pages, strict=True):
        with tab:
            cards = page.get("cards") or []
            cols = st.columns(min(3, max(1, len(cards))))
            for idx, card in enumerate(cards):
                with cols[idx % len(cols)]:
                    if card.get("status") == "no_calculable":
                        st.metric(card["title"], "No calculable")
                        st.warning(card.get("non_calculable_reason") or "Datos insuficientes.")
                    else:
                        st.metric(card["title"], card.get("formatted_value", "-"))
                    st.caption(format_provenance_caption(card))

            for chart in page.get("charts") or []:
                fig = build_plotly_figure(chart, accent_color=accent)
                st.plotly_chart(fig, use_container_width=True)
                st.caption(format_provenance_caption(chart))

            for tbl in page.get("tables") or []:
                st.subheader(tbl.get("title", "Detalle"))
                rows = list(tbl.get("rows") or [])
                page_num = int(
                    st.number_input(
                        f"Página · {tbl['id']}", min_value=1, value=1, step=1, key=f"pg_{tbl['id']}"
                    )
                )
                page_rows, cur_pg, total_pg = paginate_rows(rows, page=page_num, page_size=15)
                st.dataframe(page_rows, use_container_width=True)
                st.caption(
                    f"Página {cur_pg}/{total_pg} · {format_provenance_caption(tbl)}"
                )

    insights = spec.get("insights") or []
    if insights:
        st.divider()
        st.subheader("Insights Estadísticos y Proyecciones")
        for ins in insights:
            st.info(
                f"**{ins['title']}** (Confianza: `{ins['confidence_level']}`) — "
                f"{ins['summary']}\n\n_{ins['method_assumptions']}_"
            )

    if spec.get("disclaimer"):
        st.caption(spec["disclaimer"])


if __name__ == "__main__" and os.getenv("STREAMLIT_SERVER_ENABLED", "1") == "1":  # pragma: no cover
    run_streamlit_app()
