"""Funciones puras de KPIs de Finanzas (pandas + numpy + Decimal): 1 KPI = 1 función."""

from __future__ import annotations

from typing import Any

import pandas as pd

from src.bi_empresarial.domain.ports import DomainKind
from src.bi_empresarial.ingestion.profiler import parse_date_safe, parse_decimal_safe
from src.bi_empresarial.kpi_engine.contracts import KpiResult, format_kpi_value, non_calculable_kpi

_DOMAIN: DomainKind = "finanzas"


def _to_float_series(series: pd.Series) -> pd.Series:
    return series.map(
        lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else float("nan")
    )


def _puc_net(
    df: pd.DataFrame,
    prefixes: str | tuple[str, ...],
    *,
    credit_normal: bool = False,
) -> float:
    mask = df["_puc"].str.startswith(prefixes)
    deb = df.loc[mask, "_deb"]
    cred = df.loc[mask, "_cred"]
    return float((cred - deb).sum() if credit_normal else (deb - cred).sum())


def _period_col(df: pd.DataFrame) -> pd.Series:
    if "fecha" not in df.columns:
        return pd.Series(["sin_periodo"] * len(df), index=df.index)
    return df["fecha"].map(
        lambda v: dt.strftime("%Y-%m") if (dt := parse_date_safe(v)) is not None else "sin_periodo"
    )


def _filter_period(df: pd.DataFrame, period: str | None) -> pd.DataFrame:
    if df.empty or not period or period.lower() in ("all", "todos", "acumulado"):
        return df
    p_series = _period_col(df)
    return df.loc[p_series == period].copy()


def _coverage_pct(df: pd.DataFrame, cols: list[str]) -> float:
    if df.empty:
        return 0.0
    present = [c for c in cols if c in df.columns]
    if not present:
        return 0.0
    valid_rows = df[present].notna().all(axis=1).sum()
    return round((float(valid_rows) / len(df)) * 100.0, 2)


def _extract_pnl_components(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str | None = None,
) -> dict[str, Any]:
    """Extrae totales deterministas de P&L desde finanzas o asientos contables PUC."""
    fdf = _filter_period(fin_df, period)
    if not fdf.empty and {"monto_cop", "tipo_movimiento"}.issubset(fdf.columns):
        work = fdf.copy()
        work["_monto"] = _to_float_series(work["monto_cop"])
        work["_tipo"] = work["tipo_movimiento"].astype(str).str.strip().str.lower()
        work["_cat"] = (
            work["categoria"].astype(str).str.strip().str.lower()
            if "categoria" in work.columns
            else ""
        )
        work["_period"] = _period_col(work)
        valid = work.dropna(subset=["_monto"])
        ingresos = float(valid.loc[valid["_tipo"] == "ingreso", "_monto"].sum())
        costos = float(valid.loc[valid["_tipo"] == "costo", "_monto"].sum())
        gastos = float(valid.loc[valid["_tipo"] == "gasto", "_monto"].sum())
        da_mask = valid["_cat"].str.contains("depreci|amortiz", regex=True, na=False)
        tax_mask = valid["_cat"].str.contains("impuesto|renta", regex=True, na=False)
        depreciacion = float(valid.loc[(valid["_tipo"] == "gasto") & da_mask, "_monto"].sum())
        impuestos = float(valid.loc[(valid["_tipo"] == "gasto") & tax_mask, "_monto"].sum())
        fin_neto = float(valid.loc[valid["_tipo"] == "financiero", "_monto"].sum())
        gastos_op = gastos - impuestos
        utilidad_op = ingresos - costos - gastos_op
        utilidad_neta = utilidad_op - impuestos - fin_neto
        ebitda = utilidad_op + depreciacion

        monthly = (
            valid.groupby(["_period", "_tipo"], as_index=False)["_monto"]
            .sum()
            .pivot(index="_period", columns="_tipo", values="_monto")
            .fillna(0.0)
        )
        series = []
        for per_key, row in monthly.sort_index().iterrows():
            inc = float(row.get("ingreso", 0.0))
            cst = float(row.get("costo", 0.0))
            gst = float(row.get("gasto", 0.0))
            series.append(
                {
                    "period": str(per_key),
                    "ingresos": round(inc, 2),
                    "margen_bruto_pct": round(((inc - cst) / inc) * 100.0, 2) if inc else 0.0,
                    "ebitda": round(inc - cst - gst, 2),
                    "flujo_neto": round(inc - cst - gst, 2),
                }
            )
        return {
            "ready": len(valid) > 0,
            "n": len(valid),
            "coverage": _coverage_pct(fdf, ["monto_cop", "tipo_movimiento"]),
            "ingresos": ingresos,
            "costos": costos,
            "gastos_op": gastos_op,
            "depreciacion": depreciacion,
            "impuestos": impuestos,
            "ebitda": ebitda,
            "utilidad_op": utilidad_op,
            "utilidad_neta": utilidad_neta,
            "series": series,
            "df": valid,
        }

    # Respaldo automático desde contabilidad PUC (4*=Ingresos, 6*/7*=Costos, 5*=Gastos).
    adf = _filter_period(acct_df if acct_df is not None else pd.DataFrame(), period)
    if not adf.empty and {"cuenta_puc", "debito_cop", "credito_cop"}.issubset(adf.columns):
        work = adf.copy()
        work["_deb"] = _to_float_series(work["debito_cop"]).fillna(0.0)
        work["_cred"] = _to_float_series(work["credito_cop"]).fillna(0.0)
        work["_puc"] = work["cuenta_puc"].astype(str).str.strip()
        work["_period"] = _period_col(work)
        ingresos = _puc_net(work, "4", credit_normal=True)
        costos = _puc_net(work, ("6", "7"))
        gastos = _puc_net(work, "5")
        depreciacion = _puc_net(work, "5160")
        impuestos = _puc_net(work, "5405")
        gastos_op = gastos - impuestos
        utilidad_op = ingresos - costos - gastos_op
        utilidad_neta = utilidad_op - impuestos
        ebitda = utilidad_op + depreciacion

        series = []
        for per_key, grp in work.groupby("_period"):
            p_ing = _puc_net(grp, "4", credit_normal=True)
            p_cst = _puc_net(grp, ("6", "7"))
            p_gst = _puc_net(grp, "5")
            mb_pct = round(((p_ing - p_cst) / p_ing) * 100.0, 2) if p_ing else 0.0
            series.append(
                {
                    "period": str(per_key),
                    "ingresos": round(p_ing, 2),
                    "margen_bruto_pct": mb_pct,
                    "ebitda": round(p_ing - p_cst - p_gst, 2),
                    "flujo_neto": round(p_ing - p_cst - p_gst, 2),
                }
            )
        series.sort(key=lambda r: r["period"])
        return {
            "ready": len(work) > 0,
            "n": len(work),
            "coverage": _coverage_pct(adf, ["cuenta_puc", "debito_cop", "credito_cop"]),
            "ingresos": ingresos,
            "costos": costos,
            "gastos_op": gastos_op,
            "depreciacion": depreciacion,
            "impuestos": impuestos,
            "ebitda": ebitda,
            "utilidad_op": utilidad_op,
            "utilidad_neta": utilidad_neta,
            "series": series,
            "df": work,
        }

    return {"ready": False, "n": 0, "coverage": 0.0, "series": [], "df": pd.DataFrame()}


def _extract_balance_components(
    acct_df: pd.DataFrame | None,
    *,
    period: str | None = None,
) -> dict[str, Any]:
    """Extrae totales de balance general desde asientos o saldos contables PUC."""
    adf = _filter_period(acct_df if acct_df is not None else pd.DataFrame(), period)
    if adf.empty or "cuenta_puc" not in adf.columns:
        return {"ready": False, "n": 0, "coverage": 0.0}

    work = adf.copy()
    work["_puc"] = work["cuenta_puc"].astype(str).str.strip()
    if "saldo_cop" in work.columns and work["saldo_cop"].notna().any():
        work["_net"] = _to_float_series(work["saldo_cop"]).fillna(0.0)
    elif {"debito_cop", "credito_cop"}.issubset(work.columns):
        deb = _to_float_series(work["debito_cop"]).fillna(0.0)
        cred = _to_float_series(work["credito_cop"]).fillna(0.0)
        # Naturaleza débito (1,5,6,7) vs crédito (2,3,4).
        is_credit_nat = work["_puc"].str.startswith(("2", "3", "4"))
        work["_net"] = (cred - deb).where(is_credit_nat, deb - cred)
    else:
        return {"ready": False, "n": len(work), "coverage": 0.0}

    activo_total = float(work.loc[work["_puc"].str.startswith("1"), "_net"].sum())
    pasivo_total = float(work.loc[work["_puc"].str.startswith("2"), "_net"].sum())
    patrimonio = float(work.loc[work["_puc"].str.startswith("3"), "_net"].sum())

    activo_corr = float(
        work.loc[work["_puc"].str.startswith(("11", "12", "13", "14")), "_net"].sum()
    )
    pasivo_corr = float(
        work.loc[work["_puc"].str.startswith(("21", "22", "23", "24", "25", "26")), "_net"].sum()
    )
    inventarios = float(work.loc[work["_puc"].str.startswith("14"), "_net"].sum())
    cxc = float(work.loc[work["_puc"].str.startswith("13"), "_net"].sum())
    cxp = float(work.loc[work["_puc"].str.startswith("22"), "_net"].sum())

    return {
        "ready": True,
        "n": len(work),
        "coverage": _coverage_pct(adf, ["cuenta_puc"]),
        "activo_total": activo_total,
        "pasivo_total": pasivo_total,
        "patrimonio": patrimonio,
        "activo_corriente": activo_corr,
        "pasivo_corriente": pasivo_corr,
        "inventarios": inventarios,
        "cxc": cxc,
        "cxp": cxp,
    }


def _missing_pnl(
    kpi_id: str,
    name: str,
    unit: str,
    formula: str,
    source: str,
    period: str,
    direction: Any = "higher_is_better",
) -> KpiResult:
    return non_calculable_kpi(
        kpi_id=kpi_id,
        name=name,
        domain=_DOMAIN,
        unit=unit,
        formula=formula,
        source=source,
        period=period,
        direction=direction,
        reason="Faltan movimientos financieros (monto_cop, tipo_movimiento) o asientos PUC.",
    )


def compute_ingresos(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas",
) -> KpiResult:
    formula = "SUM(monto_cop donde tipo_movimiento = 'ingreso')"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    if not pnl["ready"]:
        return _missing_pnl("ingresos", "Ingresos Operacionales", "COP", formula, source, period)
    val = round(pnl["ingresos"], 2)
    return KpiResult(
        kpi_id="ingresos",
        name="Ingresos Operacionales",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "COP"),
        unit="COP",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=pnl["coverage"],
        n=pnl["n"],
        series=[{"period": r["period"], "value": r["ingresos"]} for r in pnl["series"]],
    )


def compute_margen_bruto(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas",
) -> KpiResult:
    formula = "((Ingresos - Costos) / Ingresos) * 100"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    if not pnl["ready"] or pnl["ingresos"] <= 0:
        return non_calculable_kpi(
            kpi_id="margen_bruto",
            name="Margen Bruto (%)",
            domain=_DOMAIN,
            unit="%",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Ingresos <= 0 o sin datos financieros suficientes.",
            coverage_pct=pnl["coverage"],
            n=pnl["n"],
        )
    val = round(((pnl["ingresos"] - pnl["costos"]) / pnl["ingresos"]) * 100.0, 2)
    return KpiResult(
        kpi_id="margen_bruto",
        name="Margen Bruto (%)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "%"),
        unit="%",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=pnl["coverage"],
        n=pnl["n"],
        series=[{"period": r["period"], "value": r["margen_bruto_pct"]} for r in pnl["series"]],
    )


def compute_margen_operativo(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas",
) -> KpiResult:
    formula = "((Ingresos - Costos - Gastos Operativos) / Ingresos) * 100"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    if not pnl["ready"] or pnl["ingresos"] <= 0:
        return _missing_pnl(
            "margen_operativo", "Margen Operativo (%)", "%", formula, source, period
        )
    val = round((pnl["utilidad_op"] / pnl["ingresos"]) * 100.0, 2)
    return KpiResult(
        kpi_id="margen_operativo",
        name="Margen Operativo (%)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "%"),
        unit="%",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=pnl["coverage"],
        n=pnl["n"],
    )


def compute_margen_neto(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas",
) -> KpiResult:
    formula = "(Utilidad Neta / Ingresos) * 100"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    if not pnl["ready"] or pnl["ingresos"] <= 0:
        return _missing_pnl("margen_neto", "Margen Neto (%)", "%", formula, source, period)
    val = round((pnl["utilidad_neta"] / pnl["ingresos"]) * 100.0, 2)
    return KpiResult(
        kpi_id="margen_neto",
        name="Margen Neto (%)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "%"),
        unit="%",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=pnl["coverage"],
        n=pnl["n"],
    )


def compute_ebitda(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas",
) -> KpiResult:
    formula = "Utilidad Operativa + Depreciación y Amortización"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    if not pnl["ready"]:
        return _missing_pnl("ebitda", "EBITDA", "COP", formula, source, period)
    val = round(pnl["ebitda"], 2)
    return KpiResult(
        kpi_id="ebitda",
        name="EBITDA",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "COP"),
        unit="COP",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=pnl["coverage"],
        n=pnl["n"],
        series=[{"period": r["period"], "value": r["ebitda"]} for r in pnl["series"]],
    )


def compute_flujo_caja(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas",
) -> KpiResult:
    formula = "Entradas operacionales - Salidas operacionales y financieras"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    if not pnl["ready"]:
        return _missing_pnl("flujo_caja", "Flujo de Caja Neto", "COP", formula, source, period)
    val = round(pnl["utilidad_neta"] + pnl["depreciacion"], 2)
    return KpiResult(
        kpi_id="flujo_caja",
        name="Flujo de Caja Neto",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "COP"),
        unit="COP",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=pnl["coverage"],
        n=pnl["n"],
        series=[{"period": r["period"], "value": r["flujo_neto"]} for r in pnl["series"]],
    )


def compute_capital_trabajo(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
) -> KpiResult:
    del fin_df
    formula = "Activo Corriente (11-14xx) - Pasivo Corriente (21-26xx)"
    bal = _extract_balance_components(acct_df, period=period)
    if not bal["ready"]:
        return non_calculable_kpi(
            kpi_id="capital_trabajo",
            name="Capital de Trabajo Neto",
            domain=_DOMAIN,
            unit="COP",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Se requiere balance contable PUC (cuentas 11-14 y 21-26).",
        )
    val = round(bal["activo_corriente"] - bal["pasivo_corriente"], 2)
    return KpiResult(
        kpi_id="capital_trabajo",
        name="Capital de Trabajo Neto",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "COP"),
        unit="COP",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=bal["coverage"],
        n=bal["n"],
    )


def compute_razon_corriente(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
) -> KpiResult:
    del fin_df
    formula = "Activo Corriente / Pasivo Corriente"
    bal = _extract_balance_components(acct_df, period=period)
    if not bal["ready"] or bal["pasivo_corriente"] <= 0:
        return non_calculable_kpi(
            kpi_id="razon_corriente",
            name="Razón Corriente",
            domain=_DOMAIN,
            unit="x",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Pasivo corriente <= 0 o balance contable ausente.",
            coverage_pct=bal.get("coverage", 0.0),
            n=bal.get("n", 0),
        )
    val = round(bal["activo_corriente"] / bal["pasivo_corriente"], 2)
    return KpiResult(
        kpi_id="razon_corriente",
        name="Razón Corriente",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "x"),
        unit="x",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=bal["coverage"],
        n=bal["n"],
    )


def compute_prueba_acida(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
) -> KpiResult:
    del fin_df
    formula = "(Activo Corriente - Inventarios) / Pasivo Corriente"
    bal = _extract_balance_components(acct_df, period=period)
    if not bal["ready"] or bal["pasivo_corriente"] <= 0:
        return non_calculable_kpi(
            kpi_id="prueba_acida",
            name="Prueba Ácida",
            domain=_DOMAIN,
            unit="x",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Pasivo corriente <= 0 o balance contable ausente.",
            coverage_pct=bal.get("coverage", 0.0),
            n=bal.get("n", 0),
        )
    val = round((bal["activo_corriente"] - bal["inventarios"]) / bal["pasivo_corriente"], 2)
    return KpiResult(
        kpi_id="prueba_acida",
        name="Prueba Ácida",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "x"),
        unit="x",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=bal["coverage"],
        n=bal["n"],
    )


def compute_endeudamiento(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
) -> KpiResult:
    del fin_df
    formula = "(Pasivo Total / Activo Total) * 100"
    bal = _extract_balance_components(acct_df, period=period)
    if not bal["ready"] or bal["activo_total"] <= 0:
        return non_calculable_kpi(
            kpi_id="endeudamiento",
            name="Nivel de Endeudamiento (%)",
            domain=_DOMAIN,
            unit="%",
            direction="lower_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Activo total <= 0 o balance contable ausente.",
            coverage_pct=bal.get("coverage", 0.0),
            n=bal.get("n", 0),
        )
    val = round((bal["pasivo_total"] / bal["activo_total"]) * 100.0, 2)
    return KpiResult(
        kpi_id="endeudamiento",
        name="Nivel de Endeudamiento (%)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "%"),
        unit="%",
        direction="lower_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=bal["coverage"],
        n=bal["n"],
    )


def compute_roa(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas+contabilidad",
) -> KpiResult:
    formula = "(Utilidad Neta / Activo Total) * 100"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    bal = _extract_balance_components(acct_df, period=period)
    if not pnl["ready"] or not bal["ready"] or bal["activo_total"] <= 0:
        return non_calculable_kpi(
            kpi_id="roa",
            name="ROA (Retorno sobre Activos)",
            domain=_DOMAIN,
            unit="%",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Se requiere Utilidad Neta y Activo Total > 0.",
        )
    val = round((pnl["utilidad_neta"] / bal["activo_total"]) * 100.0, 2)
    return KpiResult(
        kpi_id="roa",
        name="ROA (Retorno sobre Activos)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "%"),
        unit="%",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=min(pnl["coverage"], bal["coverage"]),
        n=min(pnl["n"], bal["n"]),
    )


def compute_roe(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas+contabilidad",
) -> KpiResult:
    formula = "(Utilidad Neta / Patrimonio) * 100"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    bal = _extract_balance_components(acct_df, period=period)
    if not pnl["ready"] or not bal["ready"] or bal["patrimonio"] <= 0:
        return non_calculable_kpi(
            kpi_id="roe",
            name="ROE (Retorno sobre Patrimonio)",
            domain=_DOMAIN,
            unit="%",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Se requiere Utilidad Neta y Patrimonio > 0.",
        )
    val = round((pnl["utilidad_neta"] / bal["patrimonio"]) * 100.0, 2)
    return KpiResult(
        kpi_id="roe",
        name="ROE (Retorno sobre Patrimonio)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "%"),
        unit="%",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=min(pnl["coverage"], bal["coverage"]),
        n=min(pnl["n"], bal["n"]),
    )


def compute_dso(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas+contabilidad",
    days_in_period: int = 30,
) -> KpiResult:
    formula = f"(Cuentas por Cobrar / Ingresos) * {days_in_period} días"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    bal = _extract_balance_components(acct_df, period=period)
    if not pnl["ready"] or not bal["ready"] or pnl["ingresos"] <= 0:
        return non_calculable_kpi(
            kpi_id="dso",
            name="DSO (Días de Cartera)",
            domain=_DOMAIN,
            unit="días",
            direction="lower_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Se requiere saldo CxC (13xx) e Ingresos > 0.",
        )
    val = round((bal["cxc"] / pnl["ingresos"]) * days_in_period, 2)
    return KpiResult(
        kpi_id="dso",
        name="DSO (Días de Cartera)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "días"),
        unit="días",
        direction="lower_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=min(pnl["coverage"], bal["coverage"]),
        n=bal["n"],
    )


def compute_dpo(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas+contabilidad",
    days_in_period: int = 30,
) -> KpiResult:
    formula = f"(Cuentas por Pagar / Costos) * {days_in_period} días"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    bal = _extract_balance_components(acct_df, period=period)
    if not pnl["ready"] or not bal["ready"] or pnl["costos"] <= 0:
        return non_calculable_kpi(
            kpi_id="dpo",
            name="DPO (Días de Proveedores)",
            domain=_DOMAIN,
            unit="días",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Se requiere saldo CxP (22xx) y Costos > 0.",
        )
    val = round((bal["cxp"] / pnl["costos"]) * days_in_period, 2)
    return KpiResult(
        kpi_id="dpo",
        name="DPO (Días de Proveedores)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "días"),
        unit="días",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=min(pnl["coverage"], bal["coverage"]),
        n=bal["n"],
    )


def compute_ciclo_conversion(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas+contabilidad",
    days_in_period: int = 30,
) -> KpiResult:
    formula = f"DIO + DSO - DPO (base {days_in_period} días)"
    dso_res = compute_dso(
        fin_df, acct_df, period=period, source=source, days_in_period=days_in_period
    )
    dpo_res = compute_dpo(
        fin_df, acct_df, period=period, source=source, days_in_period=days_in_period
    )
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    bal = _extract_balance_components(acct_df, period=period)
    if (
        dso_res.status != "calculable"
        or dpo_res.status != "calculable"
        or dso_res.value is None
        or dpo_res.value is None
        or pnl["costos"] <= 0
    ):
        return non_calculable_kpi(
            kpi_id="ciclo_conversion",
            name="Ciclo de Conversión de Efectivo",
            domain=_DOMAIN,
            unit="días",
            direction="lower_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Se requieren DSO, DPO y Costos > 0 para calcular DIO + DSO - DPO.",
        )
    dio = (bal["inventarios"] / pnl["costos"]) * days_in_period
    val = round(dio + dso_res.value - dpo_res.value, 2)
    return KpiResult(
        kpi_id="ciclo_conversion",
        name="Ciclo de Conversión de Efectivo",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "días"),
        unit="días",
        direction="lower_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=min(dso_res.coverage_pct, dpo_res.coverage_pct),
        n=bal["n"],
        breakdown=[
            {"componente": "DIO (Inventario)", "dias": round(dio, 2)},
            {"componente": "DSO (Cartera)", "dias": dso_res.value},
            {"componente": "DPO (Proveedores)", "dias": dpo_res.value},
        ],
    )


def compute_punto_equilibrio(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas",
) -> KpiResult:
    formula = "Gastos Operativos / (1 - (Costos / Ingresos))"
    pnl = _extract_pnl_components(fin_df, acct_df, period=period)
    if not pnl["ready"] or pnl["ingresos"] <= 0:
        return _missing_pnl(
            "punto_equilibrio",
            "Punto de Equilibrio (Ventas)",
            "COP",
            formula,
            source,
            period,
            direction="lower_is_better",
        )
    mc_ratio = 1.0 - (pnl["costos"] / pnl["ingresos"])
    if mc_ratio <= 0:
        return non_calculable_kpi(
            kpi_id="punto_equilibrio",
            name="Punto de Equilibrio (Ventas)",
            domain=_DOMAIN,
            unit="COP",
            direction="lower_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Margen de contribución <= 0: costos superan o igualan ingresos.",
            coverage_pct=pnl["coverage"],
            n=pnl["n"],
        )
    val = round(pnl["gastos_op"] / mc_ratio, 2)
    return KpiResult(
        kpi_id="punto_equilibrio",
        name="Punto de Equilibrio (Ventas)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "COP"),
        unit="COP",
        direction="lower_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=pnl["coverage"],
        n=pnl["n"],
    )


def compute_variacion_presupuesto(
    fin_df: pd.DataFrame,
    acct_df: pd.DataFrame | None = None,
    *,
    period: str = "acumulado",
    source: str = "finanzas",
) -> KpiResult:
    del acct_df
    formula = "((Ejecutado - Presupuestado) / Presupuestado) * 100"
    fdf = _filter_period(fin_df, period)
    if fdf.empty or not {"monto_cop", "presupuesto_cop"}.issubset(fdf.columns):
        return non_calculable_kpi(
            kpi_id="variacion_presupuesto",
            name="Variación vs Presupuesto (%)",
            domain=_DOMAIN,
            unit="%",
            direction="neutral",
            formula=formula,
            source=source,
            period=period,
            reason="Falta columna presupuesto_cop en la fuente financiera.",
        )
    work = fdf.copy()
    work["_exec"] = _to_float_series(work["monto_cop"])
    work["_ppto"] = _to_float_series(work["presupuesto_cop"])
    valid = work.dropna(subset=["_exec", "_ppto"])
    total_ppto = float(valid["_ppto"].sum())
    if valid.empty or total_ppto <= 0:
        return non_calculable_kpi(
            kpi_id="variacion_presupuesto",
            name="Variación vs Presupuesto (%)",
            domain=_DOMAIN,
            unit="%",
            direction="neutral",
            formula=formula,
            source=source,
            period=period,
            reason="Presupuesto total <= 0 o sin pares ejecutado/presupuesto válidos.",
            coverage_pct=_coverage_pct(fdf, ["monto_cop", "presupuesto_cop"]),
            n=len(valid),
        )
    total_exec = float(valid["_exec"].sum())
    val = round(((total_exec - total_ppto) / total_ppto) * 100.0, 2)
    return KpiResult(
        kpi_id="variacion_presupuesto",
        name="Variación vs Presupuesto (%)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "%"),
        unit="%",
        direction="neutral",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=_coverage_pct(fdf, ["monto_cop", "presupuesto_cop"]),
        n=len(valid),
        breakdown=[
            {"concepto": "Ejecutado", "monto_cop": round(total_exec, 2)},
            {"concepto": "Presupuestado", "monto_cop": round(total_ppto, 2)},
        ],
    )
