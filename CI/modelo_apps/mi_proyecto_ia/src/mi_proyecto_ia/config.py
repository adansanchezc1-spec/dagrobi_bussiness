"""Configuración tipada Pydantic v2 de modelos, prompts, Vector Search y MLflow."""

from __future__ import annotations

import os
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any, TypeVar

import yaml
from pydantic import BaseModel, ConfigDict, Field

F = TypeVar("F", bound=Callable[..., Any])


def find_project_root(start: Path | None = None) -> Path:
    """Encuentra la raíz buscando configs/models.yaml o pyproject.toml."""
    cur = (start or Path(__file__).resolve()).resolve()
    for parent in (cur, *cur.parents):
        if (parent / "configs" / "models.yaml").exists() or (
            parent / "pyproject.toml"
        ).exists():
            return parent
    return Path.cwd().resolve()


class LlmSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: str = "databricks_model_serving"
    serving_endpoint: str = "databricks-meta-llama-3-3-70b-instruct"
    judge_model: str = "databricks:/system.ai.meta_llama_v3_3_70b_instruct"
    temperature: float = Field(default=0.1, ge=0.0, le=2.0)
    max_tokens: int = Field(default=700, ge=64, le=8192)
    timeout_seconds: float = Field(default=30.0, ge=1.0, le=120.0)


class EmbeddingSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    serving_endpoint: str = "databricks-gte-large-en"
    chunk_size: int = Field(default=800, ge=100, le=4000)
    chunk_overlap: int = Field(default=120, ge=0, le=1000)


class UnityCatalogSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    catalog: str = "dev_ai"
    schema_name: str = Field(default="rag_assistant", alias="schema")
    source_table: str = "knowledge_chunks"
    vector_search_endpoint: str = "rag_vector_endpoint"
    vector_search_index: str = "knowledge_chunks_index"
    top_k: int = Field(default=5, ge=1, le=25)

    @property
    def full_index_name(self) -> str:
        return f"{self.catalog}.{self.schema_name}.{self.vector_search_index}"

    @property
    def full_source_table(self) -> str:
        return f"{self.catalog}.{self.schema_name}.{self.source_table}"


class PromptPaths(BaseModel):
    model_config = ConfigDict(extra="forbid")

    system_file: str = "prompts/system_assistant_v1.md"
    rag_file: str = "prompts/rag_answer_v1.md"


class GuardrailSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_input_chars: int = Field(default=2000, ge=50, le=16000)
    require_citations: bool = True


class MlflowSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tracking_uri: str = "sqlite:///mlflow.db"
    experiment_name: str = "/Shared/mi_proyecto_ia_experimentos"


class ModelsConfig(BaseModel):
    """Configuración unificada del agente RAG sobre Databricks y MLflow."""

    model_config = ConfigDict(extra="forbid")

    root_dir: Path
    llm: LlmSettings = Field(default_factory=LlmSettings)
    embeddings: EmbeddingSettings = Field(default_factory=EmbeddingSettings)
    unity_catalog: UnityCatalogSettings = Field(default_factory=UnityCatalogSettings)
    prompts: PromptPaths = Field(default_factory=PromptPaths)
    guardrails: GuardrailSettings = Field(default_factory=GuardrailSettings)
    mlflow: MlflowSettings = Field(default_factory=MlflowSettings)


def load_models_config(config_path: str | Path | None = None) -> ModelsConfig:
    """Carga configs/models.yaml aplicando sobreescrituras de entorno."""
    root = find_project_root()
    raw_override = config_path or os.getenv("IA_CONFIG_PATH")
    cfg_file = Path(raw_override) if raw_override else root / "configs" / "models.yaml"
    if not cfg_file.is_absolute():
        cfg_file = (root / cfg_file).resolve()

    data = yaml.safe_load(cfg_file.read_text(encoding="utf-8")) or {}
    cfg = ModelsConfig(root_dir=root, **data)

    if env_uri := os.getenv("MLFLOW_TRACKING_URI", "").strip():
        cfg.mlflow.tracking_uri = env_uri
    if env_exp := os.getenv("MLFLOW_EXPERIMENT_NAME", "").strip():
        cfg.mlflow.experiment_name = env_exp
    if env_cat := os.getenv("DATABRICKS_CATALOG", "").strip():
        cfg.unity_catalog.catalog = env_cat
    if env_sch := os.getenv("DATABRICKS_SCHEMA", "").strip():
        cfg.unity_catalog.schema_name = env_sch
    return cfg


def load_prompt_text(cfg: ModelsConfig, relative_path: str) -> str:
    """Lee un prompt versionado desde prompts/ eliminando encabezado markdown opcional."""
    target = (cfg.root_dir / relative_path).resolve()
    lines = target.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return "\n".join(lines).strip()


def traced_span(name: str, *, span_type: str = "CHAIN") -> Callable[[F], F]:
    """Decorador compatible con @mlflow.trace cuando MLflow está instalado."""

    def _decorator(func: F) -> F:
        try:
            import mlflow  # type: ignore[import-not-found]

            return mlflow.trace(name=name, span_type=span_type)(func)
        except Exception:

            @wraps(func)
            def _passthrough(*args: Any, **kwargs: Any) -> Any:
                return func(*args, **kwargs)

            return _passthrough  # type: ignore[return-value]

    return _decorator
