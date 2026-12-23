"""API FastAPI sobre el agente LangGraph con soporte de trazas MLflow."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, FastAPI

from mi_proyecto_ia.agents.graph import run_rag_agent
from mi_proyecto_ia.config import ModelsConfig, load_models_config
from mi_proyecto_ia.llm.client import DatabricksModelServingClient, LLMClientProtocol
from mi_proyecto_ia.retrieval.vector_search import RetrieverProtocol, UnityCatalogVectorRetriever
from mi_proyecto_ia.serving.schemas import AskRequest, AskResponse


def get_models_config() -> ModelsConfig:
    """Provee ModelsConfig para inyección de dependencias."""
    return load_models_config()


def get_retriever(
    cfg: Annotated[ModelsConfig, Depends(get_models_config)],
) -> RetrieverProtocol:
    """Provee retriever Unity Catalog (sobreescribible en tests)."""
    return UnityCatalogVectorRetriever(cfg)


def get_llm_client(
    cfg: Annotated[ModelsConfig, Depends(get_models_config)],
) -> LLMClientProtocol:
    """Provee cliente Databricks Model Serving (sobreescribible en tests)."""
    return DatabricksModelServingClient(cfg)


def create_app() -> FastAPI:
    """Construye la app FastAPI con rutas /health y /ask."""
    application = FastAPI(
        title="mi_proyecto_ia · Agente RAG Databricks",
        version="0.1.0",
        description="Servicio FastAPI sobre LangGraph, Vector Search, Model Serving y MLflow.",
    )

    @application.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.post("/ask", response_model=AskResponse, tags=["agent"])
    def ask(
        body: AskRequest,
        cfg: Annotated[ModelsConfig, Depends(get_models_config)],
        retriever: Annotated[RetrieverProtocol, Depends(get_retriever)],
        llm_client: Annotated[LLMClientProtocol, Depends(get_llm_client)],
    ) -> AskResponse:
        state = run_rag_agent(
            body.question, cfg=cfg, retriever=retriever, llm_client=llm_client
        )
        return AskResponse(
            answer=str(state.get("answer", "")),
            citations=list(state.get("citations") or []),
            model=str(state.get("model", cfg.llm.serving_endpoint)),
            blocked=bool(state.get("blocked", False)),
            guardrail_passed=bool(state.get("guardrail_passed", True)),
            retrieved_count=len(state.get("retrieved_chunks") or []),
        )

    return application


app = create_app()
