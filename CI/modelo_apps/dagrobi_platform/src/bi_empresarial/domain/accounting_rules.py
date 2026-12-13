"""Reglas puras de partida doble, precisión Decimal COP y validación DIAN NIT."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

TWO_DECIMALS = Decimal("0.01")
_NIT_WEIGHTS = (3, 7, 13, 17, 19, 23, 29, 37, 41, 43, 47, 53, 59, 67, 71)


def quantize_cop(value: Decimal | str | int | float) -> Decimal:
    """Redondea montos monetarios exactamente a 2 decimales con HALF_UP."""
    return Decimal(str(value)).quantize(TWO_DECIMALS, rounding=ROUND_HALF_UP)


def compute_dian_nit_dv(nit_digits: str) -> str:
    """Calcula el dígito de verificación (DV) módulo-11 DIAN para un NIT."""
    clean = "".join(ch for ch in str(nit_digits) if ch.isdigit())
    if not clean or len(clean) > len(_NIT_WEIGHTS):
        raise ValueError("El NIT debe contener entre 1 y 15 dígitos numéricos.")
    total = sum(int(d) * w for d, w in zip(reversed(clean), _NIT_WEIGHTS, strict=False))
    remainder = total % 11
    return str(remainder) if remainder in (0, 1) else str(11 - remainder)


@dataclass(frozen=True)
class JournalLineSpec:
    """Línea validada de asiento contable de partida doble."""

    puc_code: str
    debit_cop: Decimal = Decimal("0.00")
    credit_cop: Decimal = Decimal("0.00")
    cost_center: str | None = None
    memo: str | None = None


def validate_double_entry(lines: list[JournalLineSpec]) -> tuple[Decimal, Decimal]:
    """Garantiza invariante estricto: SUM(débitos) == SUM(créditos) > 0."""
    if len(lines) < 2:
        raise ValueError("Un asiento contable requiere al menos dos líneas (partida doble).")
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")
    for line in lines:
        d = quantize_cop(line.debit_cop)
        c = quantize_cop(line.credit_cop)
        if d < 0 or c < 0:
            raise ValueError("Los débitos y créditos no pueden ser negativos.")
        if (d > 0 and c > 0) or (d == 0 and c == 0):
            raise ValueError(
                f"La cuenta {line.puc_code} debe tener exactamente un débito o crédito > 0."
            )
        total_debit += d
        total_credit += c
    if total_debit <= Decimal("0.00") or total_debit != total_credit:
        raise ValueError(
            f"Asiento descuadrado: débitos ({total_debit}) != créditos ({total_credit})."
        )
    return total_debit, total_credit
