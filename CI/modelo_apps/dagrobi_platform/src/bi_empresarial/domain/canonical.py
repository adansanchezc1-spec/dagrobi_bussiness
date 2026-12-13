"""Modelo canónico por dominio e invariantes contables y de privacidad (puro)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from src.bi_empresarial.domain.accounting_rules import (
    JournalLineSpec,
    quantize_cop,
    validate_double_entry,
)
from src.bi_empresarial.domain.ports import DomainKind

CanonicalDtype = Literal["string", "decimal", "integer", "date", "boolean"]


@dataclass(frozen=True)
class CanonicalFieldSpec:
    """Definición declarativa de un campo del modelo canónico BI Empresarial."""

    name: str
    domain: DomainKind
    dtype: CanonicalDtype
    required: bool
    description: str
    aliases: tuple[str, ...]
    pii: bool = False
    sensitive_ml_excluded: bool = False
    min_value: float | None = None
    max_value: float | None = None
    allowed_values: tuple[str, ...] = ()
    example: str = ""


CANONICAL_SCHEMAS: dict[DomainKind, tuple[CanonicalFieldSpec, ...]] = {
    "finanzas": (
        CanonicalFieldSpec(
            name="fecha",
            domain="finanzas",
            dtype="date",
            required=True,
            description="Fecha de registro o causación financiera (YYYY-MM-DD).",
            aliases=("fecha", "fecha_mov", "fecha_registro", "date", "periodo_fecha", "fec"),
            example="2026-11-30",
        ),
        CanonicalFieldSpec(
            name="cuenta_codigo",
            domain="finanzas",
            dtype="string",
            required=False,
            description="Código de cuenta o rubro presupuestal.",
            aliases=(
                "cuenta_codigo",
                "codigo_cuenta",
                "cod_cuenta",
                "rubro_codigo",
                "account_code",
            ),
            example="413505",
        ),
        CanonicalFieldSpec(
            name="cuenta_nombre",
            domain="finanzas",
            dtype="string",
            required=True,
            description="Nombre de la cuenta o concepto financiero.",
            aliases=("cuenta_nombre", "concepto", "rubro", "cuenta", "account_name", "linea"),
            example="Ventas nacionales",
        ),
        CanonicalFieldSpec(
            name="categoria",
            domain="finanzas",
            dtype="string",
            required=False,
            description="Categoría o agrupación gerencial.",
            aliases=("categoria", "subcategoria", "grupo", "category", "clasificacion"),
            example="Operacional",
        ),
        CanonicalFieldSpec(
            name="tipo_movimiento",
            domain="finanzas",
            dtype="string",
            required=True,
            description="Naturaleza del flujo financiero.",
            aliases=("tipo_movimiento", "tipo", "naturaleza", "flujo", "movement_type"),
            allowed_values=("ingreso", "costo", "gasto", "inversion", "financiero"),
            example="ingreso",
        ),
        CanonicalFieldSpec(
            name="monto_cop",
            domain="finanzas",
            dtype="decimal",
            required=True,
            description="Valor ejecutado en COP (o moneda declarada).",
            aliases=("monto_cop", "monto", "valor", "valor_cop", "importe", "amount", "ejecutado"),
            min_value=0.0,
            example="15000000.00",
        ),
        CanonicalFieldSpec(
            name="presupuesto_cop",
            domain="finanzas",
            dtype="decimal",
            required=False,
            description="Valor presupuestado para análisis de desviación.",
            aliases=("presupuesto_cop", "presupuesto", "budget", "meta_cop", "ppto"),
            min_value=0.0,
            example="14500000.00",
        ),
        CanonicalFieldSpec(
            name="centro_costo",
            domain="finanzas",
            dtype="string",
            required=False,
            description="Centro de costos o unidad de negocio.",
            aliases=("centro_costo", "centro_costos", "area", "unidad", "cost_center", "cc"),
            example="Planta Norte",
        ),
        CanonicalFieldSpec(
            name="tercero",
            domain="finanzas",
            dtype="string",
            required=False,
            description="Cliente o proveedor asociado (no usar en ML).",
            aliases=("tercero", "cliente", "proveedor", "counterparty", "razon_social"),
            pii=True,
            sensitive_ml_excluded=True,
            example="Distribuidora Central",
        ),
        CanonicalFieldSpec(
            name="documento_ref",
            domain="finanzas",
            dtype="string",
            required=False,
            description="Número de factura, orden o soporte.",
            aliases=("documento_ref", "factura", "soporte", "referencia", "doc_num", "comprobante"),
            example="FV-1042",
        ),
    ),
    "contabilidad": (
        CanonicalFieldSpec(
            name="asiento_id",
            domain="contabilidad",
            dtype="string",
            required=True,
            description="Identificador del comprobante o asiento contable.",
            aliases=("asiento_id", "comprobante", "numero_asiento", "entry_number", "documento"),
            example="CD-202611-001",
        ),
        CanonicalFieldSpec(
            name="fecha",
            domain="contabilidad",
            dtype="date",
            required=True,
            description="Fecha contable del asiento (YYYY-MM-DD).",
            aliases=("fecha", "fecha_asiento", "fecha_contable", "entry_date", "fec_doc"),
            example="2026-11-30",
        ),
        CanonicalFieldSpec(
            name="cuenta_puc",
            domain="contabilidad",
            dtype="string",
            required=True,
            description="Código de cuenta PUC Colombia / plan contable.",
            aliases=("cuenta_puc", "puc", "codigo_puc", "cod_cta", "cuenta_codigo", "puc_code"),
            example="111005",
        ),
        CanonicalFieldSpec(
            name="cuenta_nombre",
            domain="contabilidad",
            dtype="string",
            required=False,
            description="Nombre descriptivo de la cuenta contable.",
            aliases=("cuenta_nombre", "nombre_cuenta", "descripcion_cuenta", "account_name"),
            example="Bancos Moneda Nacional",
        ),
        CanonicalFieldSpec(
            name="naturaleza_cuenta",
            domain="contabilidad",
            dtype="string",
            required=False,
            description="Clase contable NIIF/PUC para ecuación patrimonial.",
            aliases=(
                "naturaleza_cuenta",
                "clase_cuenta",
                "clase_puc",
                "tipo_cuenta",
                "account_class",
            ),
            allowed_values=("activo", "pasivo", "patrimonio", "ingreso", "gasto", "costo"),
            example="activo",
        ),
        CanonicalFieldSpec(
            name="debito_cop",
            domain="contabilidad",
            dtype="decimal",
            required=True,
            description="Valor débito de la línea (>= 0).",
            aliases=("debito_cop", "debito", "debe", "cargos", "valor_debito", "debit"),
            min_value=0.0,
            example="5000000.00",
        ),
        CanonicalFieldSpec(
            name="credito_cop",
            domain="contabilidad",
            dtype="decimal",
            required=True,
            description="Valor crédito de la línea (>= 0).",
            aliases=("credito_cop", "credito", "haber", "abonos", "valor_credito", "credit"),
            min_value=0.0,
            example="0.00",
        ),
        CanonicalFieldSpec(
            name="saldo_cop",
            domain="contabilidad",
            dtype="decimal",
            required=False,
            description="Saldo neto de cierre de la cuenta.",
            aliases=("saldo_cop", "saldo", "saldo_final", "balance", "saldo_neto"),
            example="5000000.00",
        ),
        CanonicalFieldSpec(
            name="centro_costo",
            domain="contabilidad",
            dtype="string",
            required=False,
            description="Centro de costo contable.",
            aliases=("centro_costo", "cost_center", "cc", "unidad_negocio"),
            example="Administracion",
        ),
        CanonicalFieldSpec(
            name="tercero_id",
            domain="contabilidad",
            dtype="string",
            required=False,
            description="NIT o identificación del tercero (seudonimizado si es persona natural).",
            aliases=("tercero_id", "nit_tercero", "identificacion_tercero", "tercero", "nit"),
            pii=True,
            sensitive_ml_excluded=True,
            example="900123456",
        ),
        CanonicalFieldSpec(
            name="descripcion",
            domain="contabilidad",
            dtype="string",
            required=False,
            description="Detalle o concepto del movimiento contable.",
            aliases=("descripcion", "detalle", "memo", "glosa", "concepto"),
            example="Recaudo cartera clientes",
        ),
    ),
    "talento_humano": (
        CanonicalFieldSpec(
            name="empleado_id",
            domain="talento_humano",
            dtype="string",
            required=True,
            description="Identificador del colaborador (se seudonimiza con HMAC por tenant).",
            aliases=(
                "empleado_id",
                "id_empleado",
                "codigo_empleado",
                "cedula",
                "documento",
                "id_colab",
                "employee_id",
            ),
            pii=True,
            sensitive_ml_excluded=True,
            example="EMP-001",
        ),
        CanonicalFieldSpec(
            name="fecha_corte",
            domain="talento_humano",
            dtype="date",
            required=True,
            description="Fecha de corte del registro de nómina o planta (YYYY-MM-DD).",
            aliases=("fecha_corte", "periodo", "fecha", "mes_corte", "cutoff_date"),
            example="2026-11-30",
        ),
        CanonicalFieldSpec(
            name="area",
            domain="talento_humano",
            dtype="string",
            required=True,
            description="Área o departamento organizacional.",
            aliases=("area", "departamento", "dependencia", "gerencia", "department"),
            example="Operaciones",
        ),
        CanonicalFieldSpec(
            name="cargo",
            domain="talento_humano",
            dtype="string",
            required=False,
            description="Cargo o rol dentro de la organización.",
            aliases=("cargo", "puesto", "rol", "position", "job_title"),
            example="Analista de Calidad",
        ),
        CanonicalFieldSpec(
            name="tipo_contrato",
            domain="talento_humano",
            dtype="string",
            required=False,
            description="Modalidad contractual.",
            aliases=("tipo_contrato", "contrato", "modalidad", "contract_type"),
            example="indefinido",
        ),
        CanonicalFieldSpec(
            name="salario_base_cop",
            domain="talento_humano",
            dtype="decimal",
            required=True,
            description="Salario base mensual en COP (dato sensible: solo agregados n >= 5).",
            aliases=("salario_base_cop", "salario", "sueldo", "salario_base", "basico", "salary"),
            pii=True,
            sensitive_ml_excluded=True,
            min_value=0.0,
            example="3800000.00",
        ),
        CanonicalFieldSpec(
            name="fecha_ingreso",
            domain="talento_humano",
            dtype="date",
            required=True,
            description="Fecha de vinculación laboral.",
            aliases=("fecha_ingreso", "ingreso", "fecha_alta", "hire_date", "fec_ing"),
            example="2024-03-01",
        ),
        CanonicalFieldSpec(
            name="fecha_requisicion",
            domain="talento_humano",
            dtype="date",
            required=False,
            description="Fecha de apertura de vacante para medir tiempo de contratación.",
            aliases=("fecha_requisicion", "requisicion", "apertura_vacante", "req_date"),
            example="2024-02-01",
        ),
        CanonicalFieldSpec(
            name="fecha_retiro",
            domain="talento_humano",
            dtype="date",
            required=False,
            description="Fecha de desvinculación (si aplica; debe ser >= fecha_ingreso).",
            aliases=("fecha_retiro", "retiro", "fecha_baja", "egreso", "termination_date"),
            example="",
        ),
        CanonicalFieldSpec(
            name="motivo_retiro",
            domain="talento_humano",
            dtype="string",
            required=False,
            description="Causa de retiro (voluntario / involuntario / fin contrato).",
            aliases=("motivo_retiro", "causa_retiro", "tipo_retiro", "reason"),
            example="",
        ),
        CanonicalFieldSpec(
            name="estado_empleado",
            domain="talento_humano",
            dtype="string",
            required=True,
            description="Estado actual del colaborador en el corte.",
            aliases=("estado_empleado", "estado", "status", "situacion", "activo_retirado"),
            allowed_values=("activo", "retirado", "licencia"),
            example="activo",
        ),
        CanonicalFieldSpec(
            name="dias_ausencia",
            domain="talento_humano",
            dtype="decimal",
            required=False,
            description="Días de ausentismo o incapacidad en el período.",
            aliases=("dias_ausencia", "ausencias", "dias_incapacidad", "absent_days"),
            min_value=0.0,
            max_value=31.0,
            example="0",
        ),
        CanonicalFieldSpec(
            name="horas_extra",
            domain="talento_humano",
            dtype="decimal",
            required=False,
            description="Horas extra reportadas en el período.",
            aliases=("horas_extra", "extras", "overtime_hours"),
            min_value=0.0,
            max_value=200.0,
            example="4",
        ),
    ),
}


def get_domain_fields(domain: DomainKind) -> tuple[CanonicalFieldSpec, ...]:
    """Retorna la lista ordenada de campos canónicos para el dominio dado."""
    return CANONICAL_SCHEMAS[domain]


def get_field_spec(domain: DomainKind, field_name: str) -> CanonicalFieldSpec | None:
    """Busca un campo canónico por nombre exacto dentro del dominio."""
    for spec in CANONICAL_SCHEMAS[domain]:
        if spec.name == field_name:
            return spec
    return None


def build_template_columns(domain: DomainKind) -> list[str]:
    """Retorna las columnas canónicas en orden para plantillas descargables."""
    return [spec.name for spec in CANONICAL_SCHEMAS[domain]]


def build_template_example_row(domain: DomainKind) -> dict[str, str]:
    """Retorna una fila de guía estructural (solo encabezados/formato de referencia)."""
    return {spec.name: spec.example for spec in CANONICAL_SCHEMAS[domain]}


def verify_double_entry_balance(
    debits: list[Decimal | str | int | float],
    credits: list[Decimal | str | int | float],
) -> tuple[bool, Decimal, Decimal]:
    """Valida el invariante de partida doble SUM(débitos) == SUM(créditos) > 0."""
    if len(debits) != len(credits) or len(debits) < 2:
        total_d = sum((quantize_cop(Decimal(str(v))) for v in debits), Decimal("0.00"))
        total_c = sum((quantize_cop(Decimal(str(v))) for v in credits), Decimal("0.00"))
        return False, total_d, total_c

    total_d = Decimal("0.00")
    total_c = Decimal("0.00")
    lines: list[JournalLineSpec] = []
    for idx, (d_raw, c_raw) in enumerate(zip(debits, credits, strict=True)):
        d_val = quantize_cop(Decimal(str(d_raw)))
        c_val = quantize_cop(Decimal(str(c_raw)))
        total_d += d_val
        total_c += c_val
        lines.append(
            JournalLineSpec(
                puc_code=f"L{idx}",
                debit_cop=d_val,
                credit_cop=c_val,
            )
        )
    try:
        validate_double_entry(lines)
        return True, total_d, total_c
    except ValueError:
        return False, total_d, total_c


def verify_accounting_equation(
    assets: Decimal | str | int | float,
    liabilities: Decimal | str | int | float,
    equity: Decimal | str | int | float,
    tolerance: Decimal = Decimal("0.01"),
) -> tuple[bool, Decimal]:
    """Valida la ecuación patrimonial Activo == Pasivo + Patrimonio."""
    a = quantize_cop(Decimal(str(assets)))
    p = quantize_cop(Decimal(str(liabilities)))
    pat = quantize_cop(Decimal(str(equity)))
    diff = abs(a - (p + pat))
    return diff <= tolerance, diff


def check_k_anonymity(group_sizes: list[int], min_n: int = 5) -> tuple[bool, list[int]]:
    """Verifica regla de agregación mínima (n >= 5) para datos de RRHH y sensibles."""
    if min_n < 5:
        raise ValueError("min_n no puede ser menor a 5.")
    violations = [idx for idx, count in enumerate(group_sizes) if count < min_n]
    return len(violations) == 0, violations
