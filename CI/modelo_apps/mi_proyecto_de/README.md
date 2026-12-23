# mi_proyecto_de

Plantilla modular de **Ingeniería de Datos en Databricks** basada en **Declarative Automation Bundles (DABs)**, **Lakeflow Spark Declarative Pipelines (SDP · Medallion Bronze/Silver/Gold)**, **Lakeflow Jobs Serverless** y **Unity Catalog**.

## Principios de arquitectura

1. **Lógica reutilizable desacoplada (`src/mi_proyecto/`)**: los pipelines SDP, jobs y exploraciones importan esquemas, transformaciones puras, expectativas y clientes HTTP desde el paquete Python instalable (`pip install -e ".[dev]"`).
2. **Medallion declarativo sobre Unity Catalog (`src/pipelines/`)**:
   - **Bronze** (`ventas_raw.py`): ingesta incremental con **Auto Loader** (`cloudFiles`) desde Unity Catalog Volumes (`/Volumes/...`).
   - **Silver** (`ventas.py`): limpieza, enriquecimiento y **Expectations** (`@dp.expect_all_or_drop`) definidas centralmente en `mi_proyecto.quality.expectations`.
   - **Gold** (`ventas_diarias.py`): `@dp.materialized_view()` con agregaciones diarias reutilizables.
3. **Serverless por defecto y `STANDARD`**: tanto el pipeline (`serverless: true`) como el Lakeflow Job (`performance_target: STANDARD`) operan en cómputo serverless gestionado.

## Comandos principales

```bash
# Instalar paquete y herramientas locales
pip install -e ".[dev]"

# Validar lint y pruebas locales
ruff check src tests explorations
pytest

# Validar y desplegar el bundle Databricks (dev / prod)
databricks bundle validate --strict --target dev
databricks bundle deploy --target dev
databricks bundle run etl_orchestrator --target dev
```
