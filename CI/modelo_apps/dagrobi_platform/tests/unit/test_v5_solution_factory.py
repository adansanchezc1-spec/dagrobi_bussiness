"""Pruebas unitarias y E2E de la Fábrica de Soluciones v5.0 (4 Servicios + Gradio + Streamlit)."""

from __future__ import annotations

import base64

import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.api.routers import bi_analytics_router, bi_ingestion_router, solutions_router
from src.api.security.rbac import Principal
from src.bi_dash.api_client import BiDashApiClient, DashAuthContext
from src.bi_empresarial.adapters.bi_repository import InMemoryBiRepository
from src.bi_empresarial.domain.ports import TabularDataset
from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService
from src.bi_studio.api_client import BiStudioApiClient, StudioAuthContext
from src.bi_studio.app import StudioController
from src.solutions.core.auto_schema import AutoSchemaDetector
from src.solutions.core.contracts import ClientWorkspaceConfig, RecipeExecutionInput
from src.solutions.core.registry import get_default_registry


def _sample_sales_dataset() -> TabularDataset:
    rows = []
    cats = ["Café", "Cacao", "Aguacate", "Banano"]
    for i in range(1, 21):
        rows.append(
            {
                "id_venta": f"V-{i:03d}",
                "fecha": f"2026-{(i % 12) + 1:02d}-01",
                "producto": cats[i % len(cats)],
                "inversion": float(100 + i * 12),
                "clientes": float(15 + i * 2),
                "ventas": f"${500 + i * 40:,}",
            }
        )
    # Duplicado intencional para probar limpieza DAMA-BOK
    rows.append(dict(rows[0]))
    return TabularDataset(
        columns=("id_venta", "fecha", "producto", "inversion", "clientes", "ventas"),
        rows=rows,
        source_name="ventas_cliente.csv",
        source_format="csv",
    )


def test_auto_schema_detector_and_registry_recommendations() -> None:
    ds = _sample_sales_dataset()
    schema = AutoSchemaDetector().detect(ds)
    assert schema.primary_date == "fecha"
    assert schema.primary_metric == "ventas"
    assert schema.primary_category == "producto"
    assert "id_venta" in schema.id_columns

    reg = get_default_registry()
    assert len(reg.list_ids()) == 9

    recs = reg.recommend_for_need("necesito limpiar datos sucios y pronosticar ventas")
    rec_ids = {m.recipe_id for m in recs}
    assert "data_health_cleaner" in rec_ids
    assert "business_forecast" in rec_ids


def test_all_four_service_bounded_contexts_execute_cleanly() -> None:
    reg = get_default_registry()
    ws = ClientWorkspaceConfig(tenant_id=77, client_name="AgroNorte S.A.S.", sector="agro")
    ds = _sample_sales_dataset()

    # 1. Ingeniería de Datos
    clean_res = reg.get("data_health_cleaner").execute(RecipeExecutionInput(dataset=ds), ws)  # type: ignore[union-attr]
    assert clean_res.status == "completed"
    assert clean_res.download_base64 is not None
    cleaned_csv = base64.b64decode(clean_res.download_base64).decode("utf-8-sig")
    assert "ventas" in cleaned_csv

    dict_res = reg.get("data_dictionary_builder").execute(RecipeExecutionInput(dataset=ds), ws)  # type: ignore[union-attr]
    assert dict_res.status == "completed"
    assert dict_res.download_filename == "diccionario_datos.md"

    # 2. Analítica / BI
    bi_res = reg.get("instant_executive_bi").execute(RecipeExecutionInput(dataset=ds), ws)  # type: ignore[union-attr]
    assert bi_res.status == "completed"
    assert len(bi_res.charts) == 2
    assert bi_res.download_filename == "reporte_ejecutivo_bi.html"

    corp_res = reg.get("corporate_bi_suite").execute(RecipeExecutionInput(), ws)  # type: ignore[union-attr]
    assert corp_res.status == "completed"

    # 3. Ciencia de Datos (en lenguaje de negocio)
    fc_res = reg.get("business_forecast").execute(  # type: ignore[union-attr]
        RecipeExecutionInput(dataset=ds, params={"horizon": 4}), ws
    )
    assert fc_res.status == "completed"
    assert len(fc_res.tables[0]["rows"]) == 4

    seg_res = reg.get("smart_segmentation").execute(  # type: ignore[union-attr]
        RecipeExecutionInput(dataset=ds, params={"n_groups": 3}), ws
    )
    assert seg_res.status == "completed"

    drv_res = reg.get("key_drivers").execute(RecipeExecutionInput(dataset=ds), ws)  # type: ignore[union-attr]
    assert drv_res.status == "completed"
    assert len(drv_res.charts) == 1

    # 4. Ingeniería de Software
    req_res = reg.get("requirements_studio").execute(  # type: ignore[union-attr]
        RecipeExecutionInput(
            params={
                "project_name": "Portal Pedidos",
                "business_problem": "Pedidos manuales por WhatsApp",
                "key_processes": "Tomar pedido\nFacturar\nDespachar",
            }
        ),
        ws,
    )
    assert req_res.status == "completed"
    assert "RF-001" in req_res.summary_markdown

    pdco_res = reg.get("project_delivery_hub").execute(  # type: ignore[union-attr]
        RecipeExecutionInput(
            params={"plan_pct": 100, "dev_pct": 80, "ctrl_pct": 60, "ops_pct": 40}
        ),
        ws,
    )
    assert pdco_res.status == "completed"
    assert "70.0%" in pdco_res.headline


def test_e2e_consultant_gradio_to_client_streamlit_multitenant() -> None:
    repo = InMemoryBiRepository()
    svc = BiOnboardingIngestionService(repo)
    active_tenant = {"id": 501}

    def _principal_override() -> Principal:
        tid = active_tenant["id"]
        return Principal(
            tenant_id=tid,
            user_id=tid * 10,
            email=f"consultor{tid}@cliente.co",
            roles=frozenset({"owner"}),
            is_platform_admin=False,
            account_key=str(tid),
        )

    app = FastAPI()
    app.include_router(bi_ingestion_router.router, prefix="/api/v1")
    app.include_router(bi_analytics_router.router, prefix="/api/v1")
    app.include_router(solutions_router.router, prefix="/api/v1")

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
                resp.status_code, headers=dict(resp.headers), content=resp.content
            )

        transport = httpx.MockTransport(_dispatch)
        studio_ctrl = StudioController(
            BiStudioApiClient(base_url="http://test/api/v1", transport=transport)
        )
        dash_api = BiDashApiClient(base_url="http://test/api/v1", transport=transport)
        s_auth = StudioAuthContext(bearer_token="test")
        d_auth = DashAuthContext(bearer_token="test")

        # 1. Consultor pide recomendación en Gradio
        rec_ids, rec_msg = studio_ctrl.recommend_workspace_recipes(
            s_auth, need_text="quiero limpiar excel, ver tablero de ventas y hacer requerimientos"
        )
        assert "data_health_cleaner" in rec_ids
        assert "Soluciones recomendadas" in rec_msg

        # 2. Consultor publica la app del cliente con marca propia
        pub_msg, preview_html = studio_ctrl.publish_client_workspace(
            s_auth,
            app_title="Analítica Café Sur",
            client_name="Café del Sur S.A.S.",
            tagline="Control total del negocio",
            sector="agro",
            business_goal="Limpiar ventas y proyectar demanda",
            color_principal="#1D4ED8",
            active_recipes=["data_health_cleaner", "instant_executive_bi", "requirements_studio"],
        )
        assert "App publicada" in pub_msg
        assert "Analítica Café Sur" in preview_html

        # 3. Cliente abre Streamlit y recibe SOLO su marca y sus 3 recetas
        ws_data = dash_api.fetch_client_workspace(d_auth)
        assert ws_data["workspace"]["branding"]["app_title"] == "Analítica Café Sur"
        assert ws_data["workspace"]["active_recipes"] == [
            "data_health_cleaner",
            "instant_executive_bi",
            "requirements_studio",
        ]

        # 4. Cliente ejecuta una receta desde Streamlit con un CSV cualquiera
        csv_bytes = (
            b"fecha,categoria,ventas\n2026-01-01,A,1000\n2026-02-01,B,1500\n2026-03-01,A,2200\n"
        )
        exec_res = dash_api.execute_recipe(
            d_auth,
            recipe_id="instant_executive_bi",
            filename="mis_ventas.csv",
            content=csv_bytes,
        )
        assert exec_res["status"] == "completed"
        assert "4,700.00" in exec_res["headline"]

        # 5. Aislamiento multi-tenant: Tenant 502 no ve la configuración de Tenant 501
        active_tenant["id"] = 502
        ws_other = dash_api.fetch_client_workspace(d_auth)
        assert ws_other["workspace"]["client_name"] != "Café del Sur S.A.S."
    finally:
        app.dependency_overrides.clear()
