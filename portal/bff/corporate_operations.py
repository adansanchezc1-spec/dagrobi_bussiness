"""Business records for the corporate document, BPMN auto-generation, and Google Drive lifecycle."""
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
import os
from pathlib import Path
import sqlite3
import urllib.error
import urllib.request
from uuid import uuid4

from portal.bff.adapters.google_drive_adapter import (
    EXPEDIENTE_SUBFOLDERS,
    KIND_TO_SUBFOLDER_KEY,
    GoogleDriveExpedienteAdapter,
)
from scripts.corporate_document_catalog import (
    BRAND_DIR,
    DOCUMENT_FIELDS,
    DOCUMENT_TITLES,
    PHASE_REQUIREMENTS,
    brand_keys,
    document_group,
    phase_requirements,
)

PHASES = tuple(PHASE_REQUIREMENTS)


def now():
    return datetime.now(timezone.utc).isoformat()


def build_auto_field_values(case_data: dict, kind: str, extra: dict | None = None) -> dict[str, str]:
    """Build rich, context-aware field values from the expediente's confirmed client & task data."""
    extra = extra or {}
    client = str(case_data.get("client") or "Cliente").strip()
    third_party = str(case_data.get("third_party") or "Pendiente").strip()
    units = str(case_data.get("units") or "STATSOLBI").strip()
    svc = str(case_data.get("service_type") or "software").strip()
    val = str(case_data.get("contract_value") or "0").strip()
    crm = str(case_data.get("crm_reference") or "Registrado en Portal").strip()
    jira = str(case_data.get("jira_reference") or "Pendiente remisión técnica").strip()
    scope = str(case_data.get("scope_summary") or f"Ejecución profesional de servicio de {svc} bajo estándares BPMN 2.0 y SWEBOK para {client}.").strip()
    deliverables = str(case_data.get("deliverables") or f"Entregables técnicos, pruebas de calidad y documentación del servicio ({svc}) para {client}.").strip()
    contact = str(case_data.get("client_signer") or case_data.get("contact_name") or f"Representante designado de {client}").strip()
    contact_email = str(case_data.get("contact_email") or "").strip()
    contact_full = f"{contact} ({contact_email})" if contact_email else contact
    issuer = str(case_data.get("issuer_name") or units).strip()
    issuer_nit = str(case_data.get("issuer_nit") or "Según registro fiscal verificado").strip()
    sprint_num = extra.get("sprint") or 1

    templates: dict[str, dict[str, str]] = {
        "registro_cliente": {
            "Cliente": f"{client} · Terceros: {third_party} · Unidad contratada: {units}",
            "Necesidad": scope,
            "Contacto responsable": f"{contact_full} · Referencia CRM: {crm}",
        },
        "ficha_estetica": {
            "Identidad visual": f"Aplicación oficial de marca de la unidad {units} con tipografía corporativa Montserrat.",
            "Referencias aprobadas": f"Activos gráficos verificados de {units} para entregables del cliente {client}.",
            "Criterios de presentación": "Encabezado institucional sin superposición, numeración auditable y tablas de alta legibilidad.",
        },
        "remision_cliente": {
            "Necesidad del cliente": scope,
            "Servicio remitido": f"Modalidad: {svc} · Unidad ejecutora: {units} · Jira: {jira}",
            "Responsables": f"Comercial (DA) remite a Gerencia Técnica · Interlocutor cliente: {contact_full}",
        },
        "contrato_servicio": {
            "Objeto contractual": f"Prestación independiente de servicios profesionales ({svc}) por {issuer} a favor de {client}.",
            "Alcance acordado": f"{scope} Entregables principales: {deliverables}",
            "Condiciones económicas": f"Valor base contractual: {val} COP · Esquema por hitos verificados (25% / 25% / 50%). Tratamiento tributario validado por Finanzas.",
            "Terceros": f"Registro Terceros: {third_party} · Emisor: {issuer} ({issuer_nit})",
        },
        "orden_servicio": {
            "Objeto": f"Ejecución técnica del servicio de {svc} para {client} (Ref. CRM: {crm}).",
            "Entregables": deliverables,
            "Criterios de aceptación": "Verificación funcional sin defectos críticos (P1), revisión de calidad aprobada y suscripción del Acta de Aceptación.",
        },
        "tratamiento_datos": {
            "Finalidad": f"Gestión contractual, técnica, contable y de soporte del expediente de {client} conforme a la Ley 1581 de 2012 y Decreto 1377 de 2013.",
            "Responsable del tratamiento": f"{client} actúa como Responsable respecto de sus bases de datos; {issuer} actúa como Encargado bajo controles ISO/IEC 27001.",
            "Alcance": "Cifrado en tránsito y reposo, acceso de mínimo privilegio (RBAC), atención ARCO en plazos legales y supresión/devolución al cierre.",
            "Revisión jurídica": f"Sujeto a verificación de HR-FIN y representación autorizada ({contact}).",
        },
        "project_charter": {
            "Propósito": f"Constituir formalmente el proyecto de {svc} para {client} (Jira: {jira}), alineando alcance técnico y gobernanza.",
            "Alcance y exclusiones": f"Incluye: {scope} Excluye actividades no pactadas expresamente en la Orden de Servicio vigente.",
            "Objetivos": f"Entregar al 100% los artefactos comprometidos ({deliverables}) cumpliendo estándares SWEBOK e ISO/IEC 25010.",
            "Gobierno": f"Comités semanales entre Gerencia Técnica ({units}) y patrocinador del cliente ({contact}). El Charter excluye cobros y facturación.",
            "Riesgos": "Disponibilidad oportuna de insumos/accesos del cliente, calidad de fuentes de datos y control formal de cambios.",
        },
        "acta_proceso": {
            "Proceso": f"Levantamiento y estandarización BPMN 2.0 del servicio empresarial para {client}.",
            "Alcance": scope,
            "Responsables": f"Consultoría {units} y líder funcional {contact}.",
            "Acuerdos": f"Entregables acordados: {deliverables}",
        },
        "requerimientos": {
            "Necesidades": scope,
            "Requisitos funcionales": f"Implementación y validación de: {deliverables}",
            "Criterios de aceptación": "Trazabilidad IEEE 830 / ISO 29148, pruebas funcionales superadas y conformidad del usuario líder.",
        },
        "plan_desarrollo": {
            "Fases": "Marco PDCO: 1. Planificación y Arquitectura · 2. Desarrollo por Sprints · 3. Control QA/UAT · 4. Paso a Operación.",
            "Entregables": deliverables,
            "Responsables y fechas": f"Gerencia Técnica ({units}) · Seguimiento en Jira ({jira}) según cronograma acordado.",
        },
        "plan_servicio": {
            "Objetivos": scope,
            "Actividades": "Diagnóstico, estructuración, ejecución técnica, aseguramiento de calidad y transferencia de conocimiento.",
            "Entregables": deliverables,
            "Responsables y fechas": f"Equipo {units} e interlocutor {contact}.",
        },
        "plan_sprint": {
            "Objetivo del sprint": f"Sprint {sprint_num}: Construcción e integración incremental de componentes prioritarios para {client}.",
            "Trabajo previsto": f"Desarrollo, pruebas unitarias y documentación del incremento #{sprint_num} ({deliverables}).",
            "Criterios de aceptación": f"Código limpio (SOLID), pruebas automatizadas en verde y demostración funcional del Sprint {sprint_num}.",
            "Objetivo del servicio": scope,
            "Actividades": f"Ejecución de actividades programadas del bloque #{sprint_num}.",
            "Entregables": deliverables,
            "Seguimiento": "Revisión conjunta en comité semanal con registro en Google Drive.",
        },
        "control_desarrollo": {
            "Avance": extra.get("progress_note") or f"Sprint {sprint_num} ejecutado conforme a la planificación técnica registrada en el expediente.",
            "Evidencias": f"Artefactos técnicos, pruebas verificadas y respaldo sincronizado en carpeta 05_Desarrollo_y_Sprints (Jira: {jira}).",
            "Bloqueos y próximos pasos": "Sin bloqueos críticos abiertos; preparación de validación de calidad y siguiente incremento.",
            "Objetivo del servicio": scope,
            "Actividades": f"Verificación de actividades completadas en bloque #{sprint_num}.",
            "Entregables": deliverables,
            "Seguimiento": "Control de avance validado por Gerencia Técnica.",
        },
        "control_servicio": {
            "Avance": "Ejecución conforme al plan de servicio aprobado.",
            "Evidencias": f"Entregables parciales y actas archivadas en el expediente de {client}.",
            "Observaciones": "Cumplimiento de alcance y lineamientos de calidad.",
            "Próximos pasos": "Consolidación final para revisión de calidad y aceptación del cliente.",
        },
        "pruebas": {
            "Casos de prueba": f"Validación funcional, integridad de datos, seguridad RBAC y escenarios de aceptación para {deliverables}.",
            "Resultados": "Ejecución satisfactoria de pruebas técnicas y validación de criterios ISO/IEC 25010 sin defectos críticos (P1).",
            "Evidencias": f"Bitácora de pruebas vinculada al expediente de {client} (Jira: {jira}).",
        },
        "ficha_calidad": {
            "Criterios de calidad": "Adecuación funcional, mantenibilidad SOLID, seguridad ISO/IEC 27001, exactitud de datos y documentación completa.",
            "Resultados": f"Inspección técnica favorable sobre los entregables de {units} para {client}.",
            "Observaciones": "Habilitado para entrega formal y suscripción de Acta de Aceptación con el cliente.",
        },
        "acta_aceptacion": {
            "Entregables": deliverables,
            "Observaciones": f"Entrega verificada conjuntamente entre {units} y {client} conforme al alcance contratado.",
            "Decisión del cliente": f"Recibido y aceptado por {contact}, habilitando transferencia a fase de Operación y orden de hito final.",
        },
        "sla": {
            "Servicios cubiertos": f"Operación, soporte técnico y continuidad de {deliverables} ({units}).",
            "Niveles de servicio": "Atención clasificada por severidades P1–P4 en horario hábil corporativo con trazabilidad de tickets en el portal.",
            "Condiciones económicas": f"Vinculado al valor y condiciones del contrato principal con Terceros {third_party}.",
            "Terceros": f"{third_party} · Cliente: {client}",
        },
        "prestacion_servicios": {
            "Objeto": f"Orden de facturación Hito {extra.get('milestone', 1)} del contrato de {svc} para {client} (Terceros: {third_party}).",
            "Periodo": f"Emitida el {now()[:10]} con avance certificado del {extra.get('progress', 25)}%.",
            "Entregables": f"Monto de la orden: {extra.get('amount', val)} COP sobre contrato total de {val} COP.",
            "Conformidad": "Orden comercial registrada para validación tributaria y emisión oficial de factura por Finanzas (HR-FIN).",
        },
        "registro_factura": {
            "Referencia de factura emitida": str(extra.get("invoice_reference") or "Pendiente"),
            "Emisor": f"{issuer} ({issuer_nit}) · Terceros cliente: {third_party}",
            "Periodo": f"Hito {extra.get('milestone', 1)} · Registrada el {now()[:10]}",
            "Estado contable": f"Factura emitida y vinculada por Finanzas al expediente de {client} por {extra.get('amount', val)} COP.",
        },
        "registro_soporte": {
            "Solicitud": str(extra.get("request") or f"Habilitación de mesa de soporte post-entrega para {client}."),
            "Prioridad": str(extra.get("priority") or "Normal (SLA estándar)"),
            "Responsable": f"Operador Técnico ({units}) con confirmación comercial (DA).",
        },
        "soporte": {
            "Solicitud": str(extra.get("request") or "Solicitud técnica registrada por el cliente."),
            "Diagnóstico": f"Análisis técnico ejecutado por Ingeniería ({units}) sobre el entorno del expediente.",
            "Resolución": str(extra.get("resolution") or "Solución aplicada y verificada en pruebas."),
            "Confirmación comercial": str(extra.get("commercial_confirmation") or "Pendiente / Confirmado con el cliente por Comercial."),
        },
    }
    return templates.get(kind, {field: f"{client} ({units}) — {scope}" for field in DOCUMENT_FIELDS.get(kind, ())})


class CorporateOperations:
    def __init__(self, path, drive_adapter: GoogleDriveExpedienteAdapter | None = None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.drive = drive_adapter or GoogleDriveExpedienteAdapter(self.path.parent)
        with self.db() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS cases (
                    id TEXT PRIMARY KEY, data TEXT NOT NULL, phase TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY, case_id TEXT NOT NULL, kind TEXT NOT NULL,
                    name TEXT NOT NULL, content BLOB NOT NULL, status TEXT NOT NULL,
                    author TEXT NOT NULL, created TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS orders (
                    case_id TEXT NOT NULL, milestone INTEGER NOT NULL,
                    amount TEXT NOT NULL, third_party TEXT NOT NULL, created TEXT NOT NULL,
                    PRIMARY KEY(case_id, milestone));
                CREATE TABLE IF NOT EXISTS billing_receipts (
                    case_id TEXT NOT NULL, milestone INTEGER NOT NULL,
                    invoice_reference TEXT NOT NULL, recorded TEXT NOT NULL,
                    PRIMARY KEY(case_id, milestone));
                CREATE TABLE IF NOT EXISTS tickets (
                    id TEXT PRIMARY KEY, case_id TEXT NOT NULL, request TEXT NOT NULL,
                    resolution TEXT NOT NULL, status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS records (
                    id TEXT PRIMARY KEY, kind TEXT NOT NULL, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS sprints (
                    case_id TEXT NOT NULL, number INTEGER NOT NULL, completed TEXT NOT NULL,
                    PRIMARY KEY(case_id, number));
            """)
            cols = {row["name"] for row in db.execute("PRAGMA table_info(documents)")}
            if "sprint" not in cols:
                db.execute("ALTER TABLE documents ADD COLUMN sprint INTEGER NOT NULL DEFAULT 0")
            if "drive_url" not in cols:
                db.execute("ALTER TABLE documents ADD COLUMN drive_url TEXT NOT NULL DEFAULT ''")
            if "subfolder" not in cols:
                db.execute("ALTER TABLE documents ADD COLUMN subfolder TEXT NOT NULL DEFAULT ''")
            if "auto_generated" not in cols:
                db.execute("ALTER TABLE documents ADD COLUMN auto_generated INTEGER NOT NULL DEFAULT 0")

    @contextmanager
    def db(self):
        connection = sqlite3.connect(self.path, timeout=15)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _update_case_json(self, ident: str, updates: dict) -> None:
        with self.db() as db:
            row = db.execute("SELECT data FROM cases WHERE id=?", (ident,)).fetchone()
            if not row:
                return
            data = json.loads(row["data"])
            data.update(updates)
            db.execute("UPDATE cases SET data=? WHERE id=?", (json.dumps(data, ensure_ascii=False), ident))

    def create_case(self, data, author: str = "sistema-bpmn"):
        brand_keys(data["units"])
        if not data.get("client") or not data.get("third_party"):
            raise ValueError("Indique cliente y referencia de Terceros.")
        if data.get("service_type") not in ("software", "datos", "empresarial"):
            raise ValueError("Tipo de servicio inválido.")
        try:
            amount = Decimal(str(data.get("contract_value", "0")))
            if not amount.is_finite() or amount < 0:
                raise ValueError("Valor contractual inválido.")
        except InvalidOperation as exc:
            raise ValueError("Valor contractual inválido.") from exc

        ident = uuid4().hex
        workspace = self.drive.provision_case_workspace(
            case_id=ident,
            client=str(data["client"]),
            units=str(data["units"]),
            service_type=str(data["service_type"]),
        )
        record_data = {
            **data,
            "contract_value": str(amount),
            "created": now(),
            "drive_synced": workspace.get("drive_synced", False),
            "drive_mode": workspace.get("drive_mode", "local_mirror"),
            "drive_folder_id": workspace.get("drive_folder_id", ""),
            "drive_folder_url": workspace.get("drive_folder_url", ""),
            "drive_subfolders": workspace.get("drive_subfolders", {}),
            "mirror_path": workspace.get("mirror_path", ""),
        }
        with self.db() as db:
            db.execute("INSERT INTO cases VALUES (?,?,?)", (ident, json.dumps(record_data, ensure_ascii=False), PHASES[0]))

        # BPMN Event 1 (Captación): Auto-generate initial client intake documents & sync to Google Drive
        self.auto_generate_phase_documents(ident, phase=PHASES[0], author=author)
        return self.get_case(ident)

    def get_case(self, ident):
        with self.db() as db:
            row = db.execute("SELECT * FROM cases WHERE id=?", (ident,)).fetchone()
            if not row:
                raise KeyError("Expediente inexistente.")
            docs = [dict(r) for r in db.execute(
                "SELECT id,kind,name,status,author,created,sprint,drive_url,subfolder,auto_generated "
                "FROM documents WHERE case_id=? ORDER BY created", (ident,))]
            orders = [dict(r) for r in db.execute("""
                SELECT o.*, r.invoice_reference FROM orders o LEFT JOIN billing_receipts r
                ON o.case_id=r.case_id AND o.milestone=r.milestone
                WHERE o.case_id=? ORDER BY o.milestone
            """, (ident,))]
            tickets = [dict(r) for r in db.execute("SELECT * FROM tickets WHERE case_id=?", (ident,))]
            sprints = [r["number"] for r in db.execute("SELECT number FROM sprints WHERE case_id=? ORDER BY number", (ident,))]
        data = json.loads(row["data"])
        required = phase_requirements(data["service_type"])[row["phase"]]
        approved = {d["kind"] for d in docs if d["status"] == "aprobado"}
        return {
            "id": ident,
            **data,
            "phase": row["phase"],
            "documents": docs,
            "orders": orders,
            "tickets": tickets,
            "completed_sprints": sprints,
            "missing": [kind for kind in required if kind not in approved],
        }

    def list_cases(self):
        with self.db() as db:
            ids = [r["id"] for r in db.execute("SELECT id FROM cases ORDER BY rowid DESC")]
        return [self.get_case(ident) for ident in ids]

    def update_links(self, ident, links, author: str = "sistema-bpmn"):
        self.get_case(ident)
        allowed = {
            "crm_reference", "slack_channel", "engineering_channel", "issuer_name",
            "issuer_nit", "signer_name", "client_signer", "client_signer_role",
            "scope_summary", "deliverables", "contact_email",
        }
        with self.db() as db:
            row = db.execute("SELECT data FROM cases WHERE id=?", (ident,)).fetchone()
            data = json.loads(row["data"])
            data.update({k: v for k, v in links.items() if k in allowed})
            db.execute("UPDATE cases SET data=? WHERE id=?", (json.dumps(data, ensure_ascii=False), ident))

        # Refresh unapproved auto-generated documents of the current phase with the newly verified signers/scope
        self.auto_generate_phase_documents(ident, author=author, refresh_existing_drafts=True)
        return self.get_case(ident)

    def link_jira(self, ident, issue, author: str = "sistema-bpmn"):
        with self.db() as db:
            row = db.execute("SELECT data FROM cases WHERE id=?", (ident,)).fetchone()
            if not row:
                raise KeyError("Expediente inexistente.")
            data = json.loads(row["data"])
            data["jira_reference"] = issue["key"]
            data["jira_url"] = issue.get("url", "")
            db.execute("UPDATE cases SET data=? WHERE id=?", (json.dumps(data, ensure_ascii=False), ident))
        # Auto-refresh remision_cliente with the newly linked Jira ticket key
        self.auto_upsert_document(ident, "remision_cliente", author=author)

    def attach(self, ident, kind, name, content, author, sprint=0, auto_generated: int = 0):
        case = self.get_case(ident)
        if kind not in DOCUMENT_FIELDS and kind != "otro":
            raise ValueError("Tipo documental desconocido.")
        if not content or len(content) > 10 * 1024 * 1024:
            raise ValueError("El archivo debe tener entre 1 byte y 10 MB.")
        if sprint < 0:
            raise ValueError("Número de sprint inválido.")

        safe_name = Path(name).name
        sync_res = self.drive.sync_case_document(
            case_data=case,
            kind=kind,
            filename=safe_name,
            content=content,
        )
        if sync_res.get("provisioned_workspace"):
            pw = sync_res["provisioned_workspace"]
            self._update_case_json(ident, {
                "drive_synced": pw.get("drive_synced", False),
                "drive_mode": pw.get("drive_mode", "local_mirror"),
                "drive_folder_id": pw.get("drive_folder_id", ""),
                "drive_folder_url": pw.get("drive_folder_url", ""),
                "drive_subfolders": pw.get("drive_subfolders", {}),
            })

        doc_id = uuid4().hex
        with self.db() as db:
            db.execute(
                "INSERT INTO documents (id,case_id,kind,name,content,status,author,created,sprint,drive_url,subfolder,auto_generated) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    doc_id,
                    ident,
                    kind,
                    safe_name,
                    content,
                    "borrador",
                    author,
                    now(),
                    sprint,
                    sync_res.get("drive_file_url", ""),
                    sync_res.get("subfolder_name", EXPEDIENTE_SUBFOLDERS.get(KIND_TO_SUBFOLDER_KEY.get(kind, "captacion"), "")),
                    auto_generated,
                ),
            )
        return doc_id

    def _render_case_docx_bytes(
        self,
        case: dict,
        kind: str,
        values: dict[str, str] | None = None,
        sprint: int = 0,
        code_override: str = "",
        allow_incomplete_signers: bool = False,
    ) -> tuple[str, bytes]:
        from scripts.legal_docx_engine import BrandAssets, build_docx_from_spec

        if kind not in DOCUMENT_FIELDS:
            raise ValueError("Tipo documental desconocido.")
        fields = DOCUMENT_FIELDS[kind]
        if case["service_type"] == "empresarial" and kind in ("plan_sprint", "control_desarrollo"):
            fields = ("Objetivo del servicio", "Actividades", "Entregables", "Seguimiento")
        values = values or {}
        doc_code = code_override or (kind.upper() + "-" + str(case["id"])[:6].upper() + (f"-S{sprint}" if sprint else ""))
        spec = {
            "code": doc_code,
            "title": DOCUMENT_TITLES.get(kind, kind.replace("_", " ").title()),
            "subtitle": case["client"],
            "version": "1.0",
            "date": now()[:10],
            "unit": case["units"],
            "category": document_group(kind),
            "issuer_name": case.get("issuer_name", ""),
            "issuer_nit": case.get("issuer_nit", ""),
            "left_signer_name": case.get("signer_name", ""),
            "left_signer_doc": case.get("issuer_nit", ""),
            "include_wompi": False,
            "include_signatures": kind in (
                "project_charter", "contrato_servicio", "sla", "acta_aceptacion", "acta_reunion",
                "contrato_personal", "acta_inicio", "tratamiento_datos",
            ),
            "sections": [
                {
                    "heading": "Identificación del Expediente",
                    "body": (
                        "Cliente: " + case["client"]
                        + "\n\nUnidad: " + case["units"]
                        + "\n\nReferencia CRM: " + (case.get("crm_reference") or "Registrado en Portal")
                        + (f"\n\nReferencia Jira: {case['jira_reference']}" if case.get("jira_reference") else "")
                    ),
                },
                *[
                    {
                        "heading": field,
                        "body": str(values.get(field) or "").strip() or "Pendiente de completar y revisar.",
                    }
                    for field in fields
                ],
            ],
        }
        if kind in ("contrato_servicio", "sla", "prestacion_servicios", "registro_factura"):
            spec["sections"][0]["body"] += "\n\nTerceros: " + case["third_party"]
        if spec["include_signatures"]:
            spec["right_signer_name"] = case.get("client_signer", "")
            spec["right_role"] = case.get("client_signer_role") or "Representante autorizado"
            if not allow_incomplete_signers and not all(
                case.get(key) for key in ("issuer_name", "issuer_nit", "signer_name", "client_signer")
            ):
                spec["sections"][0]["body"] += "\n\nPendiente de completar y revisar."
        if sprint:
            spec["sections"][0]["body"] += "\n\nSprint: " + str(sprint)
        assets = BrandAssets(
            BRAND_DIR / "statsolbi-kit-isotipo.png",
            BRAND_DIR / "statsolbi-kit-isotipo.png",
            BRAND_DIR / "wompi-qr-pago.png",
        )
        return doc_code, build_docx_from_spec(spec, assets)

    def generate_draft(self, ident, kind, author, values=None, sprint=0):
        case = self.get_case(ident)
        code, content = self._render_case_docx_bytes(
            case,
            kind,
            values=values,
            sprint=sprint,
            code_override=kind.upper() + "-" + uuid4().hex[:10].upper(),
            allow_incomplete_signers=False,
        )
        return self.attach(ident, kind, code + ".docx", content, author, sprint)

    def auto_upsert_document(
        self,
        ident: str,
        kind: str,
        *,
        author: str = "sistema-bpmn",
        sprint: int = 0,
        extra: dict | None = None,
        allow_update_draft: bool = True,
        suffix_tag: str = "",
    ) -> str | None:
        """Automatically generate or refresh an expediente .docx populated with client data and sync to Google Drive."""
        case = self.get_case(ident)
        existing_approved = any(
            d["kind"] == kind and d["sprint"] == sprint and d["status"] == "aprobado"
            for d in case["documents"]
        )
        if existing_approved and not suffix_tag:
            return None

        existing_draft = next(
            (
                d for d in case["documents"]
                if d["kind"] == kind and d["sprint"] == sprint and d["status"] == "borrador" and d.get("auto_generated")
            ),
            None,
        )
        if existing_draft and not allow_update_draft and not suffix_tag:
            return existing_draft["id"]

        auto_values = build_auto_field_values(case, kind, extra=extra)
        tag_part = f"-{suffix_tag}" if suffix_tag else (f"-S{sprint}" if sprint else "")
        doc_code = f"{kind.upper()}-{str(ident)[:6].upper()}{tag_part}"
        filename = f"{doc_code}.docx"
        _, content = self._render_case_docx_bytes(
            case,
            kind,
            values=auto_values,
            sprint=sprint,
            code_override=doc_code,
            allow_incomplete_signers=True,
        )

        sync_res = self.drive.sync_case_document(
            case_data=case,
            kind=kind,
            filename=filename,
            content=content,
        )
        if sync_res.get("provisioned_workspace"):
            pw = sync_res["provisioned_workspace"]
            self._update_case_json(ident, {
                "drive_synced": pw.get("drive_synced", False),
                "drive_mode": pw.get("drive_mode", "local_mirror"),
                "drive_folder_id": pw.get("drive_folder_id", ""),
                "drive_folder_url": pw.get("drive_folder_url", ""),
                "drive_subfolders": pw.get("drive_subfolders", {}),
            })

        if existing_draft and not suffix_tag:
            with self.db() as db:
                db.execute(
                    "UPDATE documents SET name=?, content=?, created=?, drive_url=?, subfolder=? WHERE id=? AND case_id=?",
                    (
                        filename,
                        content,
                        now(),
                        sync_res.get("drive_file_url", ""),
                        sync_res.get("subfolder_name", ""),
                        existing_draft["id"],
                        ident,
                    ),
                )
            return existing_draft["id"]

        return self.attach(ident, kind, filename, content, author, sprint=sprint, auto_generated=1)

    def auto_generate_phase_documents(
        self,
        ident: str,
        *,
        phase: str | None = None,
        author: str = "sistema-bpmn",
        refresh_existing_drafts: bool = False,
    ) -> list[str]:
        """Generate all required BPMN documents for the active phase with client info and upload to Google Drive."""
        case = self.get_case(ident)
        target_phase = phase or case["phase"]
        req_kinds = list(phase_requirements(case["service_type"]).get(target_phase, ()))
        if target_phase == "contratacion" and "tratamiento_datos" not in req_kinds:
            req_kinds.append("tratamiento_datos")

        sprint_num = (len(case["completed_sprints"]) + 1) if (target_phase == "desarrollo" and case["service_type"] != "empresarial") else 0
        generated_ids: list[str] = []
        for kind in req_kinds:
            doc_id = self.auto_upsert_document(
                ident,
                kind,
                author=author,
                sprint=sprint_num,
                extra={"sprint": sprint_num or 1},
                allow_update_draft=refresh_existing_drafts,
            )
            if doc_id:
                generated_ids.append(doc_id)
        return generated_ids

    def sync_all_to_drive(self, ident: str) -> dict:
        """Provision/verify Google Drive folders and sync every existing document in the expediente."""
        case = self.get_case(ident)
        prov = self.drive.provision_case_workspace(
            case_id=ident,
            client=case["client"],
            units=case["units"],
            service_type=case["service_type"],
        )
        self._update_case_json(ident, {
            "drive_synced": prov.get("drive_synced", False),
            "drive_mode": prov.get("drive_mode", "local_mirror"),
            "drive_folder_id": prov.get("drive_folder_id", ""),
            "drive_folder_url": prov.get("drive_folder_url", ""),
            "drive_subfolders": prov.get("drive_subfolders", {}),
            "mirror_path": prov.get("mirror_path", ""),
        })
        updated_case = self.get_case(ident)
        synced_docs = 0
        with self.db() as db:
            rows = db.execute("SELECT id,kind,name,content FROM documents WHERE case_id=?", (ident,)).fetchall()
            for r in rows:
                res = self.drive.sync_case_document(
                    case_data=updated_case,
                    kind=r["kind"],
                    filename=r["name"],
                    content=r["content"],
                )
                db.execute(
                    "UPDATE documents SET drive_url=?, subfolder=? WHERE id=? AND case_id=?",
                    (res.get("drive_file_url", ""), res.get("subfolder_name", ""), r["id"], ident),
                )
                if res.get("drive_synced"):
                    synced_docs += 1
        return {
            "case": self.get_case(ident),
            "drive_synced": prov.get("drive_synced", False),
            "drive_mode": prov.get("drive_mode", "local_mirror"),
            "drive_folder_url": prov.get("drive_folder_url", ""),
            "synced_documents": synced_docs,
            "total_documents": len(rows),
            "drive_error": prov.get("drive_error", ""),
        }

    def export_drive_zip(self, ident: str) -> tuple[str, bytes]:
        case = self.get_case(ident)
        with self.db() as db:
            rows = db.execute("SELECT kind,name,status,sprint,content FROM documents WHERE case_id=? ORDER BY created", (ident,)).fetchall()
        docs_with_bytes = [(dict(r), bytes(r["content"])) for r in rows]
        return self.drive.build_case_drive_zip(case, docs_with_bytes)

    def approve(self, ident, doc_id, reviewer):
        self.get_case(ident)
        with self.db() as db:
            doc = db.execute("SELECT name,kind,content FROM documents WHERE id=? AND case_id=?", (doc_id, ident)).fetchone()
            if doc and doc["name"].lower().endswith(".docx"):
                from io import BytesIO
                from docx import Document
                try:
                    document = Document(BytesIO(doc["content"]))
                    if any("Pendiente de completar y revisar." in p.text for p in document.paragraphs):
                        raise ValueError("Complete el borrador y adjunte la versión revisada antes de aprobar.")
                except ValueError:
                    raise
                except Exception as exc:
                    raise ValueError("No se pudo leer el documento Word.") from exc
            result = db.execute(
                "UPDATE documents SET status='aprobado', author=author || ? WHERE id=? AND case_id=? AND status='borrador'",
                (" · Revisado por " + reviewer, doc_id, ident),
            )
            if not result.rowcount:
                raise ValueError("Documento inexistente o ya aprobado.")

    def download(self, ident, doc_id):
        with self.db() as db:
            row = db.execute("SELECT name,content FROM documents WHERE id=? AND case_id=?", (doc_id, ident)).fetchone()
            if not row:
                raise KeyError("Documento inexistente.")
            return row["name"], row["content"]

    def advance(self, ident, author: str = "sistema-bpmn"):
        case = self.get_case(ident)
        if case["missing"]:
            raise ValueError("Faltan documentos aprobados: " + ", ".join(case["missing"]))
        if case["phase"] == "desarrollo" and case["service_type"] != "empresarial" and not case["completed_sprints"]:
            raise ValueError("Registre al menos un sprint con planificación y control aprobados.")
        index = PHASES.index(case["phase"])
        if index == len(PHASES) - 1:
            raise ValueError("El expediente ya está en operación.")
        next_phase = PHASES[index + 1]
        with self.db() as db:
            result = db.execute("UPDATE cases SET phase=? WHERE id=? AND phase=?", (next_phase, ident, case["phase"]))
            if not result.rowcount:
                raise ValueError("La fase cambió. Actualice el expediente.")

        # BPMN Event 2: Automatically generate & sync to Google Drive all documents for the newly entered phase!
        self.auto_generate_phase_documents(ident, phase=next_phase, author=author)
        return self.get_case(ident)

    def complete_sprint(self, ident, number, author: str = "sistema-bpmn"):
        case = self.get_case(ident)
        if case["phase"] != "desarrollo" or case["service_type"] == "empresarial":
            raise ValueError("Los sprints se completan durante el desarrollo de software o datos.")
        if number != len(case["completed_sprints"]) + 1:
            raise ValueError("Registre los sprints en orden.")
        approved = {d["kind"] for d in case["documents"] if d["sprint"] == number and d["status"] == "aprobado"}
        if not {"plan_sprint", "control_desarrollo"} <= approved:
            raise ValueError("Cada sprint requiere planificación y control aprobados.")
        with self.db() as db:
            db.execute("INSERT INTO sprints VALUES (?,?,?)", (ident, number, now()))

    def start_next_sprint_docs(self, ident: str, author: str = "sistema-bpmn") -> int:
        case = self.get_case(ident)
        if case["service_type"] == "empresarial":
            raise ValueError("Los servicios empresariales usan plan y control de servicio, no sprints.")
        next_num = len(case["completed_sprints"]) + 1
        for kind in ("plan_sprint", "control_desarrollo"):
            self.auto_upsert_document(
                ident,
                kind,
                author=author,
                sprint=next_num,
                extra={"sprint": next_num},
                allow_update_draft=False,
            )
        return next_num

    def billing_order(self, ident, milestone, progress, accepted, author: str = "sistema-bpmn"):
        case = self.get_case(ident)
        if milestone not in (1, 2, 3):
            raise ValueError("Hito inválido.")
        if not {1: progress >= 25, 2: progress >= 50, 3: accepted}[milestone]:
            raise ValueError("El hito aún no cumple el avance o la aceptación.")
        if not any(d["kind"] == "contrato_servicio" and d["status"] == "aprobado" for d in case["documents"]):
            raise ValueError("Se requiere contrato por servicio aprobado.")
        total = Decimal(case["contract_value"])
        first = (total * Decimal("0.25")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        amount = first if milestone < 3 else total - first * 2
        with self.db() as db:
            previous = db.execute("SELECT milestone FROM orders WHERE case_id=?", (ident,)).fetchall()
            if {r["milestone"] for r in previous} != set(range(1, milestone)):
                raise ValueError("Hito duplicado o pendiente de un hito anterior.")
            db.execute("INSERT INTO orders VALUES (?,?,?,?,?)",
                       (ident, milestone, str(amount), case["third_party"], now()))

        # BPMN Event 5a: Auto-generate milestone service order document & sync to Drive (07_Financiero_y_Facturacion)
        self.auto_upsert_document(
            ident,
            "prestacion_servicios",
            author=author,
            extra={"milestone": milestone, "progress": progress, "amount": str(amount)},
            suffix_tag=f"HITO{milestone}",
        )
        return {"milestone": milestone, "amount": str(amount), "third_party": case["third_party"]}

    def record_invoice_reference(self, ident, milestone, reference, author: str = "sistema-bpmn"):
        if not reference.strip():
            raise ValueError("Indique la referencia de la factura emitida por Finanzas.")
        with self.db() as db:
            ord_row = db.execute("SELECT amount FROM orders WHERE case_id=? AND milestone=?", (ident, milestone)).fetchone()
            if not ord_row:
                raise KeyError("Orden inexistente.")
            if db.execute("SELECT 1 FROM billing_receipts WHERE case_id=? AND milestone=?", (ident, milestone)).fetchone():
                raise ValueError("La orden ya tiene una factura vinculada.")
            db.execute("INSERT INTO billing_receipts VALUES (?,?,?,?)", (ident, milestone, reference, now()))

        # BPMN Event 5b: Auto-generate invoice reconciliation record & sync to Drive (07_Financiero_y_Facturacion)
        self.auto_upsert_document(
            ident,
            "registro_factura",
            author=author,
            extra={"milestone": milestone, "invoice_reference": reference.strip(), "amount": ord_row["amount"]},
            suffix_tag=f"HITO{milestone}",
        )

    def create_ticket(self, ident, request, author: str = "sistema-bpmn"):
        self.get_case(ident)
        if not request.strip():
            raise ValueError("Describa la solicitud.")
        ticket = uuid4().hex
        with self.db() as db:
            db.execute("INSERT INTO tickets VALUES (?,?,?,?,?)", (ticket, ident, request, "", "ingenieria"))

        # BPMN Event 6a: Auto-generate support intake document & sync to Drive (08_Operacion_y_Soporte)
        self.auto_upsert_document(
            ident,
            "registro_soporte",
            author=author,
            extra={"request": request.strip()},
            suffix_tag=f"TKT-{ticket[:6].upper()}",
        )
        return ticket

    def resolve_ticket(self, ident, ticket, resolution, author: str = "sistema-bpmn"):
        if not resolution.strip():
            raise ValueError("Incluya la ficha de resolución.")
        with self.db() as db:
            t_row = db.execute("SELECT request FROM tickets WHERE id=? AND case_id=?", (ticket, ident)).fetchone()
            result = db.execute(
                "UPDATE tickets SET resolution=?,status='revision_comercial' WHERE id=? AND case_id=? AND status='ingenieria'",
                (resolution, ticket, ident),
            )
            if not result.rowcount:
                raise ValueError("Solicitud no disponible para resolución.")

        # BPMN Event 6b: Auto-generate technical resolution ficha & sync to Drive (08_Operacion_y_Soporte)
        self.auto_upsert_document(
            ident,
            "soporte",
            author=author,
            extra={
                "request": t_row["request"] if t_row else "",
                "resolution": resolution.strip(),
                "commercial_confirmation": "En revisión comercial con el cliente.",
            },
            suffix_tag=f"RES-{ticket[:6].upper()}",
        )

    def close_ticket(self, ident, ticket, author: str = "sistema-bpmn"):
        with self.db() as db:
            t_row = db.execute("SELECT request, resolution FROM tickets WHERE id=? AND case_id=?", (ticket, ident)).fetchone()
            result = db.execute("UPDATE tickets SET status='cerrado' WHERE id=? AND case_id=? AND status='revision_comercial'", (ticket, ident))
            if not result.rowcount:
                raise ValueError("Primero registre la resolución técnica.")

        if t_row:
            self.auto_upsert_document(
                ident,
                "soporte",
                author=author,
                extra={
                    "request": t_row["request"],
                    "resolution": t_row["resolution"],
                    "commercial_confirmation": f"Confirmado con el cliente y cerrado formalmente el {now()[:10]}.",
                },
                suffix_tag=f"CIERRE-{ticket[:6].upper()}",
            )

    def save_record(self, kind, data):
        if kind not in ("personal", "producto", "asignacion", "evaluacion"):
            raise ValueError("Tipo de registro inválido.")
        if not str(data.get("name") or "").strip():
            raise ValueError("Indique un nombre.")
        ident = uuid4().hex
        with self.db() as db:
            db.execute("INSERT INTO records VALUES (?,?,?)", (ident, kind, json.dumps({**data, "created": now(), "status": "borrador"})))
        return ident

    def approve_record(self, ident, reviewer):
        with self.db() as db:
            row = db.execute("SELECT data FROM records WHERE id=?", (ident,)).fetchone()
            if not row:
                raise KeyError("Registro inexistente.")
            data = json.loads(row["data"])
            data.update(status="aprobado", reviewer=reviewer, reviewed=now())
            db.execute("UPDATE records SET data=? WHERE id=?", (json.dumps(data), ident))

    def list_records(self):
        with self.db() as db:
            return [{"id": r["id"], "kind": r["kind"], **json.loads(r["data"])}
                    for r in db.execute("SELECT * FROM records ORDER BY rowid DESC")]


def post_slack(channel, message):
    """Publish an explicitly requested business update to a configured channel."""
    token = os.getenv("CORPORATE_SLACK_BOT_TOKEN", "")
    if not token:
        raise ValueError("Slack no está configurado.")
    request = urllib.request.Request("https://slack.com/api/chat.postMessage",
        data=json.dumps({"channel": channel, "text": message}).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.load(response)
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ValueError("No fue posible entregar el mensaje a Slack.") from exc
    if not result.get("ok"):
        raise ValueError("Slack no aceptó el mensaje: " + str(result.get("error", "error")))
    return {"channel": result.get("channel"), "ts": result.get("ts")}
