"""Document Editor Repository & Word (.docx) Rendering Adapter (Hexagonal Architecture).

Provides secure, path-traversal-proof CRUD over structured legal/commercial
documents for StatsolBI & DagroBI, renders publication-grade Word (.docx)
files using scripts/legal_docx_engine.py with the official StatsolBI visual kit,
and generates complete auditable Lead-Closing Document Packages (.zip + SHA-256).
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DOC_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{1,64}$")

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from legal_docx_engine import BrandAssets, build_docx_from_spec  # noqa: E402

TAX_CLAUSE_STANDARD = (
    "Régimen Tributario, Retenciones e IVA: El valor facturado corresponde al Valor Base Neto de los "
    "Servicios más el once por ciento (+11%) de impuestos de retención aplicables en Colombia (+10% "
    "Retención en la Fuente y +1% ReteICA Bogotá D.C.). StatsolBI & DagroBI (NIT 1019606600-1) actúa "
    "como No Responsable de IVA (tarifa IVA 0% — $0 COP) conforme al Art. 437 Par. 3 del Estatuto "
    "Tributario mientras su beneficio neto anual sin impuestos no exceda los $54.000.000 COP; únicamente "
    "si supera dicho umbral anual se aplicará IVA del 19%."
)

CATALOG_ORDER: tuple[str, ...] = (
    "carta-proyecto",
    "propuesta-comercial",
    "contrato-b2b",
    "orden-servicio-sow",
    "nda-mutuo",
    "dpa-ley-1581",
    "autorizacion-datos",
    "politica-ley-1581",
    "sla-tecnico",
    "acta-entrega",
    "contrato-saas-ia",
    "terminos-ia",
    "otrosi-modificatorio",
    "paz-y-salvo",
    "cesion-pi",
    "guia-tributaria",
)

DEFAULT_LEAD_CLOSE_DOCS: tuple[str, ...] = (
    "carta-proyecto",
    "contrato-b2b",
    "orden-servicio-sow",
    "propuesta-comercial",
    "nda-mutuo",
    "dpa-ley-1581",
    "autorizacion-datos",
    "politica-ley-1581",
    "sla-tecnico",
    "acta-entrega",
)

LEAD_DOC_FILE_PREFIX: dict[str, tuple[str, str]] = {
    "carta-proyecto": ("01_Carta_de_Proyecto_Project_Charter", "CHARTER"),
    "contrato-b2b": ("02_Contrato_Marco_Servicios_B2B", "CTR"),
    "orden-servicio-sow": ("03_Orden_de_Servicio_SOW", "SOW"),
    "propuesta-comercial": ("04_Propuesta_Comercial_Aprobada", "PROP"),
    "nda-mutuo": ("05_Acuerdo_Confidencialidad_NDA_Mutuo", "NDA"),
    "dpa-ley-1581": ("06_Contrato_Transmision_Datos_DPA_Ley1581", "DPA"),
    "autorizacion-datos": ("07_Autorizacion_Tratamiento_Datos_Ley1581", "AUT1581"),
    "politica-ley-1581": ("08_Politica_Tratamiento_Datos_Ley1581", "POL1581"),
    "sla-tecnico": ("09_Acuerdo_Nivel_Servicio_SLA", "SLA"),
    "acta-entrega": ("10_Acta_Entrega_y_Aceptacion_Final", "ACTA"),
    "contrato-saas-ia": ("11_Contrato_Suscripcion_SaaS_y_PanchaAI", "SAAS"),
    "terminos-ia": ("12_Terminos_y_Politica_IA_Responsable", "TCIA"),
    "otrosi-modificatorio": ("13_Otrosi_Modificatorio_Control_Cambios", "OTR"),
    "paz-y-salvo": ("14_Acuerdo_Terminacion_y_Paz_y_Salvo", "PAZ"),
}


def format_cop(amount: int | float) -> str:
    rounded = int(round(float(amount or 0)))
    formatted = f"{abs(rounded):,}".replace(",", ".")
    sign = "-" if rounded < 0 else ""
    return f"{sign}${formatted} COP"


def _parse_version_tuple(ver: Any) -> tuple[int, ...]:
    parts = re.findall(r"\d+", str(ver or "1.0"))
    return tuple(int(p) for p in parts) if parts else (1, 0)


def compute_lead_financials(
    valor_base_cop: float | int,
    descuento_pct: float = 0.0,
    excede_umbral_iva_54m: bool = False,
) -> dict[str, Any]:
    """Apply official StatsolBI & DagroBI billing formula:
    Subtotal Neto + 10% ReteFuente + 1% ReteICA (+ 19% IVA only if annual benefit > $54M COP).
    """
    base = max(0, int(round(float(valor_base_cop or 0))))
    disc = min(35.0, max(0.0, float(descuento_pct or 0.0)))
    neto = int(round(base * (1.0 - disc / 100.0)))
    retefuente_10 = int(round(neto * 0.10))
    reteica_1 = int(round(neto * 0.01))
    retenciones_11 = retefuente_10 + reteica_1
    iva = int(round(neto * 0.19)) if excede_umbral_iva_54m else 0
    total = neto + retenciones_11 + iva
    return {
        "valor_servicios_num": base,
        "descuento_pct_num": disc,
        "valor_neto_num": neto,
        "retefuente_10_num": retefuente_10,
        "reteica_1_num": reteica_1,
        "retenciones_11_num": retenciones_11,
        "iva_num": iva,
        "valor_total_num": total,
        "valor_servicios_cop": format_cop(base),
        "descuento_porcentaje": f"{disc:g}%",
        "valor_neto_cop": format_cop(neto),
        "retefuente_10_cop": format_cop(retefuente_10),
        "reteica_1_cop": format_cop(reteica_1),
        "impuestos_retenciones_11_cop": format_cop(retenciones_11),
        "iva_cop": (
            f"{format_cop(iva)} (19% Responsable IVA > $54M)"
            if excede_umbral_iva_54m
            else "$0 COP (0% — No Responsable de IVA <= $54.000.000 COP)"
        ),
        "valor_total_cop": format_cop(total),
    }


class DocumentEditorAdapter:
    """Port & Adapter for reading, editing, persisting, and rendering corporate Word documents."""

    def __init__(
        self,
        storage_dir: Path | None = None,
        assets: BrandAssets | None = None,
        seed_dir: Path | None = None,
    ) -> None:
        self.seed_dir = seed_dir or (REPO_ROOT / "Base" / "docs" / "10-legal" / "editable_templates")
        if storage_dir is not None:
            self.storage_dir = storage_dir
        else:
            env_docs_dir = os.getenv("HUB_DOCS_DIR", "").strip()
            if env_docs_dir:
                self.storage_dir = Path(env_docs_dir)
            else:
                auth_db = os.getenv("HUB_AUTH_DB_PATH", "").strip()
                if auth_db and Path(auth_db).parent.exists():
                    self.storage_dir = Path(auth_db).parent / "editable_templates"
                else:
                    self.storage_dir = self.seed_dir
        self.assets = assets or BrandAssets(
            logo_official=REPO_ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
            isotipo=REPO_ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
            wompi_qr=REPO_ROOT / "Base" / "social_networks" / "brand_assets" / "wompi-qr-pago.png",
        )
        self._ensure_seeded()

    def _ensure_seeded(self) -> None:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        if self.seed_dir.exists() and self.seed_dir.resolve() != self.storage_dir.resolve():
            for src in sorted(self.seed_dir.glob("*.json")):
                dst = self.storage_dir / src.name
                if not dst.exists():
                    dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
                    continue
                try:
                    src_data = json.loads(src.read_text(encoding="utf-8"))
                    dst_data = json.loads(dst.read_text(encoding="utf-8"))
                    src_ver = _parse_version_tuple(src_data.get("version"))
                    dst_ver = _parse_version_tuple(dst_data.get("version"))
                    updated_by = str(dst_data.get("updated_by") or "").strip().lower()
                    is_legacy_seed_author = updated_by in {"", "statsfirmco@gmail.com"}
                    if src_ver > dst_ver and is_legacy_seed_author:
                        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
                except Exception:
                    continue

    def _next_expediente_sequence(self, prefix: str = "EXP") -> str:
        year = datetime.now(timezone.utc).year
        seq_file = self.storage_dir / "_expediente_sequence.json"
        state: dict[str, int] = {}
        if seq_file.exists():
            try:
                state = json.loads(seq_file.read_text(encoding="utf-8"))
            except Exception:
                state = {}
        key = f"{prefix.upper()}-{year}"
        nxt = int(state.get(key, 0)) + 1
        state[key] = nxt
        seq_file.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
        return f"{key}-{nxt:04d}"

    def _resolve_safe_path(self, doc_id: str) -> Path:
        clean_id = str(doc_id or "").strip().lower()
        if not DOC_ID_PATTERN.match(clean_id):
            raise ValueError("Identificador de documento inválido.")
        target = (self.storage_dir / f"{clean_id}.json").resolve()
        root_resolved = self.storage_dir.resolve()
        if target.parent != root_resolved:
            raise ValueError("Acceso de ruta no permitido.")
        return target

    def list_documents(self) -> list[dict[str, Any]]:
        self._ensure_seeded()
        items: list[dict[str, Any]] = []
        order_index = {doc_id: idx for idx, doc_id in enumerate(CATALOG_ORDER)}
        for file_path in sorted(self.storage_dir.glob("*.json")):
            if file_path.name.startswith("_"):
                continue
            data = json.loads(file_path.read_text(encoding="utf-8"))
            items.append(
                {
                    "id": data["id"],
                    "group": data.get("group", "PAQUETE_CLIENTES"),
                    "code": data.get("code", ""),
                    "title": data.get("title", ""),
                    "subtitle": data.get("subtitle", ""),
                    "version": data.get("version", "3.0"),
                    "date": data.get("date", ""),
                    "category": data.get("category", ""),
                    "sections_count": len(data.get("sections") or []),
                    "updated_at": data.get("updated_at", ""),
                    "updated_by": data.get("updated_by", ""),
                }
            )
        items.sort(key=lambda d: (order_index.get(d["id"], 999), d["id"]))
        return items

    def get_document(self, doc_id: str) -> dict[str, Any]:
        self._ensure_seeded()
        path = self._resolve_safe_path(doc_id)
        if not path.exists():
            raise FileNotFoundError(f"Documento '{doc_id}' no encontrado.")
        return json.loads(path.read_text(encoding="utf-8"))

    def save_document(self, doc_id: str, payload: dict[str, Any], updated_by: str) -> dict[str, Any]:
        path = self._resolve_safe_path(doc_id)
        if not path.exists():
            raise FileNotFoundError(f"Documento '{doc_id}' no encontrado.")
        existing = json.loads(path.read_text(encoding="utf-8"))

        cleaned_sections: list[dict[str, Any]] = []
        for sec in payload.get("sections", existing.get("sections", [])):
            heading = str(sec.get("heading", "")).strip()
            body = str(sec.get("body", "")).strip()
            bullets = [str(b).strip() for b in (sec.get("bullets") or []) if str(b).strip()]
            table = sec.get("table")
            callout = sec.get("callout")
            if heading or body or bullets or table or callout:
                entry: dict[str, Any] = {"heading": heading, "body": body, "bullets": bullets}
                if isinstance(table, dict) and table.get("headers") and table.get("rows"):
                    entry["table"] = table
                if isinstance(callout, dict) and callout.get("body"):
                    entry["callout"] = callout
                cleaned_sections.append(entry)

        raw_vars = payload.get("variables", existing.get("variables", {}))
        cleaned_vars: dict[str, str] = {}
        if isinstance(raw_vars, dict):
            for k, v in raw_vars.items():
                key = str(k).strip()
                if key:
                    cleaned_vars[key] = str(v if v is not None else "").strip()[:800]

        updated = {
            **existing,
            "code": str(payload.get("code", existing.get("code", ""))).strip()[:40],
            "title": str(payload.get("title", existing.get("title", ""))).strip()[:200],
            "subtitle": str(payload.get("subtitle", existing.get("subtitle", ""))).strip()[:240],
            "version": str(payload.get("version", existing.get("version", "3.0"))).strip()[:20],
            "date": str(payload.get("date", existing.get("date", ""))).strip()[:40],
            "standards": str(payload.get("standards", existing.get("standards", ""))).strip()[:240],
            "include_wompi": bool(payload.get("include_wompi", existing.get("include_wompi", False))),
            "include_signatures": bool(payload.get("include_signatures", existing.get("include_signatures", True))),
            "left_party": str(payload.get("left_party", existing.get("left_party", "POR STATSOLBI & DAGROBI"))).strip()[:120],
            "right_party": str(payload.get("right_party", existing.get("right_party", "POR EL CLIENTE"))).strip()[:120],
            "variables": cleaned_vars,
            "sections": cleaned_sections,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "updated_by": updated_by,
        }
        path.write_text(json.dumps(updated, ensure_ascii=False, indent=2), encoding="utf-8")
        return updated

    @staticmethod
    def _apply_variables(obj: Any, values: dict[str, str]) -> Any:
        if isinstance(obj, str):
            def _repl(match: re.Match[str]) -> str:
                key = match.group(1)
                val = values.get(key, "")
                return val if val else match.group(0)
            return re.sub(r"\{\{([a-zA-Z0-9_]+)\}\}", _repl, obj)
        if isinstance(obj, list):
            return [DocumentEditorAdapter._apply_variables(item, values) for item in obj]
        if isinstance(obj, dict):
            return {
                k: (v if k == "variables" else DocumentEditorAdapter._apply_variables(v, values))
                for k, v in obj.items()
            }
        return obj

    def build_lead_variables(self, payload: dict[str, Any]) -> dict[str, str]:
        """Normalize a closed lead/deal payload into complete template variables + exact COP tax breakdown."""
        today_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        fecha_emision = str(payload.get("fecha_emision") or today_iso).strip() or today_iso
        deal_ref = str(payload.get("codigo_contable") or payload.get("deal_ref") or "").strip()
        if not deal_ref:
            deal_ref = self._next_expediente_sequence("CONT")

        unit_raw = str(payload.get("unidad_negocio") or payload.get("unit") or "StatsolBI").strip()
        unidad_negocio = "DagroBI" if unit_raw.upper() == "DAGROBI" else (
            "StatsolBI" if unit_raw.upper() == "STATSOLBI" else unit_raw
        )

        razon = str(payload.get("cliente_razon_social") or "").strip() or "Cliente Corporativo B2B"
        nit = str(payload.get("cliente_nit") or "").strip() or "Pendiente verificación RUT"
        ciudad = str(payload.get("cliente_ciudad") or "").strip() or "Bogotá D.C."
        direccion = str(payload.get("cliente_direccion") or "").strip() or ciudad
        rep = str(payload.get("cliente_representante") or "").strip() or f"Representante Legal — {razon}"
        cargo = str(payload.get("cliente_cargo") or "").strip() or "Representante Legal"
        doc_rep = str(payload.get("cliente_documento_rep") or "").strip() or nit
        correo = str(payload.get("cliente_correo") or "").strip() or "notificaciones@cliente.co"
        telefono = str(payload.get("cliente_telefono") or "").strip() or "Registrado en CRM"

        proyecto = str(payload.get("proyecto_nombre") or "").strip() or f"Proyecto {unidad_negocio} — {razon}"
        servicios = str(payload.get("servicios_codigos") or "").strip() or "S6 · Ingeniería de Software y Analítica BI"
        alcance = (
            str(payload.get("alcance_resumen") or "").strip()
            or f"Diseño, construcción, aseguramiento de calidad (QA/UAT), documentación técnica y despliegue de {servicios} para {razon}."
        )
        plazo = str(payload.get("plazo_semanas") or "").strip() or "6 semanas"

        fin = compute_lead_financials(
            valor_base_cop=float(payload.get("valor_base_cop") or 0),
            descuento_pct=float(payload.get("descuento_pct") or 0.0),
            excede_umbral_iva_54m=bool(payload.get("excede_umbral_iva_54m", False)),
        )

        ent1 = (
            str(payload.get("entregable_1") or "").strip()
            or f"Arquitectura técnica, modelo de datos y especificación aprobada ({proyecto})"
        )
        ent2 = (
            str(payload.get("entregable_2") or "").strip()
            or f"Solución funcional implementada y validada en pruebas de aceptación ({servicios})"
        )
        ent3 = (
            str(payload.get("entregable_3") or "").strip()
            or "Documentación técnica final, manual de operación y sesión de transferencia de conocimiento"
        )
        plan = str(payload.get("plan_contratado") or "").strip() or servicios

        return {
            "fecha_emision": fecha_emision,
            "codigo_contable": deal_ref,
            "unidad_negocio": unidad_negocio,
            "cliente_razon_social": razon,
            "cliente_nit": nit,
            "cliente_ciudad": ciudad,
            "cliente_direccion": direccion,
            "cliente_representante": rep,
            "cliente_cargo": cargo,
            "cliente_documento_rep": doc_rep,
            "cliente_correo": correo,
            "cliente_telefono": telefono,
            "proyecto_nombre": proyecto,
            "servicios_codigos": servicios,
            "alcance_resumen": alcance,
            "plazo_semanas": plazo,
            "valor_servicios_cop": fin["valor_servicios_cop"],
            "descuento_porcentaje": fin["descuento_porcentaje"],
            "valor_neto_cop": fin["valor_neto_cop"],
            "retefuente_10_cop": fin["retefuente_10_cop"],
            "reteica_1_cop": fin["reteica_1_cop"],
            "impuestos_retenciones_11_cop": fin["impuestos_retenciones_11_cop"],
            "iva_cop": fin["iva_cop"],
            "valor_total_cop": fin["valor_total_cop"],
            "entregable_1": ent1,
            "entregable_2": ent2,
            "entregable_3": ent3,
            "titular_nombre": str(payload.get("titular_nombre") or rep).strip(),
            "titular_documento": str(payload.get("titular_documento") or doc_rep).strip(),
            "plan_contratado": plan,
        }

    def render_docx(self, doc_id: str) -> tuple[str, bytes]:
        spec = self.get_document(doc_id)
        values = dict(spec.get("variables") or {})
        if not values.get("fecha_emision"):
            values["fecha_emision"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        resolved_spec = self._apply_variables(spec, values)
        raw_bytes = build_docx_from_spec(resolved_spec, self.assets)
        safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", resolved_spec.get("code") or doc_id).strip("_")
        filename = f"{safe_name}_StatsolBI.docx"
        return filename, raw_bytes

    def render_docx_with_variables(
        self,
        doc_id: str,
        variables: dict[str, str],
        code_override: str = "",
        persist_variables: bool = False,
        updated_by: str = "",
    ) -> tuple[str, bytes, dict[str, Any]]:
        spec = self.get_document(doc_id)
        merged_vars = {**(spec.get("variables") or {})}
        for k, v in variables.items():
            if v is not None and str(v).strip() != "":
                merged_vars[k] = str(v).strip()
        merged_vars.setdefault("fecha_emision", datetime.now(timezone.utc).strftime("%Y-%m-%d"))

        if persist_variables:
            # Persist pre-filled client variables into the editable template so user can open & tweak in Editor
            tpl_vars = {k: merged_vars.get(k, "") for k in (spec.get("variables") or {}).keys()}
            self.save_document(
                doc_id=doc_id,
                payload={**spec, "variables": tpl_vars},
                updated_by=updated_by or "cierre-lead@statsolbi.com",
            )

        work_spec = json.loads(json.dumps(spec))
        if code_override:
            work_spec["code"] = code_override
        resolved_spec = self._apply_variables(work_spec, merged_vars)
        raw_bytes = build_docx_from_spec(resolved_spec, self.assets)
        sha256_hex = hashlib.sha256(raw_bytes).hexdigest()

        prefix_label, _ = LEAD_DOC_FILE_PREFIX.get(doc_id, (doc_id, "DOC"))
        client_slug = re.sub(r"[^A-Za-z0-9]+", "_", merged_vars.get("cliente_razon_social", "Cliente")).strip("_")[:36]
        filename = f"{prefix_label}_{client_slug}_StatsolBI.docx"
        meta = {
            "doc_id": doc_id,
            "code": resolved_spec.get("code", ""),
            "title": resolved_spec.get("title", ""),
            "filename": filename,
            "size_bytes": len(raw_bytes),
            "sha256": sha256_hex,
        }
        return filename, raw_bytes, meta

    def generate_lead_closing_package(
        self,
        payload: dict[str, Any],
        generated_by: str,
    ) -> tuple[str, bytes, dict[str, Any]]:
        """Generate the complete formal Lead-Closing Legal & Project Charter ZIP package."""
        requested_docs = payload.get("doc_ids") or list(DEFAULT_LEAD_CLOSE_DOCS)
        doc_ids = [str(d).strip().lower() for d in requested_docs if str(d).strip()]
        if not doc_ids:
            doc_ids = list(DEFAULT_LEAD_CLOSE_DOCS)

        expediente_id = self._next_expediente_sequence("EXP")
        lead_vars = self.build_lead_variables(payload)
        persist_flag = bool(payload.get("persist_to_editor", True))

        zip_buffer = io.BytesIO()
        manifest_docs: list[dict[str, Any]] = []
        seq_num = expediente_id.split("-")[-1]
        year = datetime.now(timezone.utc).year

        with zipfile.ZipFile(zip_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
            for doc_id in doc_ids:
                _, code_prefix = LEAD_DOC_FILE_PREFIX.get(doc_id, (doc_id, "DOC"))
                doc_code = f"{code_prefix}-{year}-{seq_num}"
                fname, docx_bytes, doc_meta = self.render_docx_with_variables(
                    doc_id=doc_id,
                    variables=lead_vars,
                    code_override=doc_code,
                    persist_variables=persist_flag,
                    updated_by=generated_by,
                )
                zf.writestr(fname, docx_bytes)
                manifest_docs.append(doc_meta)

            manifest = {
                "expediente_id": expediente_id,
                "codigo_contable": lead_vars["codigo_contable"],
                "organization": "StatsolBI & DagroBI",
                "nit": "1019606600-1",
                "generated_at_utc": datetime.now(timezone.utc).isoformat(),
                "generated_by": generated_by,
                "unidad_negocio": lead_vars["unidad_negocio"],
                "cliente": {
                    "razon_social": lead_vars["cliente_razon_social"],
                    "nit": lead_vars["cliente_nit"],
                    "representante": lead_vars["cliente_representante"],
                    "cargo": lead_vars["cliente_cargo"],
                    "ciudad": lead_vars["cliente_ciudad"],
                    "correo": lead_vars["cliente_correo"],
                },
                "proyecto": {
                    "nombre": lead_vars["proyecto_nombre"],
                    "servicios": lead_vars["servicios_codigos"],
                    "plazo": lead_vars["plazo_semanas"],
                },
                "liquidacion_tributaria": {
                    "valor_servicios": lead_vars["valor_servicios_cop"],
                    "descuento": lead_vars["descuento_porcentaje"],
                    "subtotal_neto": lead_vars["valor_neto_cop"],
                    "retefuente_10_pct": lead_vars["retefuente_10_cop"],
                    "reteica_1_pct": lead_vars["reteica_1_cop"],
                    "iva": lead_vars["iva_cop"],
                    "valor_total_facturado": lead_vars["valor_total_cop"],
                },
                "cumplimiento_legal": [
                    "Carta de Proyecto / Project Charter (ISO 21500 / PMBOK / PDCO)",
                    "Contrato Marco B2B + Orden de Servicio SOW (Código de Comercio Colombia)",
                    "Protección Integral de Datos Personales y DPA (Ley 1581 de 2012 y Decreto 1377 de 2013)",
                    "Secreto Empresarial y Confidencialidad Mutua (Decisión 486 CAN y Ley 256 de 1996)",
                    "Validez de Firma Electrónica e Integridad SHA-256 (Ley 527 de 1999 y Decreto 2364 de 2012)",
                ],
                "total_documents": len(manifest_docs),
                "documents": manifest_docs,
            }
            zf.writestr(
                "00_MANIFIESTO_LEGAL_SHA256.json",
                json.dumps(manifest, ensure_ascii=False, indent=2),
            )

            resumen_lines = [
                "==========================================================================",
                "EXPEDIENTE FORMAL DE CIERRE DE LEAD Y CARTA DE PROYECTO — STATSOLBI & DAGROBI",
                "==========================================================================",
                f"Expediente Oficial     : {expediente_id}",
                f"Referencia / Deal      : {lead_vars['codigo_contable']}",
                f"Fecha de Emisión       : {lead_vars['fecha_emision']}",
                f"Unidad Ejecutora       : {lead_vars['unidad_negocio']} (NIT 1019606600-1)",
                f"Cliente                : {lead_vars['cliente_razon_social']} (NIT {lead_vars['cliente_nit']})",
                f"Representante Legal    : {lead_vars['cliente_representante']} ({lead_vars['cliente_cargo']})",
                f"Domicilio y Contacto   : {lead_vars['cliente_ciudad']} · {lead_vars['cliente_correo']}",
                f"Proyecto               : {lead_vars['proyecto_nombre']}",
                f"Servicios              : {lead_vars['servicios_codigos']} ({lead_vars['plazo_semanas']})",
                "--------------------------------------------------------------------------",
                "RESUMEN FINANCIERO Y TRIBUTARIO (COLOMBIA):",
                f"  Valor Base Servicios : {lead_vars['valor_servicios_cop']} (Descuento: {lead_vars['descuento_porcentaje']})",
                f"  Subtotal Neto        : {lead_vars['valor_neto_cop']}",
                f"  (+) ReteFuente (10%) : {lead_vars['retefuente_10_cop']}",
                f"  (+) ReteICA (1%)     : {lead_vars['reteica_1_cop']}",
                f"  (+) IVA              : {lead_vars['iva_cop']}",
                f"  (=) TOTAL A FACTURAR : {lead_vars['valor_total_cop']}",
                "--------------------------------------------------------------------------",
                f"DOCUMENTOS FORMALES INCLUIDOS ({len(manifest_docs)} ARCHIVOS WORD .DOCX):",
                *[f"  - [{d['code']}] {d['filename']} (SHA-256: {d['sha256'][:16]}...)" for d in manifest_docs],
                "==========================================================================",
            ]
            zf.writestr("00_RESUMEN_EXPEDIENTE_CIERRE.txt", "\n".join(resumen_lines) + "\n")

        client_slug = re.sub(r"[^A-Za-z0-9]+", "_", lead_vars["cliente_razon_social"]).strip("_")[:32]
        zip_filename = f"Expediente_Cierre_{expediente_id}_{client_slug}_StatsolBI.zip"
        return zip_filename, zip_buffer.getvalue(), manifest
