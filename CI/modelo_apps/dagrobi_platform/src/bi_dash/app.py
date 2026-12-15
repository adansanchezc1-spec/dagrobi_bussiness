"""App del Cliente en Streamlit v5.0: multipágina dinámica por Recetas de Servicio."""

from __future__ import annotations

import base64
import os
from typing import Any

from src.bi_dash.api_client import BI_SESSION_COOKIE_NAME, BiDashApiClient, DashAuthContext
from src.bi_dash.renderer import (
    build_brand_css,
    build_brand_header_html,
    build_plotly_figure,
    format_provenance_caption,
    paginate_rows,
)


def _auth_from_streamlit(st_module: Any) -> DashAuthContext:
    ctx = getattr(st_module, "context", None)
    cookies = dict(getattr(ctx, "cookies", {}) or {}) if ctx else {}
    headers = dict(getattr(ctx, "headers", {}) or {}) if ctx else {}
    cookie_val = cookies.get(BI_SESSION_COOKIE_NAME)
    auth_hdr = headers.get("authorization") or headers.get("Authorization") or ""
    bearer = auth_hdr[7:].strip() if auth_hdr.lower().startswith("bearer ") else None
    return DashAuthContext(session_cookie=cookie_val, bearer_token=bearer)


def _render_recipe_result(
    st: Any,
    result: dict[str, Any],
    *,
    accent: str,
    theme_mode: str,
) -> None:
    if result.get("status") != "completed":
        st.warning(result.get("headline") or "No hay datos suficientes para generar el resultado.")
        return

    st.success(result.get("headline", "Proceso completado."))
    if result.get("summary_markdown"):
        st.markdown(result["summary_markdown"])

    metrics = result.get("metrics") or []
    if metrics:
        cols = st.columns(min(4, len(metrics)))
        for idx, card in enumerate(metrics):
            with cols[idx % len(cols)]:
                st.metric(card.get("label", ""), card.get("value", "-"))

    for chart in result.get("charts") or []:
        fig = build_plotly_figure(chart, accent_color=accent, theme_mode=theme_mode)
        st.plotly_chart(fig, use_container_width=True)
        st.caption(format_provenance_caption(chart))

    for tbl in result.get("tables") or []:
        st.subheader(tbl.get("title", "Detalle"))
        st.dataframe(tbl.get("rows") or [], use_container_width=True)

    if result.get("download_base64") and result.get("download_filename"):
        raw_bytes = base64.b64decode(result["download_base64"])
        st.download_button(
            label=f"Descargar {result['download_filename']}",
            data=raw_bytes,
            file_name=result["download_filename"],
            mime=result.get("download_mime") or "application/octet-stream",
            type="primary",
        )


def _render_corporate_bi_page(
    st: Any,
    client: BiDashApiClient,
    auth: DashAuthContext,
    *,
    accent: str,
    theme_mode: str,
) -> None:
    st.subheader("BI Financiero, Contable y Talento Humano")
    col_p, col_r = st.columns(2)
    with col_p:
        period_sel = st.text_input("Período (YYYY-MM o acumulado)", value="acumulado")
    with col_r:
        perfil_sel = st.selectbox(
            "Perfil de vista",
            options=["gerencia", "finanzas", "rrhh", "analista"],
            index=0,
        )
    try:
        spec = client.fetch_dashboard_spec(auth, period=period_sel, perfil=perfil_sel)
    except Exception as exc:
        st.error(f"No fue posible cargar el tablero corporativo: {exc}")
        return

    pages = spec.get("pages") or []
    if not pages:
        st.info("Aún no hay datos contables o financieros cargados en este workspace.")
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
                fig = build_plotly_figure(chart, accent_color=accent, theme_mode=theme_mode)
                st.plotly_chart(fig, use_container_width=True)
                st.caption(format_provenance_caption(chart))
            for tbl in page.get("tables") or []:
                st.subheader(tbl.get("title", "Detalle"))
                rows = list(tbl.get("rows") or [])
                page_rows, cur_pg, total_pg = paginate_rows(rows, page=1, page_size=15)
                st.dataframe(page_rows, use_container_width=True)
                st.caption(f"Página {cur_pg}/{total_pg} · {format_provenance_caption(tbl)}")


def _render_file_recipe_page(
    st: Any,
    client: BiDashApiClient,
    auth: DashAuthContext,
    meta: dict[str, Any],
    *,
    accent: str,
    theme_mode: str,
) -> None:
    rid = meta["recipe_id"]
    st.subheader(meta["title"])
    st.caption(meta["business_question"])
    st.write(meta["short_description"])

    uploaded = st.file_uploader(
        "Sube tu archivo Excel o CSV",
        type=["csv", "xlsx"],
        key=f"up_{rid}",
    )
    params: dict[str, Any] = {}
    if rid == "business_forecast":
        params["horizon"] = st.slider("Períodos a proyectar", 1, 12, 3, key=f"hor_{rid}")
    elif rid == "smart_segmentation":
        params["n_groups"] = st.slider("Número de grupos", 2, 6, 3, key=f"grp_{rid}")

    if st.button("Ejecutar solución", type="primary", key=f"run_{rid}"):
        if uploaded is None:
            st.warning("Primero sube un archivo CSV o Excel arriba.")
            return
        with st.spinner("Procesando tus datos..."):
            try:
                result = client.execute_recipe(
                    auth,
                    recipe_id=rid,
                    filename=uploaded.name,
                    content=uploaded.getvalue(),
                    params=params,
                )
            except Exception as exc:
                st.error(f"Error ejecutando la solución: {exc}")
                return
        _render_recipe_result(st, result, accent=accent, theme_mode=theme_mode)


def _render_software_recipe_page(
    st: Any,
    client: BiDashApiClient,
    auth: DashAuthContext,
    meta: dict[str, Any],
    *,
    accent: str,
    theme_mode: str,
) -> None:
    rid = meta["recipe_id"]
    st.subheader(meta["title"])
    st.caption(meta["business_question"])
    params: dict[str, Any] = {}

    if rid == "requirements_studio":
        params["project_name"] = st.text_input("Nombre del proyecto o aplicación")
        params["business_problem"] = st.text_area(
            "¿Qué problema de negocio resuelve?",
            placeholder="Ej: Reducir errores manuales en pedidos y facturación...",
        )
        params["target_users"] = st.text_input(
            "¿Quiénes usarán el sistema?",
            value="Gerencia, Operaciones y Clientes",
        )
        params["key_processes"] = st.text_area(
            "Procesos principales (uno por línea)",
            value="Registro de clientes\nGestión de órdenes\nReportes ejecutivos",
        )
        params["constraints"] = st.text_input(
            "Restricciones o integraciones clave",
            value="Seguridad por roles, acceso web y respaldo automático",
        )
    else:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            params["plan_pct"] = st.slider("PLAN (%)", 0, 100, 100)
        with c2:
            params["dev_pct"] = st.slider("DEVELOPMENT (%)", 0, 100, 75)
        with c3:
            params["ctrl_pct"] = st.slider("CONTROL (%)", 0, 100, 50)
        with c4:
            params["ops_pct"] = st.slider("OPERATIONS (%)", 0, 100, 20)

    if st.button("Generar entregable", type="primary", key=f"run_{rid}"):
        with st.spinner("Generando documento y métricas..."):
            try:
                result = client.execute_recipe(auth, recipe_id=rid, params=params)
            except Exception as exc:
                st.error(f"Error generando entregable: {exc}")
                return
        _render_recipe_result(st, result, accent=accent, theme_mode=theme_mode)


def run_streamlit_app() -> None:  # pragma: no cover
    """Renderiza la App Multipágina del Cliente a partir de /api/v1/solutions/workspace."""
    import streamlit as st  # type: ignore[import-not-found]

    st.set_page_config(page_title="Plataforma de Soluciones", layout="wide")
    client = BiDashApiClient()
    auth = _auth_from_streamlit(st)

    try:
        ws_payload = client.fetch_client_workspace(auth)
    except Exception as exc:
        st.error(f"Inicia sesión primero en el Portal para abrir tu aplicación: {exc}")
        return

    workspace = ws_payload.get("workspace") or {}
    branding = workspace.get("branding") or {}
    active_meta: list[dict[str, Any]] = list(ws_payload.get("active_recipes_meta") or [])
    service_labels: dict[str, str] = dict(ws_payload.get("service_lines") or {})

    accent = branding.get("color_principal", "#0B6B4F")
    theme_mode = branding.get("theme_mode", "light")

    st.markdown(build_brand_css(branding), unsafe_allow_html=True)
    header_spec = {
        "company_name": workspace.get("client_name", "Mi Cliente"),
        "platform_stage": f"{len(active_meta)} soluciones",
        "perfil": "cliente",
        "branding": branding,
    }
    st.markdown(build_brand_header_html(header_spec), unsafe_allow_html=True)
    st.sidebar.markdown("[Configurar en Taller Gradio](/bi/studio/)")

    def _home_page() -> None:
        st.subheader(f"Bienvenido a {branding.get('app_title') or workspace.get('client_name')}")
        if workspace.get("business_goal"):
            st.info(f"**Objetivo activo**: {workspace['business_goal']}")
        st.write(
            "Selecciona cualquiera de tus soluciones activas en el menú lateral "
            "para subir un archivo o generar entregables en 1 clic."
        )
        cols = st.columns(min(2, max(1, len(active_meta))))
        for idx, meta in enumerate(active_meta):
            with cols[idx % len(cols)]:
                line_name = service_labels.get(meta["service_line"], meta["service_line"])
                st.markdown(
                    f"#### {meta['title']}\n"
                    f"**{line_name}** · _{meta['business_question']}_\n\n"
                    f"{meta['short_description']}"
                )
                st.divider()

    nav_groups: dict[str, list[Any]] = {
        "Inicio": [st.Page(_home_page, title="Resumen de Soluciones", url_path="inicio")]
    }

    for meta in active_meta:
        line_title = service_labels.get(meta["service_line"], meta["service_line"])
        rid = meta["recipe_id"]

        def _make_page_fn(m: dict[str, Any] = meta) -> Any:
            def _render() -> None:
                if m["recipe_id"] == "corporate_bi_suite":
                    _render_corporate_bi_page(
                        st, client, auth, accent=accent, theme_mode=theme_mode
                    )
                elif m.get("requires_file", True):
                    _render_file_recipe_page(
                        st, client, auth, m, accent=accent, theme_mode=theme_mode
                    )
                else:
                    _render_software_recipe_page(
                        st, client, auth, m, accent=accent, theme_mode=theme_mode
                    )

            return _render

        nav_groups.setdefault(line_title, []).append(
            st.Page(_make_page_fn(), title=meta["title"], url_path=rid)
        )

    pg = st.navigation(nav_groups)
    pg.run()


if __name__ == "__main__" and os.getenv("STREAMLIT_SERVER_ENABLED", "1") == "1":  # pragma: no cover
    run_streamlit_app()
