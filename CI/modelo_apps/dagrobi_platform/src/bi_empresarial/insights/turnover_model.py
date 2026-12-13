"""Modelo OPCIONAL de riesgo de rotación agregada por grupo (apagado por defecto)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.bi_empresarial.domain.client_spec import ClientSpec
from src.bi_empresarial.domain.ports import MANAGEMENT_DISCLAIMER
from src.bi_empresarial.ingestion.profiler import parse_date_safe, parse_decimal_safe

FORBIDDEN_SENSITIVE_COLUMNS: frozenset[str] = frozenset(
    {
        "empleado_id",
        "nombre",
        "apellido",
        "cedula",
        "documento",
        "genero",
        "sexo",
        "edad",
        "fecha_nacimiento",
        "etnia",
        "raza",
        "religion",
        "orientacion_sexual",
        "discapacidad",
        "embarazo",
        "estado_civil",
        "sindicato",
        "afiliacion_politica",
        "salario_base_cop",
    }
)

_ALLOWED_CATEGORICAL_FEATURES = ("area", "cargo")
_ALLOWED_NUMERIC_FEATURES = ("dias_ausencia", "antiguedad_meses")


class TurnoverModelBlockedError(PermissionError):
    """Se lanza cuando la ficha no autoriza modelos predictivos de RRHH o faltan requisitos."""


class GroupTurnoverRisk(BaseModel):
    """Riesgo agregado por grupo (nunca individual) sujeto a k-anonimato n >= 5."""

    model_config = ConfigDict(extra="forbid")

    group: str
    n: int = Field(ge=5)
    predicted_risk_mean: float = Field(ge=0.0, le=1.0)
    predicted_risk_pct: float = Field(ge=0.0, le=100.0)
    observed_turnover_rate_pct: float = Field(ge=0.0, le=100.0)


class TurnoverModelCard(BaseModel):
    """Ficha de transparencia, validación temporal y calibración del modelo."""

    model_config = ConfigDict(extra="forbid")

    model_name: str = "TurnoverGroupRiskCalibrated-v1"
    enabled_by_spec: bool
    legal_basis: str
    client_authorized: bool
    temporal_validation_split: str
    calibration_method: str
    brier_score: float = Field(ge=0.0, le=1.0)
    roc_auc: float | None = Field(default=None, ge=0.0, le=1.0)
    train_rows: int = Field(ge=1)
    test_rows: int = Field(ge=1)
    min_group_n: int = Field(ge=5)
    features_used: list[str]
    excluded_sensitive_columns: list[str]
    disclaimer: str = MANAGEMENT_DISCLAIMER


class TurnoverModelReport(BaseModel):
    """Resultado completo del modelo opcional de riesgo de rotación agregado."""

    model_config = ConfigDict(extra="forbid")

    model_card: TurnoverModelCard
    group_predictions: list[GroupTurnoverRisk]
    suppressed_groups_count: int = Field(default=0, ge=0)


def validate_turnover_model_gate(spec: ClientSpec) -> None:
    """Verifica que el modelo esté habilitado en ClientSpec con base legal y autorización."""
    priv = spec.privacidad
    if not priv.modelos_predictivos_rrhh:
        raise TurnoverModelBlockedError(
            "Modelo predictivo de RRHH desactivado por defecto (modelos_predictivos_rrhh=false)."
        )
    if not (priv.base_legal_rrhh and priv.base_legal_rrhh.strip()):
        raise TurnoverModelBlockedError(
            "El modelo predictivo exige documentar base_legal_rrhh en la ficha (Ley 1581/2012)."
        )
    if not priv.autorizacion_cliente_rrhh:
        raise TurnoverModelBlockedError(
            "El modelo predictivo exige autorizacion_cliente_rrhh=true en la ficha."
        )


def assert_no_sensitive_features(feature_names: list[str]) -> None:
    """Impide incluir atributos sensibles o identificadores en cualquier modelo."""
    violations = sorted(
        f for f in feature_names if f.strip().lower() in FORBIDDEN_SENSITIVE_COLUMNS
    )
    if violations:
        raise ValueError(
            f"Atributos sensibles prohibidos en modelos predictivos de RRHH: {violations}"
        )


def train_and_predict_group_turnover(
    spec: ClientSpec,
    hr_records: list[dict[str, Any]],
    *,
    requested_features: list[str] | None = None,
) -> TurnoverModelReport:
    """Entrena un modelo calibrado con split temporal y entrega riesgo solo por grupo (n >= 5)."""
    validate_turnover_model_gate(spec)
    if requested_features is not None:
        assert_no_sensitive_features(requested_features)

    df = pd.DataFrame(hr_records)
    if df.empty or len(df) < 20:
        raise ValueError("Se requieren al menos 20 registros históricos para validación temporal.")
    if "estado_empleado" not in df.columns:
        raise ValueError("Se requiere columna estado_empleado para construir objetivo de retiro.")

    min_n = max(5, spec.min_aggregation_n, spec.privacidad.rrhh_agregado_minimo_n)
    work = df.copy()
    # Ordenamiento estrictamente cronológico para evitar fuga temporal.
    if "fecha_corte" in work.columns:
        work["_sort_dt"] = work["fecha_corte"].map(
            lambda v: dt.isoformat() if (dt := parse_date_safe(v)) is not None else "1970-01-01"
        )
    elif "fecha_ingreso" in work.columns:
        work["_sort_dt"] = work["fecha_ingreso"].map(
            lambda v: dt.isoformat() if (dt := parse_date_safe(v)) is not None else "1970-01-01"
        )
    else:
        raise ValueError("Validación temporal exige fecha_corte o fecha_ingreso.")

    work = work.sort_values("_sort_dt").reset_index(drop=True)

    # Descarta explícitamente cualquier columna sensible o identificadora.
    excluded = sorted(c for c in work.columns if c.lower() in FORBIDDEN_SENSITIVE_COLUMNS)
    estados = work["estado_empleado"].astype(str).str.strip().str.lower()
    y = estados.str.startswith(("retir", "inactiv", "desvinc")).astype(int).to_numpy()
    if len(np.unique(y)) < 2:
        raise ValueError("Se necesitan casos positivos y negativos para entrenar el modelo.")

    work["area"] = (
        work.get("area", pd.Series(["General"] * len(work))).fillna("General").astype(str)
    )
    work["cargo"] = (
        work.get("cargo", pd.Series(["No especificado"] * len(work)))
        .fillna("No especificado")
        .astype(str)
    )
    if "dias_ausencia" in work.columns:
        work["dias_ausencia"] = (
            work["dias_ausencia"]
            .map(lambda v: float(d) if (d := parse_decimal_safe(v)) is not None else 0.0)
            .clip(lower=0.0)
        )
    else:
        work["dias_ausencia"] = 0.0

    antig_list: list[float] = []
    for _, row in work.iterrows():
        d_in = parse_date_safe(row.get("fecha_ingreso"))
        d_cut = parse_date_safe(row.get("fecha_corte"))
        if d_in is not None and d_cut is not None and d_cut >= d_in:
            antig_list.append((d_cut - d_in).days / 30.4375)
        else:
            antig_list.append(12.0)
    work["antiguedad_meses"] = antig_list

    features_used = [*_ALLOWED_CATEGORICAL_FEATURES, *_ALLOWED_NUMERIC_FEATURES]
    x_all = work[features_used]

    split_idx = max(int(len(work) * 0.7), 10)
    if split_idx >= len(work) - 3:
        split_idx = len(work) - max(4, len(work) // 4)
    x_train, x_test = x_all.iloc[:split_idx], x_all.iloc[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    if len(np.unique(y_train)) < 2:
        raise ValueError("El corte temporal de entrenamiento debe contener ambas clases.")

    preproc = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), list(_ALLOWED_CATEGORICAL_FEATURES)),
            ("num", StandardScaler(), list(_ALLOWED_NUMERIC_FEATURES)),
        ]
    )
    base_pipe = Pipeline(
        steps=[
            ("prep", preproc),
            ("clf", LogisticRegression(max_iter=500, random_state=42)),
        ]
    )

    pos_train = int(np.sum(y_train == 1))
    neg_train = int(np.sum(y_train == 0))
    if min(pos_train, neg_train) >= 3:
        cal_method = "CalibratedClassifierCV(sigmoid, cv=3)"
        model: Any = CalibratedClassifierCV(
            base_pipe, method="sigmoid", cv=min(3, min(pos_train, neg_train))
        )
    else:
        cal_method = "LogisticRegression(sin CV extra por baja prevalencia)"
        model = base_pipe

    model.fit(x_train, y_train)
    probs_test = model.predict_proba(x_test)[:, 1]
    brier = round(float(brier_score_loss(y_test, probs_test)), 4)
    auc: float | None = (
        round(float(roc_auc_score(y_test, probs_test)), 4) if len(np.unique(y_test)) == 2 else None
    )

    test_with_pred = work.iloc[split_idx:].copy()
    test_with_pred["_prob"] = probs_test
    test_with_pred["_y"] = y_test

    group_preds: list[GroupTurnoverRisk] = []
    suppressed = 0
    for grp_name, grp in test_with_pred.groupby("area"):
        if len(grp) < min_n:
            suppressed += 1
            continue
        mean_p = float(grp["_prob"].mean())
        obs_rate = float(grp["_y"].mean()) * 100.0
        group_preds.append(
            GroupTurnoverRisk(
                group=str(grp_name),
                n=len(grp),
                predicted_risk_mean=round(mean_p, 4),
                predicted_risk_pct=round(mean_p * 100.0, 2),
                observed_turnover_rate_pct=round(obs_rate, 2),
            )
        )

    card = TurnoverModelCard(
        enabled_by_spec=True,
        legal_basis=spec.privacidad.base_legal_rrhh or "",
        client_authorized=spec.privacidad.autorizacion_cliente_rrhh,
        temporal_validation_split=(
            f"Cronológico {split_idx}/{len(work)} ({work['_sort_dt'].iloc[0]} .. "
            f"{work['_sort_dt'].iloc[split_idx - 1]} vs test .. {work['_sort_dt'].iloc[-1]})"
        ),
        calibration_method=cal_method,
        brier_score=brier,
        roc_auc=auc,
        train_rows=len(x_train),
        test_rows=len(x_test),
        min_group_n=min_n,
        features_used=features_used,
        excluded_sensitive_columns=excluded,
    )
    return TurnoverModelReport(
        model_card=card,
        group_predictions=group_preds,
        suppressed_groups_count=suppressed,
    )
