# AGENTS.md — Reglas de Ingeniería para DagroBI (`AgroStatsApp`)

Este repositorio alberga la plataforma **DagroBI** (`AgroStatsApp`), incluyendo el módulo de Inteligencia de Mercados Agro y el módulo **BI Empresarial** (`src/bi_empresarial/`). Todo agente o desarrollador que trabaje en este repositorio debe cumplir estas normas:

## 1. Proceso y Flujo de Trabajo (PDCO)
- Trabajar bajo el ciclo **PDCO** (`PLAN → DEVELOPMENT → CONTROL → OPERATIONS`) y los estándares **SWEBOK**, **DAMA-DMBOK 2**, **ISO/IEC 25010** y **SOLID**.
- Cada fase de desarrollo se ejecuta en una rama dedicada (`feat/bi-empresarial-faseN`) con commits pequeños siguiendo **Conventional Commits** (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`, `ci:`).
- Toda librería adicional fuera del stack base requiere un **ADR** en `docs/02-architecture/adr/` antes de incorporarse a `pyproject.toml`.
- Al cerrar cada fase: todas las pruebas existentes y nuevas deben pasar, `metadata.json` debe actualizarse y debe entregarse `walkthrough.md` con evidencia real de ejecución, riesgos y decisiones pendientes.

## 2. Arquitectura y Fronteras de Módulos
- **No reescribir ni acoplar el módulo de mercados**: `app/dash`, `app/landing`, `src/dataops` y `src/chatbot_agent` se integran únicamente mediante interfaces explícitas.
- **No extender `src/finance`**: representa el back-office contable interno de DagroBI (`finance.*`, single-tenant). Para BI Empresarial solo se reutilizan sus reglas puras (`ledger_rules`, `tax_engine`, `seed_puc` de referencia) — ver `ADR-008`.
- **Arquitectura hexagonal en `src/bi_empresarial/`**: `domain` y `catalog` son puros (cero ORM, cero IO, cero framework web); los efectos secundarios viven en `adapters/`.
- **Servicios `bi-studio` (Gradio) y `bi-dash` (Streamlit)**: son capas de presentación delgadas detrás de Nginx; validan sesión mediante la API FastAPI (`ADR-009`), nunca acceden directamente a PostgreSQL ni reciben `JWT_SECRET_KEY`.

## 3. Seguridad, Multi-Tenancy y Privacidad (Cero Compromisos)
- **Aislamiento por defecto**: toda tabla de datos de clientes en `bi.*` debe incluir `tenant_id` y tener **Row-Level Security (`ENABLE` + `FORCE`)** validada bajo el rol sin privilegios `bi_app`.
- **Caché aislado**: en `bi_empresarial`, todo uso de caché debe pasar por `TenantScopedCache`.
- **Cero secretos o credenciales en código**: nunca hardcodear contraseñas, tokens, NITs o correos administrativos en `src/`; usar variables de entorno o Secret Manager.
- **Privacidad (Ley 1581/2012)**: nunca enviar filas individuales de datos contables, nómina o PII a proveedores LLM; únicamente esquemas, metadatos y estadísticas agregadas.
- **Cero código ejecutable generado por IA**: los agentes de BI proponen `ClientSpec` y parches declarativos (`SpecPatch`) validados contra esquema Pydantic, aprobados explícitamente por la persona usuaria.
- **Cero datos ficticios en producción**: cuando falten datos o cobertura suficiente, mostrar vacío o estado «insuficiente» justificado; nunca rellenar ni simular cifras.

## 4. Calidad de Código, Lint y Pruebas
- Python 3.11+, tipado estricto, Pydantic v2, `Decimal` para magnitudes monetarias (nunca `float`), **PEP 8** obligatorio.
- `ruff check src tests` debe pasar con 0 errores (el código nuevo en `src/bi_empresarial/` y pruebas nuevas no puede usar `per-file-ignores`).
- Cobertura mínima de pruebas para `src/bi_empresarial/`: **≥ 85 %** (`pytest --cov=src/bi_empresarial --cov-fail-under=85`).
- Toda evidencia reportada en walkthroughs o PRs debe provenir de ejecuciones verificadas tras la última edición.
