"""Perfilado estadístico y validación de calidad DAMA-BOK + invariantes contables."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from typing import Any

from src.bi_empresarial.domain.canonical import (
    CANONICAL_SCHEMAS,
    CanonicalFieldSpec,
    get_field_spec,
    verify_accounting_equation,
    verify_double_entry_balance,
)
from src.bi_empresarial.domain.mapping import MappingSpec
from src.bi_empresarial.domain.ports import DomainKind, TabularDataset
from src.bi_empresarial.domain.quality import (
    AccountingCheckResult,
    ColumnProfile,
    DataQualityReport,
    QualityIssue,
    QualityStatus,
)

_DATE_FORMATS = (
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%Y/%m/%d",
    "%d-%m-%Y",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S",
)
_BOOL_TRUE = frozenset({"true", "1", "si", "sí", "yes", "activo"})
_BOOL_FALSE = frozenset({"false", "0", "no"})
_CURRENCY_CLEAN_RE = re.compile(r"[\s$€£]")


def parse_decimal_safe(raw: Any) -> Decimal | None:
    """Convierte montos COP/USD con separadores locales o estándar a Decimal seguro."""
    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, Decimal):
        return raw if raw.is_finite() else None
    if isinstance(raw, (int, float)):
        try:
            d = Decimal(str(raw))
            return d if d.is_finite() else None
        except (InvalidOperation, ValueError):
            return None

    text = _CURRENCY_CLEAN_RE.sub("", str(raw).strip())
    if not text or text.startswith("'"):
        return None
    # Maneja formato latino 1.234.567,89 vs anglosajón 1,234,567.89.
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        parts = text.split(",")
        if len(parts[-1]) in (1, 2):
            text = text.replace(",", ".")
        else:
            text = text.replace(",", "")
    elif text.count(".") > 1:
        text = text.replace(".", "")

    try:
        val = Decimal(text)
        return val if val.is_finite() else None
    except (InvalidOperation, ValueError):
        return None


def parse_date_safe(raw: Any) -> date | None:
    """Convierte cadenas o objetos fecha/datetime a `datetime.date` sin lanzar excepción."""
    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, datetime):
        return raw.date()
    if isinstance(raw, date):
        return raw
    text = str(raw).strip()
    if not text or text.startswith("'"):
        return None
    if len(text) >= 10 and text[4] == "-" and text[7] == "-":
        try:
            return date.fromisoformat(text[:10])
        except ValueError:
            pass
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def infer_column_dtype(values: list[Any]) -> str:
    """Infiere el tipo predominante de una columna a partir de sus valores no nulos."""
    non_null = [v for v in values if v is not None and str(v).strip() != ""]
    if not non_null:
        return "empty"
    sample = non_null[:200]
    total = len(sample)

    date_hits = sum(1 for v in sample if parse_date_safe(v) is not None)
    if date_hits / total >= 0.8:
        return "date"

    dec_vals = [parse_decimal_safe(v) for v in sample]
    num_hits = sum(1 for v in dec_vals if v is not None)
    if num_hits / total >= 0.8:
        int_hits = sum(
            1 for v in dec_vals if v is not None and v == v.to_integral_value()
        )
        return "integer" if int_hits == num_hits else "decimal"

    bool_hits = sum(1 for v in sample if str(v).strip().lower() in (_BOOL_TRUE | _BOOL_FALSE))
    if bool_hits / total >= 0.9:
        return "boolean"

    return "string"


def _compute_min_max(values: list[Any], dtype: str) -> tuple[str | None, str | None]:
    non_null = [v for v in values if v is not None and str(v).strip() != ""]
    if not non_null:
        return None, None
    if dtype in ("integer", "decimal"):
        nums = [d for v in non_null if (d := parse_decimal_safe(v)) is not None]
        if nums:
            return str(min(nums)), str(max(nums))
    if dtype == "date":
        dates = [dt for v in non_null if (dt := parse_date_safe(v)) is not None]
        if dates:
            return min(dates).isoformat(), max(dates).isoformat()
    texts = [str(v) for v in non_null]
    return min(texts)[:60], max(texts)[:60]


class DataProfiler:
    """Genera perfiles descriptivos por columna y conteo exacto de duplicados."""

    def profile(
        self,
        dataset: TabularDataset,
        *,
        pii_columns: set[str] | None = None,
    ) -> tuple[list[ColumnProfile], int]:
        """Retorna (lista de ColumnProfile, filas duplicadas)."""
        row_count = len(dataset.rows)
        pii_cols = pii_columns or set()
        profiles: list[ColumnProfile] = []

        for col in dataset.columns:
            values = [row.get(col) for row in dataset.rows]
            non_null = [v for v in values if v is not None and str(v).strip() != ""]
            null_count = row_count - len(non_null)
            null_pct = round((null_count / row_count) * 100.0, 2) if row_count > 0 else 0.0
            inferred = infer_column_dtype(values)
            distinct_count = len({str(v) for v in non_null})
            masked = col in pii_cols
            min_v, max_v = (None, None) if masked else _compute_min_max(values, inferred)
            profiles.append(
                ColumnProfile(
                    name=col,
                    inferred_dtype=inferred,
                    null_count=null_count,
                    null_pct=null_pct,
                    distinct_count=distinct_count,
                    min_value=min_v,
                    max_value=max_v,
                    pii_masked=masked,
                )
            )

        seen_rows: set[tuple[Any, ...]] = set()
        dup_count = 0
        for row in dataset.rows:
            sig = tuple(row.get(col) for col in dataset.columns)
            if sig in seen_rows:
                dup_count += 1
            else:
                seen_rows.add(sig)
        return profiles, dup_count


class QualityValidator:
    """Validador DAMA-BOK con reglas de negocio por dominio e invariantes contables."""

    def __init__(self, profiler: DataProfiler | None = None) -> None:
        self._profiler = profiler or DataProfiler()

    def validate(
        self,
        dataset: TabularDataset,
        *,
        domain: DomainKind,
        mapping: MappingSpec | None = None,
        source_id: int | None = None,
    ) -> DataQualityReport:
        """Evalúa calidad completa y bloquea ante errores críticos."""
        col_map = mapping.column_map() if mapping is not None else {}
        reverse_map = {canon: src for src, canon in col_map.items()}
        pii_source_cols = {
            src
            for src, canon in col_map.items()
            if (spec := get_field_spec(domain, canon)) is not None and spec.pii
        }

        profiles, dup_count = self._profiler.profile(dataset, pii_columns=pii_source_cols)
        issues: list[QualityIssue] = []
        row_count = len(dataset.rows)
        col_count = len(dataset.columns)

        if row_count == 0:
            issues.append(
                QualityIssue(
                    severity="critical",
                    dimension="completeness",
                    message="El conjunto de datos no contiene filas válidas.",
                    affected_rows=0,
                )
            )

        if dataset.formula_cells_flagged > 0:
            issues.append(
                QualityIssue(
                    severity="warning",
                    dimension="validity",
                    message=(
                        f"Se neutralizaron {dataset.formula_cells_flagged} celdas con prefijo "
                        "de fórmula potencialmente peligrosa."
                    ),
                    affected_rows=dataset.formula_cells_flagged,
                )
            )

        if dup_count > 0:
            dup_ratio = dup_count / max(1, row_count)
            issues.append(
                QualityIssue(
                    severity="critical" if dup_ratio > 0.25 else "warning",
                    dimension="uniqueness",
                    message=f"Se detectaron {dup_count} filas exactamente duplicadas.",
                    affected_rows=dup_count,
                )
            )

        accounting_check = AccountingCheckResult()
        if mapping is not None and row_count > 0:
            self._validate_required_fields(domain, reverse_map, issues)
            self._validate_mapped_columns(dataset, domain, reverse_map, issues)
            self._validate_temporal_coherence(dataset, domain, reverse_map, issues)
            if domain == "contabilidad":
                accounting_check = self._validate_accounting(dataset, reverse_map, issues)

        dim_scores = self._compute_dimension_scores(issues, row_count, dup_count)
        overall_score = round(sum(dim_scores.values()) / len(dim_scores), 2)
        critical_issues = [iss for iss in issues if iss.severity == "critical"]
        if critical_issues:
            status: QualityStatus = "blocked"
            blocked_reason = critical_issues[0].message
        elif issues or overall_score < 85.0:
            status = "warning"
            blocked_reason = None
        else:
            status = "passed"
            blocked_reason = None

        return DataQualityReport(
            domain=domain,
            source_id=source_id,
            mapping_version=mapping.version if mapping is not None else None,
            row_count=row_count,
            column_count=col_count,
            duplicate_rows=dup_count,
            score=overall_score,
            status=status,
            blocked_reason=blocked_reason,
            dimension_scores=dim_scores,
            accounting_check=accounting_check,
            issues=issues,
            column_profiles=profiles,
        )

    @staticmethod
    def _validate_required_fields(
        domain: DomainKind,
        reverse_map: dict[str, str],
        issues: list[QualityIssue],
    ) -> None:
        for spec in CANONICAL_SCHEMAS[domain]:
            if spec.required and spec.name not in reverse_map:
                issues.append(
                    QualityIssue(
                        severity="critical",
                        dimension="completeness",
                        column=spec.name,
                        message=f"Falta mapear el campo obligatorio '{spec.name}'.",
                        affected_rows=0,
                    )
                )

    @staticmethod
    def _validate_mapped_columns(
        dataset: TabularDataset,
        domain: DomainKind,
        reverse_map: dict[str, str],
        issues: list[QualityIssue],
    ) -> None:
        row_count = len(dataset.rows)
        for spec in CANONICAL_SCHEMAS[domain]:
            src_col = reverse_map.get(spec.name)
            if not src_col:
                continue
            values = [row.get(src_col) for row in dataset.rows]
            null_count = sum(1 for v in values if v is None or str(v).strip() == "")
            if spec.required and null_count > 0:
                null_ratio = null_count / row_count
                issues.append(
                    QualityIssue(
                        severity="critical" if null_ratio > 0.5 else "warning",
                        dimension="completeness",
                        column=src_col,
                        message=(
                            f"El campo obligatorio '{spec.name}' tiene {null_count} valores nulos."
                        ),
                        affected_rows=null_count,
                    )
                )
            _check_field_values(values, src_col, spec, issues)

    @staticmethod
    def _validate_temporal_coherence(
        dataset: TabularDataset,
        domain: DomainKind,
        reverse_map: dict[str, str],
        issues: list[QualityIssue],
    ) -> None:
        if domain != "talento_humano":
            return
        hire_col = reverse_map.get("fecha_ingreso")
        term_col = reverse_map.get("fecha_retiro")
        if not hire_col or not term_col:
            return
        incoherent = 0
        for row in dataset.rows:
            hire_dt = parse_date_safe(row.get(hire_col))
            term_dt = parse_date_safe(row.get(term_col))
            if hire_dt is not None and term_dt is not None and term_dt < hire_dt:
                incoherent += 1
        if incoherent > 0:
            issues.append(
                QualityIssue(
                    severity="critical",
                    dimension="consistency",
                    column=term_col,
                    message=(
                        f"{incoherent} registros tienen fecha_retiro anterior a fecha_ingreso."
                    ),
                    affected_rows=incoherent,
                )
            )

    @staticmethod
    def _validate_accounting(
        dataset: TabularDataset,
        reverse_map: dict[str, str],
        issues: list[QualityIssue],
    ) -> AccountingCheckResult:
        deb_col = reverse_map.get("debito_cop")
        cred_col = reverse_map.get("credito_cop")
        if not deb_col or not cred_col:
            return AccountingCheckResult(checked=False)

        debits: list[Decimal] = []
        credits: list[Decimal] = []
        for row in dataset.rows:
            d = parse_decimal_safe(row.get(deb_col))
            c = parse_decimal_safe(row.get(cred_col))
            if d is not None and c is not None:
                debits.append(d)
                credits.append(c)

        balanced, total_d, total_c = verify_double_entry_balance(debits, credits)
        if not balanced:
            issues.append(
                QualityIssue(
                    severity="critical",
                    dimension="consistency",
                    column=deb_col,
                    message=(
                        f"Libro contable descuadrado: débitos ({total_d}) != créditos ({total_c})."
                    ),
                    affected_rows=len(dataset.rows),
                )
            )

        eq_balanced: bool | None = None
        eq_diff_str: str | None = None
        nat_col = reverse_map.get("naturaleza_cuenta")
        bal_col = reverse_map.get("saldo_cop")
        if nat_col and bal_col:
            buckets = {
                "activo": Decimal("0.00"),
                "pasivo": Decimal("0.00"),
                "patrimonio": Decimal("0.00"),
            }
            has_balance_sheet = False
            for row in dataset.rows:
                cls_name = str(row.get(nat_col) or "").strip().lower()
                bal_val = parse_decimal_safe(row.get(bal_col))
                if cls_name in buckets and bal_val is not None:
                    buckets[cls_name] += bal_val
                    has_balance_sheet = True
            if has_balance_sheet:
                eq_balanced, eq_diff = verify_accounting_equation(
                    buckets["activo"], buckets["pasivo"], buckets["patrimonio"]
                )
                eq_diff_str = str(eq_diff)
                if not eq_balanced:
                    issues.append(
                        QualityIssue(
                            severity="critical",
                            dimension="consistency",
                            column=bal_col,
                            message=(
                                "Ecuación patrimonial descuadrada (Activo != Pasivo + Patrimonio, "
                                f"diferencia {eq_diff})."
                            ),
                            affected_rows=len(dataset.rows),
                        )
                    )

        return AccountingCheckResult(
            checked=True,
            double_entry_balanced=balanced,
            total_debits_cop=str(total_d),
            total_credits_cop=str(total_c),
            accounting_equation_balanced=eq_balanced,
            equation_diff_cop=eq_diff_str,
        )

    @staticmethod
    def _compute_dimension_scores(
        issues: list[QualityIssue],
        row_count: int,
        dup_count: int,
    ) -> dict[str, float]:
        dims = {
            "completeness": 100.0,
            "validity": 100.0,
            "uniqueness": 100.0 if row_count == 0 else max(
                0.0, round(100.0 - (dup_count / max(1, row_count)) * 100.0, 2)
            ),
            "consistency": 100.0,
            "timeliness": 100.0,
        }
        for issue in issues:
            if issue.dimension == "uniqueness" and dup_count > 0:
                continue
            penalty = 35.0 if issue.severity == "critical" else (
                12.0 if issue.severity == "warning" else 3.0
            )
            dims[issue.dimension] = max(0.0, round(dims[issue.dimension] - penalty, 2))
        return dims


def _check_field_values(
    values: list[Any],
    src_col: str,
    spec: CanonicalFieldSpec,
    issues: list[QualityIssue],
) -> None:
    non_null = [v for v in values if v is not None and str(v).strip() != ""]
    if not non_null:
        return

    if spec.dtype == "date":
        bad_dates = 0
        future_dates = 0
        horizon = date.today() + timedelta(days=365)
        for v in non_null:
            parsed = parse_date_safe(v)
            if parsed is None:
                bad_dates += 1
            elif parsed > horizon:
                future_dates += 1
        if bad_dates > 0:
            ratio = bad_dates / len(non_null)
            issues.append(
                QualityIssue(
                    severity="critical" if (spec.required and ratio > 0.2) else "warning",
                    dimension="validity",
                    column=src_col,
                    message=f"{bad_dates} valores no son fechas válidas en '{spec.name}'.",
                    affected_rows=bad_dates,
                )
            )
        if future_dates > 0:
            issues.append(
                QualityIssue(
                    severity="warning",
                    dimension="timeliness",
                    column=src_col,
                    message=(
                        f"{future_dates} fechas superan +1 año hacia el futuro en '{spec.name}'."
                    ),
                    affected_rows=future_dates,
                )
            )
        return

    if spec.dtype in ("decimal", "integer"):
        bad_nums = 0
        out_of_range = 0
        for v in non_null:
            num = parse_decimal_safe(v)
            if num is None:
                bad_nums += 1
                continue
            if spec.min_value is not None and num < Decimal(str(spec.min_value)):
                out_of_range += 1
            elif spec.max_value is not None and num > Decimal(str(spec.max_value)):
                out_of_range += 1
        if bad_nums > 0:
            ratio = bad_nums / len(non_null)
            issues.append(
                QualityIssue(
                    severity="critical" if (spec.required and ratio > 0.2) else "warning",
                    dimension="validity",
                    column=src_col,
                    message=f"{bad_nums} valores no numéricos en '{spec.name}'.",
                    affected_rows=bad_nums,
                )
            )
        if out_of_range > 0:
            issues.append(
                QualityIssue(
                    severity="warning",
                    dimension="validity",
                    column=src_col,
                    message=f"{out_of_range} valores fuera de rango permitido en '{spec.name}'.",
                    affected_rows=out_of_range,
                )
            )
        return

    if spec.allowed_values:
        allowed = {item.lower() for item in spec.allowed_values}
        invalid_cat = sum(1 for v in non_null if str(v).strip().lower() not in allowed)
        if invalid_cat > 0:
            issues.append(
                QualityIssue(
                    severity="warning",
                    dimension="validity",
                    column=src_col,
                    message=(
                        f"{invalid_cat} valores fuera de catálogo permitido "
                        f"({', '.join(spec.allowed_values)}) en '{spec.name}'."
                    ),
                    affected_rows=invalid_cat,
                )
            )
