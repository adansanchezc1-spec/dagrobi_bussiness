# Auditoría técnica para el módulo «BI Empresarial» — FASE 0

**Proyecto**: DagroBI (`AgroStatsApp`) · **Rama auditada**: `main` @ `f08e71b` (árbol limpio)
**Fecha**: 2026-12-11 · **Fase PDCO**: PLAN · **Skill activa**: 01-requirements + 05-maintenance (diagnóstico)
**Alcance**: solo lectura. Este documento es el único archivo creado en la fase; no se modificó código, configuración ni `metadata.json`.

> [!IMPORTANT]
> No hay ningún `AGENTS.md` en el repositorio ni en sus carpetas padre (búsqueda con profundidad 3). Esta auditoría siguió las reglas globales del equipo (SDLC/PDCO, SOLID, PEP 8, ADR por dependencia). Ver la pregunta P1 en §7.

---

## 0. Resumen ejecutivo

| Tema | Hallazgo | Impacto en BI Empresarial |
|---|---|---|
| Multi-tenancy | **No existe.** `identity.companies` es a la vez *tenant* y *usuario*. El JWT solo trae `sub=company_id` y `email`. No hay roles, `tenant_id`, RLS ni membresías. | **Bloqueante.** El BI va a guardar datos privados (contabilidad, nómina). Hay que construir aislamiento antes de ingerir datos. |
| `src/finance` | Es la **contabilidad interna de DagroBI** (sus propios clientes, facturas y gastos). Es *single-tenant*: el PUC, los asientos y los consecutivos son globales y solo los administradores tienen acceso. | No sirve como almacén de los datos contables de cada cliente. Sí se pueden reutilizar sus **reglas puras** (partida doble, DV del NIT, `Decimal`, catálogo PUC) y la lógica de sus vistas. |
| Autorización | El administrador está **en el código**: `ADMIN_EMAILS = {"statsfirmco@gmail.com"}` en `agent_router.py`, importado por `finance_router.py`. | Se reemplaza por RBAC basado en datos (F1). |
| Pruebas | **77 pasan, 2 se omiten** (falta SQLAlchemy en el entorno local). Cobertura de `src`: **50 %**, debajo de la puerta del 80 % de `docs/06-testing/quality-gates.md`. | El paquete nuevo necesita su propia puerta de cobertura (≥ 85 %) sin depender de que mejore el código heredado. |
| Lint / CI | `ruff check src tests` → **802 infracciones** (683 son E501). El job de CI ejecuta ese mismo comando sin `--exit-zero`, así que **el pipeline debería fallar** con las reglas actuales. | Hay que acordar una línea base de ruff (por archivo) antes de abrir PRs de BI, para no heredar un CI en rojo. |
| Stack pedido | Streamlit, Gradio, Matplotlib, Seaborn, Plotly (Python) y openpyxl **no son dependencias** del proyecto. Plotly hoy solo se usa como JS desde CDN. `statsmodels` **ya está declarado**. | Se agregan como *extras* separados por servicio y con ADR (ver §5.4). |
| Versionado | Las versiones no coinciden: `pyproject` 3.2.0, `metadata.json`/`CHANGELOG` 4.2.0, OpenAPI `3.0.0`, agente `4.0.0`. No hay lockfile. | Riesgo de builds que no se pueden reproducir. Se propone un lockfile y una sola fuente de versión. |
| Secretos | No se encontraron secretos versionados (`git ls-files` y búsqueda de patrones `dapi…`, `AIza…`). El `.env` está ignorado. Cloud Run usa Secret Manager para `DATABASE_URL`. | Correcto. Para el BI faltan dos cosas: cifrar las credenciales de las BD de los clientes y definir dónde quedan los archivos subidos. |

---

## 1. Mapa real de módulos, dependencias y versiones

### 1.1 Estructura y tamaño (LOC de Python)

```mermaid
graph TB
    subgraph Frontend["Frontend estático (Nginx)"]
        LND["app/landing<br/>login/register/verify · JWT en sessionStorage"]
        DSH["app/dash<br/>D1–D8 + OLAP · Plotly JS (CDN)"]
        BLG["app/blogs · app/seo"]
    end
    subgraph API["src/api (FastAPI)"]
        MAIN["main.py · CORS · handler 500"]
        AUTH["routers/auth_router<br/>register/verify/login/me"]
        DASHR["routers/dashboard_router"]
        AGR["routers/agent_router<br/>ADMIN_EMAILS hardcoded"]
        FINR["routers/finance_router<br/>solo admin"]
        LEADS["routers/leads_router"]
        SEC["security/jwt_handler · passwords (PBKDF2)"]
        CACHE["cache.py · SharedCache L1+Redis"]
        DEPS["dependencies.py · Session por request"]
    end
    subgraph Agent["src/chatbot_agent"]
        AG["agent.py (1736 LOC)"]
        NLU["nlu.py (728)"]
        TOOLS["tools.py (694)"]
        TB["token_budget.py (835)"]
        LLM["llm_provider.py · Protocol + Gemini"]
        STATS["stats_engine.py · SciPy/sklearn/HiGHS"]
        SQLITE["database.py · SQLite en memoria sembrado"]
    end
    subgraph DataOps["src/dataops"]
        REPO["storage/analytics_repository.py (1340)"]
        DBX["storage/databricks_client.py"]
        DB["storage/database.py · engine + SessionLocal"]
        MOD["storage/models.py · identity + analytics"]
        FC["analytics/forecasting.py · sklearn"]
    end
    subgraph Finance["src/finance (back-office DagroBI)"]
        FACADE["accounting_service.py · AccountingFacade"]
        RULES["ledger_rules.py (puro)"]
        TAX["tax_engine.py (Strategy, puro)"]
        FMOD["models.py · schema finance"]
        PUC["seed_puc.py"]
    end
    PG[("PostgreSQL 16<br/>identity · analytics · reference · finance")]
    RD[("Redis 7")]
    DBXW[("Databricks SQL<br/>agro_lakehouse.gold_star")]
    GEM["Gemini API"]

    LND & DSH -->|/api/v1 Bearer| MAIN
    MAIN --> AUTH & DASHR & AGR & FINR & LEADS
    AUTH --> SEC
    AGR --> AG --> TOOLS --> STATS
    AG --> LLM --> GEM
    AG --> TB --> PG
    TOOLS --> FC
    TOOLS --> SQLITE
    DASHR --> REPO --> DBX --> DBXW
    REPO --> PG
    FINR --> FACADE --> RULES & TAX
    FACADE --> FMOD --> PG
    DEPS --> DB --> PG
    CACHE --> RD
```

| Módulo | Archivos clave | LOC | Rol |
|---|---|---:|---|
| `src/api` | `main.py`, 6 routers, `security/`, `cache.py` | ~1 600 | Raíz de composición FastAPI y endpoints `/api/v1/*` |
| `src/chatbot_agent` | `agent.py`, `nlu.py`, `tools.py`, `token_budget.py`, `llm_provider.py`, `stats_engine.py`, `database.py`, `prompts.py` | ~5 100 | DataMaster-AI: híbrido determinista + Gemini con function calling |
| `src/dataops` | `analytics_repository.py`, `databricks_client.py`, `forecasting.py`, `models.py`, `database.py` | ~2 900 | Acceso analítico (Databricks / PG de referencia) y pronósticos |
| `src/finance` | `accounting_service.py`, `models.py`, `ledger_rules.py`, `tax_engine.py`, `seed_puc.py` | ~880 | CRM, facturación, gastos y libro diario PUC **de DagroBI** |
| `migrations/` | 0001 → 0007 (cadena lineal) | — | Esquemas `identity`, `analytics`, `reference`, `finance`; 4 vistas financieras |
| `infra/` | `nginx.conf`, `nginx-cloudrun.conf`, `Caddyfile`, Dockerfiles, compose GCP, scripts GCP | — | Dos topologías: VM con Compose (Caddy → Nginx → API) y Cloud Run (web Nginx → API Cloud Run) |
| `tests/unit` | 14 archivos, 64 funciones de prueba (79 casos recolectados) | — | Unitarias y de contrato (UX, SEO, BPMN, Locust) |

### 1.2 Dependencias declaradas

| Paquete | `pyproject.toml` | `requirements.txt` | Notas |
|---|---|---|---|
| fastapi | `>=0.115,<0.116` | igual | Rango estrecho. Hay que verificar que Gradio 5 sea compatible (exige `fastapi>=0.115.2`). |
| uvicorn[standard] | `>=0.30,<1` | igual | Trae `python-dotenv` de forma **transitiva**. |
| pydantic / pydantic-settings | `>=2.8,<3` / `>=2.4,<3` | igual | Pydantic v2 ✔. `pydantic-settings` está declarado pero **no se usa** (la configuración se lee con `os.getenv`). |
| PyJWT | `>=2.9,<3` | igual | Existe un *fallback* HS256 manual si no está instalado. |
| redis | `>=5,<7` | igual | |
| SQLAlchemy / alembic / psycopg[binary] | `>=2.0,<3` / `>=1.13,<2` / `>=3.2,<4` | igual | |
| pandas / numpy / scipy / scikit-learn | `>=2.2,<3` / `>=2,<3` / `>=1.13,<2` / `>=1.5,<2` | igual | |
| statsmodels | `>=0.14,<1` | igual | **Ya está presente**: usarlo no requiere ADR nuevo. |
| google-genai | `>=2.22.0` (sin techo) | igual | Riesgo de cambios incompatibles. |
| python-dotenv | — | `>=1.0.0` | Hay **deriva**: `agent.py` lo importa y ejecuta `load_dotenv()` al importar el módulo. |
| pytest, pytest-cov, httpx, locust | extra `dev` | **en producción** | `requirements.txt` mezcla dependencias de QA con las de producción. |
| databricks-sql-connector / -sqlalchemy | extra `databricks` | — | Opcional. |
| plotly, matplotlib, seaborn, streamlit, gradio, openpyxl | **ausentes** | ausentes | Las exige el stack del BI. |

**Entorno local observado**: Python 3.13.5 global, sin `.venv`. Faltan SQLAlchemy, PyJWT, redis, alembic y psycopg. El proyecto apunta a 3.11 (Docker y CI usan `python:3.11-slim`).

---

## 2. Qué se reutiliza y qué no

| Activo | Veredicto | Justificación (evidencia) | Forma de integración |
|---|---|---|---|
| **JWT** (`jwt_handler.py`) | ✅ Se reutiliza y se extiende | HS256, `iss`, `exp`, `iat` y `sub` obligatorios; valida que el secreto tenga ≥ 32 bytes. Faltan `aud`, `jti`, roles y `tenant_id`. | Agregar claims `tid`, `roles` y `aud` (compatibles hacia atrás). Los servicios BI **no** reciben `JWT_SECRET_KEY`: validan contra la API (introspección, §5). |
| **PBKDF2** (`passwords.py`) | ✅ Tal cual | Sal aleatoria, comparación en tiempo constante, caché HMAC por proceso. | Sin cambios. |
| `get_current_claims` / `get_database_session` | ✅ Se reutiliza y se envuelve | Sesión por request con cierre garantizado. | Nueva dependencia `get_tenant_session()` que ejecuta `SET LOCAL app.tenant_id` (RLS) y `get_principal()` con RBAC. |
| **SharedCache** (`cache.py`) | ✅ Con regla de uso | Serialización JSON (no pickle) ✔, *single-flight*, *circuit breaker*. **Las claves no incluyen el tenant.** | Envolver en `TenantScopedCache` que obligue a `namespace=f"bi:{tenant_id}:…"`. No usar el patrón de `_build_chat_cache_key`, que es global entre usuarios: aceptable para datos públicos de mercado, inaceptable para datos privados. |
| `engine` / `SessionLocal` / `Base` | ✅ | Un solo pool. | Modelos nuevos en el esquema `bi`, registrados en `migrations/env.py`. |
| `src/finance` — `ledger_rules`, `tax_engine` (`quantize_cop`, DV del NIT, Strategy IVA) | ✅ Se reutiliza (puro) | Sin dependencias de ORM; 93–96 % de cobertura. | Importar desde `bi_empresarial.domain` para validar balances de prueba y NIT. |
| `src/finance` — `seed_puc` / `ChartOfAccount` | ⚠️ Como catálogo de referencia | El PUC es global, es bueno como referencia de clases y naturalezas. | Clasificar las cuentas del cliente (clases 1–9) para los KPIs contables. Se lee, no se escribe. |
| `src/finance` — `AccountingFacade`, modelos y vistas | ❌ No sirve como almacén de clientes | Sin `tenant_id`; `invoice_number` y `entry_number` son únicos de forma global; `query_view` lee `finance.*` sin filtro; el acceso está restringido a `ADMIN_EMAILS`. Es el back-office de DagroBI. | Se **toma el diseño** de `vw_trial_balance` y `vw_income_statement` para el `kpi_engine` (en pandas, sin tocar `finance.*`). **No se extiende `src/finance`** (decisión AD-03). |
| `LLMProviderProtocol` + `GeminiInteractionsProvider` | ✅ Con adaptador | Protocolo limpio (DIP) con *tool calling*. Está acoplado a `token_budget` por las importaciones. | `bi_empresarial.adapters.llm` lo envuelve. Opera en modo determinista cuando no hay LLM. |
| `TokenBudgetGuard` (FinOps) | ✅ | Billetera por `account_key`, libro mayor en PG y topes globales. | Se usa `account_key = f"tenant:{tid}"` para cobrar el consumo del BI por cliente. |
| `StatsEnginePython` (perfilado, pruebas de hipótesis, `train_model`, Simplex HiGHS) | ⚠️ Se reutilizan funciones | Son métodos estáticos útiles, pero el perfilado es básico y no hay contratos tipados. | Se llaman desde `insights` y `ingestion.profiling` detrás de una interfaz propia. |
| `forecasting.forecast_with_sklearn_ml` | ✅ | 86 % de cobertura; pronóstico recursivo. | Adaptador para series mensuales de KPIs. |
| `validate_safe_readonly_sql` | ⚠️ Solo como defensa adicional | Se basa en regex: útil, pero no basta como frontera de seguridad. | Para las BD de clientes, la garantía real es un **rol de solo lectura del lado del cliente** + `statement_timeout` + transacción `READ ONLY`. |
| **Bucle ReAct de `agent.py`** | ❌ | `run_query` ocupa ~630 líneas (L429–1060, *God Method*), con NLU, intents y herramientas del dominio agro. Singletons al importar; `load_dotenv` como efecto lateral; SQLite sembrado a mano. | El BI usa agentes nuevos y pequeños (onboarding y personalización) con herramientas tipadas y salida = **JSON Patch validado**. |
| `analytics_repository.py` | ❌ | 1 340 líneas, específico de D1–D8, 34 % de cobertura. | El módulo de mercados se integra por una interfaz (`MarketSignalPort`) que se implementa al final. |
| Nginx / Compose / Cloud Build | ✅ Se extiende | Hay *upstreams*, cabeceras de seguridad y CSP. | Nuevas `location /bi/studio/` y `/bi/dash/` con WebSocket y CSP propia (§5). |

---

## 3. Estado de la suite de pruebas y cobertura

**Comando** (sin escribir en el repo; caché y `.coverage` desviados a la carpeta temporal):
`python -m pytest tests -p no:cacheprovider --cov=src --cov-report=term` → **77 passed, 2 skipped, 24 warnings, 34 s**.

Las 2 pruebas omitidas (`test_full_accounting_lifecycle…` y `test_public_config_leads_and_finance_rbac`) se omiten por `importorskip("sqlalchemy")`. Las 24 advertencias son `ResourceWarning` por conexiones SQLite sin cerrar en `stats_engine` / `database.py`.

| Paquete / archivo | Cobertura | Comentario |
|---|---:|---|
| **TOTAL `src`** | **50 %** (4 290 stmts, 2 133 sin cubrir) | La puerta documentada es ≥ 80 % y **no está en CI** (CI ejecuta `pytest tests/ -v` sin `--cov-fail-under`). |
| `api/cache.py` | 84 % | |
| `api/security/jwt_handler.py` · `passwords.py` | 83 % · 86 % | Localmente se probó el *fallback* HS256, no PyJWT. |
| `api/routers/auth_router.py` · `finance_router.py` · `health_router.py` · `leads_router.py` · `main.py` | **0 %** | Las rutas de identidad no tienen pruebas de integración. |
| `chatbot_agent/agent.py` · `tools.py` | 48 % · 50 % | |
| `dataops/storage/analytics_repository.py` | 34 % | |
| `dataops/analytics/forecasting.py` | 86 % | |
| `finance/ledger_rules.py` · `tax_engine.py` | 93 % · 96 % | Reutilizables con confianza. |
| `finance/accounting_service.py` · `models.py` | 0 % (en este entorno) | Se cubren cuando SQLAlchemy está instalado (SQLite en memoria). |

**Brechas para el BI**: no hay pruebas contra PostgreSQL real (las vistas, RLS y JSONB no se pueden probar en SQLite), no hay `conftest.py` compartido, no hay pruebas de propiedades ni pruebas de aislamiento entre tenants.

---

## 4. Deuda técnica y riesgos que afectan al nuevo módulo

| ID | Riesgo / deuda | Evidencia | Severidad | Mitigación propuesta (fase) |
|---|---|---|---|---|
| R-01 | **Sin modelo multi-tenant** (tenant = usuario) | `identity.companies`; JWT `sub` = company_id | 🔴 Crítica | Tablas `identity.users` y `identity.memberships(role)`; `tenant_id` explícito en todo `bi.*`; claim `tid` (F1) |
| R-02 | **Sin aislamiento en BD** | No hay `ROW LEVEL SECURITY`/`POLICY` en las migraciones; un solo rol de aplicación | 🔴 Crítica | RLS en `bi.*` con `current_setting('app.tenant_id')`, rol `bi_app` sin `BYPASSRLS` y pruebas de aislamiento en PG real (F1) |
| R-03 | Administrador en el código | `ADMIN_EMAILS` en `agent_router.py:44`; email y NIT en `ADMIN_DEFAULT_LICENSE` | 🟠 Alta | Rol `platform_admin` en BD/entorno; eliminar el literal (F1, sin romper el contrato actual) |
| R-04 | El caché no separa tenants | `SharedCache._full_key(namespace, key)` sin tenant | 🟠 Alta | `TenantScopedCache` obligatorio en el BI + prueba de que no hay colisiones (F1) |
| R-05 | Datos personales de talento humano (Ley 1581/2012, Habeas Data) | No hay clasificación ni cifrado de columnas | 🟠 Alta | Clasificar columnas PII en el mapeo; seudonimizar (HMAC por tenant) los identificadores de empleados; minimizar lo que va al LLM (solo nombres de columna y estadísticas, **nunca filas**) (F3/F6) |
| R-06 | Credenciales de BD de clientes | No existe almacén de secretos por tenant | 🟠 Alta | Cifrado sobre `cryptography` (Fernet) o Secret Manager en GCP; nunca en logs; DSN escrito una vez y no legible por API (F3, requiere ADR) |
| R-07 | Subida de archivos (CSV/Excel) | Sin límite de tamaño ni almacenamiento definido | 🟠 Alta | `client_max_body_size` en Nginx; validación de tipo MIME y extensión; límite de filas y columnas; `openpyxl` en `read_only`; mitigación de inyección de fórmulas al exportar (F3) |
| R-08 | CI en rojo por lint | 802 infracciones de ruff | 🟡 Media | `per-file-ignores` como línea base para el código heredado; el paquete nuevo con ruff estricto (F1) |
| R-09 | Cobertura sin puerta en CI | CI sin `--cov-fail-under` | 🟡 Media | Puerta específica: `--cov=src/bi_empresarial --cov-fail-under=85` (F1) |
| R-10 | Deriva de dependencias, sin lockfile | `requirements.txt` ≠ `pyproject`; `google-genai` sin techo | 🟡 Media | Lockfile (`pip-tools` o `uv`, requiere ADR) y *extras* `bi-studio` / `bi-dash` (F1) |
| R-11 | Efectos laterales al importar | `agent_router` instancia el agente y SQLite al importar; `load_dotenv()` en `agent.py` | 🟡 Media | El BI no importa `src.chatbot_agent.agent`; solo `llm_provider` y `token_budget` |
| R-12 | Versiones inconsistentes | 3.2.0 / 4.2.0 / 3.0.0 / 4.0.0 | 🟢 Baja | Una sola fuente (`importlib.metadata`) (F7) |
| R-13 | Migraciones al arrancar cada instancia | `RUN_MIGRATIONS_ON_STARTUP=true` en compose | 🟡 Media | Las migraciones del BI incluyen RLS; ejecutarlas como un job único antes del despliegue (F7) |
| R-14 | JWT en `sessionStorage` + servicios BI con WebSocket | `auth_flow.js` | 🟡 Media | El navegador no manda `Authorization` al cargar el HTML de Streamlit/Gradio ni al abrir el WebSocket → se necesita un mecanismo de sesión para `/bi/*` (§5) |
| R-15 | Datos sembrados a mano en el agente | `chatbot_agent/database.py::_seed_data` | 🟢 Baja (para el BI) | El BI no hace *fallback* a datos de ejemplo: sin datos, muestra un vacío justificado (coherente con la «política cero datos ficticios») |
| R-16 | Documentación C4 citada pero no encontrada | No hay diagramas C4 en `docs/` | 🟢 Baja | Crear un C4 (contexto y contenedores) del BI en F1/F7 |

---

## 5. Propuesta de integración de Streamlit y Gradio con Nginx y la autenticación

### 5.1 Problema
Streamlit y Gradio sirven HTML y abren un **WebSocket o canal SSE** desde el navegador. El portal guarda el JWT en `sessionStorage`, así que esas peticiones **no llevan `Authorization`**. Además, se pide que ambos servicios validen contra la API y no lean la base directamente.

### 5.2 Diseño recomendado: cookie de sesión BI + `auth_request` en Nginx + introspección

```mermaid
sequenceDiagram
    actor U as Usuario
    participant L as Portal (landing/dash)
    participant N as Nginx
    participant A as API FastAPI
    participant S as bi-studio (Gradio) / bi-dash (Streamlit)

    U->>L: Clic en «BI Empresarial»
    L->>A: POST /api/v1/bi/session (Bearer JWT)
    A-->>L: 204 + Set-Cookie dagrobi_bi=<token opaco><br/>HttpOnly; Secure; SameSite=Strict; Path=/bi; Max-Age=900
    L->>N: GET /bi/dash/
    N->>A: auth_request → GET /api/v1/bi/session/introspect (cookie)
    A-->>N: 200 + X-BI-Tenant, X-BI-User, X-BI-Roles
    N->>S: proxy_pass + cabeceras de identidad (Upgrade/WebSocket)
    S->>A: llamadas REST con cookie reenviada (o token de servicio con aud=bi)
    A-->>S: datos del tenant (RLS)
    Note over N,S: Cada handshake WebSocket repite auth_request;<br/>los servicios BI descartan cabeceras X-BI-* del cliente
```

| Elemento | Decisión |
|---|---|
| Token de sesión BI | Opaco, aleatorio, guardado en Redis `bi:sess:<sha256>` con TTL de 15 min deslizante. Revocable en logout (soluciona la falta de revocación del JWT stateless). |
| Introspección | `GET /api/v1/bi/session/introspect`: responde 200 o 401 sin cuerpo, rápido (L1 y Redis). Nginx `auth_request` con `proxy_cache` de 30 s. |
| Servicios BI | Corren en red interna sin puertos publicados. Nginx hace `proxy_set_header X-BI-* ""` antes de inyectar los valores verificados. Se llaman a la API con la cookie reenviada, así que **no tienen `JWT_SECRET_KEY` ni `DATABASE_URL`**. |
| Rutas | Streamlit `--server.baseUrlPath=/bi/dash`, `--server.enableXsrfProtection=true`, `--server.enableCORS=false`. Gradio montado con `root_path="/bi/studio"`. |
| Nginx | `location /bi/studio/` y `/bi/dash/` con `proxy_http_version 1.1`, `Upgrade`/`Connection`, `proxy_read_timeout 300s`, `client_max_body_size 25m` (solo en el endpoint de subida), y CSP específica (Streamlit y Gradio necesitan `'unsafe-inline'` en estilos y `ws:`/`wss:` en `connect-src`), con `frame-ancestors 'self'`. |
| CSRF | Cookie `SameSite=Strict` + XSRF de Streamlit + verificación de `Origin` en los endpoints mutables `/api/v1/bi/*`. |
| Cloud Run | Dos servicios nuevos (`dagrobi-bi-studio`, `dagrobi-bi-dash`) detrás del Nginx web, con *session affinity* (Streamlit lo necesita) y `--no-allow-unauthenticated` + invocación con identidad de servicio desde Nginx. Alternativa a decidir (P4). |

**Alternativas descartadas**
- *Ticket de un solo uso en la URL* (`?ticket=`): más simple, pero queda en logs e historial y no protege el WebSocket después.
- *Compartir `JWT_SECRET_KEY` con los servicios BI*: amplía la superficie del secreto y contradice «validan contra la API».
- *Incrustar Streamlit en `/dashboard` con iframe*: choca con `frame-ancestors 'none'` y complica la CSP.

### 5.3 Contrato de llamadas
Los servicios BI solo consumen `/api/v1/bi/*` (specs, ingesta, KPIs, insights, parches, reportes). Toda la lógica vive en `src/bi_empresarial` y se expone por la API. Streamlit y Gradio son **capas de presentación delgadas** que no cargan lógica de dominio.

### 5.4 Dependencias nuevas e imágenes

| Extra | Paquetes | Imagen | ¿ADR? |
|---|---|---|---|
| núcleo (API) | `plotly`, `matplotlib`, `seaborn`, `openpyxl`, `PyYAML` | `api` | Stack obligatorio: plotly, matplotlib, seaborn. **ADR**: openpyxl (lectura de Excel), PyYAML (catálogo YAML) y `jsonpatch` (o implementación propia de RFC 6902 sin dependencia) |
| `bi-studio` | `gradio>=5,<6`, `httpx` | `bi-studio` | Stack obligatorio |
| `bi-dash` | `streamlit>=1.40,<2`, `httpx`, `plotly` | `bi-dash` | Stack obligatorio |
| opcionales | `pandera` (contratos de DataFrame), `cryptography` (cifrado de DSN), `jinja2` (HTML de reportes), `WeasyPrint` (PDF) | — | **ADR cada una**. Se propone **evitar WeasyPrint** (dependencias nativas de Cairo/Pango) y generar el PDF con `matplotlib.backends.backend_pdf.PdfPages` + HTML con Jinja2. |

---

## 6. Plan por fases ajustado a los hallazgos

Esfuerzo en días-persona (dp) para una persona senior a tiempo completo. Cada fase cierra con: rama `feat/bi-empresarial-faseN`, commits Conventional Commits, todas las pruebas pasando, `walkthrough.md` con evidencia y `metadata.json` actualizado.

| Fase | Entregable | dp | Criterios de aceptación clave |
|---|---|---:|---|
| **F1 · Fundaciones de seguridad y multi-tenancy** | `identity.users` y `identity.memberships` (roles `owner`/`analyst`/`viewer`/`platform_admin`), migración 0008 con backfill (1 company → 1 tenant + 1 user owner); claims `tid`/`roles`/`aud` compatibles; `get_principal`/`require_role`; esquema `bi` + rol sin BYPASSRLS + RLS; `get_tenant_session`; `TenantScopedCache`; `ADMIN_EMAILS` pasa a datos y entorno; sesión BI (cookie + introspección); línea base de ruff; puerta de cobertura; `docker-compose.test.yml` con PG real; ADR-008 (multi-tenancy), ADR-009 (gateway de auth BI), ADR-010 (dependencias y lockfile) | 8–10 | Las 79 pruebas existentes siguen pasando; login, `/me` y finanzas sin regresión; **prueba de aislamiento**: el tenant A no puede leer filas del tenant B ni con SQL directo bajo `bi_app`; el JWT antiguo sigue siendo válido durante la transición; ruff limpio en el código nuevo |
| **F2 · Dominio, catálogo y contratos** | `domain/` Pydantic v2: `ClientSpec` (versionado y con hash), modelo canónico (Finanzas: `LedgerEntry`, `TrialBalanceRow`, `ARItem`/`APItem`, `CashMovement`; Talento humano: `Employee`, `EmploymentEvent`, `PayrollLine`, `Absence`), `DashboardSpec`, `SpecPatch` (subconjunto de RFC 6902 con rutas permitidas); `catalog/*.yaml` versionado con ~35 KPIs (fórmula, unidad, dirección, granularidad, campos requeridos, referencia normativa); validador del catálogo | 6–7 | 100 % de los KPIs del catálogo validan contra el esquema; los specs generan JSON Schema exportado; `SpecPatch` rechaza rutas fuera de la lista y valores de tipo inválido; cobertura ≥ 90 % en `domain`/`catalog` |
| **F3 · Ingesta, perfilado, mapeo y calidad** | Conectores CSV/Excel (límites, encoding, separador) y BD de solo lectura (PG/MySQL/SQL Server vía SQLAlchemy, `READ ONLY` + timeout + límite de filas); perfilado; mapeador (heurísticas de nombre, tipo y patrón + LLM opcional) con confianza 0–1; confirmación humana obligatoria por debajo del umbral; reporte de calidad DAMA (completitud, validez, unicidad, consistencia, oportunidad) en JSON/MD; persistencia en `bi.*` con RLS; clasificación PII | 8–10 | Archivo de 100 k filas procesado en < 30 s; mapeo exacto ≥ 90 % en un set dorado de 10 archivos sintéticos etiquetados (solo para pruebas); el LLM nunca recibe filas (verificado con *spy*); credenciales cifradas y ausentes de los logs; balance de prueba descuadrado → bloqueado con explicación |
| **F4 · Motor de KPIs e insights** | `kpi_engine` puro (pandas/numpy, `Decimal` para dinero): KPIs con período, comparación MoM/YoY y resultado `KpiResult{valor, fórmula, fuente, período, cobertura, n}`; `insights`: tendencia (Theil-Sen/Mann-Kendall en SciPy), anomalías (z robusta / IsolationForest), pronóstico (adaptador de `forecasting`), alertas por umbral; endpoints `/api/v1/bi/kpis` y `/insights` | 7–8 | Cada KPI con prueba contra valor calculado a mano (*oracle tests*); cobertura < umbral → el KPI se marca como «insuficiente», nunca se imputa en silencio; p95 < 300 ms con caché caliente para 24 meses × 35 KPIs |
| **F5 · Generador de tableros, bi-dash y reportes** | `dashboards`: generador `ClientSpec + catálogo + disponibilidad de datos → DashboardSpec` (Builder); renderer Streamlit genérico (tarjetas KPI, tendencias Plotly, alertas, insights, pie con fórmula, fuente, período y cobertura); `reporting`: PDF (Matplotlib/Seaborn + PdfPages) y HTML | 7–8 | Un `DashboardSpec` válido se renderiza sin código específico del cliente; todo widget muestra fórmula, fuente, período y cobertura (prueba de contrato); PDF reproducible a partir del mismo spec |
| **F6 · Agentes y bi-studio (Gradio)** | Agente de onboarding (menú guiado + chat → `ClientSpec`), agente de personalización (lenguaje natural → `SpecPatch` → validación → diff → aprobación → nueva versión), herramientas tipadas (`list_kpis`, `propose_patch`, `explain_kpi`, `check_data_availability`); modo determinista sin LLM; FinOps por tenant con `TokenBudgetGuard`; auditoría de cada cambio | 8–10 | 0 salidas ejecutables (la salida del agente siempre es JSON validado); 20 instrucciones doradas («agrega rotación por área», «compara con el año pasado»…) con ≥ 85 % de parches correctos; ningún parche se aplica sin aprobación; prueba de *prompt injection* desde nombres de columna |
| **F7 · Integración, despliegue y operación** | Servicios `bi-studio`/`bi-dash` en Compose y en Cloud Run; locations de Nginx; Locust para `/api/v1/bi/*`; job de migraciones; runbook, C4 (contexto y contenedores), BPMN del onboarding BI, ADRs finales; `MarketSignalPort` (integración con el módulo de mercados por interfaz) | 6–7 | `docker compose up --wait` levanta los 7 servicios en verde; E2E: login → spec → subida → tablero → parche aprobado; Locust p95 < 500 ms a 50 usuarios; escaneo SAST (bandit) sin hallazgos altos |
| **Total** | | **50–60 dp** | |

---

## 7. Información crítica pendiente (máx. 5 preguntas)

| # | Pregunta | Supuesto por defecto si no hay respuesta |
|---|---|---|
| P1 | ¿Existe un `AGENTS.md` fuera de este repositorio que deba aplicarse? | Se aplican las reglas globales del equipo y se propone crear `AGENTS.md` en F1. |
| P2 | Modelo de tenant: ¿un cliente (empresa) tiene **varios usuarios con roles**? ¿Un consultor DagroBI puede ver varios tenants? | Sí a ambos: `memberships` N:M con roles `owner`/`analyst`/`viewer` + `platform_admin` auditado. |
| P3 | Aislamiento de datos: ¿basta con **PostgreSQL compartido + `tenant_id` + RLS**, o algún cliente exige esquema o base dedicada? | Esquema compartido `bi` con RLS (ADR-008), con la puerta abierta a «tenant dedicado» mediante el adaptador de almacenamiento. |
| P4 | Destino de despliegue de bi-studio/bi-dash: ¿VM con Compose, Cloud Run o ambos? | Ambos; Compose primero (F7), Cloud Run con *session affinity* después. |
| P5 | Privacidad y LLM: ¿se autoriza enviar a Gemini **nombres de columnas y estadísticas agregadas** (nunca filas) de datos contables y de nómina? ¿La «contabilidad» del cliente es solo analítica (lectura de balance/libro) o también registro de asientos? | Sí, solo metadatos y agregados, con opción de apagar el LLM por tenant; contabilidad **solo analítica** (no se registran asientos de clientes). |

---

## 8. Decisiones de arquitectura preliminares

| ID | Decisión | Alternativas | Justificación |
|---|---|---|---|
| AD-01 | Arquitectura hexagonal en `src/bi_empresarial` (domain/catalog puros; adapters en el borde) | Capas clásicas | Alta testabilidad; motor de KPIs sin IO |
| AD-02 | Specs declarativos (`ClientSpec`, `DashboardSpec`) + `SpecPatch` RFC 6902 con lista de rutas permitidas | Generación de código | Requisito: nunca código ejecutable; trazable y versionable |
| AD-03 | **No extender `src/finance`**; reutilizar sus reglas puras | Agregar `tenant_id` a `finance.*` | `finance` es el back-office de DagroBI; mezclar datos de clientes ahí rompe la separación de responsabilidades y el aislamiento |
| AD-04 | Cookie de sesión BI + `auth_request` + introspección | JWT compartido / ticket en URL | §5.2 |
| AD-05 | RLS en PostgreSQL como segunda línea, después del filtro en la aplicación | Solo filtro en la aplicación | Defensa en profundidad (OWASP A01) |
| AD-06 | PDF con Matplotlib PdfPages; sin WeasyPrint | WeasyPrint | Evita dependencias nativas y un ADR de alto costo |
