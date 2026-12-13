"""Funciones puras de KPIs de Talento Humano con privacidad por diseño (n >= 5 y RBAC)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from typing import Any

import numpy as np
import pandas as pd

from src.bi_empresarial.domain.ports import DomainKind
from src.bi_empresarial.ingestion.profiler import parse_date_safe, parse_decimal_safe
from src.bi_empresarial.kpi_engine import finanzas as kpi_fin
from src.bi_empresarial.kpi_engine.contracts import KpiResult, format_kpi_value, non_calculable_kpi

_DOMAIN: DomainKind = "talento_humano"
_PRIVILEGED_HR_ROLES = frozenset({"rrhh", "owner", "platform_admin"})
_AGGREGATE_SAFE_ROLES = frozenset({"gerencia", "finanzas", "analista", "analyst"})

# Estimación referencial de carga prestacional y aportes en Colombia (no es asesoría laboral).
_PRESTACIONES_FACTOR = 0.2183  # prima, cesantías, intereses y vacaciones
_SEGURIDAD_SOCIAL_FACTOR = 0.2102  # pensión 12%, salud 8.5%, ARL nivel I 0.522%
_PARAFISCALES_FACTOR = 0.09  # CCF 4%, SENA 2%, ICBF 3%
_TOTAL_CARGA_FACTOR = _PRESTACIONES_FACTOR + _SEGURIDAD_SOCIAL_FACTOR + _PARAFISCALES_FACTOR


def _enforce_min_n(min_aggregation_n: int) -> int:
    return max(5, int(min_aggregation_n))


def _is_hr_privileged(viewer_role: str) -> bool:
    return str(viewer_role or "").strip().lower() in _PRIVILEGED_HR_ROLES


def _can_view_aggregate_hr(viewer_role: str) -> bool:
    norm = str(viewer_role or "").strip().lower()
    return norm in _PRIVILEGED_HR_ROLES or norm in _AGGREGATE_SAFE_ROLES


def _to_float_series(series: pd.Series) -> pd.Series:
    return series.map(
        lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else float("nan")
    )


def _period_col(df: pd.DataFrame) -> pd.Series:
    for col in ("fecha_corte", "fecha_retiro", "fecha_ingreso"):
        if col in df.columns:
            return df[col].map(
                lambda v: (
                    dt.strftime("%Y-%m")
                    if (dt := parse_date_safe(v)) is not None
                    else "sin_periodo"
                )
            )
    return pd.Series(["sin_periodo"] * len(df), index=df.index)


def _filter_period(df: pd.DataFrame, period: str | None) -> pd.DataFrame:
    if df.empty or not period or period.lower() in ("all", "todos", "acumulado"):
        return df
    return df.loc[_period_col(df) == period].copy()


def _coverage_pct(df: pd.DataFrame, cols: list[str]) -> float:
    if df.empty:
        return 0.0
    present = [c for c in cols if c in df.columns]
    if not present:
        return 0.0
    return round((float(df[present].notna().all(axis=1).sum()) / len(df)) * 100.0, 2)


def _latest_employee_snapshot(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "empleado_id" not in df.columns:
        return df
    work = df.copy()
    if "fecha_corte" in work.columns:
        work["_sort_dt"] = work["fecha_corte"].map(
            lambda v: dt.isoformat() if (dt := parse_date_safe(v)) is not None else ""
        )
        work = work.sort_values("_sort_dt")
    return work.drop_duplicates(subset=["empleado_id"], keep="last").drop(
        columns=["_sort_dt"], errors="ignore"
    )


def _is_active_series(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().str.startswith("activ")


def _safe_group_breakdown(
    df: pd.DataFrame,
    *,
    group_col: str = "area",
    min_n: int = 5,
    metric_fn: Callable[[pd.DataFrame], dict[str, Any]],
) -> list[dict[str, Any]]:
    """Agrega por grupo aplicando estrictamente k-anonimato (supresión cuando n < min_n)."""
    if df.empty or group_col not in df.columns:
        return []
    out: list[dict[str, Any]] = []
    suppressed_count = 0
    for grp_name, grp in df.groupby(df[group_col].fillna("Sin área").astype(str)):
        n_grp = len(grp)
        if n_grp < min_n:
            suppressed_count += n_grp
            continue
        item = {"area": str(grp_name), "n": n_grp}
        item.update(metric_fn(grp))
        out.append(item)
    if suppressed_count > 0:
        out.append(
            {
                "area": f"Áreas agrupadas/suprimidas (n < {min_n})",
                "n": suppressed_count if suppressed_count >= min_n else None,
                "suppressed_for_privacy": True,
                "reason": f"Regla Ley 1581: grupos menores a {min_n} personas suprimidos.",
            }
        )
    return out


def compute_headcount(
    hr_df: pd.DataFrame,
    *,
    fin_df: pd.DataFrame | None = None,
    acct_df: pd.DataFrame | None = None,
    period: str | None = None,
    source: str = "talento_humano",
    min_aggregation_n: int = 5,
    viewer_role: str = "owner",
) -> KpiResult:
    """Headcount activo con desglose por área sujeto a n >= 5."""
    del fin_df, acct_df
    min_n = _enforce_min_n(min_aggregation_n)
    per_label = period or "acumulado"
    formula = "COUNT(DISTINCT empleado_id donde estado_empleado = 'activo')"
    req = ["empleado_id", "estado_empleado"]
    df = _filter_period(hr_df, period)
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="headcount",
            name="Headcount Activo",
            domain=_DOMAIN,
            unit="personas",
            formula=formula,
            source=source,
            period=per_label,
            reason="Se requieren columnas empleado_id y estado_empleado.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
        )
    if not _can_view_aggregate_hr(viewer_role):
        return non_calculable_kpi(
            kpi_id="headcount",
            name="Headcount Activo",
            domain=_DOMAIN,
            unit="personas",
            formula=formula,
            source=source,
            period=per_label,
            reason="Enmascarado por rol: requiere perfil analista, gerencia o rrhh.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
        )

    snap = _latest_employee_snapshot(df)
    active_df = snap.loc[_is_active_series(snap["estado_empleado"])]
    hc = int(active_df["empleado_id"].nunique())
    breakdown = _safe_group_breakdown(
        active_df,
        min_n=min_n,
        metric_fn=lambda g: {"headcount": int(g["empleado_id"].nunique())},
    )
    if hc < min_n:
        breakdown = [
            {
                "area": "Total restringido por privacidad",
                "suppressed_for_privacy": True,
                "reason": f"Total activo ({hc}) menor a n >= {min_n}; desglose omitido.",
            }
        ]
    return KpiResult(
        kpi_id="headcount",
        name="Headcount Activo",
        domain=_DOMAIN,
        value=float(hc),
        formatted_value=f"{hc} personas",
        unit="personas",
        direction="neutral",
        formula=formula,
        source=source,
        period=per_label,
        coverage_pct=_coverage_pct(df, req),
        n=len(snap),
        breakdown=breakdown,
    )


def compute_rotacion_personal(
    hr_df: pd.DataFrame,
    *,
    fin_df: pd.DataFrame | None = None,
    acct_df: pd.DataFrame | None = None,
    period: str | None = None,
    source: str = "talento_humano",
    min_aggregation_n: int = 5,
    viewer_role: str = "owner",
) -> KpiResult:
    """Tasa de rotación total, voluntaria e involuntaria con anonimización n >= 5."""
    del fin_df, acct_df
    min_n = _enforce_min_n(min_aggregation_n)
    per_label = period or "acumulado"
    formula = "(Retiros totales / Headcount promedio) * 100 (desglose voluntaria/involuntaria)"
    req = ["empleado_id", "estado_empleado"]
    df = _filter_period(hr_df, period)
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="rotacion_personal",
            name="Tasa de Rotación de Personal (%)",
            domain=_DOMAIN,
            unit="%",
            formula=formula,
            source=source,
            period=per_label,
            reason="Se requieren columnas empleado_id y estado_empleado.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="lower_is_better",
        )
    if not _can_view_aggregate_hr(viewer_role):
        return non_calculable_kpi(
            kpi_id="rotacion_personal",
            name="Tasa de Rotación de Personal (%)",
            domain=_DOMAIN,
            unit="%",
            formula=formula,
            source=source,
            period=per_label,
            reason="Enmascarado por rol.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="lower_is_better",
        )

    snap = _latest_employee_snapshot(df)
    total_emp = len(snap)
    if total_emp < min_n:
        return non_calculable_kpi(
            kpi_id="rotacion_personal",
            name="Tasa de Rotación de Personal (%)",
            domain=_DOMAIN,
            unit="%",
            formula=formula,
            source=source,
            period=per_label,
            reason=f"Privacidad Ley 1581: muestra n={total_emp} menor a mínimo n >= {min_n}.",
            coverage_pct=_coverage_pct(df, req),
            n=total_emp,
            direction="lower_is_better",
        )

    estados = snap["estado_empleado"].astype(str).str.strip().str.lower()
    retired_mask = estados.str.startswith(("retir", "inactiv", "desvinc"))
    if "fecha_retiro" in snap.columns:
        has_retiro_dt = snap["fecha_retiro"].map(lambda v: parse_date_safe(v) is not None)
        retired_mask = retired_mask | has_retiro_dt

    active_count = int((~retired_mask).sum())
    retiros_df = snap.loc[retired_mask]
    retiros = len(retiros_df)
    avg_hc = max((total_emp + active_count) / 2.0, 1.0)
    rate = round((retiros / avg_hc) * 100.0, 2)

    vol_count = 0
    invol_count = 0
    if "tipo_retiro" in retiros_df.columns and retiros > 0:
        t_norm = retiros_df["tipo_retiro"].astype(str).str.strip().str.lower()
        vol_count = int(t_norm.str.startswith("volunt").sum())
        invol_count = int(t_norm.str.startswith("involunt").sum())

    def _area_rot(grp: pd.DataFrame) -> dict[str, Any]:
        g_est = grp["estado_empleado"].astype(str).str.strip().str.lower()
        g_ret = int(g_est.str.startswith(("retir", "inactiv", "desvinc")).sum())
        g_avg = max((len(grp) + (len(grp) - g_ret)) / 2.0, 1.0)
        return {"rotacion_pct": round((g_ret / g_avg) * 100.0, 2), "retiros": g_ret}

    breakdown = [
        {"tipo": "Rotación Voluntaria (%)", "valor": round((vol_count / avg_hc) * 100.0, 2)},
        {"tipo": "Rotación Involuntaria (%)", "valor": round((invol_count / avg_hc) * 100.0, 2)},
        *_safe_group_breakdown(snap, min_n=min_n, metric_fn=_area_rot),
    ]
    return KpiResult(
        kpi_id="rotacion_personal",
        name="Tasa de Rotación de Personal (%)",
        domain=_DOMAIN,
        value=rate,
        formatted_value=format_kpi_value(rate, "%"),
        unit="%",
        direction="lower_is_better",
        formula=formula,
        source=source,
        period=per_label,
        coverage_pct=_coverage_pct(df, req),
        n=total_emp,
        breakdown=breakdown,
    )


def compute_ausentismo(
    hr_df: pd.DataFrame,
    *,
    fin_df: pd.DataFrame | None = None,
    acct_df: pd.DataFrame | None = None,
    period: str | None = None,
    source: str = "talento_humano",
    min_aggregation_n: int = 5,
    viewer_role: str = "owner",
) -> KpiResult:
    """Tasa de ausentismo laboral sobre 22 días hábiles por período."""
    del fin_df, acct_df
    min_n = _enforce_min_n(min_aggregation_n)
    per_label = period or "acumulado"
    formula = "(SUM(dias_ausencia) / (Headcount * 22 días hábiles * períodos)) * 100"
    req = ["empleado_id", "dias_ausencia"]
    df = _filter_period(hr_df, period)
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="ausentismo",
            name="Tasa de Ausentismo (%)",
            domain=_DOMAIN,
            unit="%",
            formula=formula,
            source=source,
            period=per_label,
            reason="Se requieren columnas empleado_id y dias_ausencia.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="lower_is_better",
        )
    if not _can_view_aggregate_hr(viewer_role):
        return non_calculable_kpi(
            kpi_id="ausentismo",
            name="Tasa de Ausentismo (%)",
            domain=_DOMAIN,
            unit="%",
            formula=formula,
            source=source,
            period=per_label,
            reason="Enmascarado por rol.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="lower_is_better",
        )

    work = df.copy()
    work["_aus"] = _to_float_series(work["dias_ausencia"]).fillna(0.0).clip(lower=0.0)
    n_emp = int(work["empleado_id"].nunique())
    if n_emp < min_n:
        return non_calculable_kpi(
            kpi_id="ausentismo",
            name="Tasa de Ausentismo (%)",
            domain=_DOMAIN,
            unit="%",
            formula=formula,
            source=source,
            period=per_label,
            reason=f"Privacidad Ley 1581: muestra n={n_emp} menor a mínimo n >= {min_n}.",
            coverage_pct=_coverage_pct(df, req),
            n=n_emp,
            direction="lower_is_better",
        )
    periods_distinct = max(int(_period_col(work).nunique()), 1)
    denom = max(float(n_emp * 22 * periods_distinct), 1.0)
    rate = round((float(work["_aus"].sum()) / denom) * 100.0, 2)
    breakdown = _safe_group_breakdown(
        work,
        min_n=min_n,
        metric_fn=lambda g: {
            "ausentismo_pct": round(
                (float(g["_aus"].sum()) / max(len(g) * 22.0, 1.0)) * 100.0, 2
            ),
            "dias_ausencia": round(float(g["_aus"].sum()), 1),
        },
    )
    return KpiResult(
        kpi_id="ausentismo",
        name="Tasa de Ausentismo (%)",
        domain=_DOMAIN,
        value=rate,
        formatted_value=format_kpi_value(rate, "%"),
        unit="%",
        direction="lower_is_better",
        formula=formula,
        source=source,
        period=per_label,
        coverage_pct=_coverage_pct(df, req),
        n=len(work),
        breakdown=breakdown,
    )


def compute_costo_nomina(
    hr_df: pd.DataFrame,
    *,
    fin_df: pd.DataFrame | None = None,
    acct_df: pd.DataFrame | None = None,
    period: str | None = None,
    source: str = "talento_humano",
    min_aggregation_n: int = 5,
    viewer_role: str = "owner",
) -> KpiResult:
    """Costo estimado de nómina (salarios base + carga prestacional, aportes y parafiscales)."""
    del fin_df, acct_df
    min_n = _enforce_min_n(min_aggregation_n)
    per_label = period or "acumulado"
    formula = (
        "ESTIMACIÓN: SUM(salario_base_cop) * (1 + 21.83% prestaciones + "
        "21.02% aportes SS + 9.00% parafiscales)"
    )
    req = ["salario_base_cop"]
    df = _filter_period(hr_df, period)
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="costo_nomina",
            name="Costo Total de Nómina y Carga Prestacional",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=per_label,
            reason="Falta salario_base_cop.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            is_estimate=True,
        )
    if not _can_view_aggregate_hr(viewer_role):
        return non_calculable_kpi(
            kpi_id="costo_nomina",
            name="Costo Total de Nómina y Carga Prestacional",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=per_label,
            reason="Enmascarado por rol.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            is_estimate=True,
        )

    snap = _latest_employee_snapshot(df)
    if "estado_empleado" in snap.columns:
        active = snap.loc[_is_active_series(snap["estado_empleado"])].copy()
        if not active.empty:
            snap = active
    snap["_sal"] = _to_float_series(snap["salario_base_cop"])
    valid = snap.dropna(subset=["_sal"])
    if len(valid) < min_n:
        return non_calculable_kpi(
            kpi_id="costo_nomina",
            name="Costo Total de Nómina y Carga Prestacional",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=per_label,
            reason=f"Privacidad Ley 1581: n={len(valid)} menor a mínimo agregado n >= {min_n}.",
            coverage_pct=_coverage_pct(df, req),
            n=len(valid),
            is_estimate=True,
        )

    base = float(valid["_sal"].sum())
    prest = base * _PRESTACIONES_FACTOR
    aportes = base * _SEGURIDAD_SOCIAL_FACTOR
    paraf = base * _PARAFISCALES_FACTOR
    total = round(base + prest + aportes + paraf, 2)

    breakdown: list[dict[str, Any]] = [
        {"concepto": "Salarios base", "monto_cop": round(base, 2)},
        {"concepto": "Prestaciones sociales (ESTIMACIÓN 21.83%)", "monto_cop": round(prest, 2)},
        {
            "concepto": "Aportes seguridad social (ESTIMACIÓN 21.02%)",
            "monto_cop": round(aportes, 2),
        },
        {"concepto": "Parafiscales (ESTIMACIÓN 9.00%)", "monto_cop": round(paraf, 2)},
    ]
    if _is_hr_privileged(viewer_role):
        breakdown.extend(
            _safe_group_breakdown(
                valid,
                min_n=min_n,
                metric_fn=lambda g: {
                    "costo_estimado_cop": round(
                        float(g["_sal"].sum()) * (1.0 + _TOTAL_CARGA_FACTOR), 2
                    )
                },
            )
        )
    else:
        breakdown.append(
            {
                "area": "Desglose salarial por área enmascarado",
                "masked_for_role": True,
                "reason": "Detalle por área reservado para rol rrhh/owner.",
            }
        )

    return KpiResult(
        kpi_id="costo_nomina",
        name="Costo Total de Nómina y Carga Prestacional (ESTIMACIÓN)",
        domain=_DOMAIN,
        value=total,
        formatted_value=format_kpi_value(total, "COP", is_estimate=True),
        unit="COP",
        direction="neutral",
        formula=formula,
        source=source,
        period=per_label,
        coverage_pct=_coverage_pct(df, req),
        n=len(valid),
        is_estimate=True,
        breakdown=breakdown,
    )


def compute_antiguedad_promedio(
    hr_df: pd.DataFrame,
    *,
    fin_df: pd.DataFrame | None = None,
    acct_df: pd.DataFrame | None = None,
    period: str | None = None,
    source: str = "talento_humano",
    min_aggregation_n: int = 5,
    viewer_role: str = "owner",
) -> KpiResult:
    """Antigüedad promedio de colaboradores activos medida en meses."""
    del fin_df, acct_df, min_aggregation_n
    per_label = period or "acumulado"
    formula = "AVG((fecha_corte - fecha_ingreso) / 30.4375)"
    req = ["fecha_ingreso"]
    df = _filter_period(hr_df, period)
    if df.empty or "fecha_ingreso" not in df.columns:
        return non_calculable_kpi(
            kpi_id="antiguedad_promedio",
            name="Antigüedad Promedio (Meses)",
            domain=_DOMAIN,
            unit="meses",
            formula=formula,
            source=source,
            period=per_label,
            reason="Falta fecha_ingreso.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="higher_is_better",
        )
    if not _can_view_aggregate_hr(viewer_role):
        return non_calculable_kpi(
            kpi_id="antiguedad_promedio",
            name="Antigüedad Promedio (Meses)",
            domain=_DOMAIN,
            unit="meses",
            formula=formula,
            source=source,
            period=per_label,
            reason="Enmascarado por rol.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="higher_is_better",
        )

    snap = _latest_employee_snapshot(df)
    if "estado_empleado" in snap.columns:
        active = snap.loc[_is_active_series(snap["estado_empleado"])]
        if not active.empty:
            snap = active
    months: list[float] = []
    for _, row in snap.iterrows():
        d_in = parse_date_safe(row.get("fecha_ingreso"))
        d_cut = parse_date_safe(row.get("fecha_corte")) or date.today()
        if d_in is not None and d_cut >= d_in:
            months.append((d_cut - d_in).days / 30.4375)
    if not months:
        return non_calculable_kpi(
            kpi_id="antiguedad_promedio",
            name="Antigüedad Promedio (Meses)",
            domain=_DOMAIN,
            unit="meses",
            formula=formula,
            source=source,
            period=per_label,
            reason="Sin fechas válidas de ingreso y corte.",
            coverage_pct=_coverage_pct(df, req),
            n=len(snap),
            direction="higher_is_better",
        )
    val = round(float(np.mean(months)), 2)
    return KpiResult(
        kpi_id="antiguedad_promedio",
        name="Antigüedad Promedio (Meses)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "meses"),
        unit="meses",
        direction="higher_is_better",
        formula=formula,
        source=source,
        period=per_label,
        coverage_pct=_coverage_pct(df, req),
        n=len(months),
    )


def compute_tiempo_contratacion(
    hr_df: pd.DataFrame,
    *,
    fin_df: pd.DataFrame | None = None,
    acct_df: pd.DataFrame | None = None,
    period: str | None = None,
    source: str = "talento_humano",
    min_aggregation_n: int = 5,
    viewer_role: str = "owner",
) -> KpiResult:
    """Días promedio entre fecha_requisicion y fecha_ingreso."""
    del fin_df, acct_df, min_aggregation_n
    per_label = period or "acumulado"
    formula = "AVG(fecha_ingreso - fecha_requisicion)"
    req = ["fecha_ingreso", "fecha_requisicion"]
    df = _filter_period(hr_df, period)
    if df.empty or not set(req).issubset(df.columns):
        return non_calculable_kpi(
            kpi_id="tiempo_contratacion",
            name="Tiempo de Contratación (Días)",
            domain=_DOMAIN,
            unit="días",
            formula=formula,
            source=source,
            period=per_label,
            reason="Faltan columnas fecha_requisicion y/o fecha_ingreso.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="lower_is_better",
        )
    if not _can_view_aggregate_hr(viewer_role):
        return non_calculable_kpi(
            kpi_id="tiempo_contratacion",
            name="Tiempo de Contratación (Días)",
            domain=_DOMAIN,
            unit="días",
            formula=formula,
            source=source,
            period=per_label,
            reason="Enmascarado por rol.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="lower_is_better",
        )

    days_list: list[float] = []
    for _, row in _latest_employee_snapshot(df).iterrows():
        d_req = parse_date_safe(row.get("fecha_requisicion"))
        d_ing = parse_date_safe(row.get("fecha_ingreso"))
        if d_req is not None and d_ing is not None and d_ing >= d_req:
            days_list.append(float((d_ing - d_req).days))
    if not days_list:
        return non_calculable_kpi(
            kpi_id="tiempo_contratacion",
            name="Tiempo de Contratación (Días)",
            domain=_DOMAIN,
            unit="días",
            formula=formula,
            source=source,
            period=per_label,
            reason="No hay pares válidos con fecha_ingreso >= fecha_requisicion.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
            direction="lower_is_better",
        )
    val = round(float(np.mean(days_list)), 2)
    return KpiResult(
        kpi_id="tiempo_contratacion",
        name="Tiempo de Contratación (Días)",
        domain=_DOMAIN,
        value=val,
        formatted_value=format_kpi_value(val, "días"),
        unit="días",
        direction="lower_is_better",
        formula=formula,
        source=source,
        period=per_label,
        coverage_pct=_coverage_pct(df, req),
        n=len(days_list),
    )


def compute_productividad_empleado(
    hr_df: pd.DataFrame,
    *,
    fin_df: pd.DataFrame | None = None,
    acct_df: pd.DataFrame | None = None,
    period: str | None = None,
    source: str = "talento_humano",
    min_aggregation_n: int = 5,
    viewer_role: str = "owner",
) -> KpiResult:
    """Ingresos operacionales por colaborador activo."""
    per_label = period or "acumulado"
    formula = "Ingresos Operacionales / Headcount Activo"
    hc_res = compute_headcount(
        hr_df,
        period=period,
        source=source,
        min_aggregation_n=min_aggregation_n,
        viewer_role=viewer_role,
    )
    ing_res = kpi_fin.compute_ingresos(
        fin_df if fin_df is not None else pd.DataFrame(),
        acct_df,
        period=per_label,
        source=source,
    )
    if hc_res.status != "calculable" or not hc_res.value or hc_res.value <= 0:
        return non_calculable_kpi(
            kpi_id="productividad_empleado",
            name="Productividad por Empleado (Ingresos / Headcount)",
            domain=_DOMAIN,
            unit="COP/persona",
            formula=formula,
            source=source,
            period=per_label,
            reason=hc_res.non_calculable_reason or "Headcount activo igual a cero.",
            coverage_pct=hc_res.coverage_pct,
            n=hc_res.n,
            direction="higher_is_better",
        )
    if ing_res.status != "calculable" or ing_res.value is None:
        return non_calculable_kpi(
            kpi_id="productividad_empleado",
            name="Productividad por Empleado (Ingresos / Headcount)",
            domain=_DOMAIN,
            unit="COP/persona",
            formula=formula,
            source=f"{source} + {ing_res.source}",
            period=per_label,
            reason=ing_res.non_calculable_reason or "Faltan ingresos financieros/contables.",
            coverage_pct=min(hc_res.coverage_pct, ing_res.coverage_pct),
            n=hc_res.n,
            direction="higher_is_better",
        )
    val = round(float(ing_res.value) / float(hc_res.value), 2)
    return KpiResult(
        kpi_id="productividad_empleado",
        name="Productividad por Empleado (Ingresos / Headcount)",
        domain=_DOMAIN,
        value=val,
        formatted_value=f"$ {val:,.2f} COP/persona",
        unit="COP/persona",
        direction="higher_is_better",
        formula=formula,
        source=f"{source} + {ing_res.source}",
        period=per_label,
        coverage_pct=round(min(hc_res.coverage_pct, ing_res.coverage_pct), 2),
        n=hc_res.n,
    )


def compute_distribucion_salarial(
    hr_df: pd.DataFrame,
    *,
    fin_df: pd.DataFrame | None = None,
    acct_df: pd.DataFrame | None = None,
    period: str | None = None,
    source: str = "talento_humano",
    min_aggregation_n: int = 5,
    viewer_role: str = "owner",
) -> KpiResult:
    """Estadística agregada salarial (media, mediana, P25, P75, std) con k-anonimato n >= 5."""
    del fin_df, acct_df
    min_n = _enforce_min_n(min_aggregation_n)
    per_label = period or "acumulado"
    formula = "Media, Mediana, P25, P75 y Desviación Estándar salarial agregada (n >= 5)"
    req = ["salario_base_cop"]
    df = _filter_period(hr_df, period)
    if df.empty or "salario_base_cop" not in df.columns:
        return non_calculable_kpi(
            kpi_id="distribucion_salarial",
            name="Distribución Salarial Agregada (n >= 5)",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=per_label,
            reason="Falta salario_base_cop.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
        )

    role_norm = str(viewer_role or "").strip().lower()
    if role_norm == "viewer" or not _can_view_aggregate_hr(role_norm):
        return non_calculable_kpi(
            kpi_id="distribucion_salarial",
            name="Distribución Salarial Agregada (n >= 5)",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=per_label,
            reason="Enmascarado por rol: acceso salarial restringido.",
            coverage_pct=_coverage_pct(df, req),
            n=len(df),
        )

    snap = _latest_employee_snapshot(df)
    if "estado_empleado" in snap.columns:
        active = snap.loc[_is_active_series(snap["estado_empleado"])].copy()
        if not active.empty:
            snap = active
    snap["_sal"] = _to_float_series(snap["salario_base_cop"])
    valid = snap.dropna(subset=["_sal"])
    if len(valid) < min_n:
        return non_calculable_kpi(
            kpi_id="distribucion_salarial",
            name="Distribución Salarial Agregada (n >= 5)",
            domain=_DOMAIN,
            unit="COP",
            formula=formula,
            source=source,
            period=per_label,
            reason=f"Privacidad Ley 1581: muestra n={len(valid)} menor a mínimo n >= {min_n}.",
            coverage_pct=_coverage_pct(df, req),
            n=len(valid),
        )

    arr = valid["_sal"].to_numpy(dtype=float)
    mean_v = round(float(np.mean(arr)), 2)
    median_v = round(float(np.median(arr)), 2)

    if _is_hr_privileged(role_norm):
        p25, p75 = np.percentile(arr, [25.0, 75.0])
        std_v = round(float(np.std(arr, ddof=1)), 2) if len(arr) > 1 else 0.0
        breakdown = [
            {"estadistico": "Media", "valor_cop": mean_v},
            {"estadistico": "Mediana (P50)", "valor_cop": median_v},
            {"estadistico": "Percentil 25 (P25)", "valor_cop": round(float(p25), 2)},
            {"estadistico": "Percentil 75 (P75)", "valor_cop": round(float(p75), 2)},
            {"estadistico": "Desviación Estándar", "valor_cop": std_v},
            *_safe_group_breakdown(
                valid,
                min_n=min_n,
                metric_fn=lambda g: {
                    "media_cop": round(float(g["_sal"].mean()), 2),
                    "mediana_cop": round(float(g["_sal"].median()), 2),
                    "p25_cop": round(float(np.percentile(g["_sal"], 25.0)), 2),
                    "p75_cop": round(float(np.percentile(g["_sal"], 75.0)), 2),
                },
            ),
        ]
    else:
        # Enmascaramiento por rol: gerencia/finanzas/analista solo ven mediana global agregada.
        breakdown = [
            {"estadistico": "Media global", "valor_cop": mean_v},
            {"estadistico": "Mediana global", "valor_cop": median_v},
            {
                "estadistico": "Cuartiles y detalle por área",
                "masked_for_role": True,
                "reason": "Reservado para rol rrhh/owner (enmascaramiento por rol).",
            },
        ]

    return KpiResult(
        kpi_id="distribucion_salarial",
        name="Distribución Salarial Agregada (n >= 5)",
        domain=_DOMAIN,
        value=median_v,
        formatted_value=format_kpi_value(median_v, "COP"),
        unit="COP",
        direction="neutral",
        formula=formula,
        source=source,
        period=per_label,
        coverage_pct=_coverage_pct(df, req),
        n=len(valid),
        breakdown=breakdown,
    )


HR_KPI_FUNCS: dict[str, Callable[..., KpiResult]] = {
    "headcount": compute_headcount,
    "rotacion_personal": compute_rotacion_personal,
    "ausentismo": compute_ausentismo,
    "costo_nomina": compute_costo_nomina,
    "antiguedad_promedio": compute_antiguedad_promedio,
    "tiempo_contratacion": compute_tiempo_contratacion,
    "productividad_empleado": compute_productividad_empleado,
    "distribucion_salarial": compute_distribucion_salarial,
}
