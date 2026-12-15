"""Pruebas unitarias y E2E de Identidad adaptable, Modo Abstracto y Laboratorio DS."""

from __future__ import annotations

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from src.api.routers import bi_analytics_router, bi_ds_router, bi_ingestion_router
from src.api.security.rbac import Principal
from src.bi_dash.api_client import BiDashApiClient, DashAuthContext
from src.bi_dash.renderer import build_brand_css, build_brand_header_html, build_plotly_figure
from src.bi_empresarial.adapters.bi_repository import InMemoryBiRepository
from src.bi_empresarial.domain.client_spec import (
    BrandingConfig,
    ClientSpec,
    CustomModuleSpec,
    encode_safe_logo_data_uri,
)
from src.bi_empresarial.domain.ports import TabularDataset
from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService
from src.bi_empresarial.insights.data_science_lab import (
    DataScienceExperimentRequest,
    DataScienceLabService,
)
from src.bi_studio.api_client import BiStudioApiClient, StudioAuthContext
from src.bi_studio.app import StudioController


def test_branding_logo_security_and_abstract_client_spec() -> None:
    safe_svg = b"<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10'></svg>"
    uri = encode_safe_logo_data_uri("brand.svg", safe_svg)
    assert uri.startswith("data:image/svg+xml;base64,")

    branding = BrandingConfig(
        app_title="Mi Sistema Analítico",
        tagline="De app abstracta a BI y Ciencia de Datos",
        logo="brand.svg",
        logo_data_uri=uri,
        color_principal="#1d4ed8",
        color_secundario="#0f172a",
        color_fondo="#f8fafc",
        theme_mode="light",
    )
    assert branding.color_principal == "#1D4ED8"

    spec = ClientSpec(
        tenant_id=50,
        company_name="Cliente Abstracto S.A.S.",
        sector="logistica",
        platform_stage="abstract",
        areas=[],
        custom_modules=[
            CustomModuleSpec(slug="rutas", title="Rutas", description="Control de entregas")
        ],
        branding=branding,
    )
    assert spec.platform_stage == "abstract"
    assert spec.areas == []
    assert len(spec.custom_modules) == 1

    # Anti-XSS SVG rejection
    with pytest.raises(ValueError, match="SVG rechazado"):
        encode_safe_logo_data_uri("bad.svg", b"<svg><script>alert(1)</script></svg>")

    with pytest.raises(ValueError, match="Formato de logo"):
        encode_safe_logo_data_uri("malware.exe", b"MZ")

    with pytest.raises(ValidationError):
        BrandingConfig(color_principal="not-a-color")


def test_data_science_lab_eda_and_all_four_tasks() -> None:
    rows = []
    for i in range(1, 25):
        rows.append(
            {
                "periodo": f"2026-{(i % 12) + 1:02d}",
                "inversion": float(100 + i * 15),
                "clientes": float(20 + i * 3),
                "ventas": float(500 + i * 45 + (i % 3) * 5),
                "segmento": "alto" if i > 12 else "base",
            }
        )
    ds = TabularDataset(
        columns=("periodo", "inversion", "clientes", "ventas", "segmento"),
        rows=rows,
        source_name="ventas_libres.csv",
        source_format="csv",
    )
    lab = DataScienceLabService()

    eda = lab.analyze_dataset(ds)
    assert eda.row_count == 24
    assert "ventas" in eda.numeric_columns
    assert "segmento" in eda.categorical_columns
    assert len(eda.top_correlations) >= 1

    reg = lab.run_experiment(
        ds,
        DataScienceExperimentRequest(
            dataset_name="ventas_libres.csv",
            task="regression",
            target_column="ventas",
            feature_columns=["inversion", "clientes"],
        ),
    )
    assert reg.status == "completed"
    assert "r2" in reg.metrics
    assert reg.chart_spec is not None

    clf = lab.run_experiment(
        ds,
        DataScienceExperimentRequest(
            dataset_name="ventas_libres.csv",
            task="classification",
            target_column="segmento",
            feature_columns=["inversion", "clientes"],
        ),
    )
    assert clf.status == "completed"
    assert clf.metrics["accuracy"] >= 0.5

    clu = lab.run_experiment(
        ds,
        DataScienceExperimentRequest(
            dataset_name="ventas_libres.csv",
            task="clustering",
            feature_columns=["inversion", "ventas"],
            n_clusters=3,
        ),
    )
    assert clu.status == "completed"
    assert clu.metrics["clusters"] == 3.0

    fc = lab.run_experiment(
        ds,
        DataScienceExperimentRequest(
            dataset_name="ventas_libres.csv",
            task="forecast",
            target_column="ventas",
            time_column="periodo",
            forecast_horizon=4,
        ),
    )
    assert fc.status == "completed"
    assert len(fc.summary_table) == 4

    # Insufficient data must return explicit status without fabricated metrics
    tiny = TabularDataset(
        columns=("x", "y"),
        rows=[{"x": 1, "y": 2}, {"x": 2, "y": 4}],
        source_name="tiny.csv",
        source_format="csv",
    )
    tiny_res = lab.run_experiment(
        tiny,
        DataScienceExperimentRequest(
            dataset_name="tiny.csv",
            task="regression",
            target_column="y",
            feature_columns=["x"],
        ),
    )
    assert tiny_res.status == "insufficient_data"
    assert tiny_res.metrics == {}


def test_end_to_end_identity_and_ds_lab_from_gradio_to_streamlit_isolated() -> None:
    repo = InMemoryBiRepository()
    svc = BiOnboardingIngestionService(repo)
    bi_ds_router.clear_promoted_ds_experiments()

    active_tenant = {"id": 301}

    def _principal_override() -> Principal:
        tid = active_tenant["id"]
        return Principal(
            tenant_id=tid,
            user_id=tid * 10,
            email=f"owner{tid}@cliente.co",
            roles=frozenset({"owner"}),
            is_platform_admin=False,
            account_key=str(tid),
        )

    app = FastAPI()
    app.include_router(bi_ingestion_router.router, prefix="/api/v1")
    app.include_router(bi_analytics_router.router, prefix="/api/v1")
    app.include_router(bi_ds_router.router, prefix="/api/v1")

    app.dependency_overrides[bi_ingestion_router.get_bi_principal] = _principal_override
    app.dependency_overrides[bi_ingestion_router.require_bi_writer] = _principal_override
    app.dependency_overrides[bi_ingestion_router.get_bi_service] = lambda: svc
    app.dependency_overrides[bi_analytics_router.get_bi_analytics_repo] = lambda: repo

    try:
        test_client = TestClient(app)

        def _dispatch(request: httpx.Request) -> httpx.Response:
            path = request.url.path
            if request.url.query:
                path = f"{path}?{request.url.query.decode('utf-8')}"
            resp = test_client.request(
                method=request.method,
                url=path,
                headers=dict(request.headers),
                content=request.content,
            )
            return httpx.Response(
                resp.status_code,
                headers=dict(resp.headers),
                content=resp.content,
            )

        transport = httpx.MockTransport(_dispatch)
        studio_api = BiStudioApiClient(base_url="http://test/api/v1", transport=transport)
        studio_ctrl = StudioController(studio_api)
        dash_api = BiDashApiClient(base_url="http://test/api/v1", transport=transport)

        auth = StudioAuthContext(bearer_token="ignored-by-override")
        dash_auth = DashAuthContext(bearer_token="ignored-by-override")

        # 1. Configure identity + abstract stage + custom module from Gradio
        safe_svg = b"<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20'></svg>"
        status_md, preview_html = studio_ctrl.save_identity_and_platform(
            auth,
            app_title="NovaAnalytics",
            tagline="Control Total de Datos",
            company_name="Nova S.A.S.",
            sector="retail",
            color_principal="#2563EB",
            color_secundario="#111827",
            color_fondo="#FFFFFF",
            theme_mode="light",
            platform_stage="full",
            enabled_modules=["identity", "data_studio", "bi_dashboards", "data_science_lab"],
            custom_modules_text="inventario | Inventario | Rotación de bodega",
            logo_filename="nova.svg",
            logo_bytes=safe_svg,
        )
        assert "Identidad y plataforma guardadas" in status_md
        assert "NovaAnalytics" in preview_html
        assert "data:image/svg+xml;base64," in preview_html

        # 2. Run EDA + promote regression model from Gradio DS Lab
        csv_lines = ["mes,gasto,visitas,ingresos"]
        for i in range(1, 21):
            csv_lines.append(f"2026-{(i % 12) + 1:02d},{100 + i * 10},{50 + i * 5},{400 + i * 35}")
        csv_bytes = "\n".join(csv_lines).encode("utf-8")

        eda_md, cols = studio_ctrl.run_eda_file(
            auth, filename="retail_ds.csv", content=csv_bytes
        )
        assert "EDA Automático" in eda_md
        assert "ingresos" in cols

        ds_md = studio_ctrl.run_ds_experiment_file(
            auth,
            filename="retail_ds.csv",
            content=csv_bytes,
            task="regression",
            target_column="ingresos",
            feature_columns_text="gasto, visitas",
            time_column="",
            n_clusters=3,
            forecast_horizon=3,
            promote_to_dashboard=True,
        )
        assert "Promovido automáticamente al tablero Streamlit" in ds_md

        # 3. Verify Streamlit DashboardSpec receives full identity + custom modules + DS experiment
        spec_json = dash_api.fetch_dashboard_spec(dash_auth)
        assert spec_json["branding"]["app_title"] == "NovaAnalytics"
        assert spec_json["branding"]["color_principal"] == "#2563EB"
        assert spec_json["branding"]["logo_data_uri"].startswith("data:image/svg+xml;base64,")
        assert spec_json["platform_stage"] == "full"
        assert len(spec_json["custom_modules"]) == 1
        assert len(spec_json["data_science_experiments"]) == 1

        header_html = build_brand_header_html(spec_json)
        css_html = build_brand_css(spec_json["branding"])
        assert "NovaAnalytics" in header_html
        assert "<img src='data:image/svg+xml;base64," in header_html
        assert "#2563EB" in css_html
        fig = build_plotly_figure(
            spec_json["data_science_experiments"][0]["chart_spec"],
            accent_color="#2563EB",
            theme_mode="light",
        )
        assert len(fig.data) == 1

        # 4. Multi-tenant isolation: Tenant 302 must NOT see Tenant 301's DS experiments or brand
        active_tenant["id"] = 302
        t2_spec = dash_api.fetch_dashboard_spec(dash_auth)
        assert t2_spec["branding"]["app_title"] is None
        assert t2_spec["data_science_experiments"] == []
    finally:
        app.dependency_overrides.clear()
        bi_ds_router.clear_promoted_ds_experiments()
