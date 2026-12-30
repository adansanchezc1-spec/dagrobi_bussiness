"""Portal endpoints for corporate business workflows."""
import os
import urllib.error
from pathlib import Path
from typing import Literal
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from pydantic import BaseModel, Field

from portal.bff.corporate_operations import CorporateOperations, post_slack
from scripts.corporate_document_catalog import DOCUMENTS, DOCUMENT_FIELDS, DOCUMENT_GROUPS, PHASE_REQUIREMENTS


class CaseInput(BaseModel):
    client: str = Field(min_length=1, max_length=180)
    third_party: str = Field(min_length=1, max_length=120)
    units: Literal["DAGROBI", "STATSOLBI", "STATSOLBI & DAGROBI"]
    service_type: Literal["software", "datos", "empresarial"]
    contract_value: str = "0"
    crm_reference: str = ""
    slack_channel: str = ""
    engineering_channel: str = ""
    issuer_name: str = ""
    issuer_nit: str = ""
    signer_name: str = ""
    client_signer: str = ""
    client_signer_role: str = ""


class OrderInput(BaseModel):
    milestone: int
    progress: float = Field(ge=0, le=100)
    accepted: bool = False


class TextInput(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


class LinksInput(BaseModel):
    crm_reference: str | None = None
    slack_channel: str | None = None
    engineering_channel: str | None = None
    issuer_name: str | None = None
    issuer_nit: str | None = None
    signer_name: str | None = None
    client_signer: str | None = None
    client_signer_role: str | None = None


class SlackInput(TextInput):
    destination: Literal["cliente", "ingenieria"] = "cliente"


class DraftInput(BaseModel):
    kind: str
    values: dict[str, str] = Field(default_factory=dict)
    sprint: int = Field(default=0, ge=0)


class RecordInput(BaseModel):
    kind: Literal["personal", "producto", "asignacion", "evaluacion"]
    data: dict


def make_corporate_router(require_permission, jira_factory=None):
    router = APIRouter(prefix="/admin-api/corporate", tags=["Operación corporativa"])
    read = Depends(require_permission("legal:read"))
    write = Depends(require_permission("crm:write"))
    review = Depends(require_permission("legal:read"))

    def store():
        default = Path(__file__).resolve().parents[2] / ".corporate-data" / "operations.sqlite"
        return CorporateOperations(os.getenv("HUB_CORPORATE_DB") or default)

    def run(fn, *args):
        try:
            return fn(*args)
        except KeyError as exc:
            raise HTTPException(404, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc

    @router.get("/catalog")
    def catalog(_=read):
        return {"categories": DOCUMENTS, "phases": PHASE_REQUIREMENTS,
                "document_types": list(DOCUMENT_FIELDS), "fields": DOCUMENT_FIELDS, "groups": DOCUMENT_GROUPS}

    @router.get("/cases")
    def cases(_=read):
        return {"items": store().list_cases()}

    @router.post("/cases", status_code=201)
    def create_case(payload: CaseInput, _=write):
        return run(store().create_case, payload.model_dump())

    @router.get("/cases/{ident}")
    def case(ident: str, _=read):
        return run(store().get_case, ident)

    @router.put("/cases/{ident}/links")
    def links(ident: str, payload: LinksInput, _=write):
        return run(store().update_links, ident, payload.model_dump(exclude_none=True))

    @router.post("/cases/{ident}/documents", status_code=201)
    async def attach(ident: str, kind: str = Form(...), file: UploadFile = File(...),
                     sprint: int = Form(0, ge=0), user=write):
        content = await file.read(10 * 1024 * 1024 + 1)
        doc_id = run(store().attach, ident, kind, file.filename or "documento", content, user.email, sprint)
        return {"id": doc_id}

    @router.get("/cases/{ident}/documents/{doc_id}")
    def download(ident: str, doc_id: str, format: Literal["original", "pdf"] = "original", _=read):
        name, content = run(store().download, ident, doc_id)
        if format == "pdf":
            if not name.lower().endswith(".docx"):
                raise HTTPException(400, "La conversión requiere un archivo Word.")
            from scripts.corporate_pdf import word_to_pdf
            content = run(word_to_pdf, content)
            name = str(Path(name).with_suffix(".pdf"))
        return Response(content, media_type="application/octet-stream",
                        headers={"Content-Disposition": "attachment; filename*=UTF-8''" + quote(name, safe="")})

    @router.post("/cases/{ident}/drafts", status_code=201)
    def draft(ident: str, payload: DraftInput, user=write):
        return {"id": run(store().generate_draft, ident, payload.kind, user.email, payload.values, payload.sprint)}

    @router.post("/cases/{ident}/sprints/{number}/complete")
    def complete_sprint(ident: str, number: int, _=write):
        run(store().complete_sprint, ident, number)
        return {"status": "completado"}

    @router.post("/cases/{ident}/documents/{doc_id}/approve")
    def approve(ident: str, doc_id: str, user=review):
        if user.role not in {"ADMIN", "DIR", "HR-FIN", "DA", "COMERCIAL", "FINANZAS"}:
            raise HTTPException(403, "Se requiere un responsable de revisión.")
        run(store().approve, ident, doc_id, user.email)
        return {"status": "aprobado"}

    @router.post("/cases/{ident}/advance")
    def advance(ident: str, _=write):
        return run(store().advance, ident)

    @router.post("/cases/{ident}/engineering")
    def engineering(ident: str, _=Depends(require_permission("jira:write"))):
        if jira_factory is None:
            raise HTTPException(503, "Jira no está configurado.")
        db = store()
        case = run(db.get_case, ident)
        if case.get("jira_reference"):
            return {"key": case["jira_reference"], "url": case.get("jira_url", "")}
        approved = {d["kind"] for d in case["documents"] if d["status"] == "aprobado"}
        if not {"contrato_servicio", "orden_servicio"} <= approved:
            raise HTTPException(400, "Apruebe el contrato y la orden de servicio antes de remitir.")
        try:
            issue = jira_factory().create_issue(
                summary="Remisión de servicio · " + case["client"],
                description="Expediente: " + ident + "\nUnidad: " + case["units"] +
                            "\nCRM: " + (case.get("crm_reference") or "Pendiente") +
                            "\nServicio: " + case["service_type"] + "\nPlanificar entregables y sprints.",
                labels=["corporativo", "remision-comercial"],
            )
        except urllib.error.URLError as exc:
            raise HTTPException(502, "No fue posible crear la remisión en Jira.") from exc
        run(db.link_jira, ident, issue)
        return issue

    @router.post("/cases/{ident}/orders")
    def order(ident: str, payload: OrderInput, _=write):
        return run(store().billing_order, ident, payload.milestone, payload.progress, payload.accepted)

    @router.post("/cases/{ident}/orders/{milestone}/invoice")
    def invoice_reference(ident: str, milestone: int, payload: TextInput, user=review):
        if user.role not in {"ADMIN", "DIR", "HR-FIN", "FINANZAS"}:
            raise HTTPException(403, "Se requiere un responsable financiero.")
        run(store().record_invoice_reference, ident, milestone, payload.text)
        return {"status": "factura_vinculada"}

    @router.post("/cases/{ident}/tickets")
    def ticket(ident: str, payload: TextInput, _=write):
        return {"id": run(store().create_ticket, ident, payload.text)}

    @router.post("/cases/{ident}/tickets/{ticket_id}/resolve")
    def resolve(ident: str, ticket_id: str, payload: TextInput, _=write):
        run(store().resolve_ticket, ident, ticket_id, payload.text)
        return {"status": "revision_comercial"}

    @router.post("/cases/{ident}/tickets/{ticket_id}/close")
    def close(ident: str, ticket_id: str, _=write):
        run(store().close_ticket, ident, ticket_id)
        return {"status": "cerrado"}

    @router.post("/cases/{ident}/slack")
    def slack(ident: str, payload: SlackInput, _=write):
        case = run(store().get_case, ident)
        channel = case.get("slack_channel" if payload.destination == "cliente" else "engineering_channel")
        if not channel:
            raise HTTPException(400, "Vincule primero el canal Slack correspondiente.")
        return run(post_slack, channel, payload.text)

    @router.post("/records")
    def save_record(payload: RecordInput, _=write):
        return {"id": run(store().save_record, payload.kind, payload.data)}

    @router.get("/records")
    def records(_=read):
        return {"items": store().list_records()}

    @router.post("/records/{ident}/approve")
    def approve_record(ident: str, user=review):
        if user.role not in {"ADMIN", "DIR", "HR-FIN", "DA", "COMERCIAL", "FINANZAS"}:
            raise HTTPException(403, "Se requiere un responsable de revisión.")
        run(store().approve_record, ident, user.email)
        return {"status": "aprobado"}

    return router
