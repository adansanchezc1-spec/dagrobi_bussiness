"""Funciones puras de KPIs de Contabilidad PUC (pandas + Decimal), 1 KPI = 1 función."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pandas as pd

from src.bi_empresarial.domain.accounting_rules import quantize_cop
from src.bi_empresarial.domain.canonical import (
    verify_accounting_equation,
    verify_double_entry_balance,
)
from src.bi_empresarial.domain.ports import DomainKind
from src.bi_empresarial.ingestion.profiler import parse_date_safe, parse_decimal_safe
from src.bi_empresarial.kpi_engine.contracts import KpiResult, format_kpi_value, non_calculable_kpi

_DOMAIN: DomainKind = "contabilidad"


def _filter_period(df: pd.DataFrame, period: str | None) -> pd.DataFrame:
    if df.empty or not period or period.lower() in ("all", "todos", "acumulado"):
        return df
    if "fecha" not in df.columns:
        return df
    mask = df["fecha"].map(
        lambda v: (dt.strftime("%Y-%m") == period) if (dt := parse_date_safe(v)) else False
    )
    return df.loc[mask].copy()


def _coverage_pct(df: pd.DataFrame, cols: list[str]) -> float:
    if df.empty or not all(c in df.columns for c in cols):
        return 0.0
    return round((float(df[cols].notna().all(axis=1).sum()) / len(df)) * 100.0, 2)


def compute_balance_prueba(
    acct_df: pd.DataFrame,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
) -> KpiResult:
    formula = "SUM(debito_cop), SUM(credito_cop) y saldo neto agrupado por cuenta_puc"
    df = _filter_period(acct_df, period)
    req = ["cuenta_puc", "debito_cop", "credito_cop"]
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="balance_prueba",
            name="Balance de Prueba",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=period,
            reason="Faltan columnas cuenta_puc, debito_cop o credito_cop.",
        )
    work = df.copy()
    work["_deb"] = work["debito_cop"].map(
        lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else 0.0
    )
    work["_cred"] = work["credito_cop"].map(
        lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else 0.0
    )
    work["_puc"] = work["cuenta_puc"].astype(str).str.strip()
    grouped = work.groupby("_puc", as_index=False)[["_deb", "_cred"]].sum().sort_values("_puc")
    breakdown = [
        {
            "cuenta_puc": row["_puc"],
            "debito_cop": round(float(row["_deb"]), 2),
            "credito_cop": round(float(row["_cred"]), 2),
            "saldo_neto_cop": round(float(row["_deb"] - row["_cred"]), 2),
        }
        for _, row in grouped.iterrows()
    ]
    total_deb = round(float(grouped["_deb"].sum()), 2)
    return KpiResult(
        kpi_id="balance_prueba",
        name="Balance de Prueba",
        domain=_DOMAIN,
        value=total_deb,
        formatted_value=format_kpi_value(total_deb, "COP"),
        unit="COP",
        direction="neutral",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=_coverage_pct(df, req),
        n=len(work),
        breakdown=breakdown,
    )


def compute_cuadre_contable(
    acct_df: pd.DataFrame,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
) -> KpiResult:
    formula = "SUM(debito_cop) - SUM(credito_cop) == 0 y Activo == Pasivo + Patrimonio"
    df = _filter_period(acct_df, period)
    req = ["debito_cop", "credito_cop"]
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="cuadre_contable",
            name="Cuadre Contable (Partida Doble)",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=period,
            reason="Faltan columnas debito_cop o credito_cop.",
        )
    debits = [d for v in df["debito_cop"] if (d := parse_decimal_safe(v)) is not None]
    credits = [c for v in df["credito_cop"] if (c := parse_decimal_safe(v)) is not None]
    balanced, total_d, total_c = verify_double_entry_balance(debits, credits)
    diff = float(quantize_cop(total_d - total_c))

    breakdown = [
        {"concepto": "Total Débitos", "valor_cop": float(total_d)},
        {"concepto": "Total Créditos", "valor_cop": float(total_c)},
        {"concepto": "Diferencia Partida Doble", "valor_cop": diff},
        {"concepto": "Cuadrado", "valor_cop": 1 if balanced else 0},
    ]
    if {"naturaleza_cuenta", "saldo_cop"}.issubset(df.columns):
        buckets = {
            "activo": Decimal("0.00"),
            "pasivo": Decimal("0.00"),
            "patrimonio": Decimal("0.00"),
        }
        for _, row in df.iterrows():
            cls_name = str(row.get("naturaleza_cuenta") or "").strip().lower()
            sal = parse_decimal_safe(row.get("saldo_cop"))
            if cls_name in buckets and sal is not None:
                buckets[cls_name] += sal
        if sum(buckets.values(), Decimal("0.00")) > 0:
            eq_ok, eq_diff = verify_accounting_equation(
                buckets["activo"], buckets["pasivo"], buckets["patrimonio"]
            )
            breakdown.append(
                {"concepto": "Diferencia Ecuación Patrimonial", "valor_cop": float(eq_diff)}
            )
            breakdown.append({"concepto": "Ecuación Cuadrada", "valor_cop": 1 if eq_ok else 0})

    return KpiResult(
        kpi_id="cuadre_contable",
        name="Cuadre Contable (Partida Doble)",
        domain=_DOMAIN,
        value=diff,
        formatted_value=format_kpi_value(diff, "COP"),
        unit="COP",
        direction="neutral",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=_coverage_pct(df, req),
        n=len(df),
        breakdown=breakdown,
    )


def compute_conciliaciones(
    acct_df: pd.DataFrame,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
) -> KpiResult:
    formula = "(Asientos en cuentas de control 11/13/22 con contrapartida balanceada / Total) * 100"
    df = _filter_period(acct_df, period)
    req = ["cuenta_puc", "debito_cop", "credito_cop"]
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="conciliaciones",
            name="Conciliación de Cuentas de Control",
            domain=_DOMAIN,
            unit="%",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="Faltan columnas cuenta_puc, debito_cop o credito_cop.",
        )
    work = df.copy()
    work["_puc"] = work["cuenta_puc"].astype(str).str.strip()
    work["_deb"] = work["debito_cop"].map(
        lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else 0.0
    )
    work["_cred"] = work["credito_cop"].map(
        lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else 0.0
    )
    ctrl_mask = work["_puc"].str.startswith(("11", "13", "22"))
    ctrl_rows = work.loc[ctrl_mask]
    if ctrl_rows.empty:
        return non_calculable_kpi(
            kpi_id="conciliaciones",
            name="Conciliación de Cuentas de Control",
            domain=_DOMAIN,
            unit="%",
            direction="higher_is_better",
            formula=formula,
            source=source,
            period=period,
            reason="No hay movimientos en cuentas de control (11xx, 13xx, 22xx).",
            coverage_pct=_coverage_pct(df, req),
            n=len(work),
        )
    if "asiento_id" in work.columns:
        entry_diff = work.groupby("asiento_id").apply(
            lambda g: abs(float(g["_deb"].sum()) - float(g["_cred"].sum())) <= 0.01,
            include_groups=False,
        )
        balanced_ids = set(entry_diff[entry_diff].index)
        reconciled_count = int(ctrl_rows["asiento_id"].isin(balanced_ids).sum())
    else:
        reconciled_count = (
            len(ctrl_rows) if abs(work["_deb"].sum() - work["_cred"].sum()) <= 0.01 else 0
        )

    pct = round((reconciled_count / len(ctrl_rows)) * 100.0, 2)
    return KpiResult(
        kpi_id="conciliaciones",
        name="Conciliación de Cuentas de Control",
        domain=_DOMAIN,
        value=pct,
        formatted_value=format_kpi_value(pct, "%"),
        unit="%",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=_coverage_pct(df, req),
        n=len(ctrl_rows),
        breakdown=[
            {"concepto": "Partidas de control conciliadas", "cantidad": reconciled_count},
            {"concepto": "Total partidas de control", "cantidad": len(ctrl_rows)},
        ],
    )


def _compute_aging(
    acct_df: pd.DataFrame,
    *,
    kpi_id: str,
    name: str,
    puc_prefix: str,
    debit_minus_credit: bool,
    direction: str,
    period: str,
    source: str,
    reference_date: date | None = None,
) -> KpiResult:
    formula = f"Saldo neto cuentas {puc_prefix}xx por tramos 0-30, 31-60, 61-90 y >90 días"
    df = _filter_period(acct_df, period)
    req = ["cuenta_puc", "fecha", "debito_cop", "credito_cop"]
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id=kpi_id,
            name=name,
            domain=_DOMAIN,
            unit="COP",
            direction=direction,  # type: ignore[arg-type]
            formula=formula,
            source=source,
            period=period,
            reason=f"Faltan columnas {', '.join(req)} para calcular antigüedad.",
        )
    work = df.copy()
    work["_puc"] = work["cuenta_puc"].astype(str).str.strip()
    sub = work.loc[work["_puc"].str.startswith(puc_prefix)].copy()
    if sub.empty:
        return non_calculable_kpi(
            kpi_id=kpi_id,
            name=name,
            domain=_DOMAIN,
            unit="COP",
            direction=direction,  # type: ignore[arg-type]
            formula=formula,
            source=source,
            period=period,
            reason=f"No existen movimientos en cuentas {puc_prefix}xx.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
        )
    sub["_dt"] = sub["fecha"].map(parse_date_safe)
    sub = sub.dropna(subset=["_dt"])
    if sub.empty:
        return non_calculable_kpi(
            kpi_id=kpi_id,
            name=name,
            domain=_DOMAIN,
            unit="COP",
            direction=direction,  # type: ignore[arg-type]
            formula=formula,
            source=source,
            period=period,
            reason="Las fechas de los movimientos no son válidas.",
        )
    ref_dt = reference_date or max(sub["_dt"])
    buckets = {"0-30 días": 0.0, "31-60 días": 0.0, "61-90 días": 0.0, ">90 días": 0.0}
    for _, row in sub.iterrows():
        deb = float(parse_decimal_safe(row["debito_cop"]) or 0)
        cred = float(parse_decimal_safe(row["credito_cop"]) or 0)
        net = (deb - cred) if debit_minus_credit else (cred - deb)
        age = max(0, (ref_dt - row["_dt"]).days)
        if age <= 30:
            buckets["0-30 días"] += net
        elif age <= 60:
            buckets["31-60 días"] += net
        elif age <= 90:
            buckets["61-90 días"] += net
        else:
            buckets[">90 días"] += net

    total = round(sum(buckets.values()), 2)
    breakdown = [{"tramo": k, "saldo_cop": round(v, 2)} for k, v in buckets.items()]
    return KpiResult(
        kpi_id=kpi_id,
        name=name,
        domain=_DOMAIN,
        value=total,
        formatted_value=format_kpi_value(total, "COP"),
        unit="COP",
        direction=direction,  # type: ignore[arg-type]
        formula=formula,
        source=source,
        period=period,
        coverage_pct=_coverage_pct(df, req),
        n=len(sub),
        breakdown=breakdown,
        series=[{"period": k, "value": round(v, 2)} for k, v in buckets.items()],
    )


def compute_antiguedad_cartera(
    acct_df: pd.DataFrame,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
    reference_date: date | None = None,
) -> KpiResult:
    return _compute_aging(
        acct_df,
        kpi_id="antiguedad_cartera",
        name="Antigüedad de Cartera (CxC)",
        puc_prefix="13",
        debit_minus_credit=True,
        direction="lower_is_better",
        period=period,
        source=source,
        reference_date=reference_date,
    )


def compute_antiguedad_proveedores(
    acct_df: pd.DataFrame,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
    reference_date: date | None = None,
) -> KpiResult:
    return _compute_aging(
        acct_df,
        kpi_id="antiguedad_proveedores",
        name="Antigüedad de Proveedores (CxP)",
        puc_prefix="22",
        debit_minus_credit=False,
        direction="neutral",
        period=period,
        source=source,
        reference_date=reference_date,
    )


def compute_iva_retenciones_estimacion(
    acct_df: pd.DataFrame,
    *,
    period: str = "acumulado",
    source: str = "contabilidad",
) -> KpiResult:
    formula = "ESTIMACIÓN: Saldo neto IVA (2408xx) + Retenciones por pagar (2365xx)"
    df = _filter_period(acct_df, period)
    req = ["cuenta_puc", "debito_cop", "credito_cop"]
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="iva_retenciones_estimacion",
            name="Estimación de IVA y Retenciones",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=period,
            is_estimate=True,
            reason="Faltan columnas cuenta_puc, debito_cop o credito_cop.",
        )
    work = df.copy()
    work["_puc"] = work["cuenta_puc"].astype(str).str.strip()
    tax_rows = work.loc[work["_puc"].str.startswith(("2408", "2365", "1355"))]
    if tax_rows.empty:
        return non_calculable_kpi(
            kpi_id="iva_retenciones_estimacion",
            name="Estimación de IVA y Retenciones",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=period,
            is_estimate=True,
            reason="No hay registros en cuentas tributarias (2408xx, 2365xx, 1355xx).",
            coverage_pct=_coverage_pct(df, req),
            n=len(work),
        )
    deb = tax_rows["debito_cop"].map(
        lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else 0.0
    )
    cred = tax_rows["credito_cop"].map(
        lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else 0.0
    )
    tax_rows = tax_rows.assign(_deb=deb, _cred=cred)

    iva_mask = tax_rows["_puc"].str.startswith("2408")
    rete_pay_mask = tax_rows["_puc"].str.startswith("2365")
    rete_ant_mask = tax_rows["_puc"].str.startswith("1355")

    iva_neto = float((tax_rows.loc[iva_mask, "_cred"] - tax_rows.loc[iva_mask, "_deb"]).sum())
    rete_por_pagar = float(
        (tax_rows.loc[rete_pay_mask, "_cred"] - tax_rows.loc[rete_pay_mask, "_deb"]).sum()
    )
    anticipo_rete = float(
        (tax_rows.loc[rete_ant_mask, "_deb"] - tax_rows.loc[rete_ant_mask, "_cred"]).sum()
    )
    total_estimado = round(iva_neto + rete_por_pagar - anticipo_rete, 2)

    return KpiResult(
        kpi_id="iva_retenciones_estimacion",
        name="Estimación de IVA y Retenciones (No asesoría tributaria)",
        domain=_DOMAIN,
        value=total_estimado,
        formatted_value=format_kpi_value(total_estimado, "COP", is_estimate=True),
        unit="COP",
        direction="neutral",
        formula=formula,
        source=source,
        period=period,
        coverage_pct=_coverage_pct(df, req),
        n=len(tax_rows),
        is_estimate=True,
        breakdown=[
            {"concepto": "IVA neto estimado (2408xx)", "monto_cop": round(iva_neto, 2)},
            {
                "concepto": "Retenciones por pagar estimadas (2365xx)",
                "monto_cop": round(rete_por_pagar, 2),
            },
            {"concepto": "Anticipo retenciones (1355xx)", "monto_cop": round(anticipo_rete, 2)},
        ],
    )
