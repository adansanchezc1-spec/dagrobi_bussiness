"""Estudio Gradio v1 (bi-studio): menú guiado, chat, mapeo asistido y reporte de calidad."""

from __future__ import annotations

import base64
import html
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

try:
    import gradio as gr  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    gr = None  # type: ignore[assignment]

from src.bi_studio.api_client import BiStudioApiClient, BiStudioApiError, StudioAuthContext

_SAFE_LOGO_MIME: dict[str, str] = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
}
_SVG_DANGEROUS_RE = re.compile(
    r"<script|javascript:|onload=|onerror=|<!ENTITY", re.IGNORECASE
)
_MAX_INLINE_LOGO_BYTES = 250 * 1024


def _encode_safe_logo_data_uri(filename: str, raw_bytes: bytes) -> str:
    """Valida y codifica un logo en data URI seguro sin acoplar bi-studio al backend."""
    lower = filename.strip().lower()
    ext = next((c for c in _SAFE_LOGO_MIME if lower.endswith(c)), "")
    if not ext:
        raise ValueError("Formato de logo no soportado. Usa PNG, JPG, WEBP o SVG.")
    if not raw_bytes:
        raise ValueError("El archivo de logo está vacío.")
    if len(raw_bytes) > _MAX_INLINE_LOGO_BYTES:
        raise ValueError("El logo supera el límite permitido de 250 KiB.")
    if ext == ".svg" and _SVG_DANGEROUS_RE.search(raw_bytes.decode("utf-8", errors="replace")):
        raise ValueError("SVG rechazado por contener script o entidad peligrosa.")
    return f"data:{_SAFE_LOGO_MIME[ext]};base64,{base64.b64encode(raw_bytes).decode('ascii')}"


_STAGE_LABELS: dict[str, str] = {
    "abstract": "App Abstracta",
    "bi": "Sistema BI",
    "data_science": "Ciencia de Datos",
    "full": "Suite Completa",
}

_WIZARD_STEPS: tuple[tuple[int, str, str], ...] = (
    (0, "1. Identidad", "Marca, logo y modo"),
    (1, "2. Tu Negocio", "Áreas y KPIs BI"),
    (2, "3. Tus Datos", "Carga, mapeo y calidad"),
    (3, "4. Ciencia de Datos", "EDA y modelos ML"),
    (4, "5. Tablero y Reportes", "Ajustes y PDF/HTML"),
)

_STUDIO_LIGHT_CSS = """
html, body, .gradio-container {
    background: #F8FAFC !important;
    color: #0F172A !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}
.gradio-container {
    max-width: 1120px !important;
    margin: 0 auto !important;
    padding: 20px 24px 48px !important;
}
.ux-card {
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important;
    padding: 20px 22px !important;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05) !important;
    margin-bottom: 14px !important;
}
.ux-step-intro {
    background: #F1F5F9;
    border-left: 4px solid #0B6B4F;
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 14px;
    color: #1E293B;
    font-size: 0.94rem;
    line-height: 1.5;
}
.ux-cta-box {
    background: #ECFDF5;
    border: 1px solid #A7F3D0;
    border-radius: 12px;
    padding: 16px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
}
.ux-cta-btn {
    display: inline-block;
    background: #0B6B4F;
    color: #FFFFFF !important;
    text-decoration: none !important;
    font-weight: 600;
    padding: 10px 18px;
    border-radius: 8px;
    white-space: nowrap;
}
.ux-cta-btn:hover { background: #09563F; }
.tabs > .tab-nav {
    border-bottom: 1px solid #E2E8F0 !important;
    gap: 6px !important;
    margin-bottom: 16px !important;
}
.tabs > .tab-nav > button {
    background: #FFFFFF !important;
    color: #475569 !important;
    border: 1px solid #E2E8F0 !important;
    border-bottom: none !important;
    border-radius: 10px 10px 0 0 !important;
    padding: 10px 16px !important;
    font-weight: 600 !important;
}
.tabs > .tab-nav > button.selected {
    background: #ECFDF5 !important;
    color: #065F46 !important;
    border-color: #A7F3D0 !important;
}
footer { display: none !important; }
"""


def render_stepper_html(active_step: int = 0) -> str:
    """Barra visual de progreso paso a paso (Heurística #1 de Nielsen: visibilidad de estado)."""
    items: list[str] = []
    for idx, title, subtitle in _WIZARD_STEPS:
        if idx < active_step:
            bg, border, text_c, badge_bg = "#ECFDF5", "#A7F3D0", "#065F46", "#059669"
            mark = "✓"
        elif idx == active_step:
            bg, border, text_c, badge_bg = "#FFFFFF", "#0B6B4F", "#0F172A", "#0B6B4F"
            mark = str(idx + 1)
        else:
            bg, border, text_c, badge_bg = "#F8FAFC", "#E2E8F0", "#64748B", "#CBD5E1"
            mark = str(idx + 1)
        items.append(
            f"<div style='flex:1;min-width:155px;background:{bg};border:1.5px solid {border};"
            f"border-radius:10px;padding:10px 12px;display:flex;align-items:center;gap:10px;'>"
            f"<div style='width:26px;height:26px;border-radius:999px;background:{badge_bg};"
            f"color:#FFFFFF;font-weight:700;font-size:0.82rem;display:flex;align-items:center;"
            f"justify-content:center;flex-shrink:0;'>{mark}</div>"
            f"<div><div style='font-size:0.86rem;font-weight:700;color:{text_c};'>"
            f"{html.escape(title)}</div>"
            f"<div style='font-size:0.75rem;color:#64748B;'>{html.escape(subtitle)}</div>"
            f"</div></div>"
        )
    return (
        "<div style='display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 14px;'>"
        + "".join(items)
        + "</div>"
    )


def render_brand_preview_html(
    *,
    app_title: str,
    tagline: str | None,
    color_principal: str,
    color_secundario: str,
    logo_data_uri: str | None = None,
    platform_stage: str = "abstract",
) -> str:
    """Encabezado blanco y limpio con identidad del cliente y acceso directo a Streamlit."""
    safe_title = html.escape(app_title or "Mi Plataforma Analítica")
    safe_tag = html.escape(tagline or "Empieza simple y evoluciona hacia BI y Ciencia de Datos")
    safe_primary = html.escape(color_principal)
    safe_secondary = html.escape(color_secundario)
    safe_stage = html.escape(_STAGE_LABELS.get(platform_stage, platform_stage.upper()))
    logo_img = (
        f"<img src='{html.escape(logo_data_uri)}' alt='Logo' "
        "style='height:46px;width:auto;border-radius:8px;border:1px solid #E2E8F0;"
        "background:#FFFFFF;padding:4px;' />"
        if logo_data_uri
        else (
            f"<div style='width:44px;height:44px;border-radius:10px;background:{safe_primary};"
            "color:#FFFFFF;font-weight:800;font-size:1.1rem;display:flex;align-items:center;"
            f"justify-content:center;flex-shrink:0;'>{safe_title[:2].upper()}</div>"
        )
    )
    return (
        "<div style='display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;"
        "gap:14px;padding:16px 20px;border-radius:14px;background:#FFFFFF;"
        f"border:1px solid #E2E8F0;border-left:6px solid {safe_primary};"
        "box-shadow:0 1px 3px rgba(15,23,42,0.06);'>"
        "<div style='display:flex;align-items:center;gap:14px;'>"
        f"{logo_img}"
        f"<div><div style='font-size:1.2rem;font-weight:700;color:{safe_secondary};'>"
        f"{safe_title} "
        f"<span style='font-size:0.72rem;background:{safe_primary};color:#FFFFFF;"
        f"padding:3px 10px;border-radius:999px;margin-left:8px;vertical-align:middle;'>"
        f"{safe_stage}</span></div>"
        f"<div style='font-size:0.88rem;color:#475569;margin-top:2px;'>{safe_tag}</div>"
        "</div></div>"
        "<a href='/bi/dash/' target='_blank' "
        f"style='background:{safe_primary};color:#FFFFFF;text-decoration:none;font-weight:600;"
        "font-size:0.88rem;padding:9px 16px;border-radius:8px;white-space:nowrap;'>"
        "Abrir mi Tablero Streamlit ↗</a>"
        "</div>"
    )


def format_eda_markdown(report: dict[str, Any]) -> str:
    """Formatea un DataScienceEdaReport en Markdown auditable para Gradio."""
    lines = [
        f"### EDA Automático · `{report.get('dataset_name', 'dataset')}`",
        (
            f"- Filas: `{report.get('row_count', 0)}` · "
            f"Columnas: `{report.get('column_count', 0)}` · "
            f"Duplicados: `{report.get('duplicate_rows', 0)}` · "
            f"Nulos totales: `{report.get('missing_pct', 0)}%`"
        ),
        f"- Numéricas: `{', '.join(report.get('numeric_columns') or []) or 'ninguna'}`",
        f"- Categóricas: `{', '.join(report.get('categorical_columns') or []) or 'ninguna'}`",
    ]
    warnings = report.get("warnings") or []
    for warn in warnings:
        lines.append(f"- **Advertencia**: {warn}")

    num_summary = report.get("numeric_summary") or []
    if num_summary:
        lines.append("\n#### Resumen Numérico")
        for col in num_summary[:10]:
            lines.append(
                f"- `{col['column']}`: media=`{col['mean']}`, std=`{col['std']}`, "
                f"min=`{col['min']}`, mediana=`{col['median']}`, max=`{col['max']}` "
                f"(nulos={col['missing']})"
            )

    corrs = report.get("top_correlations") or []
    if corrs:
        lines.append("\n#### Correlaciones Pearson Significativas (`|r| >= 0.30`)")
        for pair in corrs[:8]:
            lines.append(
                f"- `{pair['column_a']}` ↔ `{pair['column_b']}`: "
                f"r=`{pair['pearson_r']}` (p=`{pair['p_value']}`, n=`{pair['n']}`)"
            )
    return "\n".join(lines)


def format_ds_experiment_markdown(result: dict[str, Any], *, promoted: bool) -> str:
    """Formatea un DataScienceExperimentResult en Markdown claro y trazable."""
    status_val = str(result.get("status", "insufficient_data")).upper()
    if status_val != "COMPLETED":
        return (
            f"### Experimento DS (`{result.get('task')}`) · Estado: **DATOS INSUFICIENTES**\n"
            f"- Motivo: {result.get('reason') or 'Muestra insuficiente.'}\n"
            f"- Registros válidos: `{result.get('sample_size', 0)}`"
        )
    metrics = result.get("metrics") or {}
    metrics_str = " · ".join(f"**{k}**: `{v}`" for k, v in metrics.items())
    promo_str = (
        "Promovido automáticamente al tablero Streamlit (`/bi/dash/`)."
        if promoted
        else "Ejecutado solo en laboratorio (no promovido al tablero)."
    )
    lines = [
        (
            f"### Experimento DS · `{result.get('task')}` · "
            f"Modelo ganador: **{result.get('winner_model')}**"
        ),
        f"- Dataset: `{result.get('dataset_name')}` · Muestra: `n={result.get('sample_size')}`",
        f"- Métricas: {metrics_str}",
        f"- Estado en BI: {promo_str}",
    ]
    importances = result.get("feature_importances") or []
    if importances:
        lines.append("\n#### Importancia de Variables")
        for item in importances[:8]:
            lines.append(f"- `{item['feature']}`: `{item['importance']}`")
    if result.get("methodology_notes"):
        lines.append(f"\n> {result['methodology_notes']}")
    return "\n".join(lines)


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

    def propose_nl_customization(
        self,
        auth: StudioAuthContext,
        *,
        instruction: str,
        period: str = "acumulado",
    ) -> tuple[dict[str, Any] | None, str]:
        try:
            proposal = self._api.propose_nl_patch(auth, instruction=instruction, period=period)
        except BiStudioApiError as error:
            return None, f"Error proponiendo cambio ({error.status_code}): {error.detail}"
        patch = proposal.get("patch") or {}
        changes = "\n".join(f"- `{c}`" for c in proposal.get("preview_changes") or [])
        md = (
            f"### Propuesta de Parche Declarativo (`SpecPatch`)\n"
            f"- Motivo: **{patch.get('reason', '-')}**\n"
            f"- Requiere aprobación humana: `{proposal.get('requires_human_approval', True)}`\n"
            f"- Cambios:\n{changes}\n\n"
            f"```json\n{json.dumps(patch, indent=2, ensure_ascii=False)}\n```"
        )
        return patch, md

    def confirm_nl_customization(
        self,
        auth: StudioAuthContext,
        *,
        patch: dict[str, Any] | None,
        period: str = "acumulado",
    ) -> str:
        if not patch:
            return "Genera primero una propuesta de personalización antes de confirmar."
        try:
            updated = self._api.apply_dashboard_patch(
                auth, patch=patch, approved_by_human=True, period=period
            )
        except BiStudioApiError as error:
            return f"Error aplicando parche ({error.status_code}): {error.detail}"
        return (
            f"Tablero actualizado a `spec_version={updated.get('spec_version')}` · "
            f"Período `{updated.get('period')}` · Perfil `{updated.get('perfil')}`."
        )

    def export_executive_report(
        self,
        auth: StudioAuthContext,
        *,
        report_format: str = "pdf",
        period: str = "acumulado",
    ) -> str:
        raw = self._api.export_report(auth, report_format=report_format, period=period)
        ext = "pdf" if report_format == "pdf" else "html"
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}")
        tmp.write(raw)
        tmp.flush()
        tmp.close()
        return tmp.name

    def save_identity_and_platform(
        self,
        auth: StudioAuthContext,
        *,
        app_title: str,
        tagline: str,
        company_name: str,
        sector: str,
        color_principal: str,
        color_secundario: str,
        color_fondo: str,
        theme_mode: str,
        platform_stage: str,
        enabled_modules: list[str],
        custom_modules_text: str,
        logo_filename: str | None = None,
        logo_bytes: bytes | None = None,
    ) -> tuple[str, str]:
        logo_uri: str | None = None
        if logo_filename and logo_bytes:
            try:
                logo_uri = _encode_safe_logo_data_uri(logo_filename, logo_bytes)
            except ValueError as err:
                return f"Logo rechazado: {err}", ""

        custom_modules: list[dict[str, Any]] = []
        for raw_line in (custom_modules_text or "").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            parts = [p.strip() for p in line.split("|")]
            slug = parts[0].lower().replace(" ", "_")
            title = parts[1] if len(parts) > 1 and parts[1] else slug.title()
            desc = parts[2] if len(parts) > 2 else ""
            custom_modules.append(
                {"slug": slug, "title": title, "description": desc, "enabled": True}
            )

        branding: dict[str, Any] = {
            "app_title": app_title.strip() or None,
            "tagline": tagline.strip() or None,
            "logo": logo_filename or None,
            "logo_data_uri": logo_uri,
            "color_principal": color_principal.strip() or "#0B6B4F",
            "color_secundario": color_secundario.strip() or "#0F172A",
            "color_fondo": color_fondo.strip() or "#F8FAFC",
            "theme_mode": theme_mode or "light",
        }
        payload: dict[str, Any] = {
            "company_name": company_name.strip() or None,
            "sector": sector.strip() or None,
            "platform_stage": platform_stage or "abstract",
            "enabled_modules": list(enabled_modules or []),
            "custom_modules": custom_modules,
            "branding": branding,
        }
        try:
            res = self._api.save_branding(auth, payload)
        except BiStudioApiError as error:
            return f"Error guardando identidad ({error.status_code}): {error.detail}", ""

        spec = res.get("spec") or {}
        saved_brand = spec.get("branding") or branding
        preview = render_brand_preview_html(
            app_title=saved_brand.get("app_title") or spec.get("company_name") or "Mi Plataforma",
            tagline=saved_brand.get("tagline"),
            color_principal=saved_brand.get("color_principal", "#0B6B4F"),
            color_secundario=saved_brand.get("color_secundario", "#0F172A"),
            logo_data_uri=saved_brand.get("logo_data_uri"),
            platform_stage=str(spec.get("platform_stage", platform_stage)),
        )
        msg = (
            f"Identidad y plataforma guardadas (**v{spec.get('version', 1)}**, "
            f"etapa `{spec.get('platform_stage')}`). "
            "Abre `/bi/dash/` para ver el tablero con tu marca."
        )
        return msg, preview

    def run_eda_file(
        self,
        auth: StudioAuthContext,
        *,
        filename: str,
        content: bytes,
    ) -> tuple[str, list[str]]:
        try:
            report = self._api.run_ds_eda(auth, filename=filename, content=content)
        except BiStudioApiError as error:
            return f"Error ejecutando EDA ({error.status_code}): {error.detail}", []
        cols = list(report.get("numeric_columns") or []) + list(
            report.get("categorical_columns") or []
        )
        return format_eda_markdown(report), cols

    def run_ds_experiment_file(
        self,
        auth: StudioAuthContext,
        *,
        filename: str,
        content: bytes,
        task: str,
        target_column: str,
        feature_columns_text: str,
        time_column: str,
        n_clusters: int,
        forecast_horizon: int,
        promote_to_dashboard: bool,
    ) -> str:
        features = [c.strip() for c in (feature_columns_text or "").split(",") if c.strip()]
        try:
            res = self._api.run_ds_experiment(
                auth,
                filename=filename,
                content=content,
                task=task,
                target_column=target_column.strip() or None,
                feature_columns=features,
                time_column=time_column.strip() or None,
                n_clusters=int(n_clusters),
                forecast_horizon=int(forecast_horizon),
                promote_to_dashboard=promote_to_dashboard,
            )
        except BiStudioApiError as error:
            return f"Error en experimento DS ({error.status_code}): {error.detail}"
        exp = res.get("experiment") or {}
        return format_ds_experiment_markdown(exp, promoted=bool(res.get("promoted")))

    def recommend_workspace_recipes(
        self,
        auth: StudioAuthContext,
        *,
        need_text: str,
    ) -> tuple[list[str], str]:
        if not (need_text or "").strip():
            return [], "Describe brevemente qué necesita tu cliente para sugerir soluciones."
        try:
            res = self._api.recommend_solutions(auth, need_text=need_text)
        except BiStudioApiError as error:
            return [], f"No se pudo consultar el recomendador ({error.status_code}): {error.detail}"
        ids = list(res.get("recommended_ids") or [])
        names = [str(r.get("title", "")) for r in (res.get("recipes") or [])]
        summary = (
            "Soluciones recomendadas y marcadas automáticamente: **"
            + "**, **".join(names)
            + "**."
            if names
            else "No se encontraron coincidencias; elige las recetas manualmente abajo."
        )
        return ids, summary

    def publish_client_workspace(
        self,
        auth: StudioAuthContext,
        *,
        app_title: str,
        client_name: str,
        tagline: str,
        sector: str,
        business_goal: str,
        color_principal: str,
        active_recipes: list[str],
        logo_filename: str | None = None,
        logo_bytes: bytes | None = None,
    ) -> tuple[str, str]:
        if not active_recipes:
            return "Activa al menos una solución antes de publicar la app del cliente.", ""
        logo_uri: str | None = None
        if logo_filename and logo_bytes:
            try:
                logo_uri = _encode_safe_logo_data_uri(logo_filename, logo_bytes)
            except ValueError as err:
                return f"Logo rechazado: {err}", ""

        payload = {
            "client_name": client_name.strip() or app_title.strip() or "Mi Cliente",
            "sector": sector.strip() or "general",
            "business_goal": business_goal.strip(),
            "active_recipes": list(active_recipes),
            "branding": {
                "app_title": app_title.strip() or client_name.strip() or "Mi App Analítica",
                "tagline": tagline.strip() or None,
                "logo": logo_filename or None,
                "logo_data_uri": logo_uri,
                "color_principal": color_principal.strip() or "#0B6B4F",
                "color_secundario": "#0F172A",
                "color_fondo": "#F8FAFC",
                "theme_mode": "light",
            },
        }
        try:
            res = self._api.save_client_workspace(auth, payload)
        except BiStudioApiError as error:
            return f"Error publicando la app ({error.status_code}): {error.detail}", ""

        ws = res.get("workspace") or {}
        brand = ws.get("branding") or payload["branding"]
        preview = render_brand_preview_html(
            app_title=brand.get("app_title") or ws.get("client_name") or "Mi App",
            tagline=brand.get("tagline"),
            color_principal=brand.get("color_principal", "#0B6B4F"),
            color_secundario=brand.get("color_secundario", "#0F172A"),
            logo_data_uri=brand.get("logo_data_uri"),
            platform_stage=f"{len(ws.get('active_recipes') or active_recipes)} soluciones",
        )
        msg = (
            f"App publicada para **{ws.get('client_name')}** con "
            f"**{len(ws.get('active_recipes') or active_recipes)} soluciones activas**. "
            "Ya puedes abrirla en [App del Cliente Streamlit](/bi/dash/)."
        )
        return msg, preview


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
    from src.bi_studio.ui_blocks import build_guided_studio_blocks

    return build_guided_studio_blocks(controller)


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
