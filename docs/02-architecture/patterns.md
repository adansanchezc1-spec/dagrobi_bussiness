# Catálogo de Patrones de Diseño (GoF / GRASP) y Registro de Decisiones de Arquitectura (ADRs)

**Proyecto**: DagroBI · AgroData Intelligence Platform (`AgroStatsApp` / `dagrobi-app`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `PLAN → DEVELOPMENT → OPERATIONS`  
**Skill Activa**: `02-architecture` & `05-maintenance`  
**Estándar**: SWEBOK v4 Cap. 2 · Gang of Four (GoF) · GRASP (Craig Larman) · ISO/IEC/IEEE 42010  

---

## 1. Catálogo de Patrones GoF Aplicados en `DagroBI · AgroStatsApp v3.2.0`

```mermaid
flowchart TD
    subgraph GOF ["Patrones Gang of Four (GoF) Implementados en DagroBI v3.2.0"]
        subgraph CREATIONAL ["1. Creacionales"]
            C1["Factory Method · DatabricksConfig.from_env() y resolve_tax_strategy()"]
            C2["Singleton (Por Proceso) · shared_cache (SharedCache) y DataMasterAgentPython"]
        end

        subgraph STRUCTURAL ["2. Estructurales"]
            S1["Adapter · databricks_client.py (Thrift vs. REST API) y analytics_repository.py"]
            S2["Facade · StatsEnginePython (Ciencia de Datos) y AccountingFacade (ERP PUC ACID)"]
            S3["Proxy / Cache · SharedCache (L1 + Redis 7 L2 zlib + Single-Flight + Circuit Breaker)"]
            S4["Repository · ReferenceAnalyticsRepository e identity_repository.py"]
        end

        subgraph BEHAVIORAL ["3. Comportamiento"]
            B1["Strategy · TaxStrategy (IVA/Exento), Bifurcacion Estadistica y Torneo 5 Regresores ML"]
            B2["Template Method · Bucle Cognitivo ReAct (THOUGHT -> ACTION -> OBSERVATION)"]
            B3["Command · AgentToolRequest (/api/v1/agent/tools/execute) encapsula invocaciones"]
        end
    end

    C1 & C2 --> S1 & S2 & S3 & S4
    S1 & S2 & S3 & S4 --> B1 & B2 & B3
```

### 1.1 Matriz de Trazabilidad de Patrones GoF

| Patrón GoF | Categoría | Ubicación en el Código (`AgroStatsApp v3.2.0`) | Problema de Diseño que Resuelve | Implementación Concreta |
|---|---|---|---|---|
| **Strategy** | Comportamiento | `src/finance/tax_engine.py`, `src/dataops/storage/databricks_client.py`, `src/chatbot_agent/stats_engine.py`, `src/dataops/analytics/forecasting.py` | Intercambiar reglas tributarias colombianas, transporte SQL, rutas estadísticas o regresores ML en tiempo de ejecución. | 1) `TaxStrategy` (`StandardVatTaxStrategy` 19% IVA + retenciones vs. `ExemptTaxStrategy`) en `Decimal` exacto.<br/>2) `databricks_client.py`: alterna driver nativo vs. SQL Statement Execution REST API.<br/>3) `StatsEnginePython`: Student t, Welch t o Mann-Whitney U según Shapiro-Wilk/Levene.<br/>4) `forecasting.py`: torneo de 5 regresores ML + Stacking. |
| **Adapter** | Estructural | `src/dataops/storage/analytics_repository.py` (`_exec_rows`), `src/dataops/storage/databricks_client.py` | Incompatibilidad de dialectos SQL entre PostgreSQL y Databricks Spark SQL, y ausencia opcional de drivers binarios C/Thrift. | `_exec_rows()` adapta SQL parametrizado y normaliza tipos; `databricks_client.py` cae transparentemente a REST API con `HTTPAdapter` keep-alive de 64 sockets. |
| **Facade** | Estructural | `src/finance/accounting_service.py` (`AccountingFacade`), `src/chatbot_agent/stats_engine.py` (`StatsEnginePython`) | Coordinar múltiples subsistemas complejos (CRM + Facturación + Impuestos + Cartera + Libro Diario PUC ACID; o SciPy + scikit-learn + HiGHS). | `AccountingFacade` orquesta atómicamente clientes, facturas, pagos, gastos y asientos contables balanceados; `StatsEnginePython` expone 4 métodos JSON-serializables de alto nivel. |
| **Proxy / Circuit Breaker** | Estructural / Resiliencia | `src/api/cache.py` (`SharedCache`), `src/api/security/passwords.py` | Evitar estampidas de consultas (*cache stampede*) hacia Databricks/ML y tormentas de CPU en `PBKDF2` bajo 400 usuarios concurrentes. | `SharedCache.get_or_compute()` interpone `L1` + `Redis 7 L2` (`zlib` >2 KB) + locks *single-flight* por clave + *circuit breaker* de `15s` hacia `memory-l1`. |
| **Repository** | Estructural / DDD | `src/dataops/storage/analytics_repository.py`, `src/api/repositories/identity_repository.py` | Desacoplar controladores FastAPI de consultas SQL sobre `agro_lakehouse.gold_star` e `identity.*`. | `ReferenceAnalyticsRepository` encapsula `D1–D8` y `OLAP` devolviendo contratos `DashboardView` con metadatos de procedencia y calidad. |
| **Factory Method** | Creacional | `src/dataops/storage/databricks_client.py` (`DatabricksConfig.from_env()`), `src/finance/tax_engine.py` (`resolve_tax_strategy()`) | Construcción consistente y validada de configuraciones inmutables y estrategias fiscales según régimen tributario. | `DatabricksConfig.from_env()` produce un `@dataclass(frozen=True)`; `resolve_tax_strategy()` resuelve `StandardVatTaxStrategy` o `ExemptTaxStrategy`. |
| **Template Method** | Comportamiento | Bucle ReAct (`src/chatbot_agent/agent.py`) | Garantizar el orden invariante `THOUGHT → ACTION → OBSERVATION` en toda respuesta cognitiva verificable. | Estructura fija de razonamiento que delega únicamente la consulta SQL y la herramienta matemática según la intención extraída. |
| **Command** | Comportamiento | `src/api/routers/agent_router.py` (`AgentToolRequest` $\to$ `_agent.execute_tool`) | Encapsular la invocación de herramientas estadísticas/optimización como objeto validado auditable vía REST. | `POST /api/v1/agent/tools/execute` despacha comandos tipados al motor matemático con manejo uniforme de errores. |

---

## 2. Catálogo de Patrones GRASP Aplicados

| Patrón GRASP | Ubicación en el Código | Aplicación y Beneficio Arquitectónico |
|---|---|---|
| **Information Expert** | `ReferenceAnalyticsRepository`, `DatabricksConfig`, `StatsEnginePython` | La responsabilidad de construir agregados analíticos reside en el repositorio que conoce el esquema estrella; la verificación de configuración (`is_configured`) reside en `DatabricksConfig`; el cálculo de tamaños del efecto (Cohen's $d$, Hedges' $g$, Cliff's $\delta$) reside en `StatsEnginePython`. |
| **Controller** | `auth_router.py`, `dashboard_router.py`, `agent_router.py` | Los routers de FastAPI actúan exclusivamente como controladores de fachada para eventos HTTP: validan DTOs de entrada con Pydantic, delegan el trabajo al dominio/repositorio y traducen excepciones de dominio a códigos HTTP (`400`, `401`, `403`, `404`, `409`, `422`, `502`, `503`). |
| **Low Coupling & High Cohesion** | Separación entre `app/landing`, `app/dash`, `src/api`, `src/chatbot_agent` y `src/dataops` | Cada paquete tiene una única razón de existir: `src/chatbot_agent` no importa nada de `src/api`; `src/dataops/analytics/forecasting.py` opera únicamente sobre listas de períodos y valores numéricos sin depender de SQLAlchemy ni de FastAPI. |
| **Pure Fabrication** | `jwt_handler.py`, `passwords.py`, `databricks_client.py` | Clases e infraestructura técnica que no representan entidades del dominio agroindustrial (como Municipio o Cultivo), creadas específicamente para mantener limpio el modelo de dominio y preservar alta cohesión. |
| **Protected Variations** | Envoltorio de contrato `DashboardView` y adaptador `databricks_client.py` | Protege al frontend (`plotly_renderers.js`) frente a cambios en los nombres de tablas o motores de base de datos, y protege al repositorio frente a la ausencia de drivers binarios mediante el fallback automático a la API REST de Databricks. |

---

## 3. Architecture Decision Records (ADRs) Consolidados

### ADR-001: Publicación Gobernada según Cadencia Oficial y Política de Cero Datos Ficticios
- **Fecha**: `2026-11-10` (Actualizado `2026-11-25`)
- **Estado**: **Aceptado y Vigente**
- **Contexto**: Las fuentes públicas agropecuarias de Colombia (DANE SIPSA, UPRA EVA, IDEAM, DANE CSAA) tienen cadencias heterogéneas (diaria, semanal, mensual, semestral o anual) y sus servidores pueden presentar intermitencias o retrasos de publicación.
- **Decisión**:
  1. Toda respuesta analítica (`DashboardView`, `OLAPView`) incluye un bloque `meta` obligatorio con `source`, `period`, `extracted_at`, `published_at`, `revision_status`, `unit` y `quality_status`.
  2. Una extracción reciente nunca convierte un período histórico en dato de tiempo real.
  3. Si una corrida de extracción falla, el worker registra el fallo en `analytics.source_runs` y conserva intacta la última carga válida verificada. Queda estrictamente prohibido generar datos sintéticos de respaldo.
- **Consecuencias**:
  - *Positivas*: Confianza ejecutiva total, cumplimiento de auditoría DAMA-DMBOK 2 e ISO/IEC 25012.
  - *Trade-offs*: Los tableros cuya fuente oficial aún no tenga cobertura para un filtro específico se muestran honestamente en estado `empty` o `partial`.

---

### ADR-002: Verificación Obligatoria de Propiedad de Correo Corporativo y Autenticación JWT
- **Fecha**: `2026-11-10`
- **Estado**: **Aceptado y Vigente**
- **Contexto**: Como plataforma B2B, DagroBI requiere asegurar que las cuentas registradas pertenezcan a correos reales bajo control de la empresa solicitante antes de conceder acceso a los endpoints autenticados `/api/v1/dashboards/*` y `/api/v1/agent/*`.
- **Decisión**:
  1. `POST /api/v1/auth/register` crea la empresa con `email_verified = False`, emite un token aleatorio de un solo uso con vigencia de 24 horas (persistiendo únicamente su hash en BD) y lo envía vía SMTP. Si el envío SMTP falla, se revierte la transacción (`session.rollback()`).
  2. `POST /api/v1/auth/verify` consume el token por única vez y activa la cuenta.
  3. `POST /api/v1/auth/login` exige `email_verified == True`, valida la contraseña con `PBKDF2-HMAC-SHA256` y emite un Bearer JWT sin estado con TTL de 60 minutos.
- **Consecuencias**:
  - *Positivas*: Mitiga registros falsos, enumeración y abuso de API; elimina sesiones huérfanas ante caída de SMTP.
  - *Trade-offs*: Requiere un servidor SMTP operativo (Mailpit en desarrollo local, proveedor SMTP con STARTTLS en producción).

---

### ADR-003: Rutas Canónicas de Aplicación y Sistema de Diseño Perceptual OKLCH Compartido
- **Fecha**: `2026-11-10` (Actualizado `2026-11-25`)
- **Estado**: **Aceptado y Vigente**
- **Contexto**: Existían iteraciones previas de interfaz que podían generar confusión de rutas o inconsistencias visuales entre el portal comercial y la suite analítica privada.
- **Decisión**:
  1. Establecer `app/landing/` como única ruta canónica para el portal público (`/`, `/login`, `/register`) y `app/dash/` para la suite privada (`/dashboard`). Nginx bloquea cualquier copia legacy.
  2. Unificar el sistema visual mediante `app/landing/assets/css/design_tokens.css` basado en el espacio de color perceptual **OKLCH** (`Pergamino #FAFAF7`, `Bosque Profundo #0A2317`, `Esmeralda #186436`, `Ámbar #B45309`, `Azul #1D5FA8`), cumpliendo **ISO 9241-210** y **WCAG 2.2 AA**.
- **Consecuencias**:
  - *Positivas*: Coherencia visual absoluta, baja carga cognitiva, seguridad para usuarios con daltonismo y mantenimiento CSS centralizado.

---

### ADR-004: Arquitectura Híbrida Lakehouse con Databricks SQL (`agro_lakehouse.gold_star`) y Fallback Transparente
- **Fecha**: `2026-11-19`
- **Estado**: **Aceptado y Vigente**
- **Contexto**: El volumen nacional certificado de microdatos agroindustriales alcanzó **2.842.625 registros** en 12 tablas y vistas del esquema estrella, requiriendo cómputo analítico escalable en la nube sin perder la capacidad de operar en entornos sin drivers binarios C/Thrift.
- **Decisión**:
  1. Integrar el catálogo Unity Catalog `agro_lakehouse.gold_star` sobre el SQL Warehouse `34dd3bbc3113d516` (`dbc-3f97d9a3-1cce.cloud.databricks.com`).
  2. Implementar `databricks_client.py` con soporte dual: conector nativo `databricks-sql-connector` cuando está instalado y fallback automático transparente al endpoint oficial `SQL Statement Execution REST API (/api/2.0/sql/statements/)`.
  3. Adaptar `ReferenceAnalyticsRepository` y `DataMasterAgentPython` para consultar directamente las 12 tablas/vistas de `agro_lakehouse.gold_star`.
- **Consecuencias**:
  - *Positivas*: Acceso en tiempo real a los 2,84M de registros desde los tableros `D1–D8`, el explorador `OLAP` y el agente `DataMaster-AI`, sin dependencia obligatoria de compiladores locales.

---

### ADR-005: Marco Estadístico Dual Bifurcado y Torneo Machine Learning con Backtest Fuera de Muestra
- **Fecha**: `2026-11-24`
- **Estado**: **Aceptado y Vigente**
- **Contexto**: Las series agropecuarias colombianas presentan asimetría, heterocedasticidad y choques extremos (sequías, heladas, bloqueos logísticos) que invalidan los supuestos gaussianos clásicos y hacen que un único modelo lineal falle en pronóstico.
- **Decisión**:
  1. En inferencia estadística (`StatsEnginePython.execute_hypothesis_test`), evaluar siempre normalidad (**Shapiro-Wilk**) y homocedasticidad (**Levene**) con $\alpha = 0.05$ antes de elegir la prueba: ruta paramétrica (**Student t** o **Welch t** + **Cohen's $d$ / Hedges' $g$**) o ruta no paramétrica (**Mann-Whitney U** + **Cliff's $\delta$ / Correlación Rango-Biserial**).
  2. En pronóstico de series de precios (`forecasting.py` para `D8` y `DataMaster-AI`), ejecutar un **torneo competitivo fuera de muestra** entre 5 regresores de `scikit-learn` (`RandomForestRegressor`, `GradientBoostingRegressor`, `Ridge + Fourier`, `HuberRegressor / TheilSenRegressor` y `Ensemble Stacking`) sobre una matriz supervisada de 15 características temporales.
- **Consecuencias**:
  - *Positivas*: Protección matemática contra falsos positivos y selección empírica del modelo predictivo con menor error de generalización (`RMSE`/`WAPE`).

---

### ADR-006: Purga de Código Legacy (*Lava Flow*) y Separación Estricta Databricks vs. App Consumidora Gold (`v3.2.0`)
- **Fecha**: `2026-12-02`
- **Estado**: **Aceptado y Ejecutado** (`docs/05-maintenance/refactoring-log.md` en `AgroStatsApp`)
- **Contexto**: Tras una auditoría del grafo de importaciones AST desde los puntos de entrada productivos (`src/api/main.py`, `migrations/`, `locustfile.py`), se detectaron múltiples paquetes heredados de ingesta local, constructores de notebooks y un contenedor `worker` que duplicaban responsabilidades ya delegadas al pipeline de Databricks Lakehouse, arrastrando dependencias pesadas (`zeep`, `PyYAML`, `duckdb`, `pypdf`, `matplotlib`, `missingno`).
- **Decisión**:
  1. Eliminar todos los módulos legacy no importados en producción (`src/ingestion/`, `src/imputer/`, `src/cleaning/`, `src/lakehouse/`, `src/modeling/`, `src/validation/`, `src/visualization/`, `src/governance/`, `src/database/`, `src/core/`, `src/notebook_code/`, `config/sources.yaml`, `run_pipeline.py`, `worker` en `docker-compose.yml`).
  2. Establecer como frontera arquitectónica definitiva que **la ingesta primaria desde APIs gubernamentales y los notebooks analíticos residen exclusivamente en Databricks**, mientras la aplicación web/API consume únicamente `agro_lakehouse.gold_star` y PostgreSQL transaccional.
- **Consecuencias**:
  - *Positivas*: Repositorio liviano, imágenes Docker más rápidas, menor superficie de vulnerabilidades y cero confusión entre pipelines batch y API en tiempo real.

---

### ADR-007: Caché Compartido Multinivel (`L1 + Redis 7 L2`) y Hardening para 400 Usuarios Concurrentes
- **Fecha**: `2026-12-02`
- **Estado**: **Aceptado y Verificado en Carga (Locust 2.47.0)**
- **Contexto**: Las pruebas de carga iniciales a 400 usuarios concurrentes con 1 worker y sin caché compartido evidenciaron `57.92%` de fallos HTTP, inanición del threadpool (`40 threads`), agotamiento del pool PostgreSQL (`15` conexiones), tormenta de CPU en `PBKDF2` (`600k` iteraciones) y estampidas repetidas hacia Databricks y `scikit-learn`.
- **Decisión**:
  1. Crear `src/api/cache.py` (`SharedCache`) unificando `L1` local acotado (`128` entradas, tope `30s`) + **`Redis 7 Alpine` L2 compartido (`512 MB`, `allkeys-lru`)** con compresión `zlib` ($\ge 2\text{ KB}$), locks *single-flight* por clave y *circuit breaker* de `15s` hacia `memory-l1`.
  2. Escalar `api` a **4 workers Uvicorn** (`120` tokens AnyIO/worker = `480` slots), pool PostgreSQL `20+30`/worker (`max_connections=300`), Nginx `keepalive 128` y caché efímero firmado con HMAC por proceso + *single-flight* en `passwords.py`.
- **Consecuencias**:
  - *Positivas*: Reducción de fallos de `57.92%` a `0.00%` (30s) / `1.25%` (60s), latencia mediana `14–56 ms` y throughput útil `102–176 req/s` con huella estable de `~1.46 GiB`.

---

### ADR-008: Esquema Relacional `finance` (PUC Colombia / Partida Doble Diferida) y Soporte Google Cloud SQL PostgreSQL 16
- **Fecha**: `2026-12-01`
- **Estado**: **Aceptado y Desplegado** (`migrations/versions/0006_clients_finance_accounting.py`)
- **Contexto**: DagroBI requería capturar en vivo las solicitudes comerciales B2B desde el portal v2 y administrar clientes (NIT DIAN), contratos, facturación electrónica, recaudos, gastos FinOps (GCP/Databricks) y estados financieros bajo normativa colombiana sin depender de hojas de cálculo desconectadas.
- **Decisión**:
  1. Crear el esquema PostgreSQL `finance` con 10 tablas, aritmética monetaria estricta `NUMERIC(18,2)` (`Decimal`), catálogo semilla de 36 cuentas **PUC Colombia** (`Decreto 2650 / NIIF PyMEs`), 2 *Constraint Triggers* diferidos (`DEFERRABLE INITIALLY DEFERRED`) que impiden confirmar asientos descuadrados y 4 vistas analíticas SQL.
  2. Proveer el override productivo `infra/docker-compose.gcp.yml` con **Cloud SQL Auth Proxy v2.14.1 (mTLS)** y scripts PowerShell para aprovisionar **Google Cloud SQL PostgreSQL 16** en región `us-east1` con backups diarios y PITR.
- **Consecuencias**:
  - *Positivas*: Trazabilidad financiera y tributaria auditable de extremo a extremo, RBAC estricto (`require_finance_admin`) y portabilidad inmediata de Docker local a GCP.
