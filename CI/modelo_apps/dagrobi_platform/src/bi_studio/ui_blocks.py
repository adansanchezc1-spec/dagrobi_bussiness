"""Taller del Consultor en Gradio v5.0: 1 pantalla limpia para ensamblar apps de clientes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

try:
    import gradio as gr  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    gr = None  # type: ignore[assignment]

from src.bi_studio.app import (
    StudioController,
    _auth_from_gradio_request,
    render_brand_preview_html,
)

_DE_CHOICES: list[tuple[str, str]] = [
    ("Salud y Limpieza de Datos (CSV/Excel limpio + puntaje)", "data_health_cleaner"),
    ("Diccionario de Datos Automático (documentación de columnas)", "data_dictionary_builder"),
]
_BI_CHOICES: list[tuple[str, str]] = [
    ("Tablero Ejecutivo Instantáneo (KPIs + Pareto 80/20 + Reporte)", "instant_executive_bi"),
    ("BI Corporativo (Finanzas, Contabilidad PUC y Talento Humano)", "corporate_bi_suite"),
]
_DS_CHOICES: list[tuple[str, str]] = [
    ("Pronóstico de Demanda y Ventas (¿cuánto venderé?)", "business_forecast"),
    ("Segmentación Inteligente (¿qué grupos de clientes tengo?)", "smart_segmentation"),
    ("Factores Clave de Resultados (¿qué explica mis resultados?)", "key_drivers"),
]
_SWE_CHOICES: list[tuple[str, str]] = [
    ("Levantamiento de Requerimientos (IEEE 830 en 5 preguntas)", "requirements_studio"),
    ("Seguimiento de Proyecto (Tablero PDCO + Calidad ISO 25010)", "project_delivery_hub"),
]

_WORKBENCH_CSS = """
:root, .dark {
    --body-background-fill: #F8FAFC !important;
    --background-fill-primary: #FFFFFF !important;
    --background-fill-secondary: #F8FAFC !important;
    --block-background-fill: #FFFFFF !important;
    --panel-background-fill: #FFFFFF !important;
    --block-border-color: #E2E8F0 !important;
    --border-color-primary: #E2E8F0 !important;
    --body-text-color: #0F172A !important;
    --body-text-color-subdued: #475569 !important;
    --block-title-text-color: #0F172A !important;
    --block-label-text-color: #334155 !important;
    --input-background-fill: #FFFFFF !important;
    --input-border-color: #CBD5E1 !important;
    --button-primary-background-fill: #0B6B4F !important;
    --button-primary-background-fill-hover: #09563F !important;
    --button-primary-text-color: #FFFFFF !important;
    --shadow-drop: none !important;
}
html, body, .gradio-container {
    background: #F8FAFC !important;
    color: #0F172A !important;
    font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif !important;
}
.gradio-container {
    max-width: 1060px !important;
    margin: 0 auto !important;
    padding: 20px 24px 48px !important;
}
.gradio-container .form, .gradio-container .block {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}
.gradio-container input[type="text"], .gradio-container textarea {
    background: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
    color: #0F172A !important;
}
.wb-card {
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important;
    padding: 20px 24px !important;
    margin-bottom: 14px !important;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05) !important;
}
.wb-subcard {
    background: #F8FAFC !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
    padding: 14px 16px !important;
}
.wb-step-tag {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #065F46;
    background: #ECFDF5;
    border: 1px solid #A7F3D0;
    padding: 2px 9px;
    border-radius: 999px;
    margin-bottom: 6px;
}
.wb-title {
    margin: 0 0 4px 0;
    font-size: 1.12rem;
    font-weight: 700;
    color: #0F172A;
}
.wb-desc {
    margin: 0 0 10px 0;
    font-size: 0.88rem;
    color: #475569;
}
footer { display: none !important; }
"""


def _build_light_theme() -> Any:
    return gr.themes.Base(
        primary_hue="emerald",
        secondary_hue="slate",
        neutral_hue="slate",
        radius_size="md",
    ).set(
        body_background_fill="#F8FAFC",
        body_background_fill_dark="#F8FAFC",
        background_fill_primary="#FFFFFF",
        background_fill_primary_dark="#FFFFFF",
        body_text_color="#0F172A",
        body_text_color_dark="#0F172A",
        input_background_fill="#FFFFFF",
        input_background_fill_dark="#FFFFFF",
        button_primary_background_fill="#0B6B4F",
        button_primary_background_fill_hover="#09563F",
        button_primary_text_color="#FFFFFF",
    )


def build_guided_studio_blocks(controller: StudioController | None = None) -> Any:
    """Taller del Consultor v5.0: 1 pantalla limpia para crear la app de cualquier cliente."""
    if gr is None:
        raise RuntimeError("La librería 'gradio' no está instalada en este entorno.")

    ctrl = controller or StudioController()
    theme = _build_light_theme()

    with gr.Blocks(
        title="Taller del Consultor · Fábrica de Soluciones Empresariales",
        theme=theme,
        css=_WORKBENCH_CSS,
    ) as demo:
        brand_preview_html = gr.HTML(
            render_brand_preview_html(
                app_title="Mi Espacio de Soluciones",
                tagline="Configura la marca y activa las soluciones para tu cliente en 2 minutos",
                color_principal="#0B6B4F",
                color_secundario="#0F172A",
                platform_stage="4 soluciones",
            )
        )

        # ------------------------------------------------------------------
        # BLOQUE 1: IDENTIDAD DEL CLIENTE (3 campos esenciales + logo)
        # ------------------------------------------------------------------
        with gr.Column(elem_classes=["wb-card"]):
            gr.HTML(
                "<span class='wb-step-tag'>Paso 1 · Identidad</span>"
                "<h2 class='wb-title'>Personaliza la marca de tu cliente</h2>"
                "<p class='wb-desc'>Tu cliente verá su propio nombre, color y logo "
                "al abrir su aplicación en Streamlit.</p>"
            )
            with gr.Row():
                app_title_in = gr.Textbox(
                    label="Nombre de la App del cliente",
                    value="Portal Analítico Empresarial",
                    placeholder="Ej: Analítica Norte",
                )
                client_name_in = gr.Textbox(
                    label="Nombre de la empresa",
                    value="Mi Cliente S.A.S.",
                    placeholder="Ej: Comercializadora del Norte S.A.S.",
                )
                sector_in = gr.Textbox(
                    label="Industria / Sector",
                    value="general",
                    placeholder="Ej: retail, agro, salud, logística",
                )
            with gr.Row():
                tagline_in = gr.Textbox(
                    label="Subtítulo o mensaje de bienvenida",
                    value="Decisiones claras con Datos, Analítica BI, Ciencia de Datos y Software",
                    scale=3,
                )
                color_in = gr.ColorPicker(label="Color de marca", value="#0B6B4F", scale=1)
                logo_in = gr.File(
                    label="Logo (PNG, JPG, WEBP o SVG)",
                    type="filepath",
                    height=82,
                    scale=2,
                )

        # ------------------------------------------------------------------
        # BLOQUE 2: RECOMENDADOR EN LENGUAJE HUMANO
        # ------------------------------------------------------------------
        with gr.Column(elem_classes=["wb-card"]):
            gr.HTML(
                "<span class='wb-step-tag'>Paso 2 · Diagnóstico rápido (opcional)</span>"
                "<h2 class='wb-title'>¿Qué problema quiere resolver tu cliente?</h2>"
                "<p class='wb-desc'>Escríbelo en lenguaje normal y te marcamos las "
                "soluciones ideales automáticamente.</p>"
            )
            with gr.Row():
                need_in = gr.Textbox(
                    label="Necesidad del cliente",
                    placeholder=(
                        "Ej: Tiene archivos de ventas sucios, quiere un tablero ejecutivo "
                        "y proyectar ventas del próximo trimestre"
                    ),
                    lines=2,
                    scale=4,
                )
                recommend_btn = gr.Button("Sugerir soluciones", variant="secondary", scale=1)
            recommend_md = gr.Markdown()

        # ------------------------------------------------------------------
        # BLOQUE 3: CATÁLOGO DE SOLUCIONES ON/OFF (4 VERTICALES)
        # ------------------------------------------------------------------
        with gr.Column(elem_classes=["wb-card"]):
            gr.HTML(
                "<span class='wb-step-tag'>Paso 3 · Soluciones activas</span>"
                "<h2 class='wb-title'>Enciende las soluciones que entregará esta app</h2>"
                "<p class='wb-desc'>Cada opción activada aparece como una página lista "
                "para usar dentro de la App del Cliente en Streamlit.</p>"
            )
            with gr.Row():
                with gr.Column(elem_classes=["wb-subcard"]):
                    de_checks = gr.CheckboxGroup(
                        label="1. Ingeniería de Datos",
                        choices=_DE_CHOICES,
                        value=["data_health_cleaner"],
                    )
                with gr.Column(elem_classes=["wb-subcard"]):
                    bi_checks = gr.CheckboxGroup(
                        label="2. Analítica de Datos (BI)",
                        choices=_BI_CHOICES,
                        value=["instant_executive_bi"],
                    )
            with gr.Row():
                with gr.Column(elem_classes=["wb-subcard"]):
                    ds_checks = gr.CheckboxGroup(
                        label="3. Ciencia de Datos",
                        choices=_DS_CHOICES,
                        value=["business_forecast"],
                    )
                with gr.Column(elem_classes=["wb-subcard"]):
                    swe_checks = gr.CheckboxGroup(
                        label="4. Ingeniería de Software",
                        choices=_SWE_CHOICES,
                        value=["requirements_studio"],
                    )

            publish_btn = gr.Button("Publicar App del Cliente →", variant="primary", size="lg")
            publish_status_md = gr.Markdown()

        def _on_recommend(
            need_txt: str, request: gr.Request
        ) -> tuple[list[str], list[str], list[str], list[str], str]:
            ids, msg = ctrl.recommend_workspace_recipes(
                _auth_from_gradio_request(request), need_text=need_txt
            )
            if not ids:
                return (
                    ["data_health_cleaner"],
                    ["instant_executive_bi"],
                    ["business_forecast"],
                    ["requirements_studio"],
                    msg,
                )
            de_set = {v for _l, v in _DE_CHOICES}
            bi_set = {v for _l, v in _BI_CHOICES}
            ds_set = {v for _l, v in _DS_CHOICES}
            swe_set = {v for _l, v in _SWE_CHOICES}
            return (
                [i for i in ids if i in de_set],
                [i for i in ids if i in bi_set],
                [i for i in ids if i in ds_set],
                [i for i in ids if i in swe_set],
                msg,
            )

        def _on_publish(
            a_title: str,
            c_name: str,
            sect: str,
            tag: str,
            color: str,
            logo_path: str | None,
            need_txt: str,
            de_sel: list[str],
            bi_sel: list[str],
            ds_sel: list[str],
            swe_sel: list[str],
            request: gr.Request,
        ) -> tuple[str, str]:
            logo_name: str | None = None
            logo_bytes: bytes | None = None
            if logo_path:
                p = Path(logo_path)
                logo_name = p.name
                logo_bytes = p.read_bytes()
            combined = [*(de_sel or []), *(bi_sel or []), *(ds_sel or []), *(swe_sel or [])]
            return ctrl.publish_client_workspace(
                _auth_from_gradio_request(request),
                app_title=a_title,
                client_name=c_name,
                tagline=tag,
                sector=sect,
                business_goal=need_txt,
                color_principal=color,
                active_recipes=combined,
                logo_filename=logo_name,
                logo_bytes=logo_bytes,
            )

        recommend_btn.click(
            _on_recommend,
            inputs=[need_in],
            outputs=[de_checks, bi_checks, ds_checks, swe_checks, recommend_md],
        )
        publish_btn.click(
            _on_publish,
            inputs=[
                app_title_in,
                client_name_in,
                sector_in,
                tagline_in,
                color_in,
                logo_in,
                need_in,
                de_checks,
                bi_checks,
                ds_checks,
                swe_checks,
            ],
            outputs=[publish_status_md, brand_preview_html],
        )

    return demo
