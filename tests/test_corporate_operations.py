import io
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from docx import Document
from portal.bff.corporate_operations import CorporateOperations
from scripts.corporate_document_catalog import BRAND_DIR, PHASE_REQUIREMENTS
from scripts.legal_docx_engine import BrandAssets, build_docx_from_spec


class CorporateOperationsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = CorporateOperations(Path(self.temp.name) / "test.sqlite")
        self.case = self.store.create_case({
            "client": "Cliente de prueba", "third_party": "T-1",
            "units": "STATSOLBI & DAGROBI", "service_type": "datos",
            "contract_value": "1000.00",
        })["id"]

    def approved(self, kind):
        doc = self.store.attach(self.case, kind, "evidencia.txt", b"Revisado", "autor")
        self.store.approve(self.case, doc, "revisor")

    def test_phase_requires_approved_evidence(self):
        with self.assertRaises(ValueError):
            self.store.advance(self.case)
        for phase, required in PHASE_REQUIREMENTS.items():
            self.assertEqual(self.store.get_case(self.case)["phase"], phase)
            for kind in required:
                if phase == "desarrollo":
                    doc = self.store.attach(self.case, kind, "evidencia.txt", b"Revisado", "autor", sprint=1)
                    self.store.approve(self.case, doc, "revisor")
                else:
                    self.approved(kind)
            if phase == "desarrollo":
                self.store.complete_sprint(self.case, 1)
            if phase != "operacion":
                self.store.advance(self.case)

    def test_billing_and_support(self):
        self.approved("contrato_servicio")
        with self.assertRaises(ValueError):
            self.store.billing_order(self.case, 2, 50, False)
        first = self.store.billing_order(self.case, 1, 25, False)
        self.assertEqual(first["amount"], "250.00")
        with self.assertRaises(ValueError):
            self.store.billing_order(self.case, 1, 25, False)
        self.store.billing_order(self.case, 2, 50, False)
        self.assertEqual(self.store.billing_order(self.case, 3, 100, True)["amount"], "500.00")
        ticket = self.store.create_ticket(self.case, "Solicitud")
        with self.assertRaises(ValueError):
            self.store.close_ticket(self.case, ticket)
        self.store.resolve_ticket(self.case, ticket, "Resuelto")
        self.store.close_ticket(self.case, ticket)
        self.assertEqual(self.store.get_case(self.case)["tickets"][0]["status"], "cerrado")

    def test_generated_draft_needs_completion(self):
        doc = self.store.generate_draft(self.case, "project_charter", "autor")
        name, content = self.store.download(self.case, doc)
        self.assertTrue(name.endswith(".docx"))
        self.assertEqual(len(Document(io.BytesIO(content)).inline_shapes), 2)
        with self.assertRaises(ValueError):
            self.store.approve(self.case, doc, "revisor")

    def test_single_brand(self):
        assets = BrandAssets(BRAND_DIR / "statsolbi-kit-isotipo.png",
                             BRAND_DIR / "statsolbi-kit-isotipo.png", BRAND_DIR / "wompi-qr-pago.png")
        for unit in ("DAGROBI", "STATSOLBI"):
            raw = build_docx_from_spec({"unit": unit, "title": "Prueba", "include_signatures": False}, assets)
            doc = Document(io.BytesIO(raw))
            self.assertEqual(len(doc.inline_shapes), 1)

    def test_portal_case_workflow(self):
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from portal.bff.corporate_routes import make_corporate_router
        app = FastAPI()
        user = SimpleNamespace(email="revisor@example.test", role="DIR")
        calls = []
        def create_issue(**kwargs):
            calls.append(kwargs)
            return {"key": "DAG-1", "url": "https://example.test/DAG-1"}
        jira = SimpleNamespace(create_issue=create_issue)
        app.router.routes.extend(make_corporate_router(lambda permission: lambda: user, lambda: jira).routes)
        with patch.dict("os.environ", {"HUB_CORPORATE_DB": str(Path(self.temp.name) / "api.sqlite")}):
            client = TestClient(app)
            response = client.post("/admin-api/corporate/cases", json={
                "client": "Cliente", "third_party": "T-2", "units": "DAGROBI",
                "service_type": "empresarial", "contract_value": "100",
            })
            self.assertEqual(response.status_code, 201, response.text)
            ident = response.json()["id"]
            base = "/admin-api/corporate/cases/" + ident
            response = client.post(base + "/drafts", json={
                "kind": "registro_cliente",
                "values": {"Cliente": "Cliente", "Necesidad": "Asesoría", "Contacto responsable": "Comercial"},
            })
            self.assertEqual(response.status_code, 201, response.text)
            doc = response.json()["id"]
            self.assertEqual(client.post(base + "/documents/" + doc + "/approve").status_code, 200)
            self.assertEqual(client.post(base + "/advance").json()["phase"], "remision")
            store = CorporateOperations(Path(self.temp.name) / "api.sqlite")
            for kind in ("contrato_servicio", "orden_servicio"):
                item = store.attach(ident, kind, "evidencia.txt", b"Revisado", "autor")
                store.approve(ident, item, "revisor")
            self.assertEqual(client.post(base + "/engineering").json()["key"], "DAG-1")
            self.assertEqual(client.post(base + "/engineering").json()["key"], "DAG-1")
            self.assertEqual(len(calls), 1)

    def test_pancha_fills_corporate_drafts_and_administers_cases_with_hitl(self):
        import json
        from fastapi.testclient import TestClient
        from portal.bff.adapters.document_editor_adapter import DocumentEditorAdapter
        from portal.bff.adapters.pancha_ai_adapter import PanchaOrchestrator
        from portal.bff.auth import HubAuthStore
        from portal.bff.config import BffSettings
        from portal.bff.main import create_app

        auth = HubAuthStore(Path(self.temp.name) / "auth.sqlite", secret_key="c" * 44)
        auth.bootstrap_admin(full_name="Admin", email="admin@statsfirmco.com", password="StrongPassword#2026")
        _, token = auth.authenticate("admin@statsfirmco.com", "StrongPassword#2026")
        headers = {"Authorization": f"Bearer {token}"}
        corp_db = str(Path(self.temp.name) / "corp_pancha.sqlite")

        with patch.dict("os.environ", {"HUB_CORPORATE_DB": corp_db}):
            app = create_app(
                BffSettings("", "owner/repo", "", "", "", "CRM", "Tarea", llm_api_key="AIzaFakeRealLengthKey12345"),
                auth_store=auth,
                doc_editor=DocumentEditorAdapter(storage_dir=Path(self.temp.name) / "docs"),
            )
            client = TestClient(app)

            # 1. Fill corporate draft fields (e.g., project_charter) from uploaded document
            with patch.object(
                PanchaOrchestrator,
                "fill_structured_fields",
                return_value={
                    "fields": {"Propósito": "Unificar ERP y BI", "Objetivos": "Reducir reprocesos 40%"},
                    "unfilled": ["Riesgos"],
                },
            ):
                draft_fill = client.post(
                    "/admin-api/pancha/fill-corporate-fields",
                    headers=headers,
                    data={
                        "target_mode": "draft",
                        "draft_kind": "project_charter",
                        "service_type": "software",
                        "external_processing_confirmed": "true",
                    },
                    files={"file": ("brief.txt", b"Proposito: Unificar ERP y BI", "text/plain")},
                )
            self.assertEqual(draft_fill.status_code, 200, draft_fill.text)
            self.assertEqual(draft_fill.json()["fields"]["Propósito"], "Unificar ERP y BI")

            # 2. Upload document directly in Pancha chat to create a corporate expediente via HITL
            with patch.object(
                PanchaOrchestrator,
                "fill_structured_fields",
                return_value={
                    "fields": {
                        "client": "Advanced Gear OFS S.A.S.",
                        "third_party": "TER-AG-01",
                        "units": "STATSOLBI",
                        "service_type": "software",
                        "contract_value": "11100000",
                    },
                    "unfilled": [],
                },
            ):
                chat_up = client.post(
                    "/admin-api/pancha/chat-upload",
                    headers=headers,
                    data={
                        "message": "Crea un expediente corporativo con este documento",
                        "external_processing_confirmed": "true",
                    },
                    files={"file": ("contrato.md", b"# Advanced Gear OFS S.A.S.\nValor: 11100000", "text/markdown")},
                )
            self.assertEqual(chat_up.status_code, 200, chat_up.text)
            payload = chat_up.json()
            self.assertTrue(payload["requires_approval"])
            self.assertEqual(payload["pending_action"]["action_type"], "create_corporate_case")
            self.assertEqual(payload["ui_action"]["type"], "open_and_fill_corporate_case")

            # Approve HITL action and confirm real corporate case was persisted
            action_id = payload["pending_action"]["action_id"]
            approved = client.post(f"/admin-api/pancha/actions/{action_id}/approve", headers=headers)
            self.assertEqual(approved.status_code, 200, approved.text)
            self.assertEqual(approved.json()["result"]["client"], "Advanced Gear OFS S.A.S.")
            self.assertEqual(len(CorporateOperations(corp_db).list_cases()), 1)


if __name__ == "__main__":
    unittest.main()
