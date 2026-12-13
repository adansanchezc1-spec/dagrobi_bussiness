"""Estudio Gradio v1 (bi-studio): menú guiado, chat, mapeo asistido y reporte de calidad."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any

from src.bi_studio.api_client import BiStudioApiClient, BiStudioApiError, StudioAuthContext


def format_quality_markdown(report: dict[str, Any], persisted_rows: int | None = None) -> str:
    """Formatea un DataQualityReport en Markdown auditable para la interfaz de Estudio."""
    status_val = str(report.get("status", "unknown")).upper()
    score = report.get("score", 0)
    lines = [
        f"### Reporte de Calidad DAMA-BOK · Estado: **{status_val}** (`{score}/100`)",
        (
            f"- Dominio: `{report.get('domain')}` · Filas: `{report.get('row_count')}` · "
            f"Columnas: `{report.get('column_count')}` · "
            f"Duplicados: `{report.get('duplicate_rows')}`"
        ),
    ]
    if persisted_rows is not None:
        lines.append(f"- Registros canónicos persistidos (PII seudonimizado): `{persisted_rows}`")
    if report.get("blocked_reason"):
        lines.append(f"- **BLOQUEADO**: {report['blocked_reason']}")

    acc = report.get("accounting_check") or {}
    if acc.get("checked"):
        de_label = "CUADRADA" if acc.get("double_entry_balanced") else "DESCUADRADA"
        lines.append(
            f"- **Partida doble**: `{de_label}` "
            f"(Débitos={acc.get('total_debits_cop')} · Créditos={acc.get('total_credits_cop')})"
        )
        if acc.get("accounting_equation_balanced") is not None:
            eq_label = "CUADRADA" if acc.get("accounting_equation_balanced") else "DESCUADRADA"
            diff_val = acc.get("equation_diff_cop")
            lines.append(f"- **Ecuación patrimonial**: `{eq_label}` (diferencia={diff_val})")

    issues = report.get("issues") or []
    if issues:
        lines.append("\n#### Hallazgos")
        for issue in issues[:25]:
            lines.append(
                f"- **[{str(issue.get('severity')).upper()}]** ({issue.get('dimension')}) "
                f"`{issue.get('column') or 'general'}`: {issue.get('message')}"
            )
    else:
        lines.append("\nSin hallazgos críticos ni advertencias.")

    if report.get("disclaimer"):
        lines.append(f"\n> {report['disclaimer']}")
    return "\n".join(lines)


class StudioController:
    """Controlador puro del Estudio Gradio desacoplado de la librería UI."""

    def __init__(self, api_client: BiStudioApiClient | None = None) -> None:
        self._api = api_client or BiStudioApiClient()

    def save_spec_form(
        self,
        auth: StudioAuthContext,
        *,
        company_name: str,
        sector: str,
        company_size: str,
        areas: list[str],
        objectives_text: str,
        kpis_text: str,
        llm_enabled: bool = True,
    ) -> str:
        payload = {
            "company_name": company_name,
            "sector": sector,
            "company_size": company_size,
            "areas": areas,
            "objectives": [line.strip() for line in objectives_text.splitlines() if line.strip()],
            "priority_kpis": [k.strip() for k in kpis_text.split(",") if k.strip()],
            "llm_enabled": llm_enabled,
            "min_aggregation_n": 5,
        }
        try:
            res = self._api.save_spec(auth, payload)
        except BiStudioApiError as error:
            return f"Error guardando ficha ({error.status_code}): {error.detail}"
        spec = res.get("spec", {})
        return (
            f"Ficha **ClientSpec v{spec.get('version')}** guardada para "
            f"**{spec.get('company_name')}** (`hash={str(res.get('spec_hash', ''))[:12]}...`)."
        )

    def onboarding_chat_step(
        self,
        auth: StudioAuthContext,
        *,
        message: str,
        history: list[tuple[str, str]] | None,
        draft: dict[str, Any] | None,
    ) -> tuple[list[tuple[str, str]], dict[str, Any], str]:
        chat_hist = list(history or [])
        if not message.strip():
            return chat_hist, dict(draft or {}), "Escribe un mensaje para continuar."
        try:
            res = self._api.onboarding_chat(
                auth,
                message=message,
                current_draft=dict(draft or {}),
            )
        except BiStudioApiError as error:
            chat_hist.append((message, f"Error ({error.status_code}): {error.detail}"))
            return chat_hist, dict(draft or {}), error.detail
        reply = str(res.get("reply") or "")
        new_draft = dict(res.get("draft") or {})
        chat_hist.append((message, reply))
        return chat_hist, new_draft, reply

    def prepare_template_file(
        self,
        auth: StudioAuthContext,
        *,
        domain: str,
        file_format: str = "csv",
    ) -> str:
        content = self._api.download_template(auth, domain=domain, file_format=file_format)
        out_dir = Path(tempfile.gettempdir()) / "dagrobi_templates"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"plantilla_{domain}.{file_format}"
        out_path.write_bytes(content)
        return str(out_path)

    def upload_file_and_propose(
        self,
        auth: StudioAuthContext,
        *,
        domain: str,
        filename: str,
        content: bytes,
    ) -> tuple[int | None, list[list[Any]], str, str]:
        try:
            res = self._api.upload_file(auth, domain=domain, filename=filename, content=content)
        except BiStudioApiError as error:
            return None, [], f"Error en carga ({error.status_code}): {error.detail}", ""

        proposal = res.get("mapping_proposal") or {}
        table_rows: list[list[Any]] = []
        for item in proposal.get("items", []):
            table_rows.append(
                [
                    item.get("source_column"),
                    item.get("canonical_field") or "",
                    item.get("confidence"),
                    bool(item.get("pii_flag")),
                    bool(not item.get("requires_confirmation")),
                    item.get("justification"),
                ]
            )
        missing_req = proposal.get("missing_required_fields") or "ninguno"
        summary = (
            f"Fuente **#{res.get('source_id')}** (`{res.get('name')}`) cargada: "
            f"`{res.get('row_count')}` filas, `{res.get('column_count')}` columnas. "
            f"Campos obligatorios faltantes: `{missing_req}`."
        )
        quality_md = format_quality_markdown(res.get("preliminary_quality") or {})
        return int(res["source_id"]), table_rows, summary, quality_md

    def confirm_mapping_rows(
        self,
        auth: StudioAuthContext,
        *,
        source_id: int | None,
        domain: str,
        table_rows: list[list[Any]],
    ) -> str:
        if not source_id:
            return "Primero sube o selecciona una fuente de datos válida."
        items: list[dict[str, Any]] = []
        for row in table_rows:
            if not row or not str(row[0]).strip():
                continue
            target = str(row[1]).strip() if len(row) > 1 and row[1] else None
            confirmed = bool(row[4]) if len(row) > 4 else bool(target)
            items.append(
                {
                    "source_column": str(row[0]).strip(),
                    "canonical_field": target or None,
                    "confirmed": bool(confirmed and target),
                }
            )
        try:
            res = self._api.confirm_mapping(
                auth,
                source_id=int(source_id),
                domain=domain,
                items=items,
            )
        except BiStudioApiError as error:
            return f"Error confirmando mapeo ({error.status_code}): {error.detail}"
        return format_quality_markdown(
            res.get("quality_report") or {},
            persisted_rows=res.get("persisted_rows"),
        )


def _auth_from_gradio_request(request: Any) -> StudioAuthContext:
    if request is None:
        return StudioAuthContext()
    cookies = getattr(request, "cookies", {}) or {}
    headers = getattr(request, "headers", {}) or {}
    cookie_val = cookies.get("dagrobi_bi")
    auth_header = headers.get("authorization") or headers.get("Authorization") or ""
    bearer = auth_header[7:].strip() if auth_header.lower().startswith("bearer ") else None
    return StudioAuthContext(session_cookie=cookie_val, bearer_token=bearer)


def build_studio_blocks(controller: StudioController | None = None) -> Any:
    """Construye la aplicación Gradio v1 de BI Empresarial."""
    import gradio as gr  # type: ignore[import-not-found]

    ctrl = controller or StudioController()

    with gr.Blocks(title="DagroBI · Estudio BI Empresarial") as demo:
        gr.Markdown(
            "# DagroBI · Estudio BI Empresarial (v1)\n"
            "Configura tu ficha técnica, descarga plantillas, carga tus datos y confirma el mapeo."
        )
        draft_state = gr.State({})
        source_id_state = gr.State(None)

        with gr.Tab("1. Ficha Técnica (ClientSpec)"):
            with gr.Row():
                with gr.Column(scale=1):
                    company_in = gr.Textbox(label="Nombre de la empresa")
                    sector_in = gr.Textbox(label="Sector", value="agroindustria")
                    size_in = gr.Dropdown(
                        label="Tamaño",
                        choices=["micro", "pequena", "mediana", "grande"],
                        value="mediana",
                    )
                    areas_in = gr.CheckboxGroup(
                        label="Áreas prioritarias",
                        choices=["finanzas", "contabilidad", "talento_humano"],
                        value=["finanzas", "contabilidad"],
                    )
                    objectives_in = gr.Textbox(
                        label="Objetivos (uno por línea)", lines=3
                    )
                    kpis_in = gr.Textbox(
                        label="KPIs prioritarios (separados por coma)",
                        value="margen_ebitda, razon_corriente, rotacion_personal",
                    )
                    llm_in = gr.Checkbox(
                        label="Habilitar asistencia LLM (solo metadatos)",
                        value=True,
                    )
                    save_spec_btn = gr.Button("Guardar Ficha Técnica", variant="primary")
                    spec_status = gr.Markdown()
                with gr.Column(scale=1):
                    chatbot = gr.Chatbot(label="Asistente guiado de configuración")
                    chat_msg = gr.Textbox(label="Describe tu empresa, áreas y objetivos")
                    chat_btn = gr.Button("Enviar al asistente")

        with gr.Tab("2. Plantillas y Carga de Datos"):
            domain_in = gr.Dropdown(
                label="Dominio de negocio",
                choices=["finanzas", "contabilidad", "talento_humano"],
                value="contabilidad",
            )
            with gr.Row():
                tpl_fmt = gr.Radio(["csv", "xlsx"], value="csv", label="Formato de plantilla")
                tpl_btn = gr.Button("Descargar plantilla")
                tpl_file = gr.File(label="Plantilla generada")
            file_in = gr.File(label="Subir archivo CSV o XLSX (máx. 10 MB)", type="filepath")
            upload_btn = gr.Button("Analizar y proponer mapeo", variant="primary")
            upload_summary = gr.Markdown()

        with gr.Tab("3. Mapeo Asistido (Confirmación Humana)"):
            mapping_df = gr.Dataframe(
                headers=[
                    "Columna Origen",
                    "Campo Canónico",
                    "Confianza",
                    "PII",
                    "Confirmado",
                    "Justificación",
                ],
                datatype=["str", "str", "number", "bool", "bool", "str"],
                interactive=True,
                label="Revisa y confirma columnas (confianza < 0.75 requiere revisión)",
            )
            confirm_btn = gr.Button("Confirmar mapeo y validar calidad", variant="primary")

        with gr.Tab("4. Reporte de Calidad y Cuadre"):
            quality_md = gr.Markdown("Sube un archivo para generar el perfil y reporte DAMA-BOK.")

        def _on_save_spec(
            c_name: str,
            sect: str,
            sz: str,
            ars: list[str],
            objs: str,
            kps: str,
            use_llm: bool,
            request: gr.Request,
        ) -> str:
            return ctrl.save_spec_form(
                _auth_from_gradio_request(request),
                company_name=c_name,
                sector=sect,
                company_size=sz,
                areas=ars,
                objectives_text=objs,
                kpis_text=kps,
                llm_enabled=use_llm,
            )

        def _on_chat(
            msg: str,
            hist: list[tuple[str, str]],
            dr: dict[str, Any],
            request: gr.Request,
        ) -> tuple[list[tuple[str, str]], dict[str, Any], str]:
            new_hist, new_dr, _ = ctrl.onboarding_chat_step(
                _auth_from_gradio_request(request),
                message=msg,
                history=hist,
                draft=dr,
            )
            return new_hist, new_dr, ""

        def _on_template(dom: str, fmt: str, request: gr.Request) -> str:
            return ctrl.prepare_template_file(
                _auth_from_gradio_request(request), domain=dom, file_format=fmt
            )

        def _on_upload(
            dom: str, filepath: str | None, request: gr.Request
        ) -> tuple[int | None, list[list[Any]], str, str]:
            if not filepath:
                return None, [], "Selecciona un archivo .csv o .xlsx.", ""
            path = Path(filepath)
            return ctrl.upload_file_and_propose(
                _auth_from_gradio_request(request),
                domain=dom,
                filename=path.name,
                content=path.read_bytes(),
            )

        def _on_confirm(
            sid: int | None,
            dom: str,
            rows: Any,
            request: gr.Request,
        ) -> str:
            raw_rows = rows.values.tolist() if hasattr(rows, "values") else list(rows or [])
            return ctrl.confirm_mapping_rows(
                _auth_from_gradio_request(request),
                source_id=sid,
                domain=dom,
                table_rows=raw_rows,
            )

        save_spec_btn.click(
            _on_save_spec,
            inputs=[company_in, sector_in, size_in, areas_in, objectives_in, kpis_in, llm_in],
            outputs=[spec_status],
        )
        chat_btn.click(
            _on_chat,
            inputs=[chat_msg, chatbot, draft_state],
            outputs=[chatbot, draft_state, chat_msg],
        )
        tpl_btn.click(_on_template, inputs=[domain_in, tpl_fmt], outputs=[tpl_file])
        upload_btn.click(
            _on_upload,
            inputs=[domain_in, file_in],
            outputs=[source_id_state, mapping_df, upload_summary, quality_md],
        )
        confirm_btn.click(
            _on_confirm,
            inputs=[source_id_state, domain_in, mapping_df],
            outputs=[quality_md],
        )

    return demo


def main() -> None:
    """Punto de entrada del servicio bi-studio detrás de Nginx."""
    app_blocks = build_studio_blocks()
    app_blocks.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", "7860")),
        root_path=os.getenv("BI_STUDIO_ROOT_PATH", "/bi/studio"),
    )


if __name__ == "__main__":  # pragma: no cover
    main()
