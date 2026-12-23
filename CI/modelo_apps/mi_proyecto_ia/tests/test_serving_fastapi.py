"""Pruebas del endpoint FastAPI de serving RAG y cliente Databricks Model Serving."""

from __future__ import annotations

import httpx
from fastapi.testclient import TestClient

from mi_proyecto_ia.config import load_models_config
from mi_proyecto_ia.llm.client import DatabricksModelServingClient, LLMCompletion
from mi_proyecto_ia.retrieval.vector_search import InMemoryVectorRetriever, RetrievedChunk
from mi_proyecto_ia.serving.api import create_app, get_llm_client, get_retriever


def test_fastapi_serving_endpoint_and_httpx_mock_client() -> None:
    cfg = load_models_config()

    def _mock_transport(request: httpx.Request) -> httpx.Response:
        assert "/serving-endpoints/" in str(request.url)
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "Respuesta desde endpoint [doc_api]."}}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 8},
            },
        )

    serving_client = DatabricksModelServingClient(
        cfg,
        host="https://demo.cloud.databricks.com",
        token="tok-demo",
        transport=httpx.MockTransport(_mock_transport),
    )
    comp = serving_client.complete(system_prompt="sys", user_prompt="usr")
    assert isinstance(comp, LLMCompletion)
    assert "[doc_api]" in comp.content

    app = create_app()
    retriever = InMemoryVectorRetriever(
        [
            RetrievedChunk(
                doc_id="doc_api",
                chunk_id="c1",
                content="El endpoint FastAPI expone /ask validado con Pydantic v2.",
                score=0.95,
            )
        ]
    )
    app.dependency_overrides[get_retriever] = lambda: retriever
    app.dependency_overrides[get_llm_client] = lambda: serving_client
    client = TestClient(app)

    assert client.get("/health").status_code == 200
    r_ask = client.post("/ask", json={"question": "¿Cómo expone preguntas FastAPI?"})
    assert r_ask.status_code == 200
    body = r_ask.json()
    assert body["blocked"] is False
    assert body["citations"] == ["doc_api"]
    assert body["retrieved_count"] == 1
