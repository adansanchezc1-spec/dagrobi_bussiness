"""Carga centralizada de config.yaml, rutas del proyecto y URI de MLflow."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


def find_project_root(start: Path | None = None) -> Path:
    """Localiza la raíz del proyecto buscando configs/config.yaml o pyproject.toml."""
    cur = (start or Path(__file__).resolve()).resolve()
    for candidate in (cur, *cur.parents):
        if (candidate / "configs" / "config.yaml").exists() or (
            candidate / "pyproject.toml"
        ).exists():
            return candidate
    return Path.cwd().resolve()


@dataclass(frozen=True)
class PathsConfig:
    """Rutas absolutas derivadas de la configuración del proyecto."""

    root: Path
    raw_dir: Path
    interim_dir: Path
    processed_dir: Path
    external_dir: Path
    models_dir: Path
    figures_dir: Path
    profiling_dir: Path


@dataclass(frozen=True)
class MLflowConfig:
    """Configuración unificada de seguimiento MLflow para entrenamiento, inferencia y app."""

    tracking_uri: str
    experiment_name: str
    registered_model_name: str


@dataclass(frozen=True)
class TrainingConfig:
    """Parámetros reproducibles de entrenamiento del Pipeline."""

    test_size: float
    random_state: int
    model_filename: str
    hyperparameters: dict[str, Any]


@dataclass(frozen=True)
class ProjectConfig:
    """Configuración tipada raíz de mi_proyecto."""

    name: str
    seed: int
    paths: PathsConfig
    data: dict[str, Any]
    training: TrainingConfig
    mlflow: MLflowConfig


def _resolve_path(root: Path, raw_path: str) -> Path:
    path = Path(raw_path)
    return path if path.is_absolute() else (root / path).resolve()


def _resolve_tracking_uri(root: Path, raw_uri: str) -> str:
    env_uri = os.getenv("MLFLOW_TRACKING_URI", "").strip()
    uri = env_uri or raw_uri
    if uri.startswith("sqlite:///") and not uri.startswith("sqlite:////"):
        db_rel = uri.removeprefix("sqlite:///")
        db_abs = _resolve_path(root, db_rel)
        return f"sqlite:///{db_abs.as_posix()}"
    return uri


def load_config(config_path: str | Path | None = None) -> ProjectConfig:
    """Carga variables .env y config.yaml devolviendo rutas y URI consistentes."""
    root = find_project_root()
    load_dotenv(root / ".env", override=False)

    cfg_override = config_path or os.getenv("MI_PROYECTO_CONFIG")
    cfg_file = (
        _resolve_path(root, str(cfg_override))
        if cfg_override
        else root / "configs" / "config.yaml"
    )
    raw: dict[str, Any] = yaml.safe_load(cfg_file.read_text(encoding="utf-8")) or {}

    project_raw = raw.get("project", {})
    paths_raw = raw.get("paths", {})
    training_raw = raw.get("training", {})
    mlflow_raw = raw.get("mlflow", {})

    paths = PathsConfig(
        root=root,
        raw_dir=_resolve_path(root, paths_raw.get("raw_dir", "data/raw")),
        interim_dir=_resolve_path(root, paths_raw.get("interim_dir", "data/interim")),
        processed_dir=_resolve_path(root, paths_raw.get("processed_dir", "data/processed")),
        external_dir=_resolve_path(root, paths_raw.get("external_dir", "data/external")),
        models_dir=_resolve_path(root, paths_raw.get("models_dir", "models")),
        figures_dir=_resolve_path(root, paths_raw.get("figures_dir", "reports/figures")),
        profiling_dir=_resolve_path(root, paths_raw.get("profiling_dir", "reports/profiling")),
    )
    training = TrainingConfig(
        test_size=float(training_raw.get("test_size", 0.2)),
        random_state=int(training_raw.get("random_state", project_raw.get("seed", 42))),
        model_filename=str(training_raw.get("model_filename", "model_pipeline.joblib")),
        hyperparameters=dict(training_raw.get("hyperparameters", {})),
    )
    mlflow_cfg = MLflowConfig(
        tracking_uri=_resolve_tracking_uri(
            root, str(mlflow_raw.get("tracking_uri", "sqlite:///mlflow.db"))
        ),
        experiment_name=os.getenv(
            "MLFLOW_EXPERIMENT_NAME",
            str(mlflow_raw.get("experiment_name", "mi_proyecto_experimentos")),
        ),
        registered_model_name=str(
            mlflow_raw.get("registered_model_name", "mi_proyecto_modelo")
        ),
    )
    return ProjectConfig(
        name=str(project_raw.get("name", "mi_proyecto")),
        seed=int(project_raw.get("seed", 42)),
        paths=paths,
        data=dict(raw.get("data", {})),
        training=training,
        mlflow=mlflow_cfg,
    )
