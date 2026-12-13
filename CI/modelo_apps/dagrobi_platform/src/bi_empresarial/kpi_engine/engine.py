"""Orquestador puro del motor de KPIs (implementa KPIEnginePort)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pandas as pd

from src.bi_empresarial.catalog.registry import load_kpi_catalog
from src.bi_empresarial.domain.client_spec import ClientSpec
from src.bi_empresarial.domain.ports import DomainKind
from src.bi_empresarial.kpi_engine import contabilidad as kpi_acct
from src.bi_empresarial.kpi_engine import finanzas as kpi_fin
from src.bi_empresarial.kpi_engine.contracts import KpiResult, non_calculable_kpi
from src.bi_empresarial.kpi_engine.talento_humano import HR_KPI_FUNCS

_FIN_FUNCS: dict[str, Callable[..., KpiResult]] = {
    "ingresos": kpi_fin.compute_ingresos,
    "margen_bruto": kpi_fin.compute_margen_bruto,
    "margen_operativo": kpi_fin.compute_margen_operativo,
    "margen_neto": kpi_fin.compute_margen_neto,
    "ebitda": kpi_fin.compute_ebitda,
    "flujo_caja": kpi_fin.compute_flujo_caja,
    "capital_trabajo": kpi_fin.compute_capital_trabajo,
    "razon_corriente": kpi_fin.compute_razon_corriente,
    "prueba_acida": kpi_fin.compute_prueba_acida,
    "endeudamiento": kpi_fin.compute_endeudamiento,
    "roa": kpi_fin.compute_roa,
    "roe": kpi_fin.compute_roe,
    "dso": kpi_fin.compute_dso,
    "dpo": kpi_fin.compute_dpo,
    "ciclo_conversion": kpi_fin.compute_ciclo_conversion,
    "punto_equilibrio": kpi_fin.compute_punto_equilibrio,
    "variacion_presupuesto": kpi_fin.compute_variacion_presupuesto,
}

_ACCT_FUNCS: dict[str, Callable[..., KpiResult]] = {
    "balance_prueba": kpi_acct.compute_balance_prueba,
    "cuadre_contable": kpi_acct.compute_cuadre_contable,
    "conciliaciones": kpi_acct.compute_conciliaciones,
    "antiguedad_cartera": kpi_acct.compute_antiguedad_cartera,
    "antiguedad_proveedores": kpi_acct.compute_antiguedad_proveedores,
    "iva_retenciones_estimacion": kpi_acct.compute_iva_retenciones_estimacion,
}


class KPIEngine:
    """Motor unificado de cálculo determinístico para Finanzas, Contabilidad y RRHH."""

    def __init__(self, hr_registry: dict[str, Callable[..., KpiResult]] | None = None) -> None:
        self._hr_funcs: dict[str, Callable[..., KpiResult]] = {
            **HR_KPI_FUNCS,
            **(hr_registry or {}),
        }

    def register_hr_kpis(self, funcs: dict[str, Callable[..., KpiResult]]) -> None:
        """Registra funciones de KPIs de Talento Humano (extensible OCP)."""
        self._hr_funcs.update(funcs)

    def compute_kpi(
        self,
        kpi_id: str,
        *,
        datasets_by_domain: dict[DomainKind, list[dict[str, Any]]],
        period: str | None = None,
        source_names: dict[DomainKind, str] | None = None,
        min_aggregation_n: int = 5,
        viewer_role: str = "owner",
    ) -> KpiResult:
        """Calcula un KPI individual por ID usando las fuentes canónicas disponibles."""
        per_label = period or "acumulado"
        src_map = source_names or {}
        fin_df = pd.DataFrame(datasets_by_domain.get("finanzas", []))
        acct_df = pd.DataFrame(datasets_by_domain.get("contabilidad", []))
        hr_df = pd.DataFrame(datasets_by_domain.get("talento_humano", []))

        if kpi_id in _FIN_FUNCS:
            src_name = src_map.get("finanzas") or src_map.get("contabilidad") or "finanzas"
            return _FIN_FUNCS[kpi_id](fin_df, acct_df, period=per_label, source=src_name)
        if kpi_id in _ACCT_FUNCS:
            src_name = src_map.get("contabilidad") or "contabilidad"
            return _ACCT_FUNCS[kpi_id](acct_df, period=per_label, source=src_name)
        if kpi_id in self._hr_funcs:
            src_name = src_map.get("talento_humano") or "talento_humano"
            return self._hr_funcs[kpi_id](
                hr_df,
                fin_df=fin_df,
                acct_df=acct_df,
                period=per_label,
                source=src_name,
                min_aggregation_n=min_aggregation_n,
                viewer_role=viewer_role,
            )

        catalog = load_kpi_catalog()
        meta = catalog.by_id(kpi_id)
        return non_calculable_kpi(
            kpi_id=kpi_id,
            name=meta.name if meta else kpi_id,
            domain=meta.domain if meta else "finanzas",
            unit=meta.unit if meta else "-",
            formula=meta.formula_human if meta else "No definida",
            source="sistema",
            period=per_label,
            reason=f"El KPI '{kpi_id}' no tiene motor registrado en esta versión.",
        )

    def compute_for_spec(
        self,
        *,
        spec: ClientSpec,
        datasets_by_domain: dict[DomainKind, list[dict[str, Any]]],
        period: str | None = None,
        source_names: dict[DomainKind, str] | None = None,
        viewer_role: str = "owner",
    ) -> list[KpiResult]:
        """Calcula todos los KPIs relevantes del catálogo para las áreas de la ficha."""
        catalog = load_kpi_catalog()
        candidates = catalog.for_domains(spec.areas)
        ordered_ids: list[str] = []
        for kpi_id in spec.priority_kpis:
            if any(c.id == kpi_id for c in candidates) and kpi_id not in ordered_ids:
                ordered_ids.append(kpi_id)
        for c in candidates:
            if c.id not in ordered_ids:
                ordered_ids.append(c.id)

        min_n = max(5, spec.min_aggregation_n, spec.privacidad.rrhh_agregado_minimo_n)
        return [
            self.compute_kpi(
                kid,
                datasets_by_domain=datasets_by_domain,
                period=period,
                source_names=source_names,
                min_aggregation_n=min_n,
                viewer_role=viewer_role,
            )
            for kid in ordered_ids
        ]
