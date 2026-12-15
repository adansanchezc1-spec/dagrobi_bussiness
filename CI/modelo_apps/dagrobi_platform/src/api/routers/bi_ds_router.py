"""Endpoints REST del Laboratorio Abstracto de Ciencia de Datos (EDA y ML declarativo)."""

from __future__ import annotations

import base64
import binascii
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from src.api.routers.bi_ingestion_router import get_bi_principal, require_bi_writer
from src.api.security.rbac import Principal
from src.bi_empresarial.ingestion.connectors import CsvXlsxConnector
from src.bi_empresarial.ingestion.security import IngestionSecurityError, max_upload_bytes
from src.bi_empresarial.insights.data_science_lab import (
    DataScienceExperimentRequest,
    DataScienceLabService,
    DsTaskKind,
)

router = APIRouter(prefix="/bi/ds", tags=["bi-data-science"])

# Almacén en memoria estrictamente particionado por tenant_id para experimentos promovidos.
_PROMOTED_EXPERIMENTS_BY_TENANT: dict[int, list[dict[str, Any]]] = {}
_MAX_PROMOTED_PER_TENANT = 12


def list_promoted_ds_experiments(tenant_id: int) -> list[dict[str, Any]]:
    """Retorna copia de los experimentos DS promovidos al tablero del tenant."""
    return list(_PROMOTED_EXPERIMENTS_BY_TENANT.get(tenant_id, ()))


def save_promoted_ds_experiment(tenant_id: int, experiment: dict[str, Any]) -> None:
    """Registra o actualiza un experimento DS promovido para el tenant (aislado por tenant_id)."""
    bucket = list(_PROMOTED_EXPERIMENTS_BY_TENANT.get(tenant_id, ()))
    exp_id = str(experiment.get("experiment_id", ""))
    bucket = [item for item in bucket if str(item.get("experiment_id", "")) != exp_id]
    bucket.insert(0, experiment)
    _PROMOTED_EXPERIMENTS_BY_TENANT[tenant_id] = bucket[:_MAX_PROMOTED_PER_TENANT]


def clear_promoted_ds_experiments(tenant_id: int | None = None) -> None:
    """Limpia experimentos promovidos (útil en pruebas o reinicio de workspace)."""
    if tenant_id is None:
        _PROMOTED_EXPERIMENTS_BY_TENANT.clear()
    else:
        _PROMOTED_EXPERIMENTS_BY_TENANT.pop(tenant_id, None)


class DsEdaUploadDTO(BaseModel):
    """Carga de cualquier archivo CSV/XLSX para análisis exploratorio automático."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    filename: str = Field(min_length=3, max_length=180)
    content_base64: str = Field(min_length=4)


class DsExperimentRunDTO(BaseModel):
    """Solicitud de experimento ML declarativo sobre cualquier archivo CSV/XLSX."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    filename: str = Field(min_length=3, max_length=180)
    content_base64: str = Field(min_length=4)
    task: DsTaskKind
    target_column: str | None = Field(default=None, max_length=120)
    feature_columns: list[str] = Field(default_factory=list, max_length=40)
    time_column: str | None = Field(default=None, max_length=120)
    n_clusters: int = Field(default=3, ge=2, le=10)
    forecast_horizon: int = Field(default=3, ge=1, le=24)
    promote_to_dashboard: bool = True


_READER_DEP = Depends(get_bi_principal)
_WRITER_DEP = Depends(require_bi_writer)


def _decode_safe_bytes(content_base64: str) -> bytes:
    try:
        raw = base64.b64decode(content_base64, validate=True)
    except (binascii.Error, ValueError) as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="content_base64 inválido.",
        ) from err
    if len(raw) > max_upload_bytes():
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="El archivo excede el tamaño máximo permitido.",
        )
    return raw


@router.post("/eda", summary="Ejecutar análisis exploratorio automático sobre cualquier CSV/XLSX")
def run_ds_eda(
    payload: DsEdaUploadDTO,
    _principal: Principal = _WRITER_DEP,
) -> dict[str, Any]:
    raw = _decode_safe_bytes(payload.content_base64)
    try:
        dataset = CsvXlsxConnector().read_tabular(filename=payload.filename, payload=raw)
    except IngestionSecurityError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)) from err
    report = DataScienceLabService().analyze_dataset(dataset)
    return report.model_dump(mode="json")


@router.post(
    "/experiment",
    summary="Ejecutar experimento de Ciencia de Datos y opcionalmente promoverlo a Streamlit",
)
def run_ds_experiment(
    payload: DsExperimentRunDTO,
    principal: Principal = _WRITER_DEP,
) -> dict[str, Any]:
    raw = _decode_safe_bytes(payload.content_base64)
    try:
        dataset = CsvXlsxConnector().read_tabular(filename=payload.filename, payload=raw)
    except IngestionSecurityError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)) from err

    req = DataScienceExperimentRequest(
        dataset_name=payload.filename,
        task=payload.task,
        target_column=payload.target_column,
        feature_columns=payload.feature_columns,
        time_column=payload.time_column,
        n_clusters=payload.n_clusters,
        forecast_horizon=payload.forecast_horizon,
    )
    result = DataScienceLabService().run_experiment(dataset, req)
    result_dict = result.model_dump(mode="json")

    promoted = False
    if payload.promote_to_dashboard and result.status == "completed":
        save_promoted_ds_experiment(principal.tenant_id, result_dict)
        promoted = True
        from src.api.routers.bi_analytics_router import invalidate_tenant_analytics_cache

        invalidate_tenant_analytics_cache(principal.tenant_id)

    return {"experiment": result_dict, "promoted": promoted}


@router.get("/experiments", summary="Listar experimentos DS promovidos al tablero del tenant")
def get_ds_experiments(
    principal: Principal = _READER_DEP,
) -> dict[str, Any]:
    return {
        "tenant_id": principal.tenant_id,
        "experiments": list_promoted_ds_experiments(principal.tenant_id),
    }
