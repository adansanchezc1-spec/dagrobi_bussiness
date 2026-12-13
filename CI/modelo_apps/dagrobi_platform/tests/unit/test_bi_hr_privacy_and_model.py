"""Tests dorados de Talento Humano: privacidad n >= 5, enmascaramiento y modelo (Fase 4)."""

from __future__ import annotations

import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.api.routers.bi_hr_router import get_bi_analytics_repo
from src.api.routers.bi_hr_router import router as bi_hr_router
from src.api.security.jwt_handler import create_access_token
from src.bi_empresarial.adapters.bi_repository import InMemoryBiRepository
from src.bi_empresarial.domain.client_spec import ClientSpec, PrivacyConfig
from src.bi_empresarial.insights.turnover_model import (
    TurnoverModelBlockedError,
    assert_no_sensitive_features,
    train_and_predict_group_turnover,
)
from src.bi_empresarial.kpi_engine import talento_humano as kpi_hr
from src.bi_empresarial.kpi_engine.engine import KPIEngine


def _golden_hr_records() -> list[dict[str, object]]:
    # 10 empleados:
    # - Operaciones (6 activos): salario 2_000_000 x 4 + 3_000_000 x 2 = 14_000_000
    # - Legal (2 activos -> < 5, debe suprimirse en desglose): salario 5_000_000 x 2
    # - Ventas (2 retirados: 1 voluntario, 1 involuntario): salario 4_000_000 x 2
    # Activos = 8, Retirados = 2, Total = 10 -> Avg HC = (10 + 8)/2 = 9 -> Rotación = 2/9 = 22.22%
    # Ausentismo acumulado (todos en 2026-11): 18 días sobre 10 empleados * 22 = 220 -> 8.18%
    rows: list[dict[str, object]] = []
    for i in range(1, 5):
        rows.append(
            {
                "empleado_id": f"E{i:02d}",
                "area": "Operaciones",
                "cargo": "Analista",
                "fecha_requisicion": "2026-01-01",
                "fecha_ingreso": "2026-01-11",
                "fecha_corte": "2026-11-30",
                "estado_empleado": "activo",
                "salario_base_cop": 2_000_000,
                "dias_ausencia": 2,
            }
        )
    for i in range(5, 7):
        rows.append(
            {
                "empleado_id": f"E{i:02d}",
                "area": "Operaciones",
                "cargo": "Líder",
                "fecha_requisicion": "2026-01-01",
                "fecha_ingreso": "2026-01-21",
                "fecha_corte": "2026-11-30",
                "estado_empleado": "activo",
                "salario_base_cop": 3_000_000,
                "dias_ausencia": 1,
            }
        )
    for i in range(7, 9):
        rows.append(
            {
                "empleado_id": f"E{i:02d}",
                "area": "Legal",
                "cargo": "Abogado",
                "fecha_requisicion": "2026-02-01",
                "fecha_ingreso": "2026-02-11",
                "fecha_corte": "2026-11-30",
                "estado_empleado": "activo",
                "salario_base_cop": 5_000_000,
                "dias_ausencia": 0,
            }
        )
    rows.append(
        {
            "empleado_id": "E09",
            "area": "Ventas",
            "cargo": "Asesor",
            "fecha_requisicion": "2026-01-01",
            "fecha_ingreso": "2026-01-11",
            "fecha_corte": "2026-11-30",
            "fecha_retiro": "2026-11-15",
            "tipo_retiro": "voluntario",
            "estado_empleado": "retirado",
            "salario_base_cop": 4_000_000,
            "dias_ausencia": 4,
        }
    )
    rows.append(
        {
            "empleado_id": "E10",
            "area": "Ventas",
            "cargo": "Asesor",
            "fecha_requisicion": "2026-01-01",
            "fecha_ingreso": "2026-01-11",
            "fecha_corte": "2026-11-30",
            "fecha_retiro": "2026-11-20",
            "tipo_retiro": "involuntario",
            "estado_empleado": "retirado",
            "salario_base_cop": 4_000_000,
            "dias_ausencia": 4,
        }
    )
    return rows


def test_all_8_hr_kpis_golden_and_privacy_n_ge_5() -> None:
    hr_df = pd.DataFrame(_golden_hr_records())
    fin_df = pd.DataFrame(
        [{"fecha": "2026-11-01", "tipo_movimiento": "ingreso", "monto_cop": 80_000_000}]
    )

    hc = kpi_hr.compute_headcount(hr_df, min_aggregation_n=5, viewer_role="rrhh")
    assert hc.value == pytest.approx(8.0)
    ops_rows = [b for b in hc.breakdown if b.get("area") == "Operaciones"]
    assert ops_rows and ops_rows[0]["headcount"] == 6
    # Área Legal (n=2 < 5) NO puede aparecer expuesta individualmente.
    assert not any(b.get("area") == "Legal" for b in hc.breakdown)
    assert any(b.get("suppressed_for_privacy") is True for b in hc.breakdown)

    rot = kpi_hr.compute_rotacion_personal(hr_df, min_aggregation_n=5, viewer_role="rrhh")
    assert rot.value == pytest.approx(22.22)
    assert rot.breakdown[0]["valor"] == pytest.approx(11.11)  # voluntaria
    assert rot.breakdown[1]["valor"] == pytest.approx(11.11)  # involuntaria

    aus = kpi_hr.compute_ausentismo(hr_df, min_aggregation_n=5, viewer_role="rrhh")
    assert aus.value == pytest.approx(8.18)

    nom = kpi_hr.compute_costo_nomina(hr_df, min_aggregation_n=5, viewer_role="rrhh")
    # Activos base = 14M + 10M = 24M; factor = 1 + 0.5185 = 1.5185 -> 36_444_000
    assert nom.is_estimate is True
    assert "ESTIMACIÓN" in nom.formatted_value
    assert nom.value == pytest.approx(36_444_000.0)

    ant = kpi_hr.compute_antiguedad_promedio(hr_df, viewer_role="rrhh")
    assert ant.status == "calculable" and (ant.value or 0) > 9.0

    t_con = kpi_hr.compute_tiempo_contratacion(hr_df, viewer_role="rrhh")
    assert t_con.status == "calculable" and (t_con.value or 0) > 10.0

    prod = kpi_hr.compute_productividad_empleado(hr_df, fin_df=fin_df, viewer_role="rrhh")
    assert prod.value == pytest.approx(10_000_000.0)  # 80M / 8 activos

    dist_rrhh = kpi_hr.compute_distribucion_salarial(hr_df, min_aggregation_n=5, viewer_role="rrhh")
    assert dist_rrhh.status == "calculable"
    assert any(b.get("estadistico") == "Percentil 75 (P75)" for b in dist_rrhh.breakdown)

    # Regla k-anonimato estricta: si n < 5, distribucion salarial se bloquea aunque pasen n=2.
    small_df = hr_df.head(4).copy()
    blocked_small = kpi_hr.compute_distribucion_salarial(
        small_df, min_aggregation_n=2, viewer_role="rrhh"
    )
    assert blocked_small.status == "no_calculable"
    assert "n >= 5" in (blocked_small.non_calculable_reason or "")


def test_hr_role_masking_and_endpoints_audit_log(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JWT_SECRET_KEY", "k" * 48)
    repo = InMemoryBiRepository()
    spec = ClientSpec(
        tenant_id=21,
        company_name="Empresa HR Test",
        sector="servicios",
        areas=["talento_humano"],
        perfil="gerencia",
        min_aggregation_n=5,
    )
    repo.save_client_spec(21, 1, spec)
    src = repo.create_data_source(
        tenant_id=21,
        name="empleados.csv",
        source_type="csv",
        domain="talento_humano",
        encrypted_dsn=None,
        config={},
    )
    repo.replace_canonical_records(
        21,
        src.id,
        "talento_humano",
        [("2026-11", row) for row in _golden_hr_records()],
    )

    # Enmascaramiento por rol directo en el motor: gerencia NO ve cuartiles ni área; viewer blocked.
    eng = KPIEngine()
    ds = {"talento_humano": _golden_hr_records()}
    gerencia_dist = eng.compute_kpi(
        "distribucion_salarial", datasets_by_domain=ds, viewer_role="gerencia"
    )
    assert any(b.get("masked_for_role") is True for b in gerencia_dist.breakdown)
    assert not any("p75_cop" in b for b in gerencia_dist.breakdown)

    viewer_dist = eng.compute_kpi(
        "distribucion_salarial", datasets_by_domain=ds, viewer_role="viewer"
    )
    assert viewer_dist.status == "no_calculable"

    app = FastAPI()
    app.include_router(bi_hr_router, prefix="/api/v1")
    app.dependency_overrides[get_bi_analytics_repo] = lambda: repo
    client = TestClient(app)

    analyst_tok, _ = create_access_token(
        21, "analista@t21.co", user_id=10, roles=["analyst"]
    )
    rrhh_tok, _ = create_access_token(21, "rrhh@t21.co", user_id=11, roles=["rrhh"])

    # Analista no puede acceder a registros individuales -> 403 y auditoría registrada.
    r_denied = client.get(
        "/api/v1/bi/hr/records", headers={"Authorization": f"Bearer {analyst_tok}"}
    )
    assert r_denied.status_code == 403

    # RRHH sí accede, nunca recibe empleado_id crudo (solo token seudonimizado).
    r_ok = client.get("/api/v1/bi/hr/records", headers={"Authorization": f"Bearer {rrhh_tok}"})
    assert r_ok.status_code == 200
    recs = r_ok.json()["records"]
    assert len(recs) == 10
    assert all("empleado_id" not in r and str(r["empleado_token"]).startswith("emp_") for r in recs)

    r_kpis = client.get("/api/v1/bi/hr/kpis", headers={"Authorization": f"Bearer {analyst_tok}"})
    assert r_kpis.status_code == 200
    assert any(k["kpi_id"] == "headcount" for k in r_kpis.json()["kpis"])

    # Verificar que los accesos quedaron auditados en BiAuditLog.
    actions = [a["action"] for a in repo._audit]
    assert "hr_records_access_denied" in actions
    assert "hr_records_access_granted" in actions
    assert "hr_kpis_read" in actions


def test_optional_turnover_model_gate_calibration_and_sensitive_ban() -> None:
    # Generar dataset temporalmente ordenado (36 registros, 2 áreas con n>=5 en test).
    rows: list[dict[str, object]] = []
    for i in range(36):
        area = "Operaciones" if i % 2 == 0 else "Ventas"
        is_exit = (i % 5 == 0) or (area == "Ventas" and i % 4 == 0)
        month = (i // 3) + 1
        rows.append(
            {
                "empleado_id": f"EMP{i:03d}",
                "genero": "F" if i % 2 else "M",
                "area": area,
                "cargo": "Analista",
                "fecha_ingreso": "2024-01-15",
                "fecha_corte": f"2026-{month:02d}-28",
                "estado_empleado": "retirado" if is_exit else "activo",
                "dias_ausencia": 5 if is_exit else 1,
                "salario_base_cop": 2_500_000,
            }
        )

    # Apagado por defecto: debe bloquearse.
    spec_off = ClientSpec(
        tenant_id=1,
        company_name="Empresa Off",
        sector="servicios",
        areas=["talento_humano"],
    )
    with pytest.raises(TurnoverModelBlockedError):
        train_and_predict_group_turnover(spec_off, rows)

    # Atributos sensibles prohibidos explícitamente.
    with pytest.raises(ValueError, match="sensibles"):
        assert_no_sensitive_features(["area", "genero", "edad"])

    # Activado con base legal y autorización del cliente -> calibra y agrega por grupo n >= 5.
    spec_on = ClientSpec(
        tenant_id=1,
        company_name="Empresa On",
        sector="servicios",
        areas=["talento_humano"],
        privacidad=PrivacyConfig(
            rrhh_agregado_minimo_n=5,
            modelos_predictivos_rrhh=True,
            base_legal_rrhh="Consentimiento expreso y gestión de retención - Ley 1581/2012",
            autorizacion_cliente_rrhh=True,
        ),
    )
    report = train_and_predict_group_turnover(spec_on, rows)
    assert report.model_card.enabled_by_spec is True
    assert 0.0 <= report.model_card.brier_score <= 1.0
    assert "genero" in report.model_card.excluded_sensitive_columns
    assert "empleado_id" in report.model_card.excluded_sensitive_columns
    assert len(report.group_predictions) >= 1
    assert all(gp.n >= 5 for gp in report.group_predictions)
