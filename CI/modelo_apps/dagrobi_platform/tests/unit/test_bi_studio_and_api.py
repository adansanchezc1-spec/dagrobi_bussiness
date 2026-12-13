"""Pruebas integradas de la API BI Empresarial y Estudio Gradio v1 (bi-studio) (Fase 2)."""

from __future__ import annotations

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.api.routers.bi_ingestion_router import get_bi_service
from src.api.routers.bi_ingestion_router import router as bi_ingestion_router
from src.api.routers.bi_session_router import router as bi_session_router
from src.api.security.bi_session import BI_SESSION_COOKIE_NAME, bi_session_store
from src.api.security.jwt_handler import create_access_token
from src.bi_empresarial.adapters.bi_repository import InMemoryBiRepository
from src.bi_empresarial.adapters.secrets import FernetCipherAdapter
from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService
from src.bi_studio.api_client import BiStudioApiClient, StudioAuthContext
from src.bi_studio.app import StudioController


def _build_test_api(repo: InMemoryBiRepository) -> FastAPI:
    api = FastAPI()
    api.include_router(bi_session_router, prefix="/api/v1")
    api.include_router(bi_ingestion_router, prefix="/api/v1")
    svc = BiOnboardingIngestionService(repo, cipher=FernetCipherAdapter())
    api.dependency_overrides[get_bi_service] = lambda: svc
    return api


@pytest.fixture(autouse=True)
def _env_setup(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JWT_SECRET_KEY", "z" * 48)
    monkeypatch.setenv("BI_SECRETS_KEY", "y" * 48)
    monkeypatch.setenv("BI_PII_HMAC_KEY", "w" * 48)
    monkeypatch.setenv("BI_COOKIE_SECURE", "false")
    bi_session_store.clear_memory()


def test_bi_api_rbac_and_encrypted_db_never_leaks_dsn() -> None:
    repo = InMemoryBiRepository()
    client = TestClient(_build_test_api(repo))

    viewer_tok, _ = create_access_token(33, "lector@empresa.co", user_id=2, roles=["viewer"])
    analyst_tok, _ = create_access_token(33, "analista@empresa.co", user_id=3, roles=["analyst"])

    # Viewer puede descargar plantilla, pero no mutar ficha ni fuentes.
    tpl = client.get(
        "/api/v1/bi/templates/contabilidad?format=csv",
        headers={"Authorization": f"Bearer {viewer_tok}"},
    )
    assert tpl.status_code == 200
    assert b"cuenta_puc" in tpl.content

    forbidden_spec = client.post(
        "/api/v1/bi/specs",
        headers={"Authorization": f"Bearer {viewer_tok}"},
        json={
            "company_name": "Empresa 33",
            "sector": "agroindustria",
            "areas": ["finanzas"],
        },
    )
    assert forbidden_spec.status_code == 403

    db_resp = client.post(
        "/api/v1/bi/sources/db",
        headers={"Authorization": f"Bearer {analyst_tok}"},
        json={
            "name": "ERP Contable",
            "domain": "contabilidad",
            "dsn": "postgresql+psycopg://ro_user:super_secret_pw@erp.corp:5432/prod",
            "table_name": "public.asientos",
        },
    )
    assert db_resp.status_code == 201
    assert "super_secret_pw" not in db_resp.text
    assert db_resp.json()["has_credentials"] is True
    assert repo.get_encrypted_dsn(33, db_resp.json()["source_id"]) is not None


def test_bi_studio_controller_end_to_end_via_cookie_session() -> None:
    repo = InMemoryBiRepository()
    api = _build_test_api(repo)
    test_client = TestClient(api)

    jwt_tok, _ = create_access_token(55, "owner@agro55.co", user_id=10, roles=["owner"])
    sess_resp = test_client.post(
        "/api/v1/bi/session",
        headers={"Authorization": f"Bearer {jwt_tok}"},
    )
    assert sess_resp.status_code == 200
    cookie_val = test_client.cookies.get(BI_SESSION_COOKIE_NAME)
    assert cookie_val

    # Adaptador MockTransport redirigiendo httpx del BiStudioApiClient al TestClient de FastAPI.
    def _handler(request: httpx.Request) -> httpx.Response:
        path = request.url.raw_path.decode("ascii")
        resp = test_client.request(
            method=request.method,
            url=path,
            headers=dict(request.headers),
            content=request.content,
        )
        return httpx.Response(resp.status_code, headers=dict(resp.headers), content=resp.content)

    api_client = BiStudioApiClient(
        base_url="http://testserver/api/v1",
        transport=httpx.MockTransport(_handler),
    )
    ctrl = StudioController(api_client=api_client)
    auth = StudioAuthContext(session_cookie=cookie_val)

    # 1. Onboarding chat + guardado de ClientSpec.
    hist, draft, _ = ctrl.onboarding_chat_step(
        auth,
        message=(
            "Nuestra empresa AgroSur trabaja en agroindustria, mediana, "
            "áreas contabilidad y finanzas"
        ),
        history=[],
        draft={},
    )
    assert len(hist) == 1
    assert "contabilidad" in draft["areas"]

    spec_msg = ctrl.save_spec_form(
        auth,
        company_name="AgroSur S.A.S.",
        sector="agroindustria",
        company_size="mediana",
        areas=["contabilidad", "finanzas"],
        objectives_text="Controlar margen operacional",
        kpis_text="margen_ebitda, utilidad_neta",
    )
    assert "ClientSpec v1" in spec_msg

    # 2. Descarga de plantilla y subida de archivo contable con columnas desordenadas.
    tpl_path = ctrl.prepare_template_file(auth, domain="contabilidad", file_format="xlsx")
    assert tpl_path.endswith("plantilla_contabilidad.xlsx")

    messy_accounting = (
        b"Comprobante;Fecha_Asiento;Cod_Cta;Debe;Haber;Glosa\n"
        b"JE-10;2026-11-15;111005;3200000;0;Recaudo\n"
        b"JE-10;2026-11-15;413505;0;3200000;Venta\n"
    )
    source_id, table_rows, summary, prelim_md = ctrl.upload_file_and_propose(
        auth,
        domain="contabilidad",
        filename="libro_nov.csv",
        content=messy_accounting,
    )
    assert source_id is not None
    assert "2" in summary
    assert "DAMA-BOK" in prelim_md
    assert len(table_rows) == 6

    # 3. Confirmación humana del mapeo y generación de reporte final.
    final_md = ctrl.confirm_mapping_rows(
        auth,
        source_id=source_id,
        domain="contabilidad",
        table_rows=table_rows,
    )
    assert "PASSED" in final_md
    assert "CUADRADA" in final_md
    assert "no constituyen asesoría contable" in final_md

    # 4. Endpoints de consulta y errores controlados en StudioApiClient.
    latest_spec = api_client.get_latest_spec(auth)
    assert latest_spec["spec"]["company_name"] == "AgroSur S.A.S."
    canon_fields = api_client.get_canonical_fields(auth, domain="contabilidad")
    assert any(f["name"] == "cuenta_puc" for f in canon_fields)
    q_report = api_client.get_quality_report(auth, source_id=source_id)
    assert q_report["status"] == "passed"

    sources_resp = test_client.get(
        "/api/v1/bi/sources", cookies={BI_SESSION_COOKIE_NAME: cookie_val}
    )
    assert sources_resp.status_code == 200
    assert len(sources_resp.json()) == 1

    prop_resp = test_client.get(
        f"/api/v1/bi/mappings/{source_id}/proposal",
        cookies={BI_SESSION_COOKIE_NAME: cookie_val},
    )
    assert prop_resp.status_code == 200

    assert "selecciona" in ctrl.confirm_mapping_rows(
        auth, source_id=None, domain="contabilidad", table_rows=[]
    ).lower()
    err_msg = ctrl.save_spec_form(
        auth,
        company_name="X",  # < 2 chars -> 422
        sector="agro",
        company_size="mediana",
        areas=["finanzas"],
        objectives_text="",
        kpis_text="",
    )
    assert "Error guardando ficha" in err_msg
