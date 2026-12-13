"""Endpoints protegidos de Talento Humano: privacidad n >= 5, RBAC y auditoría obligatoria."""

from __future__ import annotations

import hashlib
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field

from src.api.routers.bi_analytics_router import (
    _load_datasets_and_periods,
    _primary_role,
    _resolve_effective_spec,
    get_bi_analytics_repo,
)
from src.api.routers.bi_ingestion_router import get_bi_principal
from src.api.security.rbac import Principal
from src.bi_empresarial.adapters.bi_repository import BiRepositoryProtocol
from src.bi_empresarial.insights.turnover_model import (
    TurnoverModelBlockedError,
    train_and_predict_group_turnover,
)
from src.bi_empresarial.kpi_engine.engine import KPIEngine

router = APIRouter(prefix="/bi/hr", tags=["bi-talento-humano"])

_READER_DEP = Depends(get_bi_principal)
_REPO_DEP = Depends(get_bi_analytics_repo)
_HR_RECORD_ROLES = frozenset({"rrhh", "owner", "platform_admin"})


class TurnoverModelRequest(BaseModel):
    """Petición declarativa para ejecutar predicción agregada por grupo."""

    model_config = ConfigDict(extra="forbid")

    requested_features: list[str] | None = Field(default=None, max_length=15)


def _pseudonymize_id(raw: Any) -> str:
    val = str(raw or "").strip()
    if not val:
        return "emp_anon"
    return "emp_" + hashlib.sha256(val.encode("utf-8")).hexdigest()[:10]


@router.get("/kpis", summary="KPIs de Talento Humano agregados con enmascaramiento por rol")
def get_hr_kpis(
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
    period: Annotated[str, Query()] = "acumulado",
) -> dict[str, Any]:
    """Calcula KPIs de RRHH respetando n >= 5, enmascaramiento y registrando acceso en auditoría."""
    spec = _resolve_effective_spec(repo, principal)
    role = _primary_role(principal)
    datasets, periods, src_names = _load_datasets_and_periods(repo, principal.tenant_id)
    hr_only = spec.model_copy(update={"areas": ["talento_humano"]})
    results = KPIEngine().compute_for_spec(
        spec=hr_only,
        datasets_by_domain=datasets,
        period=period,
        source_names=src_names,
        viewer_role=role,
    )
    repo.add_audit_log(
        tenant_id=principal.tenant_id,
        user_id=principal.user_id,
        action="hr_kpis_read",
        resource_type="talento_humano",
        resource_id=period,
        details={"role": role, "kpi_count": len(results), "min_n": spec.min_aggregation_n},
    )
    return {
        "tenant_id": principal.tenant_id,
        "period": period,
        "available_periods": periods,
        "viewer_role": role,
        "min_aggregation_n": max(5, spec.min_aggregation_n, spec.privacidad.rrhh_agregado_minimo_n),
        "kpis": [r.model_dump(mode="json") for r in results],
    }


@router.get("/records", summary="Consulta restringida de registros de RRHH (solo rol rrhh/owner)")
def get_hr_records(
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> dict[str, Any]:
    """Bloquea con 403 a roles no autorizados; seudonimiza IDs y registra auditoría."""
    role = _primary_role(principal)
    has_access = bool(_HR_RECORD_ROLES.intersection(principal.roles))
    repo.add_audit_log(
        tenant_id=principal.tenant_id,
        user_id=principal.user_id,
        action="hr_records_access_granted" if has_access else "hr_records_access_denied",
        resource_type="talento_humano",
        resource_id=None,
        details={"roles": sorted(principal.roles), "resolved_role": role},
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado: registros individuales requieren rol rrhh u owner.",
        )

    rows = repo.list_canonical_records(principal.tenant_id, domain="talento_humano")[:limit]
    sanitized: list[dict[str, Any]] = []
    for _dom, per, payload in rows:
        item = {k: v for k, v in payload.items() if k != "empleado_id"}
        item["empleado_token"] = _pseudonymize_id(payload.get("empleado_id"))
        item["period"] = per
        sanitized.append(item)
    return {"tenant_id": principal.tenant_id, "count": len(sanitized), "records": sanitized}


@router.post(
    "/turnover-model",
    summary="Ejecuta modelo OPCIONAL de riesgo de rotación agregado por grupo (n >= 5)",
)
def run_turnover_model(
    body: TurnoverModelRequest,
    principal: Annotated[Principal, _READER_DEP],
    repo: Annotated[BiRepositoryProtocol, _REPO_DEP],
) -> dict[str, Any]:
    """Requiere autorización explícita y base legal en ClientSpec; apagado por defecto."""
    spec = _resolve_effective_spec(repo, principal)
    role = _primary_role(principal)
    if not _HR_RECORD_ROLES.intersection(principal.roles):
        repo.add_audit_log(
            tenant_id=principal.tenant_id,
            user_id=principal.user_id,
            action="hr_turnover_model_denied_role",
            resource_type="talento_humano_model",
            resource_id=None,
            details={"roles": sorted(principal.roles), "role": role},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado: el modelo de rotación requiere rol rrhh u owner.",
        )

    datasets, _periods, _src = _load_datasets_and_periods(repo, principal.tenant_id)
    hr_rows = datasets.get("talento_humano", [])
    try:
        report = train_and_predict_group_turnover(
            spec, hr_rows, requested_features=body.requested_features
        )
    except TurnoverModelBlockedError as err:
        repo.add_audit_log(
            tenant_id=principal.tenant_id,
            user_id=principal.user_id,
            action="hr_turnover_model_blocked_policy",
            resource_type="talento_humano_model",
            resource_id=None,
            details={"reason": str(err)},
        )
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(err)) from err
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)) from err

    repo.add_audit_log(
        tenant_id=principal.tenant_id,
        user_id=principal.user_id,
        action="hr_turnover_model_executed",
        resource_type="talento_humano_model",
        resource_id=report.model_card.model_name,
        details={
            "groups_predicted": len(report.group_predictions),
            "suppressed_groups": report.suppressed_groups_count,
            "brier_score": report.model_card.brier_score,
        },
    )
    return report.model_dump(mode="json")
