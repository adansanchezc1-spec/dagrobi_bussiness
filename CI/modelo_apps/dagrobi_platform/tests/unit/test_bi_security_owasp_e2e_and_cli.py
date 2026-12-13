"""Pruebas de aislamiento multi-tenant, seguridad OWASP, Locust, CLI y E2E (Fase 6)."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from scripts.new_tenant import main as new_tenant_cli
from scripts.new_tenant import provision_tenant_from_manifest
from src.api.routers.bi_analytics_router import get_bi_analytics_repo
from src.api.routers.bi_analytics_router import router as bi_analytics_router
from src.api.routers.bi_hr_router import router as bi_hr_router
from src.api.routers.bi_ingestion_router import get_bi_service
from src.api.routers.bi_ingestion_router import router as bi_ingestion_router
from src.api.security.jwt_handler import create_access_token
from src.bi_dash.api_client import BiDashApiClient, DashAuthContext
from src.bi_dash.renderer import DashRenderController
from src.bi_empresarial.adapters.bi_repository import InMemoryBiRepository
from src.bi_empresarial.dashboards.spec import DashboardSpec
from src.bi_empresarial.domain.client_spec import ClientSpec
from src.bi_empresarial.ingestion.connectors import CsvXlsxConnector
from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService

_ROOT = Path(__file__).resolve().parents[2]

_XYZ_MANIFEST = """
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
  - {tipo: csv, dominio: finanzas, archivo: movimientos_fin.csv}
  - {tipo: csv, dominio: talento_humano, archivo: empleados.csv}
privacidad: {rrhh_agregado_minimo_n: 5, modelos_predictivos_rrhh: false}
branding: {logo: logos/xyz.svg, color_principal: "#0B6B4F"}
limites: {usuarios: 5, consultas_agente_mes: 300}
"""


def _build_full_bi_test_app(repo: InMemoryBiRepository) -> FastAPI:
    app = FastAPI()
    app.include_router(bi_ingestion_router, prefix="/api/v1")
    app.include_router(bi_analytics_router, prefix="/api/v1")
    app.include_router(bi_hr_router, prefix="/api/v1")
    app.dependency_overrides[get_bi_service] = lambda: BiOnboardingIngestionService(repo)
    app.dependency_overrides[get_bi_analytics_repo] = lambda: repo
    return app


def test_cross_tenant_isolation_and_owasp_auth_matrix(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JWT_SECRET_KEY", "z" * 48)
    repo = InMemoryBiRepository()

    repo.save_client_spec(
        1,
        10,
        ClientSpec(
            tenant_id=1,
            company_name="Tenant Uno SAS",
            sector="comercio",
            areas=["finanzas"],
        ),
    )
    src_t1 = repo.create_data_source(
        tenant_id=1,
        name="secreto_t1.csv",
        source_type="csv",
        domain="finanzas",
        encrypted_dsn=None,
        config={},
    )
    repo.replace_canonical_records(
        1,
        src_t1.id,
        "finanzas",
        [("2026-11", {"fecha": "2026-11-01", "tipo_movimiento": "ingreso", "monto_cop": 999999})],
    )

    repo.save_client_spec(
        2,
        20,
        ClientSpec(
            tenant_id=2,
            company_name="Tenant Dos SAS",
            sector="industria",
            areas=["finanzas"],
        ),
    )

    app = _build_full_bi_test_app(repo)
    client = TestClient(app)

    # OWASP A01: Endpoints BI rechazan acceso sin credenciales.
    assert client.get("/api/v1/bi/kpis").status_code == 401
    assert client.get("/api/v1/bi/dashboard/spec").status_code == 401
    assert client.get("/api/v1/bi/hr/kpis").status_code == 401
    assert client.get("/api/v1/bi/hr/records").status_code == 401

    tok_t2_viewer, _ = create_access_token(2, "v2@dos.co", user_id=20, roles=["viewer"])
    tok_t1_owner, _ = create_access_token(1, "o1@uno.co", user_id=10, roles=["owner"])

    # Tenant 2 NO puede ver fuentes ni KPIs de Tenant 1.
    r_sources_t2 = client.get(
        "/api/v1/bi/sources", headers={"Authorization": f"Bearer {tok_t2_viewer}"}
    )
    assert r_sources_t2.status_code == 200
    assert r_sources_t2.json() == []

    r_kpis_t2 = client.get(
        "/api/v1/bi/kpis", headers={"Authorization": f"Bearer {tok_t2_viewer}"}
    )
    assert r_kpis_t2.status_code == 200
    ing_t2 = next(k for k in r_kpis_t2.json()["kpis"] if k["kpi_id"] == "ingresos")
    assert ing_t2["status"] == "no_calculable"

    # Tenant 1 sí calcula con su propio dataset aislado.
    r_kpis_t1 = client.get(
        "/api/v1/bi/kpis", headers={"Authorization": f"Bearer {tok_t1_owner}"}
    )
    assert r_kpis_t1.status_code == 200
    ing_t1 = next(k for k in r_kpis_t1.json()["kpis"] if k["kpi_id"] == "ingresos")
    assert ing_t1["value"] == pytest.approx(999999.0)


def test_new_tenant_cli_rejects_svg_xss_and_path_traversal(tmp_path: Path) -> None:
    manifest_file = tmp_path / "tenant.yaml"
    logos_dir = tmp_path / "logos"
    logos_dir.mkdir()

    # Logo SVG con <script> (XSS OWASP A03) debe bloquearse.
    (logos_dir / "xyz.svg").write_text("<svg><script>alert(1)</script></svg>", encoding="utf-8")
    manifest_file.write_text(_XYZ_MANIFEST, encoding="utf-8")

    with pytest.raises(ValueError, match="SVG rechazado"):
        provision_tenant_from_manifest(
            manifest_file, output_dir=tmp_path / "out", assets_dir=tmp_path
        )

    # Path traversal en branding.logo debe bloquearse.
    bad_manifest = _XYZ_MANIFEST.replace("logos/xyz.svg", "../../etc/passwd.svg")
    manifest_file.write_text(bad_manifest, encoding="utf-8")
    with pytest.raises(ValueError, match="Path traversal"):
        provision_tenant_from_manifest(
            manifest_file, output_dir=tmp_path / "out", assets_dir=tmp_path
        )


def test_end_to_end_manifest_to_cli_to_api_to_bi_dash(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("JWT_SECRET_KEY", "e2e" * 16)

    logos_dir = tmp_path / "logos"
    logos_dir.mkdir()
    (logos_dir / "xyz.svg").write_text(
        "<svg xmlns='http://www.w3.org/2000/svg' width='64' height='64'></svg>",
        encoding="utf-8",
    )
    (tmp_path / "movimientos_fin.csv").write_text(
        "fecha,cuenta_nombre,tipo_movimiento,categoria,monto_cop,presupuesto_cop\n"
        "2026-11-01,Ventas nacionales,ingreso,ventas,10000000,9000000\n"
        "2026-11-02,Costo de mercancia,costo,mercancia,4000000,4000000\n"
        "2026-11-03,Gastos admin,gasto,administracion,1500000,1500000\n",
        encoding="utf-8",
    )
    hr_rows = [
        "empleado_id,area,fecha_ingreso,fecha_corte,estado_empleado,salario_base_cop,dias_ausencia"
    ]
    for i in range(1, 7):
        hr_rows.append(f"E{i:02d},Operaciones,2025-01-10,2026-11-30,activo,2500000,1")
    (tmp_path / "empleados.csv").write_text("\n".join(hr_rows) + "\n", encoding="utf-8")

    manifest_path = tmp_path / "xyz.yaml"
    manifest_path.write_text(_XYZ_MANIFEST, encoding="utf-8")

    out_dir = tmp_path / "tenants_out"
    assert (
        new_tenant_cli(
            [
                "--manifest",
                str(manifest_path),
                "--output-dir",
                str(out_dir),
                "--tenant-id",
                "88",
            ]
        )
        == 0
    )

    bundle = out_dir / "comercializadora-xyz"
    assert (bundle / "client_spec.json").exists()
    assert (bundle / "branding.json").exists()
    assert (bundle / "assets" / "xyz.svg").exists()
    assert (bundle / "nginx-subdomain.conf").exists()
    preview = json.loads((bundle / "dashboard_preview_spec.json").read_text(encoding="utf-8"))
    dash_from_cli = DashboardSpec.model_validate(preview)
    assert dash_from_cli.branding.color_principal == "#0B6B4F"

    # Ahora repetimos flujo HTTP completo hasta el cliente Streamlit bi-dash.
    repo = InMemoryBiRepository()
    summary = provision_tenant_from_manifest(
        manifest_path, output_dir=out_dir, tenant_id=88, repo=repo
    )
    assert summary["status"] == "operational"
    assert len(summary["ingested_sources"]) == 2
    assert all(not src["blocked"] for src in summary["ingested_sources"])

    app = _build_full_bi_test_app(repo)
    test_client = TestClient(app)
    token, _ = create_access_token(88, "gerencia@xyz.co", user_id=1, roles=["owner"])

    def _transport_handler(request: httpx.Request) -> httpx.Response:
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
        transport=httpx.MockTransport(_transport_handler),
    )
    ctrl = DashRenderController(dash_client)
    raw_spec = ctrl.load_spec(
        DashAuthContext(bearer_token=token), period="acumulado", perfil="gerencia"
    )
    spec_obj = DashboardSpec.model_validate(raw_spec)
    fin_page = next(p for p in spec_obj.pages if p.domain == "finanzas")
    margen = next(c for c in fin_page.cards if c.kpi_id == "margen_bruto")
    assert margen.value == pytest.approx(60.0)
    assert "movimientos_fin.csv" in margen.source


def test_infra_nginx_dockerfiles_compose_and_locust_hardening() -> None:
    nginx_txt = (_ROOT / "infra" / "docker" / "nginx.conf").read_text(encoding="utf-8")
    assert "location /bi/studio/" in nginx_txt
    assert "location /bi/dash/" in nginx_txt
    assert nginx_txt.count("auth_request /_bi_auth;") >= 2
    assert "server_tokens off;" in nginx_txt
    assert "X-Content-Type-Options" in nginx_txt

    for df_name in ("bi-studio.Dockerfile", "bi-dash.Dockerfile"):
        df_txt = (_ROOT / "infra" / "docker" / df_name).read_text(encoding="utf-8")
        assert "USER dagrobi" in df_txt

    compose_txt = (_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "bi-studio:" in compose_txt and "bi-dash:" in compose_txt
    prod_txt = (_ROOT / "docker-compose.prod.yml").read_text(encoding="utf-8")
    assert "bi-studio:" in prod_txt and "bi-dash:" in prod_txt
    assert "limits:" in prod_txt

    # Verificación AST del script de carga Locust (sin activar gevent monkey_patch en pytest).
    locust_src = (_ROOT / "locustfile.py").read_text(encoding="utf-8")
    tree = ast.parse(locust_src)
    classes = [n.name for n in tree.body if isinstance(n, ast.ClassDef)]
    assert "DagroBiUser" in classes
    assert "/api/v1/bi/kpis" in locust_src and "/api/v1/bi/dashboard/spec" in locust_src
    ds = CsvXlsxConnector().read_csv_bytes(
        b"col\n=1+1\n+cmd|'/c calc'!A0\n-1250.5\n", filename="f.csv"
    )
    assert str(ds.rows[0]["col"]).startswith("'")
    assert str(ds.rows[1]["col"]).startswith("'")
    assert ds.rows[2]["col"] == "-1250.5"
