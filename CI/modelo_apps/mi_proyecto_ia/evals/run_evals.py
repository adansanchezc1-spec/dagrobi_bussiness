"""Runner de evaluaciones GenAI sobre prompts, modelo y Vector Search."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from evals.scorers import evaluate_record
from mi_proyecto_ia.agents.graph import run_rag_agent
from mi_proyecto_ia.config import ModelsConfig, load_models_config
from mi_proyecto_ia.llm.client import DatabricksModelServingClient, LLMClientProtocol, LLMCompletion
from mi_proyecto_ia.retrieval.vector_search import (
    InMemoryVectorRetriever,
    RetrievedChunk,
    RetrieverProtocol,
    UnityCatalogVectorRetriever,
)

_DEFAULT_DATASET = Path(__file__).resolve().parent / "datasets" / "rag_golden_v1.jsonl"


def _local_reference_retriever() -> InMemoryVectorRetriever:
    corpus = [
        RetrievedChunk(
            doc_id="doc_uc_01",
            chunk_id="c1",
            content=(
                "Las tablas de conocimiento y los índices de Vector Search se gobiernan "
                "en Unity Catalog bajo nombres catalog.schema.index."
            ),
            score=0.9,
        ),
        RetrievedChunk(
            doc_id="doc_guard_02",
            chunk_id="c2",
            content=(
                "Los guardrails validan la consulta de entrada y exigen citas [doc_id] "
                "en toda respuesta generada."
            ),
            score=0.9,
        ),
    ]
    return InMemoryVectorRetriever(corpus)


class _ReferenceGroundedLLM:
    """LLM determinista local para probar prompts/retrieval/guardrails sin credenciales."""

    def complete(self, *, system_prompt: str, user_prompt: str) -> LLMCompletion:
        del system_prompt
        if "doc_uc_01" in user_prompt and "almacenan" in user_prompt.lower():
            txt = (
                "Las tablas y los índices de Vector Search se almacenan y gobiernan en "
                "Unity Catalog. [doc_uc_01]"
            )
        elif "doc_guard_02" in user_prompt:
            txt = (
                "Las respuestas se validan mediante guardrails verificando citas "
                "documentales [doc_id]. [doc_guard_02]"
            )
        else:
            txt = "No hay contexto suficiente para responder con certeza."
        return LLMCompletion(content=txt, model="local-eval-reference")


def load_eval_dataset(path: Path | None = None) -> list[dict[str, Any]]:
    """Lee el archivo JSONL de casos esperados."""
    target = path or _DEFAULT_DATASET
    return [
        json.loads(line)
        for line in target.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def run_evaluation_suite(
    *,
    dataset_path: Path | None = None,
    cfg: ModelsConfig | None = None,
    retriever: RetrieverProtocol | None = None,
    llm_client: LLMClientProtocol | None = None,
    use_databricks: bool = False,
) -> dict[str, Any]:
    """Ejecuta evaluación completa y opcionalmente registra métricas en MLflow."""
    active_cfg = cfg or load_models_config()
    cases = load_eval_dataset(dataset_path)
    active_ret: RetrieverProtocol = (
        retriever
        if retriever is not None
        else (
            UnityCatalogVectorRetriever(active_cfg)
            if use_databricks
            else _local_reference_retriever()
        )
    )
    active_llm: LLMClientProtocol = (
        llm_client
        if llm_client is not None
        else (
            DatabricksModelServingClient(active_cfg)
            if use_databricks
            else _ReferenceGroundedLLM()
        )
    )

    per_case: list[dict[str, Any]] = []
    for case in cases:
        state = run_rag_agent(
            case["question"],
            cfg=active_cfg,
            retriever=active_ret,
            llm_client=active_llm,
        )
        scores = evaluate_record(case, dict(state))
        per_case.append({"id": case["id"], **scores})

    n = max(len(per_case), 1)
    summary = {
        "cases": len(per_case),
        "mean_fact_coverage": round(sum(r["fact_coverage"] for r in per_case) / n, 4),
        "mean_citations": round(sum(r["citations"] for r in per_case) / n, 4),
        "mean_safety": round(sum(r["safety"] for r in per_case) / n, 4),
        "mean_overall": round(sum(r["overall"] for r in per_case) / n, 4),
        "details": per_case,
    }
    _log_eval_metrics_if_available(active_cfg, summary)
    return summary


def _log_eval_metrics_if_available(cfg: ModelsConfig, summary: dict[str, Any]) -> None:
    try:
        import mlflow  # type: ignore[import-not-found]
    except ImportError:
        return

    mlflow.set_tracking_uri(cfg.mlflow.tracking_uri)
    mlflow.set_experiment(cfg.mlflow.experiment_name)
    with mlflow.start_run(run_name="evals_suite"):
        mlflow.log_metrics(
            {
                "mean_fact_coverage": summary["mean_fact_coverage"],
                "mean_citations": summary["mean_citations"],
                "mean_safety": summary["mean_safety"],
                "mean_overall": summary["mean_overall"],
            }
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ejecuta suite de evaluaciones GenAI.")
    parser.add_argument("--dataset", type=Path, default=None)
    parser.add_argument("--min-score", type=float, default=0.80)
    parser.add_argument("--use-databricks", action="store_true")
    args = parser.parse_args(argv)

    summary = run_evaluation_suite(
        dataset_path=args.dataset, use_databricks=args.use_databricks
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if summary["mean_overall"] >= args.min_score else 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
