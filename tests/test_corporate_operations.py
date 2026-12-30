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

    def test_bpmn_auto_generates_documents_across_lifecycle_and_syncs_google_drive(self):
        import xml.etree.ElementTree as ET
        import zipfile
        from portal.bff.adapters.google_drive_adapter import GoogleDriveExpedienteAdapter

        # 1. Validate all 14 OMG BPMN 2.0 XML files and BPMNDiagram geometry
        bpmn_dir = Path(__file__).resolve().parents[1] / "Base" / "docs" / "08-processes" / "bpmn"
        bpmn_files = sorted(bpmn_dir.glob("P-*.bpmn"))
        self.assertEqual(len(bpmn_files), 14)
        ns = {
            "bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL",
            "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI",
        }
        for bf in bpmn_files:
            root = ET.parse(bf).getroot()
            self.assertIsNotNone(root.find("bpmn:process", ns), f"Missing process in {bf.name}")
            self.assertIsNotNone(root.find("bpmndi:BPMNDiagram", ns), f"Missing BPMNDiagram in {bf.name}")

        # 2. Configure mocked Google Drive API v3 on adapter and verify automatic folder + document generation
        drive = GoogleDriveExpedienteAdapter(Path(self.temp.name) / "drive_data")
        drive.save_config(root_folder_id="https://drive.google.com/drive/folders/1RootFolderStatsFirmCo2026", access_token="ya29.fake_token")
        uploaded_files = []

        with patch.object(
            drive,
            "_ensure_drive_folder",
            side_effect=lambda tok, parent, name: {"id": f"fld_{name[:12]}", "url": f"https://drive.google.com/drive/folders/fld_{name[:12]}"},
        ), patch.object(
            drive,
            "_upload_or_update_drive_file",
            side_effect=lambda tok, parent, fname, raw, mime="": (
                uploaded_files.append((parent, fname, len(raw)))
                or {"id": f"file_{len(uploaded_files)}", "url": f"https://drive.google.com/file/d/file_{len(uploaded_files)}/view"}
            ),
        ):
            ops = CorporateOperations(Path(self.temp.name) / "auto_bpmn.sqlite", drive_adapter=drive)
            created = ops.create_case({
                "client": "Agroindustrias del Norte S.A.S.",
                "third_party": "TER-901222333",
                "units": "STATSOLBI & DAGROBI",
                "service_type": "software",
                "contract_value": "8000000",
                "crm_reference": "CRM-4",
                "issuer_name": "StatsolBI",
                "issuer_nit": "1019606600-1",
                "signer_name": "Adan Sanchez",
                "client_signer": "Maria Fernanda Ruiz",
                "scope_summary": "Sistema ERP y tableros BI integrados",
                "deliverables": "API FastAPI, Frontend Web y Tablero BI",
            })
            cid = created["id"]
            self.assertTrue(created["drive_synced"])
            self.assertIn("drive.google.com/drive/folders/", created["drive_folder_url"])

            # Opening case auto-generated registro_cliente in 01_Captacion_CRM with Drive URL!
            kinds_phase0 = {d["kind"]: d for d in created["documents"]}
            self.assertIn("registro_cliente", kinds_phase0)
            self.assertEqual(kinds_phase0["registro_cliente"]["subfolder"], "01_Captacion_CRM")
            self.assertTrue(kinds_phase0["registro_cliente"]["drive_url"].startswith("https://drive.google.com/file/"))

            # Walk through all 7 BPMN phases approving ONLY the auto-generated documents (zero manual uploads!)
            while True:
                curr = ops.get_case(cid)
                for doc in curr["documents"]:
                    if doc["status"] == "borrador":
                        ops.approve(cid, doc["id"], "revisor@statsolbi.com")
                if curr["phase"] == "desarrollo":
                    ops.complete_sprint(cid, 1)
                if curr["phase"] == "operacion":
                    break
                ops.advance(cid)

            # Execute billing milestone + invoice link + support ticket lifecycle -> auto-generates financial & support docs
            ops.billing_order(cid, 1, 25, False)
            ops.record_invoice_reference(cid, 1, "FE-2026-0105")
            tkt = ops.create_ticket(cid, "Ajustar filtro de fechas en tablero")
            ops.resolve_ticket(cid, tkt, "Filtro corregido y desplegado en Cloud Run")
            ops.close_ticket(cid, tkt)

            final_case = ops.get_case(cid)
            self.assertEqual(final_case["phase"], "operacion")
            final_kinds = {d["kind"] for d in final_case["documents"]}
            for expected_kind in (
                "registro_cliente", "ficha_estetica", "remision_cliente",
                "contrato_servicio", "orden_servicio", "tratamiento_datos",
                "project_charter", "requerimientos", "plan_desarrollo",
                "plan_sprint", "control_desarrollo", "pruebas",
                "ficha_calidad", "acta_aceptacion", "sla",
                "prestacion_servicios", "registro_factura", "registro_soporte", "soporte",
            ):
                self.assertIn(expected_kind, final_kinds)
            self.assertGreaterEqual(len(uploaded_files), 19)

            # Verify Drive ZIP export packages the 9 BPMN subfolders + index JSON
            zip_name, zip_bytes = ops.export_drive_zip(cid)
            self.assertTrue(zip_name.endswith("_Drive_BPMN.zip"))
            with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
                znames = zf.namelist()
                self.assertTrue(any("00_INDICE_EXPEDIENTE_BPMN.json" in n for n in znames))
                self.assertTrue(any("/04_Planeacion_y_Charter/" in n and n.endswith(".docx") for n in znames))
                self.assertTrue(any("/07_Financiero_y_Facturacion/" in n and n.endswith(".docx") for n in znames))


if __name__ == "__main__":
    unittest.main()
