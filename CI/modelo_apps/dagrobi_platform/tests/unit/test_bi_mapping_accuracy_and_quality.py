"""Pruebas de precisión de mapeo (>=90% en set desordenado) y calidad DAMA/contable (Fase 2)."""

from __future__ import annotations

import pytest

from src.bi_empresarial.adapters.bi_repository import InMemoryBiRepository
from src.bi_empresarial.domain.mapping import MappingConfirmationItem, MappingConfirmationRequest
from src.bi_empresarial.domain.ports import DomainKind
from src.bi_empresarial.ingestion.connectors import CsvXlsxConnector
from src.bi_empresarial.ingestion.mapper import ColumnMappingAgent
from src.bi_empresarial.ingestion.profiler import QualityValidator
from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService

# 10 archivos sintéticos desordenados con alias heterogéneos, tildes, camelCase y separadores.
_GOLDEN_MESSY_CASES: list[tuple[DomainKind, str, dict[str, str]]] = [
    (
        "finanzas",
        "Valor_COP;FechaRegistro;Rubro;Movimiento;Ppto;CentroCostos\n"
        "12500000;2026-10-31;Ventas;ingreso;12000000;Norte\n",
        {
            "Valor_COP": "monto_cop",
            "FechaRegistro": "fecha",
            "Rubro": "cuenta_nombre",
            "Movimiento": "tipo_movimiento",
            "Ppto": "presupuesto_cop",
            "CentroCostos": "centro_costo",
        },
    ),
    (
        "finanzas",
        "Concepto,Importe,Fec,Flujo,Factura,Cliente\n"
        "Arriendo,3500000,2026-11-05,gasto,FC-22,Inmobiliaria\n",
        {
            "Concepto": "cuenta_nombre",
            "Importe": "monto_cop",
            "Fec": "fecha",
            "Flujo": "tipo_movimiento",
            "Factura": "documento_ref",
            "Cliente": "tercero",
        },
    ),
    (
        "finanzas",
        "account_code|account_name|amount|budget|date|category\n"
        "413505|Ventas|9800000|9000000|2026-11-15|Operacional\n",
        {
            "account_code": "cuenta_codigo",
            "account_name": "cuenta_nombre",
            "amount": "monto_cop",
            "budget": "presupuesto_cop",
            "date": "fecha",
            "category": "categoria",
        },
    ),
    (
        "contabilidad",
        "Haber,Debe,Cod_Cta,Fecha_Asiento,Comprobante,Glosa\n"
        "0,2500000,111005,2026-11-01,JE-1,Ingreso bancos\n"
        "2500000,0,413505,2026-11-01,JE-1,Ingreso ventas\n",
        {
            "Haber": "credito_cop",
            "Debe": "debito_cop",
            "Cod_Cta": "cuenta_puc",
            "Fecha_Asiento": "fecha",
            "Comprobante": "asiento_id",
            "Glosa": "descripcion",
        },
    ),
    (
        "contabilidad",
        "NumeroAsiento;CodigoPUC;NombreCuenta;ValorDebito;ValorCredito;ClaseCuenta;SaldoFinal;EntryDate\n"
        "AS-1;111005;Bancos;1000000;0;activo;1000000;2026-11-10\n"
        "AS-1;220505;Proveedores;0;1000000;pasivo;1000000;2026-11-10\n",
        {
            "NumeroAsiento": "asiento_id",
            "CodigoPUC": "cuenta_puc",
            "NombreCuenta": "cuenta_nombre",
            "ValorDebito": "debito_cop",
            "ValorCredito": "credito_cop",
            "ClaseCuenta": "naturaleza_cuenta",
            "SaldoFinal": "saldo_cop",
            "EntryDate": "fecha",
        },
    ),
    (
        "contabilidad",
        "puc_code,debit,credit,entry_date,entry_number,cost_center,nit\n"
        "510506,400000,0,2026-11-20,CD-9,Planta,900111222\n"
        "111005,0,400000,2026-11-20,CD-9,Planta,900111222\n",
        {
            "puc_code": "cuenta_puc",
            "debit": "debito_cop",
            "credit": "credito_cop",
            "entry_date": "fecha",
            "entry_number": "asiento_id",
            "cost_center": "centro_costo",
            "nit": "tercero_id",
        },
    ),
    (
        "talento_humano",
        "Cedula;Sueldo;Dependencia;FechaAlta;FechaBaja;Estado;MesCorte\n"
        "101010;3200000;Logistica;2024-01-15;;activo;2026-11-30\n",
        {
            "Cedula": "empleado_id",
            "Sueldo": "salario_base_cop",
            "Dependencia": "area",
            "FechaAlta": "fecha_ingreso",
            "FechaBaja": "fecha_retiro",
            "Estado": "estado_empleado",
            "MesCorte": "fecha_corte",
        },
    ),
    (
        "talento_humano",
        "employee_id,department,job_title,salary,hire_date,termination_date,status,cutoff_date\n"
        "E-1,Ventas,Ejecutivo,4200000,2023-05-01,,activo,2026-11-30\n",
        {
            "employee_id": "empleado_id",
            "department": "area",
            "job_title": "cargo",
            "salary": "salario_base_cop",
            "hire_date": "fecha_ingreso",
            "termination_date": "fecha_retiro",
            "status": "estado_empleado",
            "cutoff_date": "fecha_corte",
        },
    ),
    (
        "talento_humano",
        "IdColab|Cargo|SalarioBase|Modalidad|DiasIncapacidad|HorasExtra|Periodo|Area|Ingreso\n"
        "C-99|Operario|2100000|indefinido|2|6|2026-11-30|Planta|2025-02-01\n",
        {
            "IdColab": "empleado_id",
            "Cargo": "cargo",
            "SalarioBase": "salario_base_cop",
            "Modalidad": "tipo_contrato",
            "DiasIncapacidad": "dias_ausencia",
            "HorasExtra": "horas_extra",
            "Periodo": "fecha_corte",
            "Area": "area",
            "Ingreso": "fecha_ingreso",
        },
    ),
    (
        "finanzas",
        "Fecha_Mov,Cuenta,Tipo,Monto,Subcategoria,Unidad\n"
        "2026-11-28,Servicios Cloud,gasto,1900000,Infraestructura,TI\n",
        {
            "Fecha_Mov": "fecha",
            "Cuenta": "cuenta_nombre",
            "Tipo": "tipo_movimiento",
            "Monto": "monto_cop",
            "Subcategoria": "categoria",
            "Unidad": "centro_costo",
        },
    ),
]


def test_mapping_agent_exceeds_90_percent_accuracy_on_messy_files() -> None:
    connector = CsvXlsxConnector()
    agent = ColumnMappingAgent()
    total_expected = 0
    total_hits = 0

    for idx, (domain, csv_text, expected_map) in enumerate(_GOLDEN_MESSY_CASES):
        ds = connector.read_csv_bytes(csv_text.encode("utf-8"), filename=f"messy_{idx}.csv")
        proposal = agent.propose_mapping(ds, domain=domain, llm_enabled=False)
        proposed_by_col = {item.source_column: item.canonical_field for item in proposal.items}
        for src_col, expected_canon in expected_map.items():
            total_expected += 1
            if proposed_by_col.get(src_col) == expected_canon:
                total_hits += 1

    accuracy = total_hits / total_expected
    assert accuracy >= 0.90, f"Precisión observada {accuracy:.2%} (< 90%)."


def test_quality_blocks_unbalanced_accounting_and_incoherent_hr_dates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("BI_PII_HMAC_KEY", "c" * 40)
    repo = InMemoryBiRepository()
    svc = BiOnboardingIngestionService(repo, validator=QualityValidator())

    # 1. Libro contable descuadrado debe bloquearse.
    unbalanced_csv = (
        b"asiento_id,fecha,cuenta_puc,debito_cop,credito_cop\n"
        b"AS-1,2026-11-01,111005,1000000,0\n"
        b"AS-1,2026-11-01,413505,0,900000\n"
    )
    up = svc.ingest_uploaded_file(
        1, 10, domain="contabilidad", filename="descuadrado.csv", payload=unbalanced_csv
    )
    confirm_req = MappingConfirmationRequest(
        domain="contabilidad",
        items=[
            MappingConfirmationItem(
                source_column=c, canonical_field=c, confirmed=True
            )
            for c in ("asiento_id", "fecha", "cuenta_puc", "debito_cop", "credito_cop")
        ],
    )
    res = svc.confirm_mapping_and_validate(
        1, 10, source_id=up["source_id"], confirmation=confirm_req
    )
    assert res["quality_report"]["status"] == "blocked"
    assert "descuadrado" in res["quality_report"]["blocked_reason"].lower()
    assert res["persisted_rows"] == 0

    # 2. Ecuación patrimonial descuadrada también bloquea.
    bad_eq_csv = (
        b"asiento_id,fecha,cuenta_puc,naturaleza_cuenta,debito_cop,credito_cop,saldo_cop\n"
        b"AS-2,2026-11-01,111005,activo,500000,0,500000\n"
        b"AS-2,2026-11-01,220505,pasivo,0,500000,200000\n"
    )
    up_eq = svc.ingest_uploaded_file(
        1, 10, domain="contabilidad", filename="ecuacion_mal.csv", payload=bad_eq_csv
    )
    req_eq = MappingConfirmationRequest(
        domain="contabilidad",
        items=[
            MappingConfirmationItem(source_column=c, canonical_field=c, confirmed=True)
            for c in (
                "asiento_id",
                "fecha",
                "cuenta_puc",
                "naturaleza_cuenta",
                "debito_cop",
                "credito_cop",
                "saldo_cop",
            )
        ],
    )
    res_eq = svc.confirm_mapping_and_validate(
        1, 10, source_id=up_eq["source_id"], confirmation=req_eq
    )
    assert res_eq["quality_report"]["status"] == "blocked"
    assert res_eq["quality_report"]["accounting_check"]["accounting_equation_balanced"] is False

    # 3. Talento humano: fecha_retiro < fecha_ingreso bloquea; archivo sano seudonimiza PII.
    bad_hr = (
        b"empleado_id,fecha_corte,area,salario_base_cop,fecha_ingreso,fecha_retiro,estado_empleado\n"
        b"102030,2026-11-30,Planta,2500000,2025-05-01,2024-01-01,retirado\n"
    )
    up_hr = svc.ingest_uploaded_file(
        2, 20, domain="talento_humano", filename="hr_malo.csv", payload=bad_hr
    )
    hr_items = [
        MappingConfirmationItem(source_column=c, canonical_field=c, confirmed=True)
        for c in (
            "empleado_id",
            "fecha_corte",
            "area",
            "salario_base_cop",
            "fecha_ingreso",
            "fecha_retiro",
            "estado_empleado",
        )
    ]
    res_hr_bad = svc.confirm_mapping_and_validate(
        2,
        20,
        source_id=up_hr["source_id"],
        confirmation=MappingConfirmationRequest(domain="talento_humano", items=hr_items),
    )
    assert res_hr_bad["quality_report"]["status"] == "blocked"

    good_hr = (
        b"empleado_id,fecha_corte,area,salario_base_cop,fecha_ingreso,fecha_retiro,estado_empleado\n"
        b"102030,2026-11-30,Planta,2500000,2024-01-01,2026-10-01,retirado\n"
    )
    up_hr_ok = svc.ingest_uploaded_file(
        2, 20, domain="talento_humano", filename="hr_ok.csv", payload=good_hr
    )
    res_hr_ok = svc.confirm_mapping_and_validate(
        2,
        20,
        source_id=up_hr_ok["source_id"],
        confirmation=MappingConfirmationRequest(domain="talento_humano", items=hr_items),
    )
    assert res_hr_ok["quality_report"]["status"] == "passed"
    assert res_hr_ok["persisted_rows"] == 1
    persisted = repo.get_canonical_records(2, up_hr_ok["source_id"])
    assert persisted[0][0] == "2026-11"
    assert persisted[0][1]["empleado_id"].startswith("pse_")
    assert persisted[0][1]["empleado_id"] != "102030"


def test_profiler_handles_latin_numbers_dates_ranges_and_duplicates() -> None:
    from src.bi_empresarial.ingestion.profiler import (
        infer_column_dtype,
        parse_date_safe,
        parse_decimal_safe,
    )

    assert str(parse_decimal_safe("$ 1.250.000,50")) == "1250000.50"
    assert str(parse_decimal_safe("1,250,000.50")) == "1250000.50"
    assert parse_decimal_safe("abc") is None
    assert parse_date_safe("15/11/2026").isoformat() == "2026-11-15"  # type: ignore[union-attr]
    assert parse_date_safe("no-fecha") is None
    assert infer_column_dtype(["si", "no", "si"]) == "boolean"
    assert infer_column_dtype([None, ""]) == "empty"

    repo = InMemoryBiRepository()
    svc = BiOnboardingIngestionService(repo, validator=QualityValidator())
    messy_fin = (
        b"fecha,cuenta_nombre,tipo_movimiento,monto_cop\n"
        b"2026-11-01,Ventas,tipo_raro,-500\n"
        b"2026-11-01,Ventas,tipo_raro,-500\n"
        b"2099-01-01,Ventas,ingreso,no_num\n"
    )
    up = svc.ingest_uploaded_file(
        9, 1, domain="finanzas", filename="fin_warnings.csv", payload=messy_fin
    )
    conf = MappingConfirmationRequest(
        domain="finanzas",
        items=[
            MappingConfirmationItem(source_column=c, canonical_field=c, confirmed=True)
            for c in ("fecha", "cuenta_nombre", "tipo_movimiento", "monto_cop")
        ],
    )
    res = svc.confirm_mapping_and_validate(9, 1, source_id=up["source_id"], confirmation=conf)
    report = res["quality_report"]
    assert report["duplicate_rows"] == 1
    assert report["status"] == "blocked"
    assert any("rango" in i["message"] or "numéricos" in i["message"] for i in report["issues"])
