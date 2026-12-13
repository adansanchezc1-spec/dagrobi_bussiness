"""Pruebas de dominio puro, propiedades contables y privacidad k-anonymity (Fase 2)."""

from __future__ import annotations

import random
from decimal import Decimal

import pytest
from pydantic import ValidationError

from src.bi_empresarial.domain import (
    CANONICAL_SCHEMAS,
    ClientSpec,
    build_template_columns,
    check_k_anonymity,
    verify_accounting_equation,
    verify_double_entry_balance,
)


def test_client_spec_validation_hash_and_privacy_floor() -> None:
    spec = ClientSpec(
        tenant_id=7,
        company_name="Agroindustria Del Sur S.A.S.",
        sector="agroindustria",
        company_size="mediana",
        areas=["finanzas", "finanzas", "contabilidad"],
        objectives=["Reducir cartera vencida", "Reducir cartera vencida"],
        priority_kpis=["margen_ebitda", "razon_corriente"],
        min_aggregation_n=5,
    )
    assert spec.areas == ["finanzas", "contabilidad"]
    assert spec.objectives == ["Reducir cartera vencida"]
    h1 = spec.compute_hash()
    h2 = spec.model_copy().compute_hash()
    assert h1 == h2 and len(h1) == 64

    with pytest.raises(ValidationError):
        ClientSpec(
            tenant_id=7,
            company_name="X",
            sector="agro",
            areas=["finanzas"],
            min_aggregation_n=4,
        )


def test_double_entry_property_across_randomized_ledgers() -> None:
    rng = random.Random(202612)
    for _ in range(30):
        n_lines = rng.randint(2, 12)
        amounts = [Decimal(str(rng.randint(100, 500_000))) / Decimal("100") for _ in range(n_lines)]
        total = sum(amounts, Decimal("0.00"))
        debits = [*amounts, Decimal("0.00")]
        credits = [*([Decimal("0.00")] * n_lines), total]
        ok, d_sum, c_sum = verify_double_entry_balance(debits, credits)
        assert ok is True
        assert d_sum == c_sum == total

        # Perturbing any single centavo must break the invariant.
        bad_credits = list(credits)
        bad_credits[-1] += Decimal("0.01")
        bad_ok, _, _ = verify_double_entry_balance(debits, bad_credits)
        assert bad_ok is False


def test_accounting_equation_and_k_anonymity_invariants() -> None:
    ok, diff = verify_accounting_equation(
        Decimal("125000000.00"),
        Decimal("45000000.00"),
        Decimal("80000000.00"),
    )
    assert ok is True
    assert diff == Decimal("0.00")

    bad_ok, bad_diff = verify_accounting_equation(
        Decimal("125000000.00"),
        Decimal("45000000.00"),
        Decimal("79000000.00"),
    )
    assert bad_ok is False
    assert bad_diff == Decimal("1000000.00")

    k_ok, violations = check_k_anonymity([5, 12, 8], min_n=5)
    assert k_ok is True
    assert violations == []

    k_fail, bad_groups = check_k_anonymity([10, 3, 5, 2], min_n=5)
    assert k_fail is False
    assert bad_groups == [1, 3]


def test_canonical_schemas_and_templates_cover_all_three_domains() -> None:
    assert set(CANONICAL_SCHEMAS.keys()) == {"finanzas", "contabilidad", "talento_humano"}
    for domain in ("finanzas", "contabilidad", "talento_humano"):
        cols = build_template_columns(domain)  # type: ignore[arg-type]
        assert len(cols) >= 8
