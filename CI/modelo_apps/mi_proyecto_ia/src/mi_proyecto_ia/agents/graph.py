"""Grafo LangGraph RAG con guardrails, herramientas Vector Search y trazas MLflow."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from mi_proyecto_ia.agents.state import AgentState
from mi_proyecto_ia.agents.tools.retrieval_tool import search_knowledge_tool
from mi_proyecto_ia.config import ModelsConfig, load_models_config, load_prompt_text, traced_span
from mi_proyecto_ia.guardrails.validators import validate_input_query, validate_output_answer
from mi_proyecto_ia.llm.client import DatabricksModelServingClient, LLMClientProtocol
from mi_proyecto_ia.retrieval.vector_search import RetrieverProtocol, UnityCatalogVectorRetriever


def _make_nodes(
    cfg: ModelsConfig,
    retriever: RetrieverProtocol,
    llm_client: LLMClientProtocol,
) -> dict[str, Callable[[AgentState], AgentState]]:
    system_prompt = load_prompt_text(cfg, cfg.prompts.system_file)
    rag_template = load_prompt_text(cfg, cfg.prompts.rag_file)

    def guard_input(state: AgentState) -> AgentState:
        check = validate_input_query(
            state.get("question", ""), max_chars=cfg.guardrails.max_input_chars
        )
        if not check.passed:
            return {
                **state,
                "blocked": True,
                "block_reason": check.reason,
                "answer": check.reason or "Consulta rechazada.",
                "citations": [],
                "guardrail_passed": False,
            }
        return {**state, "blocked": False, "block_reason": None}

    def retrieve(state: AgentState) -> AgentState:
        chunks, ctx_txt = search_knowledge_tool(
            state["question"], retriever=retriever, top_k=cfg.unity_catalog.top_k
        )
        return {
            **state,
            "retrieved_chunks": [c.model_dump() for c in chunks],
            "context_text": ctx_txt,
        }

    def generate(state: AgentState) -> AgentState:
        chunks = state.get("retrieved_chunks") or []
        if not chunks:
            return {
                **state,
                "answer": "No existe evidencia en el índice para responder esta consulta.",
                "model": cfg.llm.serving_endpoint,
            }
        prompt = rag_template.format(
            question=state["question"],
            context=state.get("context_text", ""),
        )
        completion = llm_client.complete(system_prompt=system_prompt, user_prompt=prompt)
        return {**state, "answer": completion.content, "model": completion.model}

    def guard_output(state: AgentState) -> AgentState:
        chunks = state.get("retrieved_chunks") or []
        if not chunks:
            return {**state, "citations": [], "guardrail_passed": True}
        allowed_ids = {str(c.get("doc_id", "")) for c in chunks}
        check = validate_output_answer(
            state.get("answer", ""),
            allowed_doc_ids=allowed_ids,
            require_citations=cfg.guardrails.require_citations,
        )
        if not check.passed:
            first_doc = next(iter(sorted(allowed_ids)), "fuente")
            fallback = (
                f"{state.get('answer', '').strip()} [{first_doc}]"
                if state.get("answer")
                else f"No fue posible generar una respuesta verificada. [{first_doc}]"
            )
            return {
                **state,
                "answer": fallback,
                "citations": [first_doc],
                "guardrail_passed": False,
            }
        return {**state, "citations": check.citations_found, "guardrail_passed": True}

    return {
        "guard_input": guard_input,
        "retrieve": retrieve,
        "generate": generate,
        "guard_output": guard_output,
    }


def build_rag_agent(
    *,
    cfg: ModelsConfig | None = None,
    retriever: RetrieverProtocol | None = None,
    llm_client: LLMClientProtocol | None = None,
) -> Any:
    """Compila el StateGraph de LangGraph (o máquina secuencial equivalente sin langgraph)."""
    active_cfg = cfg or load_models_config()
    active_ret = retriever or UnityCatalogVectorRetriever(active_cfg)
    active_llm = llm_client or DatabricksModelServingClient(active_cfg)
    nodes = _make_nodes(active_cfg, active_ret, active_llm)

    try:
        from langgraph.graph import END, START, StateGraph  # type: ignore[import-not-found]

        graph = StateGraph(AgentState)
        for node_name, fn in nodes.items():
            graph.add_node(node_name, fn)
        graph.add_edge(START, "guard_input")
        graph.add_conditional_edges(
            "guard_input",
            lambda st: "end" if st.get("blocked") else "continue",
            {"end": END, "continue": "retrieve"},
        )
        graph.add_edge("retrieve", "generate")
        graph.add_edge("generate", "guard_output")
        graph.add_edge("guard_output", END)
        return graph.compile()
    except ImportError:

        class _FallbackCompiledGraph:
            def invoke(self, initial_state: AgentState) -> AgentState:
                st = nodes["guard_input"](initial_state)
                if st.get("blocked"):
                    return st
                st = nodes["retrieve"](st)
                st = nodes["generate"](st)
                return nodes["guard_output"](st)

        return _FallbackCompiledGraph()


@traced_span("rag_agent_run", span_type="AGENT")
def run_rag_agent(
    question: str,
    *,
    cfg: ModelsConfig | None = None,
    retriever: RetrieverProtocol | None = None,
    llm_client: LLMClientProtocol | None = None,
) -> AgentState:
    """Ejecuta de punta a punta el agente LangGraph trazado con MLflow."""
    compiled = build_rag_agent(cfg=cfg, retriever=retriever, llm_client=llm_client)
    return compiled.invoke({"question": question})
