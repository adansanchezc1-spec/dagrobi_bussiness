"""Business records for the corporate document and client lifecycle."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3
import urllib.error
import urllib.request
from uuid import uuid4

from scripts.corporate_document_catalog import DOCUMENT_FIELDS, PHASE_REQUIREMENTS, brand_keys, phase_requirements

PHASES = tuple(PHASE_REQUIREMENTS)


def now():
    return datetime.now(timezone.utc).isoformat()


class CorporateOperations:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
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
            if "sprint" not in {row["name"] for row in db.execute("PRAGMA table_info(documents)")}:
                db.execute("ALTER TABLE documents ADD COLUMN sprint INTEGER NOT NULL DEFAULT 0")

    @contextmanager
    def db(self):
        connection = sqlite3.connect(self.path, timeout=15)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def create_case(self, data):
        brand_keys(data["units"])
        if not data.get("client") or not data.get("third_party"):
            raise ValueError("Indique cliente y referencia de Terceros.")
        if data.get("service_type") not in ("software", "datos", "empresarial"):
            raise ValueError("Tipo de servicio inválido.")
        from decimal import Decimal, InvalidOperation
        try:
            amount = Decimal(str(data.get("contract_value", "0")))
            if not amount.is_finite() or amount < 0:
                raise ValueError("Valor contractual inválido.")
        except InvalidOperation as exc:
            raise ValueError("Valor contractual inválido.") from exc
        data = {**data, "contract_value": str(amount), "created": now()}
        ident = uuid4().hex
        with self.db() as db:
            db.execute("INSERT INTO cases VALUES (?,?,?)", (ident, json.dumps(data), PHASES[0]))
        return self.get_case(ident)

    def get_case(self, ident):
        with self.db() as db:
            row = db.execute("SELECT * FROM cases WHERE id=?", (ident,)).fetchone()
            if not row:
                raise KeyError("Expediente inexistente.")
            docs = [dict(r) for r in db.execute(
                "SELECT id,kind,name,status,author,created,sprint FROM documents WHERE case_id=? ORDER BY created", (ident,))]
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
        return {"id": ident, **data, "phase": row["phase"],
                "documents": docs, "orders": orders, "tickets": tickets, "completed_sprints": sprints,
                "missing": [kind for kind in required if kind not in approved]}

    def list_cases(self):
        with self.db() as db:
            ids = [r["id"] for r in db.execute("SELECT id FROM cases ORDER BY rowid DESC")]
        return [self.get_case(ident) for ident in ids]

    def update_links(self, ident, links):
        self.get_case(ident)
        allowed = {"crm_reference", "slack_channel", "engineering_channel", "issuer_name",
                   "issuer_nit", "signer_name", "client_signer", "client_signer_role"}
        with self.db() as db:
            row = db.execute("SELECT data FROM cases WHERE id=?", (ident,)).fetchone()
            data = json.loads(row["data"])
            data.update({k: v for k, v in links.items() if k in allowed})
            db.execute("UPDATE cases SET data=? WHERE id=?", (json.dumps(data), ident))
        return self.get_case(ident)

    def link_jira(self, ident, issue):
        with self.db() as db:
            row = db.execute("SELECT data FROM cases WHERE id=?", (ident,)).fetchone()
            if not row:
                raise KeyError("Expediente inexistente.")
            data = json.loads(row["data"])
            data["jira_reference"] = issue["key"]
            data["jira_url"] = issue.get("url", "")
            db.execute("UPDATE cases SET data=? WHERE id=?", (json.dumps(data), ident))

    def attach(self, ident, kind, name, content, author, sprint=0):
        self.get_case(ident)
        if kind not in DOCUMENT_FIELDS and kind != "otro":
            raise ValueError("Tipo documental desconocido.")
        if not content or len(content) > 10 * 1024 * 1024:
            raise ValueError("El archivo debe tener entre 1 byte y 10 MB.")
        if sprint < 0:
            raise ValueError("Número de sprint inválido.")
        doc_id = uuid4().hex
        with self.db() as db:
            db.execute("INSERT INTO documents (id,case_id,kind,name,content,status,author,created,sprint) VALUES (?,?,?,?,?,?,?,?,?)",
                       (doc_id, ident, kind, Path(name).name, content, "borrador", author, now(), sprint))
        return doc_id

    def generate_draft(self, ident, kind, author, values=None, sprint=0):
        from scripts.legal_docx_engine import BrandAssets, build_docx_from_spec
        from scripts.corporate_document_catalog import BRAND_DIR, DOCUMENT_TITLES, document_group
        case = self.get_case(ident)
        if kind not in DOCUMENT_FIELDS:
            raise ValueError("Tipo documental desconocido.")
        fields = DOCUMENT_FIELDS[kind]
        if case["service_type"] == "empresarial" and kind in ("plan_sprint", "control_desarrollo"):
            fields = ("Objetivo del servicio", "Actividades", "Entregables", "Seguimiento")
        values = values or {}
        spec = {
            "code": kind.upper() + "-" + uuid4().hex[:10].upper(),
            "title": DOCUMENT_TITLES.get(kind, kind.replace("_", " ").title()),
            "subtitle": case["client"], "version": "1.0", "date": now()[:10],
            "unit": case["units"], "category": document_group(kind),
            "issuer_name": case.get("issuer_name", ""), "issuer_nit": case.get("issuer_nit", ""),
            "left_signer_name": case.get("signer_name", ""),
            "left_signer_doc": case.get("issuer_nit", ""),
            "include_wompi": False, "include_signatures": kind in (
                "project_charter", "contrato_servicio", "sla", "acta_aceptacion", "acta_reunion",
                "contrato_personal", "acta_inicio", "tratamiento_datos"),
            "sections": [
                {"heading": "Identificación", "body": "Cliente: " + case["client"] +
                 "\n\nReferencia CRM: " + (case.get("crm_reference") or "Pendiente")},
                *[{"heading": field, "body": str(values.get(field) or "").strip() or
                   "Pendiente de completar y revisar."} for field in fields],
            ],
        }
        if kind in ("contrato_servicio", "sla"):
            spec["sections"][0]["body"] += "\n\nTerceros: " + case["third_party"]
        if spec["include_signatures"]:
            spec["right_signer_name"] = case.get("client_signer", "")
            spec["right_role"] = case.get("client_signer_role") or "Representante autorizado"
            if not all(case.get(key) for key in ("issuer_name", "issuer_nit", "signer_name", "client_signer")):
                spec["sections"][0]["body"] += "\n\nPendiente de completar y revisar."
        if sprint:
            spec["sections"][0]["body"] += "\n\nSprint: " + str(sprint)
        assets = BrandAssets(BRAND_DIR / "statsolbi-kit-isotipo.png",
                             BRAND_DIR / "statsolbi-kit-isotipo.png", BRAND_DIR / "wompi-qr-pago.png")
        content = build_docx_from_spec(spec, assets)
        return self.attach(ident, kind, spec["code"] + ".docx", content, author, sprint)

    def approve(self, ident, doc_id, reviewer):
        self.get_case(ident)
        with self.db() as db:
            doc = db.execute("SELECT name,content FROM documents WHERE id=? AND case_id=?", (doc_id, ident)).fetchone()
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
            result = db.execute("UPDATE documents SET status='aprobado', author=author || ? WHERE id=? AND case_id=? AND status='borrador'",
                                (" · Revisado por " + reviewer, doc_id, ident))
            if not result.rowcount:
                raise ValueError("Documento inexistente o ya aprobado.")

    def download(self, ident, doc_id):
        with self.db() as db:
            row = db.execute("SELECT name,content FROM documents WHERE id=? AND case_id=?", (doc_id, ident)).fetchone()
            if not row:
                raise KeyError("Documento inexistente.")
            return row["name"], row["content"]

    def advance(self, ident):
        case = self.get_case(ident)
        if case["missing"]:
            raise ValueError("Faltan documentos aprobados: " + ", ".join(case["missing"]))
        if case["phase"] == "desarrollo" and case["service_type"] != "empresarial" and not case["completed_sprints"]:
            raise ValueError("Registre al menos un sprint con planificación y control aprobados.")
        index = PHASES.index(case["phase"])
        if index == len(PHASES) - 1:
            raise ValueError("El expediente ya está en operación.")
        with self.db() as db:
            result = db.execute("UPDATE cases SET phase=? WHERE id=? AND phase=?", (PHASES[index + 1], ident, case["phase"]))
            if not result.rowcount:
                raise ValueError("La fase cambió. Actualice el expediente.")
        return self.get_case(ident)

    def complete_sprint(self, ident, number):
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

    def billing_order(self, ident, milestone, progress, accepted):
        from decimal import Decimal, ROUND_HALF_UP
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
        return {"milestone": milestone, "amount": str(amount), "third_party": case["third_party"]}

    def record_invoice_reference(self, ident, milestone, reference):
        if not reference.strip():
            raise ValueError("Indique la referencia de la factura emitida por Finanzas.")
        with self.db() as db:
            if not db.execute("SELECT 1 FROM orders WHERE case_id=? AND milestone=?", (ident, milestone)).fetchone():
                raise KeyError("Orden inexistente.")
            if db.execute("SELECT 1 FROM billing_receipts WHERE case_id=? AND milestone=?", (ident, milestone)).fetchone():
                raise ValueError("La orden ya tiene una factura vinculada.")
            db.execute("INSERT INTO billing_receipts VALUES (?,?,?,?)", (ident, milestone, reference, now()))

    def create_ticket(self, ident, request):
        self.get_case(ident)
        if not request.strip():
            raise ValueError("Describa la solicitud.")
        ticket = uuid4().hex
        with self.db() as db:
            db.execute("INSERT INTO tickets VALUES (?,?,?,?,?)", (ticket, ident, request, "", "ingenieria"))
        return ticket

    def resolve_ticket(self, ident, ticket, resolution):
        if not resolution.strip():
            raise ValueError("Incluya la ficha de resolución.")
        with self.db() as db:
            result = db.execute("UPDATE tickets SET resolution=?,status='revision_comercial' WHERE id=? AND case_id=? AND status='ingenieria'",
                                (resolution, ticket, ident))
            if not result.rowcount:
                raise ValueError("Solicitud no disponible para resolución.")

    def close_ticket(self, ident, ticket):
        with self.db() as db:
            result = db.execute("UPDATE tickets SET status='cerrado' WHERE id=? AND case_id=? AND status='revision_comercial'", (ticket, ident))
            if not result.rowcount:
                raise ValueError("Primero registre la resolución técnica.")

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
