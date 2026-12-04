# Documento Maestro de Arquitectura de Software y Datos · DagroBI · AgroStatsApp 3.2

**Proyecto**: DagroBI · AgroData Intelligence Platform (`AgroStatsApp` / `dagrobi-app`)  
**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `PLAN → DEVELOPMENT → OPERATIONS`  
**Skill Activa**: `02-architecture` & `05-maintenance`  
**Estándares**: ISO/IEC/IEEE 42010:2022 · SWEBOK v4 Cap. 2 · C4 Model · Principios SOLID · DAMA-DMBOK 2 · Decreto 2650 (PUC Colombia)  
**Estilo Arquitectónico**: **Arquitectura Hexagonal Limpia (Ports & Adapters) + Lakehouse Gold en Databricks + Caché Multinivel L1/Redis 7 L2 + Agente Cognitivo ReAct + ERP Contable ACID**  

---

## 1. Visión Arquitectónica General y Justificación del Estilo

**DagroBI · AgroStatsApp v3.2.0** evoluciona hacia una **arquitectura limpia de consumo Gold** (*zero dead code*, tras la purga de artefactos legacy de ingesta local en `v3.2.0`) combinando cuatro pilares arquitectónicos para satisfacer `RNF-001` a `RNF-018`:

1. **Arquitectura Hexagonal (*Ports & Adapters* / Clean Architecture) en el Backend (`src/`)**:
   - Separa estrictamente routers FastAPI (`health`, `auth`, `dashboard`, `agent`, `leads`, `finance`), contratos DTO (`schemas/`), caché compartido (`src/api/cache.py`), repositorios (`identity_repository`, `analytics_repository`), dominio financiero puro (`src/finance/`) y motores científicos (`StatsEnginePython`, `forecasting.py`).
2. **Separación Estricta Lakehouse Databricks vs. Aplicación Consumidora Gold (`ADR-006`)**:
   - Toda la ingesta primaria desde APIs gubernamentales (DANE SIPSA, UPRA EVA, IDEAM, ICA, CSAA), curaduría Medallion (`Bronze → Silver → Gold`) y notebooks corren exclusivamente en **Databricks Lakehouse (`agro_lakehouse.gold_star`, 2.842.625 registros)**. La aplicación web/API consume únicamente la capa Gold y persiste operaciones transaccionales (Identidad, CRM Leads y Contabilidad PUC) en **PostgreSQL 16 / Google Cloud SQL**.
3. **Aceleración Multi-Worker con Caché Multinivel `L1 + Redis 7 L2` (`ADR-007`)**:
   - Centraliza en `SharedCache` (`src/api/cache.py`) una caché L1 acotada por worker + **Redis 7 Alpine** compartido con compresión `zlib` ($\ge 2\text{ KB}$), coalescencia **single-flight** y *circuit breaker* de `15s`, escalado con **4 workers Uvicorn** (`480` slots AnyIO) y **Nginx `keepalive 128`** para sostener **400 usuarios concurrentes**.
4. **Arquitectura Cognitiva Determinista ReAct (`DataMaster-AI`) + ERP Financiero PUC (`src/finance/`)**:
   - `DataMaster-AI` delega cada cálculo en motores deterministas (`Databricks SQL`, `SciPy`, `scikit-learn`, `HiGHS`), mientras `AccountingFacade` + `TaxStrategy` garantizan contabilidad colombiana por Partida Doble en `NUMERIC(18,2)` con triggers diferidos en PostgreSQL 16 / **Google Cloud SQL** (`ADR-008`).

---

## 2. Modelado Arquitectónico C4 (Contexto, Contenedores, Componentes y Despliegue)

### 2.1 Nivel C1 — Diagrama de Contexto del Sistema

```mermaid
flowchart TD
    subgraph USUARIOS ["Actores Empresariales B2B"]
        U1(["Ejecutivo / Analista Comercializador Mayorista"])
        U2(["Director de Operaciones Empresa Agroindustrial"])
        U3(["Investigador / Economista Gremio Agropecuario"])
        U4(["Administrador Financiero DagroBI (statsfirmco@gmail.com)"])
    end

    subgraph DAGROBI_SYS ["Sistema Principal: DagroBI · AgroStatsApp v3.2.0 (400 Usuarios Concurrentes)"]
        CORE["DagroBI v3.2.0 · Portal v2 (CRM/WhatsApp/GA4), Suite D1-D8, OLAP, DataMaster-AI y ERP Finanzas PUC"]
    end

    subgraph EXTERNOS ["Sistemas Externos y Nube de Datos"]
        DBX[("Databricks Cloud Lakehouse · agro_lakehouse.gold_star (Warehouse 34dd3bbc3113d516 · 2,84M filas)")]
        GCP_SQL[("Google Cloud SQL PostgreSQL 16 (Opcional mTLS Auth Proxy · identity, analytics, finance)")]
        SMTP_EXT["Proveedor SMTP Corporativo (no-reply@dagrobi.co) / Mailpit Local"]
        WA_GA4["WhatsApp Business B2B & Google Analytics 4 (Sin PII · CSP Estricta)"]
    end

    U1 & U2 & U3 & U4 -->|"HTTPS / Navegador Web (Bearer JWT)"| CORE
    CORE -->|"Thrift Arrow / REST API + Redis L2 Single-Flight"| DBX
    CORE -->|"SQLAlchemy 2.0 + psycopg3 (Local o Cloud SQL mTLS)"| GCP_SQL
    CORE -->|"STARTTLS / SMTP"| SMTP_EXT
    CORE -->|"Eventos Sin PII / Deep Link WhatsApp"| WA_GA4
```

---

### 2.2 Nivel C2 — Diagrama de Contenedores (Runtime Architecture `v3.2.0`)

```mermaid
flowchart LR
    Browser(["400 Usuarios Concurrentes (HTML5 + Bone & Emerald OKLCH + Plotly.js 2.35.2 + GA4)"])

    subgraph DOCKER_HOST ["Stack Docker Compose Unificado (docker-compose.yml · 5 Servicios)"]
        Web["Contenedor web (Nginx 1.27 :8080 · keepalive 128 · CSP Estricta)"]
        API["Contenedor api (FastAPI · 4 Workers Uvicorn · 120 Tokens AnyIO · SharedCache L1)"]
        Redis[("Contenedor redis (Redis 7 Alpine :6379 · L2 Compartido · zlib · 512 MB allkeys-lru)")]
        PG[("Contenedor postgres (PostgreSQL 16 :5432 · max_connections=300 · identity, analytics, finance)")]
        Mail["Contenedor mailpit (:8025 / :1025) · Captura SMTP Local / Proveedor SMTP Real"]
    end

    subgraph CLOUD_EXT ["Nube Productiva (Databricks + GCP Opcional)"]
        SQLWH["Databricks SQL Warehouse (ID: 34dd3bbc3113d516)"]
        UnityCat[("Unity Catalog: agro_lakehouse.gold_star (12 Tablas/Vistas · 2.842.625 Registros)")]
        CloudSQL[("Google Cloud SQL PostgreSQL 16 via Cloud SQL Auth Proxy 2.14.1 (infra/docker-compose.gcp.yml)")]
    end

    Browser -->|"HTTP/HTTPS :8080"| Web
    Web -->|"Estaticos /app/landing y /app/dash"| Browser
    Web -->|"Upstream keepalive 128 (:8000)"| API
    API -->|"L2 SharedCache (zlib + single-flight)"| Redis
    API -->|"SQLAlchemy Pool (20+30/worker)"| PG
    API -.->|"Override GCP mTLS"| CloudSQL
    API -->|"SMTP :1025 / :587"| Mail
    API -->|"Cache miss -> databricks_client.py (64 sockets keep-alive)"| SQLWH
    SQLWH --> UnityCat
```

---

### 2.3 Nivel C3 — Diagrama de Componentes Internos del Backend (`src/`)

```mermaid
flowchart TD
    subgraph ENTRY_ADAPTERS ["Capa de Presentacion / Adaptadores de Entrada (src/api/routers/)"]
        R_Health["health_router.py (/health/live, /health/ready + estado cache)"]
        R_Auth["auth_router.py (/auth/register, /verify, /login, /me)"]
        R_Leads["leads_router.py (/public/config, /leads/request)"]
        R_Dash["dashboard_router.py (/dashboards/status, /d1..d8, /olap, /databricks)"]
        R_Agent["agent_router.py (/agent/status, /demo-activate, /chat, /tools/execute)"]
        R_Fin["finance_router.py (/finance/* Admin JWT · 14 endpoints)"]
    end

    subgraph SECURITY_CACHE ["Seguridad, Dependencias, DTOs y Cache (src/api/)"]
        Deps["dependencies.py (get_current_claims, get_database_session)"]
        Sec["security/ (jwt_handler.py, passwords.py PBKDF2 + Cache HMAC Single-Flight)"]
        Cache["cache.py (SharedCache: L1 + Redis 7 L2 zlib + Single-Flight + Circuit Breaker 15s)"]
        DTOs["schemas/ (auth_schema, dashboard_schema, finance_schema)"]
    end

    subgraph CORE_ENGINES ["Nucleo de Dominio: Ciencia de Datos, IA y Finanzas PUC"]
        AgentCore["src/chatbot_agent/agent.py (DataMasterAgentPython · NLU Multi-Turno + ReAct)"]
        StatsEng["src/chatbot_agent/stats_engine.py (SciPy Bifurcado + ML CV + Simplex HiGHS)"]
        ForecastEng["src/dataops/analytics/forecasting.py (Torneo 5 Regresores + Stacking)"]
        FinCore["src/finance/ (AccountingFacade, TaxStrategy DIAN, ledger_rules, seed_puc, models)"]
    end

    subgraph INFRA_ADAPTERS ["Adaptadores de Salida y Persistencia (src/dataops/storage y repositories)"]
        IdRepo["identity_repository.py (Empresas y Tokens Single-Use)"]
        AnaRepo["analytics_repository.py (ReferenceAnalyticsRepository · Read-Model Gold)"]
        DbxClient["databricks_client.py (Thrift / SQLAlchemy / REST Adapter + HTTP keep-alive)"]
    end

    R_Health --> Cache
    R_Auth --> Deps & Sec & DTOs & IdRepo
    R_Leads --> Deps & DTOs & FinCore
    R_Fin --> Deps & DTOs & FinCore
    R_Dash --> Deps & DTOs & AnaRepo & DbxClient
    R_Agent --> Deps & Cache & AgentCore
    AgentCore --> StatsEng & ForecastEng & DbxClient
    AnaRepo --> Cache & ForecastEng & DbxClient
    DbxClient --> Cache
```

---

## 3. Diagrama UML de Clases del Núcleo del Sistema

```mermaid
classDiagram
    class FastAPIApp {
        +String title
        +String version
        +include_router(router, prefix) void
        +unexpected_error(request, error) JSONResponse
    }

    class DatabricksConfig {
        <<dataclass>>
        +String server_hostname
        +int port
        +String http_path
        +String warehouse_id
        +String catalog
        +String schema
        +Optional~String~ token
        +from_env()$ DatabricksConfig
        +is_configured() bool
        +sqlalchemy_url() String
    }

    class DashboardFilters {
        <<dataclass>>
        +Optional~String~ period_from
        +Optional~String~ period_to
        +Optional~String~ department_code
        +Optional~String~ municipality_code
        +String territory_level
        +Optional~String~ crop
        +Optional~String~ variety
        +Optional~String~ plaza
        +bool include_imputed
    }

    class ReferenceAnalyticsRepository {
        -Session session
        -DatabricksConfig dbx
        +_use_databricks() bool
        +has_import() bool
        +_exec_rows(sql_query, params) List~dict~
        +datasets() List~dict~
        +filter_options(dashboard_id, department_code, crop) dict
        +read(dashboard_id, filters) dict
        +table_page(dataset_id, limit, offset, search, period) tuple
        -_forecast(filters) dict
    }

    class DataMasterAgentPython {
        -DatabaseManagerPython db_manager
        -StatsEnginePython stats_engine
        +run_query(user_message, model_name, history) dict
        +execute_tool(tool_name, arguments) dict
        -_extract_semantic_context(message, history) dict
        -_query_databricks_context(ctx) dict
    }

    class StatsEnginePython {
        <<Facade>>
        +profile_data(df, columns)$ dict
        +execute_hypothesis_test(df, group_col, metric_col, alpha)$ dict
        +train_predictive_model(df, target_col, feature_cols, model_type)$ dict
        +solve_linear_optimization(c, A_ub, b_ub, A_eq, b_eq, bounds, maximize)$ dict
    }

    class ForecastEngine {
        <<Service>>
        +forecast_with_sklearn_ml(periods, values, horizon)$ dict
        -_build_feature_row(history, month_num, step_idx, total_scale)$ ndarray
        -_build_supervised_dataset(values, months, min_lag)$ tuple
        -_recursive_forecast(model, history_values, future_months)$ List~float~
    }

    class SharedCache {
        <<Service>>
        -dict _l1
        -Redis _redis_client
        -dict _inflight
        +get_or_compute(namespace, key, ttl, compute_fn) Any
        +clear(namespace) void
        +status() dict
    }

    class AccountingFacade {
        <<Facade>>
        -Session session
        +ensure_puc() int
        +create_service_request(...) ServiceRequest
        +create_client(...) Client
        +issue_invoice(...) tuple
        +record_payment(...) tuple
        +record_expense(...) tuple
        +post_journal_entry(...) JournalEntry
        +financial_summary() dict
        +query_view(view_name, period) list
    }

    class TaxStrategy {
        <<Protocol>>
        +calculate(subtotal_cop, iva_rate, retefuente_rate, reteica_rate) TaxBreakdown
    }

    FastAPIApp --> ReferenceAnalyticsRepository : routes_dashboards
    FastAPIApp --> DataMasterAgentPython : routes_agent
    FastAPIApp --> AccountingFacade : routes_leads_and_finance
    ReferenceAnalyticsRepository --> SharedCache : caches_L1_Redis_L2
    ReferenceAnalyticsRepository --> DatabricksConfig : uses
    ReferenceAnalyticsRepository --> DashboardFilters : accepts
    ReferenceAnalyticsRepository --> ForecastEngine : delegates_D8
    DataMasterAgentPython --> StatsEnginePython : delegates_math_stats
    DataMasterAgentPython --> ForecastEngine : delegates_ML_forecast
    DataMasterAgentPython --> DatabricksConfig : queries_live_Lakehouse
    AccountingFacade --> TaxStrategy : resolves_by_regime
```

---

## 4. Diagramas UML de Interacción (Secuencia y Comunicación)

### 4.1 Diagrama de Secuencia — Consulta Analítica Híbrida (`D1–D8`) y Torneo ML

```mermaid
sequenceDiagram
    autonumber
    actor User as Ejecutivo B2B (Navegador)
    participant Router as dashboard_router.py
    participant Auth as dependencies.py (JWT)
    participant Repo as ReferenceAnalyticsRepository
    participant DBX as databricks_client.py
    participant ML as forecasting.py (scikit-learn)
    participant Cloud as Databricks SQL (gold_star)

    User->>Router: GET /api/v1/dashboards/d8?crop=PAPA&plaza=CORABASTOS (Bearer JWT)
    Router->>Auth: get_current_claims(token)
    Auth-->>Router: claims (sub, email, exp)
    Router->>Repo: read(d8, DashboardFilters(crop=PAPA, plaza=CORABASTOS))
    Repo->>Repo: _use_databricks() -> True
    Repo->>DBX: query_agrostats_db(SQL mensual sobre fact_mercadeo_precios)
    DBX->>Cloud: Thrift / SQL Statement Execution REST API
    Cloud-->>DBX: Serie mensual historica (periodos y precios promedio)
    DBX-->>Repo: list(dict) normalizada
    Repo->>ML: forecast_with_sklearn_ml(periods, values, horizon=12)
    ML->>ML: Construye matriz supervisada (15 features: Lags, Rolling, Fourier)
    ML->>ML: Entrena RF, GradientBoosting, Ridge, Huber/Theil-Sen + Backtest 12M
    ML->>ML: Pondera Ensemble Stacking por RMSE inverso y calcula cono 95%
    ML-->>Repo: Payload de pronostico, metricas de backtest y tabla del torneo
    Repo-->>Router: DashboardView JSON (state=available, meta, data)
    Router-->>User: HTTP 200 OK (Plotly.js renderiza serie, backtest y cono 95%)
```

### 4.2 Diagrama de Comunicación (Colaboración UML) — Ejecución Cognitiva `DataMaster-AI`

```mermaid
flowchart LR
    Client((":ClienteWeb (Tab IA)"))
    ARouter((":AgentRouter (/api/v1/agent)"))
    Agent((":DataMasterAgentPython (Motor ReAct)"))
    NLU((":ExtractorNLU (Lexicos + Memoria)"))
    DBX((":DatabricksClient (Conector SQL)"))
    Stats((":StatsEnginePython (SciPy / HiGHS)"))
    Forecast((":ForecastEngine (scikit-learn)"))

    Client -->|"1: POST /agent/chat (message, history)"| ARouter
    ARouter -->|"2: run_query(message, history)"| Agent
    Agent -->|"3: _extract_semantic_context()"| NLU
    NLU -->|"3.1: entidades + herencia multi-turno"| Agent
    Agent -->|"4: (ACTION) query_agrostats_db(sql)"| DBX
    DBX -->|"4.1: registros reales de gold_star"| Agent
    Agent -->|"5a: (ACTION) execute_hypothesis_test / solve_linear_optimization"| Stats
    Agent -->|"5b: (ACTION) forecast_with_sklearn_ml()"| Forecast
    Stats -->|"5a.1: ruta parametrica/no-parametrica + p-valor + optimo Simplex"| Agent
    Forecast -->|"5b.1: proyeccion 12M + modelo campeon"| Agent
    Agent -->|"6: (OBSERVATION) respuesta Markdown + trazas ReAct"| ARouter
    ARouter -->|"7: HTTP 200 JSON"| Client
```

---

## 5. Validación Formal de Principios SOLID por Componente

| Componente / Módulo | **S** (SRP) | **O** (OCP) | **L** (LSP) | **I** (ISP) | **D** (DIP) | Evidencia de Cumplimiento en Código |
|---|:---:|:---:|:---:|:---:|:---:|---|
| **`src/dataops/storage/databricks_client.py`** | ✅ | ✅ | ✅ | ✅ | ✅ | Encapsula únicamente configuración y transporte hacia Databricks (`SRP`); permite agregar nuevas estrategias de transporte (Thrift, SQLAlchemy, REST) sin tocar routers (`OCP`); recibe `DatabricksConfig` inyectable para tests sin red (`DIP`). |
| **`src/dataops/storage/analytics_repository.py`** | ✅ | ✅ | ✅ | ✅ | ✅ | Actúa como Read-Model unificado que devuelve agregados del tamaño exacto del gráfico en lugar de escaneos crudos; abstrae completamente si el motor subyacente es PostgreSQL o Databricks SQL (`DIP`/`OCP`). |
| **`src/chatbot_agent/stats_engine.py`** | ✅ | ✅ | ✅ | ✅ | ✅ | Fachada matemática pura (`StatsEnginePython`) sin acoplamiento a HTTP, FastAPI ni base de datos (`SRP`); métodos estáticos deterministas que operan sobre `pd.DataFrame` o vectores `numpy`. |
| **`src/dataops/analytics/forecasting.py`** | ✅ | ✅ | ✅ | ✅ | ✅ | Módulo autocontenido de ingeniería de características temporales y torneo de regresores `scikit-learn`; extensible a nuevos estimadores compatibles con la interfaz `.fit(X, y)` / `.predict(X)` de scikit-learn (`LSP`/`OCP`). |
| **`src/api/routers/auth_router.py` & `identity_repository.py`** | ✅ | ✅ | ✅ | ✅ | ✅ | El router delega la persistencia en `identity_repository.py`, el hashing + caché HMAC en `passwords.py` y la firma de tokens en `jwt_handler.py` (`SRP`), recibiendo la sesión de BD por inyección de dependencias (`Depends(get_database_session)` - `DIP`). |
| **`src/api/cache.py` (`SharedCache`)** | ✅ | ✅ | ✅ | ✅ | ✅ | Centraliza en un solo componente caché `L1`, `Redis 7 L2` (`zlib`), locks *single-flight* y *circuit breaker* de `15s` (`SRP`), eliminando 3 cachés duplicadas y degradando transparentemente a `memory-l1` sin acoplar consumidores a Redis (`OCP`/`DIP`). |
| **`src/finance/` (`AccountingFacade`, `TaxStrategy`, `ledger_rules`)** | ✅ | ✅ | ✅ | ✅ | ✅ | `ledger_rules.py` encapsula partida doble sin dependencias ORM (`SRP`); `TaxStrategy` permite añadir regímenes tributarios sin modificar facturación (`OCP`/`LSP`); `AccountingFacade` orquesta transacciones ACID recibiendo `Session` inyectada (`DIP`). |

---

## 6. Radar de Antipatrones Detectados y Mitigados en `DagroBI · AgroStatsApp v3.2.0`

| Antipatrón Evitado / Eliminado | Riesgo que Representaba | Solución Arquitectónica Implementada en `v3.2.0` |
|---|---|---|
| **Lava Flow & Boat Anchor (Código Muerto Legacy)** | Módulos heredados de ingesta local (`src/ingestion/`, `src/imputer/`, `src/cleaning/`, `src/lakehouse/`, `src/notebook_code/`, `config/sources.yaml`, servicio `worker`, librerías `zeep`/`duckdb`/`missingno`) generaban confusión arquitectónica y superficie de mantenimiento innecesaria. | **Eliminado en `v3.2.0`**: Auditoría completa del grafo AST desde puntos de entrada reales y purga total del código muerto; la ingesta y notebooks corren exclusivamente en Databricks (`ADR-006`). |
| **Cache Stampede & Threadpool Starvation** | Con 1 worker (`40 threads`) y sin caché compartido, 400 usuarios concurrentes provocaban `57.92%` de fallos HTTP, timeouts de `60s` en `PBKDF2` y estampidas hacia Databricks y `D8` ML. | **Mitigado en `v3.1.2` / `v3.2.0`**: 4 workers Uvicorn (`480` slots AnyIO), `SharedCache` (`L1 + Redis 7 L2 zlib` + *single-flight*), caché HMAC efímero `PBKDF2`, pool SQLAlchemy `20+30`/worker y Nginx `keepalive 128` (`0.00%` fallos en ráfaga 400u). |
| **Silent Fallback / Synthetic Data Fabrication** | Ocultar caídas de servicios externos devolviendo datos ficticios o simulando pagos inexistentes en `/agent/activate`. | **Mitigado**: `POST /api/v1/agent/activate` retorna `410 Gone` (`billing_not_configured`), `demo-activate` ofrece demo explícita y los tableros sin cobertura devuelven `state: empty` con razón auditable. |
| **God Object / Fat Controller** | Concentrar SQL, lógica estadística, contabilidad y rutas HTTP en un solo archivo. | **Mitigado**: 6 routers especializados (`health`, `auth`, `leads`, `dashboard`, `agent`, `finance`), fachadas de dominio (`AccountingFacade`, `StatsEnginePython`), repositorios y `SharedCache`. |
| **Golden Hammer Estadístico & Aritmética Float en Dinero** | Asumir normalidad ciega en precios mayoristas o usar `float` binario para facturas/contabilidad en COP. | **Mitigado**: Marco Dual Bifurcado (`Shapiro-Wilk` + `Levene`) en `StatsEnginePython`, `Theil-Sen`/`Huber` en `D1/D4/D8` y `Decimal`/`NUMERIC(18,2)` estricto en todo `src/finance/`. |
| **Hard Coding de Secretos y Conexiones** | Contraseñas, llaves JWT, tokens `dapi...` o credenciales GCP incrustadas en código. | **Mitigado**: Variables de entorno (`.env`), secretos GCP en `infra/gcp/secrets/` excluidos en `.gitignore` y validación estricta al arranque de Docker Compose. |

---

## 7. Stack Tecnológico Oficial de la Empresa (`v3.2.0`)

| Capa Arquitectónica | Tecnología / Librería | Versión | Justificación Técnica y de Negocio |
|---|---|---|---|
| **Gateway & Servidor Web** | Nginx Alpine (`keepalive 128`) | `1.27+` | Reverse proxy de alto rendimiento con reintentos upstream, compresión gzip, CSP estricta y rutas canónicas. |
| **Frontend & Visualización** | HTML5 + CSS3 OKLCH (*Bone & Emerald v2*) + ES6 + Plotly.js + GA4 | `2.35.2` | Cero overhead de frameworks pesados, Bento `3+2`, WCAG 2.2 AA, mapas GeoJSON DIVIPOLA, Sankey, modal CRM, WhatsApp y GA4 sin PII. |
| **API Backend** | Python + FastAPI + Uvicorn (4 workers) + Pydantic | `3.11+` / `0.115+` | Tipado estático estricto, 34 endpoints REST OpenAPI 3.1, 480 slots AnyIO y validación DTO. |
| **Caché Compartido Multi-Worker** | Redis Alpine (`SharedCache L1+L2`) | `7-alpine` / `redis 5+` | Caché compartido de `512 MB` (`allkeys-lru`), compresión `zlib` (>2 KB), *single-flight* y *circuit breaker* de `15s`. |
| **Seguridad & Identidad** | PyJWT + PBKDF2 (`600k` iter + HMAC cache) + Mailpit/SMTP | `2.9+` / `v1.33.1` | Autenticación stateless, verificación single-use SMTP (`no-reply@dagrobi.co`) y RBAC admin para `/api/v1/finance/*`. |
| **Cloud Lakehouse (Gold)** | Databricks SQL Warehouse + Unity Catalog | `agro_lakehouse.gold_star` | Procesamiento distribuido sobre 2,84 millones de registros certificados en 12 tablas/vistas; fuente exclusiva del pipeline Medallion. |
| **Base de Datos Transaccional** | PostgreSQL 16 (Local / **Google Cloud SQL** + Auth Proxy mTLS) + SQLAlchemy + Alembic | `16-alpine` / `2.0+` / `Proxy 2.14.1` | Integridad ACID para `identity`, `analytics` y **`finance`** (10 tablas PUC, triggers diferidos de Partida Doble, 4 vistas SQL, PITR en GCP). |
| **Ciencia de Datos & IA** | SciPy + scikit-learn + statsmodels + NumPy + Pandas | `1.13+` / `1.5+` | Pruebas de hipótesis bifurcadas, torneo de 5 regresores ML con validación cruzada y solver Simplex `HiGHS`. |
| **Calidad, Carga & CI/CD** | Pytest + Pytest-Cov + **Locust** + Ruff + Mypy + Docker Compose | `8.0+` / `2.47+` / `0.6+` | Pruebas unitarias (incl. contabilidad PUC y Databricks), pruebas de carga a 400 usuarios concurrentes, linting PEP 8 y despliegue reproducible. |
