# mi_proyecto_ia

Plantilla modular de **Ingeniería de IA** sobre **Databricks** (**Model Serving**, **Vector Search** y **Unity Catalog**) con **LangGraph**, **MLflow (trazas + GenAI evaluate)**, **Pydantic v2**, **FastAPI** y **pytest**.

## Principios de trabajo

1. **`tests/` valida que el código funciona** (guardrails, chunking, retrieval, grafo LangGraph y FastAPI).
2. **`evals/` mide la calidad de las respuestas** (citas, relevancia, groundedness y cumplimiento de seguridad) sobre datasets versionados (`evals/datasets/`).
3. **Ejecuta las evaluaciones cada vez que cambies un prompt (`prompts/`), un modelo (`configs/models.yaml`) o la recuperación (`src/mi_proyecto_ia/retrieval/`)**:

```bash
pip install -e ".[dev]"
pytest
python -m evals.run_evals --min-score 0.80
```

## Despliegue en Databricks

```bash
databricks bundle validate --strict --target dev
databricks bundle deploy --target dev
```
