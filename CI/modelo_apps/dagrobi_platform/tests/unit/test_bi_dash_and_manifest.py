"""Pruebas de TenantManifest YAML, DashboardSpec, parches y renderer bi-dash (Fase 3)."""

from __future__ import annotations

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.api.routers.bi_analytics_router import get_bi_analytics_repo
from src.api.routers.bi_analytics_router import router as bi_analytics_router
from src.api.security.jwt_handler import create_access_token
from src.bi_dash.api_client import BiDashApiClient, DashAuthContext
from src.bi_dash.renderer import (
    DashRenderController,
    build_plotly_figure,
    format_provenance_caption,
    paginate_rows,
)
from src.bi_empresarial.adapters.bi_repository import InMemoryBiRepository
from src.bi_empresarial.catalog.registry import load_kpi_catalog
from src.bi_empresarial.dashboards.spec import (
    DashboardSpec,
    SpecPatch,
    SpecPatchOp,
    apply_spec_patch,
)
from src.bi_empresarial.domain.client_spec import parse_tenant_manifest_yaml

_SAMPLE_MANIFEST_YAML = """
version: 1
tenant: comercializadora-xyz
empresa: {nombre: Comercializadora XYZ, sector: comercio_agro, tamano: pyme, moneda: COP, pais: CO}
areas: [finanzas, contabilidad, talento_humano]
perfil: gerencia
objetivos:
  - "Controlar capital de trabajo y cartera"
  - "Entender el costo de nómina frente a las ventas"
kpis_prioritarios: [margen_bruto, ebitda, dso, rotacion_personal]
periodicidad: mensual
ano_fiscal_inicio: 1
fuentes:
  - {tipo: xlsx, dominio: contabilidad, archivo: libro_diario.xlsx}
  - {tipo: csv,  dominio: rrhh,         archivo: empleados.csv}
privacidad: {rrhh_agregado_minimo_n: 5, modelos_predictivos_rrhh: false}
branding: {logo: logos/xyz.svg, color_principal: "#0B6B4F"}
limites: {usuarios: 5, consultas_agente_mes: 300}
"""


def test_yaml_manifest_parses_and_converts_to_client_spec() -> None:
    manifest = parse_tenant_manifest_yaml(_SAMPLE_MANIFEST_YAML)
    assert manifest.tenant == "comercializadora-xyz"
    spec_in = manifest.to_client_spec_input()
    assert spec_in.areas == ["finanzas", "contabilidad", "talento_humano"]
    assert spec_in.branding.color_principal == "#0B6B4F"
    assert spec_in.limites.usuarios == 5

    catalog = load_kpi_catalog()
    assert len(catalog.kpis) >= 25
    assert catalog.by_id("iva_retenciones_estimacion") is not None


def test_dashboard_spec_endpoint_patch_and_bi_dash_renderer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("JWT_SECRET_KEY", "k" * 48)
    repo = InMemoryBiRepository()
    manifest = parse_tenant_manifest_yaml(_SAMPLE_MANIFEST_YAML)
    spec_in = manifest.to_client_spec_input()
    from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService

    svc = BiOnboardingIngestionService(repo)
    svc.save_client_spec(77, 1, spec_in)
    repo.replace_canonical_records(
        77,
        1,
        "finanzas",
        [
            ("2026-10", {"fecha": "2026-10-15", "tipo_movimiento": "ingreso", "monto_cop": 5000}),
            ("2026-10", {"fecha": "2026-10-16", "tipo_movimiento": "costo", "monto_cop": 2000}),
            ("2026-11", {"fecha": "2026-11-15", "tipo_movimiento": "ingreso", "monto_cop": 7000}),
            ("2026-11", {"fecha": "2026-11-16", "tipo_movimiento": "costo", "monto_cop": 2800}),
        ],
    )

    api = FastAPI()
    api.include_router(bi_analytics_router, prefix="/api/v1")
    api.dependency_overrides[get_bi_analytics_repo] = lambda: repo
    test_client = TestClient(api)
    token, _ = create_access_token(77, "gerencia@xyz.co", user_id=1, roles=["owner"])

    def _handler(request: httpx.Request) -> httpx.Response:
        path = request.url.raw_path.decode("ascii")
        resp = test_client.request(
            method=request.method,
            url=path,
            headers=dict(request.headers),
            content=request.content,
        )
        return httpx.Response(resp.status_code, headers=dict(resp.headers), content=resp.content)

    dash_client = BiDashApiClient(
        base_url="http://testserver/api/v1",
        transport=httpx.MockTransport(_handler),
    )
    ctrl = DashRenderController(dash_client)
    spec_json = ctrl.load_spec(
        DashAuthContext(bearer_token=token), period="acumulado", perfil="gerencia"
    )
    dash_spec = DashboardSpec.model_validate(spec_json)
    assert dash_spec.branding.color_principal == "#0B6B4F"
    assert len(dash_spec.pages) == 3

    # Verifica que KPIs sin datos aparecen como no_calculable con motivo explícito.
    fin_page = dash_spec.pages[0]
    margen_card = next(c for c in fin_page.cards if c.kpi_id == "margen_bruto")
    assert margen_card.status == "calculable"
    assert margen_card.value == pytest.approx(60.0)
    cap_card = next(c for c in fin_page.cards if c.kpi_id == "capital_trabajo")
    assert cap_card.status == "no_calculable"
    assert cap_card.non_calculable_reason

    # Render Plotly y paginación desde JSON declarativo.
    assert len(fin_page.charts) >= 1
    fig = build_plotly_figure(fin_page.charts[0].model_dump(), accent_color="#0B6B4F")
    assert len(fig.data) == 1
    assert "Fórmula:" in format_provenance_caption(margen_card.model_dump())

    page_rows, cur, total = paginate_rows([{"i": i} for i in range(25)], page=2, page_size=10)
    assert cur == 2 and total == 3 and len(page_rows) == 10

    # Parches RFC 6902 validados: acepta rutas permitidas, rechaza rutas fuera de lista.
    patched = apply_spec_patch(
        dash_spec,
        SpecPatch(
            reason="Filtrar período noviembre",
            operations=[SpecPatchOp(op="replace", path="/period", value="2026-11")],
        ),
    )
    assert patched.period == "2026-11"
    with pytest.raises(ValueError):
        apply_spec_patch(
            dash_spec,
            SpecPatch(
                reason="Intento ilegal",
                operations=[SpecPatchOp(op="replace", path="/tenant_id", value=999)],
            ),
        )
