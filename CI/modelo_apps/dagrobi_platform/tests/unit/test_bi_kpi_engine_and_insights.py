"""Tests dorados del KPIEngine (Finanzas + Contabilidad) e Insights estadísticos (Fase 3)."""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from src.bi_empresarial.insights.engine import StatisticalInsightsEngine
from src.bi_empresarial.kpi_engine import contabilidad as kpi_acct
from src.bi_empresarial.kpi_engine import finanzas as kpi_fin
from src.bi_empresarial.kpi_engine.engine import KPIEngine


def _golden_finance_df() -> pd.DataFrame:
    # Ingresos=1000, Costos=400 -> Margen Bruto=60%
    # Gastos totales=250 (150 admin + 50 depreciación + 50 impuestos):
    # Gastos Op=200; Utilidad Op=400; EBITDA=450; Utilidad Neta=350 (35%)
    return pd.DataFrame(
        [
            {
                "fecha": "2026-11-01",
                "tipo_movimiento": "ingreso",
                "categoria": "ventas",
                "monto_cop": 1000,
                "presupuesto_cop": 800,
            },
            {
                "fecha": "2026-11-02",
                "tipo_movimiento": "costo",
                "categoria": "mercancia",
                "monto_cop": 400,
                "presupuesto_cop": 400,
            },
            {
                "fecha": "2026-11-03",
                "tipo_movimiento": "gasto",
                "categoria": "administracion",
                "monto_cop": 150,
                "presupuesto_cop": 150,
            },
            {
                "fecha": "2026-11-04",
                "tipo_movimiento": "gasto",
                "categoria": "depreciacion",
                "monto_cop": 50,
                "presupuesto_cop": 50,
            },
            {
                "fecha": "2026-11-05",
                "tipo_movimiento": "gasto",
                "categoria": "impuesto renta",
                "monto_cop": 50,
                "presupuesto_cop": 50,
            },
        ]
    )


def _golden_accounting_df() -> pd.DataFrame:
    # Balance cuadrado (sum deb = 1010, sum cred = 1010) y Activo(1000) == Pasivo(400)+Pat(600)
    return pd.DataFrame(
        [
            {
                "asiento_id": "A1",
                "fecha": "2026-10-01",
                "cuenta_puc": "111005",
                "naturaleza_cuenta": "activo",
                "debito_cop": 500,
                "credito_cop": 0,
                "saldo_cop": 500,
            },
            {
                "asiento_id": "A1",
                "fecha": "2026-10-10",
                "cuenta_puc": "130505",
                "naturaleza_cuenta": "activo",
                "debito_cop": 300,
                "credito_cop": 0,
                "saldo_cop": 300,
            },
            {
                "asiento_id": "A1",
                "fecha": "2026-11-01",
                "cuenta_puc": "143505",
                "naturaleza_cuenta": "activo",
                "debito_cop": 200,
                "credito_cop": 0,
                "saldo_cop": 200,
            },
            {
                "asiento_id": "A1",
                "fecha": "2026-11-05",
                "cuenta_puc": "220505",
                "naturaleza_cuenta": "pasivo",
                "debito_cop": 0,
                "credito_cop": 350,
                "saldo_cop": 350,
            },
            {
                "asiento_id": "A1",
                "fecha": "2026-11-10",
                "cuenta_puc": "240801",
                "naturaleza_cuenta": "pasivo",
                "debito_cop": 0,
                "credito_cop": 50,
                "saldo_cop": 50,
            },
            {
                "asiento_id": "A1",
                "fecha": "2026-11-10",
                "cuenta_puc": "240802",
                "naturaleza_cuenta": "pasivo",
                "debito_cop": 10,
                "credito_cop": 0,
                "saldo_cop": -10,
            },
            {
                "asiento_id": "A1",
                "fecha": "2026-11-10",
                "cuenta_puc": "236540",
                "naturaleza_cuenta": "pasivo",
                "debito_cop": 0,
                "credito_cop": 10,
                "saldo_cop": 10,
            },
            {
                "asiento_id": "A1",
                "fecha": "2026-11-15",
                "cuenta_puc": "310505",
                "naturaleza_cuenta": "patrimonio",
                "debito_cop": 0,
                "credito_cop": 600,
                "saldo_cop": 600,
            },
        ]
    )


def test_all_17_finance_kpis_match_golden_oracle_values() -> None:
    fdf = _golden_finance_df()
    adf = _golden_accounting_df()

    assert kpi_fin.compute_ingresos(fdf, adf).value == pytest.approx(1000.0)
    assert kpi_fin.compute_margen_bruto(fdf, adf).value == pytest.approx(60.0)
    assert kpi_fin.compute_margen_operativo(fdf, adf).value == pytest.approx(40.0)
    assert kpi_fin.compute_margen_neto(fdf, adf).value == pytest.approx(35.0)
    assert kpi_fin.compute_ebitda(fdf, adf).value == pytest.approx(450.0)
    assert kpi_fin.compute_flujo_caja(fdf, adf).value == pytest.approx(400.0)
    assert kpi_fin.compute_capital_trabajo(fdf, adf).value == pytest.approx(600.0)
    assert kpi_fin.compute_razon_corriente(fdf, adf).value == pytest.approx(2.5)
    assert kpi_fin.compute_prueba_acida(fdf, adf).value == pytest.approx(2.0)
    assert kpi_fin.compute_endeudamiento(fdf, adf).value == pytest.approx(40.0)
    assert kpi_fin.compute_roa(fdf, adf).value == pytest.approx(35.0)
    assert kpi_fin.compute_roe(fdf, adf).value == pytest.approx(58.33, abs=0.02)
    # DSO = (300 / 1000) * 30 = 9.0; DPO = (350 / 400) * 30 = 26.25; DIO = (200 / 400) * 30 = 15.0
    assert kpi_fin.compute_dso(fdf, adf).value == pytest.approx(9.0)
    assert kpi_fin.compute_dpo(fdf, adf).value == pytest.approx(26.25)
    assert kpi_fin.compute_ciclo_conversion(fdf, adf).value == pytest.approx(-2.25)
    # Punto equilibrio = 200 / (1 - 400/1000) = 200 / 0.6 = 333.33
    assert kpi_fin.compute_punto_equilibrio(fdf, adf).value == pytest.approx(333.33, abs=0.02)
    # Variación presupuesto: total exec = 1650 vs total ppto = 1450 -> +13.79%
    assert kpi_fin.compute_variacion_presupuesto(fdf, adf).value == pytest.approx(13.79, abs=0.02)

    # Sin datos -> "no_calculable" explícito, nunca inventa cifras.
    missing = kpi_fin.compute_capital_trabajo(fdf, pd.DataFrame())
    assert missing.status == "no_calculable"
    assert missing.non_calculable_reason


def test_all_6_accounting_kpis_match_golden_oracle_values() -> None:
    adf = _golden_accounting_df()

    bp = kpi_acct.compute_balance_prueba(adf)
    assert bp.status == "calculable"
    assert bp.value == pytest.approx(1010.0)
    assert len(bp.breakdown) == 8

    cuadre = kpi_acct.compute_cuadre_contable(adf)
    assert cuadre.value == pytest.approx(0.0)

    conc = kpi_acct.compute_conciliaciones(adf)
    assert conc.value == pytest.approx(100.0)

    cxc = kpi_acct.compute_antiguedad_cartera(adf, reference_date=date(2026, 11, 15))
    assert cxc.value == pytest.approx(300.0)
    assert any(b["tramo"] == "31-60 días" and b["saldo_cop"] == 300.0 for b in cxc.breakdown)

    cxp = kpi_acct.compute_antiguedad_proveedores(adf, reference_date=date(2026, 11, 15))
    assert cxp.value == pytest.approx(350.0)

    tax = kpi_acct.compute_iva_retenciones_estimacion(adf)
    assert tax.is_estimate is True
    assert "ESTIMACIÓN" in tax.formatted_value
    # IVA neto (50 - 10 = 40) + Retefuente (10) = 50.0
    assert tax.value == pytest.approx(50.0)


def test_insights_engine_scipy_anomalies_and_forecast_with_baseline() -> None:
    engine = StatisticalInsightsEngine()

    var_sig = engine.analyze_variation(
        [100.0, 102.0, 98.0, 101.0, 99.0, 100.0],
        [140.0, 142.0, 138.0, 141.0, 139.0, 140.0],
        metric_name="ingresos",
    )
    assert var_sig.confidence_level == "alta"
    assert var_sig.evidence["p_value"] < 0.01

    # Detección de anomalía clara con n >= 12 (activa IsolationForest + IQR/MAD).
    vals = [100.0, 101.0, 99.0, 100.5, 98.5, 101.5, 100.0, 99.5, 100.2, 99.8, 100.1, 450.0]
    labels = [f"2026-{i:02d}" for i in range(1, 13)]
    anom = engine.detect_anomalies(vals, labels, metric_name="gastos")
    assert len(anom.evidence["anomalies"]) >= 1
    assert anom.evidence["anomalies"][0]["period"] == "2026-12"

    # Serie lineal con ruido mínimo debe superar la línea base ingenua.
    trend_vals = [100.0 + 20.0 * i for i in range(10)]
    trend_lbls = [f"2026-{i:02d}" for i in range(1, 11)]
    fc = engine.forecast_with_baseline(trend_vals, trend_lbls, metric_name="ingresos", horizon=2)
    assert fc.evidence["beats_baseline"] is True
    assert len(fc.evidence["forecast"]) == 2
    assert fc.evidence["forecast"][0]["lower_95"] <= fc.evidence["forecast"][0]["point"]
    assert fc.evidence["forecast"][0]["upper_95"] >= fc.evidence["forecast"][0]["point"]

    # Serie corta (< 6) no proyecta.
    short_fc = engine.forecast_with_baseline([10.0, 20.0], ["2026-01", "2026-02"], metric_name="x")
    assert short_fc.confidence_level == "baja"
    assert "no disponible" in short_fc.title.lower()

    # KPIEngine con KPI desconocido devuelve no_calculable.
    unknown = KPIEngine().compute_kpi("kpi_inexistente", datasets_by_domain={})
    assert unknown.status == "no_calculable"
