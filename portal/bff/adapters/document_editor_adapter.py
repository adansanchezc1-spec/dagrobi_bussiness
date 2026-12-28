"""Document Editor Repository & Word (.docx) Rendering Adapter (Hexagonal Architecture).

Provides secure, path-traversal-proof CRUD over structured legal/commercial
documents for StatsolBI & DagroBI, and renders publication-grade Word (.docx)
files using scripts/legal_docx_engine.py with the official StatsolBI visual kit.
"""

from __future__ import annotations

import json
import re
import sys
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
    "Régimen Tributario y Retenciones: StatsolBI & DagroBI (NIT 1019606600-1) actúa actualmente "
    "como No Responsable de IVA (tarifa IVA 0%) mientras su beneficio neto anual sin impuestos no "
    "exceda los $54.000.000 COP; únicamente en caso de superarse dicho umbral se aplicará IVA del "
    "19% conforme al Estatuto Tributario. Los valores facturados incorporan el ajuste del 11% "
    "correspondiente a las retenciones de ley (10% Retención en la Fuente y 1% ReteICA)."
)


def _default_documents() -> list[dict[str, Any]]:
    today = "2026-12-27"
    return [
        {
            "id": "propuesta-comercial",
            "group": "PAQUETE_CLIENTES",
            "code": "SB-PROP-2026",
            "title": "Propuesta Comercial y Cotización Formal B2B",
            "subtitle": "StatsolBI · Datos, BI y software que resuelven",
            "version": "2.0",
            "date": today,
            "unit": "STATSOLBI & DAGROBI",
            "category": "Propuesta Comercial",
            "standards": "Código de Comercio · Estatuto Tributario Colombia",
            "client_facing": True,
            "include_wompi": True,
            "include_signatures": True,
            "left_party": "POR STATSOLBI & DAGROBI",
            "right_party": "ACEPTACIÓN — EL CLIENTE",
            "sections": [
                {
                    "heading": "1. IDENTIFICACIÓN DEL CLIENTE Y REFERENCIA",
                    "body": (
                        "Razón Social: [Nombre del Cliente] · NIT: [NIT-DV] · Ciudad: [Ciudad].\n\n"
                        "Vigencia de la oferta: treinta (30) días calendario contados a partir de la fecha de emisión."
                    ),
                    "bullets": [],
                },
                {
                    "heading": "2. ALCANCE Y ENTREGABLES",
                    "body": (
                        "StatsolBI & DagroBI ejecutará el servicio contratado bajo metodología profesional, "
                        "entregando documentación técnica, código/modelos y sesión formal de transferencia."
                    ),
                    "bullets": [
                        "Mapeo y levantamiento de requerimientos del proceso.",
                        "Diseño de arquitectura de datos, BI o software a la medida.",
                        "Implementación, pruebas de calidad y entrega formal mediante Acta de Aceptación.",
                    ],
                },
                {
                    "heading": "3. CONDICIONES ECONÓMICAS, IMPUESTOS Y FORMA DE PAGO",
                    "body": TAX_CLAUSE_STANDARD,
                    "bullets": [
                        "Forma de pago proyectos S1–S6: 50% de anticipo al aprobar la orden y 50% contra firma del Acta de Entrega.",
                        "Suscripciones mensuales SaaS / PanchaAI: pago anticipado dentro de los primeros 5 días del mes.",
                    ],
                },
            ],
        },
        {
            "id": "contrato-b2b",
            "group": "PAQUETE_CLIENTES",
            "code": "SB-CTR-B2B-2026",
            "title": "Contrato Marco de Prestación de Servicios Profesionales B2B",
            "subtitle": "Ingeniería de Procesos, Analítica BI, Ciencia de Datos y Desarrollo de Software",
            "version": "2.0",
            "date": today,
            "unit": "STATSOLBI & DAGROBI",
            "category": "Contrato Comercial B2B",
            "standards": "Código de Comercio · Código Civil · Ley 527 de 1999 · Ley 1581 de 2012",
            "client_facing": True,
            "include_wompi": True,
            "include_signatures": True,
            "left_party": "EL CONTRATISTA — STATSOLBI & DAGROBI",
            "right_party": "EL CONTRATANTE — EL CLIENTE",
            "sections": [
                {
                    "heading": "CLÁUSULA PRIMERA — OBJETO",
                    "body": (
                        "EL CONTRATISTA se obliga para con EL CONTRATANTE a prestar de manera autónoma e "
                        "independiente los servicios profesionales de datos, inteligencia de negocios (BI), "
                        "automatización y/o ingeniería de software detallados en la Orden de Servicio anexa."
                    ),
                    "bullets": [],
                },
                {
                    "heading": "CLÁUSULA SEGUNDA — VALOR, IMPUESTOS Y FORMA DE PAGO",
                    "body": (
                        "El valor total del contrato corresponderá al estipulado en la Cotización u Orden de "
                        "Servicio aprobada por las partes.\n\n" + TAX_CLAUSE_STANDARD
                    ),
                    "bullets": [],
                },
                {
                    "heading": "CLÁUSULA TERCERA — PROPIEDAD INTELECTUAL Y CONFIDENCIALIDAD",
                    "body": (
                        "Una vez cancelado el 100% del valor pactado, los derechos patrimoniales sobre los "
                        "entregables desarrollados a la medida se ceden a EL CONTRATANTE. Las herramientas base, "
                        "librerías previas y know-how general permanecen bajo titularidad de EL CONTRATISTA. "
                        "Ambas partes mantendrán estricta reserva sobre la información confidencial durante la "
                        "vigencia del contrato y tres (3) años adicionales."
                    ),
                    "bullets": [],
                },
                {
                    "heading": "CLÁUSULA CUARTA — PROTECCIÓN DE DATOS PERSONALES Y JURISDICCIÓN",
                    "body": (
                        "El tratamiento de datos personales se regirá estrictamente por la Ley 1581 de 2012 y "
                        "el Decreto 1377 de 2013. Para todos los efectos legales se fija como domicilio "
                        "contractual la ciudad de Bogotá D.C., República de Colombia."
                    ),
                    "bullets": [],
                },
            ],
        },
        {
            "id": "nda-mutuo",
            "group": "PAQUETE_CLIENTES",
            "code": "SB-NDA-2026",
            "title": "Acuerdo de Confidencialidad y No Divulgación Mutuo (NDA)",
            "subtitle": "Protección de Información Técnica, Comercial y Bases de Datos",
            "version": "2.0",
            "date": today,
            "unit": "STATSOLBI & DAGROBI",
            "category": "Acuerdo Legal",
            "standards": "Decisión Andina 486 · Código de Comercio · Ley 1581 de 2012",
            "client_facing": True,
            "include_wompi": False,
            "include_signatures": True,
            "left_party": "POR STATSOLBI & DAGROBI",
            "right_party": "POR LA CONTRAPARTE",
            "sections": [
                {
                    "heading": "1. DEFINICIÓN DE INFORMACIÓN CONFIDENCIAL",
                    "body": (
                        "Se entiende por Información Confidencial toda información técnica, financiera, "
                        "comercial, bases de datos, código fuente, arquitecturas, algoritmos o listas de "
                        "clientes revelada por cualquiera de las partes de forma escrita, verbal o digital."
                    ),
                    "bullets": [],
                },
                {
                    "heading": "2. OBLIGACIONES DE RESERVA Y VIGENCIA",
                    "body": (
                        "La parte receptora se obliga a utilizar la Información Confidencial únicamente para "
                        "la evaluación o ejecución del proyecto acordado, adoptando medidas de seguridad "
                        "razonables y absteniéndose de divulgarla a terceros sin autorización previa y escrita. "
                        "La obligación permanecerá vigente por tres (3) años tras la terminación de la relación."
                    ),
                    "bullets": [],
                },
            ],
        },
        {
            "id": "acta-entrega",
            "group": "PAQUETE_CLIENTES",
            "code": "SB-ACTA-2026",
            "title": "Acta de Entrega y Aceptación Final de Servicios",
            "subtitle": "Constancia de Cumplimiento de Entregables y Cierre de Proyecto",
            "version": "2.0",
            "date": today,
            "unit": "STATSOLBI & DAGROBI",
            "category": "Acta Formal B2B",
            "standards": "Código de Comercio · Ley 527 de 1999",
            "client_facing": True,
            "include_wompi": True,
            "include_signatures": True,
            "left_party": "ENTREGA — STATSOLBI & DAGROBI",
            "right_party": "RECIBE A SATISFACCIÓN — EL CLIENTE",
            "sections": [
                {
                    "heading": "1. CONSTANCIA DE ENTREGA Y VERIFICACIÓN",
                    "body": (
                        "Por medio de la presente Acta, EL CLIENTE deja constancia de haber recibido, revisado "
                        "y aceptado a plena satisfacción los entregables pactados en la Orden de Servicio, "
                        "cumpliendo con el alcance técnico y funcional acordado."
                    ),
                    "bullets": [
                        "Entregable 1: [Describir entregable y evidencia].",
                        "Entregable 2: [Documentación técnica / repositorio / tablero].",
                    ],
                },
                {
                    "heading": "2. CIERRE COMERCIAL Y LIQUIDACIÓN",
                    "body": (
                        "Con la suscripción de esta Acta se habilita el cobro del saldo final acordado.\n\n"
                        + TAX_CLAUSE_STANDARD
                    ),
                    "bullets": [],
                },
            ],
        },
        {
            "id": "politica-ley-1581",
            "group": "PAQUETE_CLIENTES",
            "code": "SB-DAT-1581",
            "title": "Política de Tratamiento de Datos Personales (Ley 1581 de 2012)",
            "subtitle": "Aviso de Privacidad y Procedimiento de Derechos ARCO en Colombia",
            "version": "2.0",
            "date": today,
            "unit": "STATSOLBI & DAGROBI",
            "category": "Protección de Datos",
            "standards": "Constitución Art. 15 · Ley 1581 de 2012 · Decreto 1377 de 2013",
            "client_facing": True,
            "include_wompi": False,
            "include_signatures": False,
            "left_party": "RESPONSABLE DEL TRATAMIENTO — STATSOLBI & DAGROBI",
            "right_party": "REPRESENTACIÓN LEGAL",
            "sections": [
                {
                    "heading": "1. RESPONSABLE DEL TRATAMIENTO",
                    "body": (
                        "StatsolBI & DagroBI, identificado con NIT 1019606600-1, domiciliado en Bogotá D.C., "
                        "Colombia, correo oficial de atención de peticiones ARCO: contacto@dagrobi.com."
                    ),
                    "bullets": [],
                },
                {
                    "heading": "2. FINALIDADES Y DERECHOS DEL TITULAR",
                    "body": (
                        "Los datos personales recolectados se tratan exclusivamente para la gestión comercial, "
                        "contractual, contable, soporte técnico y cumplimiento de obligaciones legales en Colombia."
                    ),
                    "bullets": [
                        "Conocer, actualizar y rectificar sus datos personales en cualquier momento.",
                        "Solicitar prueba de la autorización otorgada y revocarla o solicitar supresión cuando proceda.",
                        "Consultas atendidas en máximo diez (10) días hábiles; reclamos en máximo quince (15) días hábiles.",
                    ],
                },
            ],
        },
        {
            "id": "autorizacion-datos",
            "group": "PAQUETE_CLIENTES",
            "code": "SB-AUT-1581",
            "title": "Autorización Previa y Expresa de Tratamiento de Datos Personales",
            "subtitle": "Consentimiento Informado conforme a la Ley 1581 de 2012",
            "version": "2.0",
            "date": today,
            "unit": "STATSOLBI & DAGROBI",
            "category": "Protección de Datos",
            "standards": "Ley 1581 de 2012 · Decreto 1377 de 2013",
            "client_facing": True,
            "include_wompi": False,
            "include_signatures": True,
            "left_party": "RESPONSABLE — STATSOLBI & DAGROBI",
            "right_party": "EL TITULAR DE LOS DATOS",
            "sections": [
                {
                    "heading": "DECLARACIÓN DE AUTORIZACIÓN",
                    "body": (
                        "Autorizo de manera previa, expresa e informada a StatsolBI & DagroBI (NIT 1019606600-1) "
                        "para recolectar, almacenar, usar y administrar mis datos personales con fines "
                        "comerciales, contractuales, de facturación y soporte técnico, conforme a la Política "
                        "de Tratamiento de Datos Personales y a la Ley 1581 de 2012. Declaro conocer mis derechos "
                        "a consultar, actualizar, rectificar y suprimir mis datos a través de contacto@dagrobi.com."
                    ),
                    "bullets": [],
                },
            ],
        },
        {
            "id": "terminos-ia",
            "group": "PAQUETE_CLIENTES",
            "code": "SB-TC-IA-2026",
            "title": "Términos y Condiciones de Uso de Plataforma y Asistente PanchaAI",
            "subtitle": "Condiciones de Servicio SaaS, Analítica y Uso Responsable de IA",
            "version": "2.0",
            "date": today,
            "unit": "STATSOLBI & DAGROBI",
            "category": "Términos y Condiciones",
            "standards": "Ley 527 de 1999 · Ley 1581 de 2012 · ISO/IEC 42001",
            "client_facing": True,
            "include_wompi": False,
            "include_signatures": False,
            "left_party": "STATSOLBI & DAGROBI",
            "right_party": "ACEPTACIÓN DEL USUARIO",
            "sections": [
                {
                    "heading": "1. ACCESO Y USO AUTORIZADO",
                    "body": (
                        "El acceso a las plataformas de StatsolBI, DagroBI y al asistente PanchaAI se concede "
                        "bajo licencia no exclusiva y no transferible conforme al plan contratado. El usuario "
                        "es responsable de la custodia de sus credenciales y del uso lícito de la información."
                    ),
                    "bullets": [],
                },
                {
                    "heading": "2. USO RESPONSABLE DE PANCHAAI Y SUPERVISIÓN HUMANA",
                    "body": (
                        "PanchaAI opera como herramienta de apoyo al análisis de procesos, datos y "
                        "automatización. Las recomendaciones generadas requieren validación humana antes de "
                        "su adopción en decisiones críticas de negocio o cumplimiento regulatorio."
                    ),
                    "bullets": [],
                },
            ],
        },
        {
            "id": "guia-tributaria",
            "group": "LEGAL_TRIBUTARIO",
            "code": "LEG-TRI-01",
            "title": "Política Tributaria y Reglas de Facturación Colombia (2026)",
            "subtitle": "No Responsable de IVA (≤ $54M) · Retenciones 11% (10% ReteFuente + 1% ReteICA)",
            "version": "2.0",
            "date": today,
            "unit": "STATSOLBI & DAGROBI",
            "category": "Manual Tributario",
            "standards": "Estatuto Tributario · Art. 437 Par. 3 ET · Decreto 2650 / NIIF PyMEs",
            "client_facing": False,
            "include_wompi": False,
            "include_signatures": False,
            "left_party": "DIRECCIÓN GENERAL — STATSOLBI & DAGROBI",
            "right_party": "CONTADOR PÚBLICO (LEY 43 DE 1990)",
            "sections": [
                {
                    "heading": "1. CONDICIÓN DE NO RESPONSABLE DE IVA Y UMBRAL DE $54.000.000 COP",
                    "body": TAX_CLAUSE_STANDARD,
                    "bullets": [
                        "Mientras el beneficio neto anual sin impuestos sea ≤ $54.000.000 COP, la tarifa de IVA en facturación es 0%.",
                        "Al exceder $54.000.000 COP de beneficio anual sin impuestos, el sistema contable activa automáticamente el costo y liquidación de IVA (19%).",
                    ],
                },
                {
                    "heading": "2. RETENCIONES EN FACTURACIÓN (10% RETEFUENTE + 1% RETEICA)",
                    "body": (
                        "Al emitir cada factura se añade un 11% al valor base neto para cubrir las retenciones "
                        "practicadas por el cliente (10% ReteFuente cuenta PUC 135515 + 1% ReteICA cuenta PUC 135518). "
                        "El cálculo del beneficio neto interno sin impuestos ('lo que nos queda') se mantiene "
                        "exclusivamente en el control contable interno y nunca se incluye en la factura enviada al cliente."
                    ),
                    "bullets": [],
                },
            ],
        },
    ]


class DocumentEditorAdapter:
    """Port & Adapter for reading, editing, persisting, and rendering corporate Word documents."""

    def __init__(self, storage_dir: Path | None = None, assets: BrandAssets | None = None) -> None:
        self.storage_dir = storage_dir or (REPO_ROOT / "Base" / "docs" / "10-legal" / "editable_templates")
        self.assets = assets or BrandAssets(
            logo_official=REPO_ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
            isotipo=REPO_ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
            wompi_qr=REPO_ROOT / "Base" / "social_networks" / "brand_assets" / "wompi-qr-pago.png",
        )
        self._ensure_seeded()

    def _ensure_seeded(self) -> None:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        for doc in _default_documents():
            path = self.storage_dir / f"{doc['id']}.json"
            if not path.exists():
                path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")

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
        for file_path in sorted(self.storage_dir.glob("*.json")):
            data = json.loads(file_path.read_text(encoding="utf-8"))
            items.append(
                {
                    "id": data["id"],
                    "group": data.get("group", "PAQUETE_CLIENTES"),
                    "code": data.get("code", ""),
                    "title": data.get("title", ""),
                    "subtitle": data.get("subtitle", ""),
                    "version": data.get("version", "2.0"),
                    "date": data.get("date", ""),
                    "category": data.get("category", ""),
                    "updated_at": data.get("updated_at", ""),
                    "updated_by": data.get("updated_by", ""),
                }
            )
        return items

    def get_document(self, doc_id: str) -> dict[str, Any]:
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
            if heading or body or bullets:
                cleaned_sections.append({"heading": heading, "body": body, "bullets": bullets})

        updated = {
            **existing,
            "code": str(payload.get("code", existing.get("code", ""))).strip()[:40],
            "title": str(payload.get("title", existing.get("title", ""))).strip()[:200],
            "subtitle": str(payload.get("subtitle", existing.get("subtitle", ""))).strip()[:240],
            "version": str(payload.get("version", existing.get("version", "2.0"))).strip()[:20],
            "date": str(payload.get("date", existing.get("date", ""))).strip()[:20],
            "standards": str(payload.get("standards", existing.get("standards", ""))).strip()[:240],
            "include_wompi": bool(payload.get("include_wompi", existing.get("include_wompi", False))),
            "include_signatures": bool(payload.get("include_signatures", existing.get("include_signatures", True))),
            "left_party": str(payload.get("left_party", existing.get("left_party", "POR STATSOLBI & DAGROBI"))).strip()[:120],
            "right_party": str(payload.get("right_party", existing.get("right_party", "POR EL CLIENTE"))).strip()[:120],
            "sections": cleaned_sections,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "updated_by": updated_by,
        }
        path.write_text(json.dumps(updated, ensure_ascii=False, indent=2), encoding="utf-8")
        return updated

    def render_docx(self, doc_id: str) -> tuple[str, bytes]:
        spec = self.get_document(doc_id)
        raw_bytes = build_docx_from_spec(spec, self.assets)
        safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", spec.get("code") or doc_id).strip("_")
        filename = f"{safe_name}_StatsolBI.docx"
        return filename, raw_bytes
