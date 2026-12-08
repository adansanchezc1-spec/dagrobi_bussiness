# Especificación de Casos de Uso por Entidad y Diagramas de Comportamiento · DagroBI · AgroStatsApp 3.2

**Proyecto**: DagroBI · AgroData Intelligence Platform (`AgroStatsApp` / `dagrobi-app`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `PLAN`  
**Skill Activa**: `01-requirements`  
**Estándar**: IEEE 830 / ISO/IEC/IEEE 29148 · OMG UML 2.5.1  

---

## 1. Diagrama General de Casos de Uso del Sistema (UML Mermaid)

```mermaid
flowchart LR
    subgraph ACTORES_PRIMARIOS ["Actores Primarios (Clientes B2B y Usuarios)"]
        Visitor(["Prospecto Empresarial (Visitante B2B)"])
        CompanyUser(["Analista / Ejecutivo de Empresa Verificada"])
        AdminUser(["Administrador DagroBI (statsfirmco@gmail.com)"])
    end

    subgraph SISTEMA ["Sistema DagroBI · AgroStatsApp v3.2.0 (Plataforma B2B, Lakehouse y ERP PUC)"]
        subgraph MOD_AUTH ["1. Dominio de Identidad, Portal v2 y CRM Leads"]
            UC1["UC-001: Explorar Portal v2 (Bento 3+2, Testimonios, WhatsApp, GA4)"]
            UC2["UC-002: Registrar Empresa y Emitir Token Single-Use SMTP"]
            UC3["UC-003: Verificar Propiedad de Correo Corporativo"]
            UC4["UC-004: Autenticar Sesion y Emitir Bearer JWT (Cache PBKDF2)"]
            UC13["UC-013: Registrar Solicitud Comercial CRM (Modal -> DBI-REQ)"]
        end

        subgraph MOD_BI ["2. Dominio Analitico D1-D8 y OLAP (Redis L2)"]
            UC5["UC-005: Consultar Estado de Fuentes y Filtros DIVIPOLA"]
            UC6["UC-006: Analizar Tableros Ejecutivos D1-D7"]
            UC7["UC-007: Ejecutar Torneo ML y Pronostico 12 Meses en D8"]
            UC8["UC-008: Auditar Microdatos en OLAP y Exportar CSV Sanitizado"]
        end

        subgraph MOD_AI ["3. Dominio Cognitivo DataMaster-AI"]
            UC9["UC-009: Activar Demo Gratuita o Acceso Admin DataMaster-AI"]
            UC10["UC-010: Ejecutar Consulta ReAct, Pruebas Bifurcadas y Simplex"]
        end

        subgraph MOD_DATAOPS ["4. Dominio Lakehouse, Cache y Finanzas PUC"]
            UC11["UC-011: Gobernar Pipeline Medallion en Databricks Lakehouse"]
            UC12["UC-012: Consultar Gold Star con Cache Multinivel L1 + Redis 7 L2"]
            UC14["UC-014: Gestionar Clientes NIT DIAN, Facturacion, FinOps y Contabilidad PUC"]
        end
    end

    subgraph ACTORES_SECUNDARIOS ["Actores Secundarios (Sistemas Externos)"]
        SMTP(["Servidor SMTP / Mailpit"])
        DBX(["Databricks SQL Warehouse (34dd3bbc3113d516)"])
        REDIS(["Redis 7 Alpine (Cache L2 Comprimido)"])
        PGSQL(["PostgreSQL 16 / Google Cloud SQL"])
    end

    Visitor --> UC1 & UC2 & UC3 & UC13
    CompanyUser --> UC4 & UC5 & UC6 & UC7 & UC8 & UC9 & UC10
    AdminUser --> UC4 & UC10 & UC11 & UC12 & UC14

    UC2 --> SMTP
    UC13 & UC14 --> PGSQL
    UC6 & UC7 & UC8 & UC10 -.->|"include"| UC12
    UC12 --> REDIS & DBX
    UC11 --> DBX
```

---

## 2. Catálogo Detallado de Casos de Uso por Entidad (`UC-001` a `UC-014`)

### 2.1 Entidad: `Company` & `EmailVerificationToken` (Esquema `identity`)

#### `UC-001`: Explorar Catálogo Corporativo de Cinco Servicios y Portal B2B
- **Actor Principal**: Prospecto Empresarial (`Visitor`).
- **Precondición**: El gateway Nginx y el contenedor `web` están activos en el puerto `8080`.
- **Flujo Principal**:
  1. El visitante accede a `GET /`.
  2. El sistema presenta la propuesta de valor agroindustrial, los indicadores de cobertura de fuentes oficiales (Abastecimiento, Precios Mayoristas, Insumos) y las 5 líneas de servicio B2B (`S1` a `S5`).
  3. El visitante inspecciona la sección del Agente Cognitivo `DataMaster-AI` y selecciona *"Crear cuenta"* (`/register`) o *"Iniciar sesión"* (`/login`).
- **Postcondición**: El prospecto comprende el alcance B2B (y sus límites explícitos) e inicia su proceso de onboarding.
- **Requerimientos relacionados**: `RF-001`, `RNF-009`, `R-001`.

#### `UC-002`: Registrar Empresa y Emitir Token de Verificación de Un Solo Uso
- **Actor Principal**: Prospecto Empresarial (`Visitor`).
- **Actor Secundario**: Servidor SMTP / Mailpit.
- **Precondición**: El correo corporativo no está registrado previamente en `identity.companies`.
- **Flujo Principal**:
  1. El visitante completa el formulario en `/register` con `legal_name`, `corporate_email`, `password`, `monthly_volume_tons` y `operation_type`.
  2. El cliente envía `POST /api/v1/auth/register`.
  3. El sistema deriva el hash `PBKDF2-HMAC-SHA256` de la contraseña, crea el registro `Company` con `email_verified = False` y genera un token aleatorio de un solo uso con hash SHA-256 y expiración a 24 horas en `identity.email_verification_tokens`.
  4. El sistema envía el correo de confirmación vía SMTP con el enlace `/verify?token=<raw_token>` y ejecuta `session.commit()`.
  5. El sistema responde `HTTP 202 Accepted`.
- **Flujo Alternativo (`FA-2A` · Correo Duplicado)**: Si `corporate_email` ya existe, captura `IntegrityError`, ejecuta `session.rollback()` y devuelve `HTTP 409 Conflict`.
- **Flujo Alternativo (`FA-2B` · Fallo de Servidor SMTP)**: Si el despacho SMTP lanza excepción o no está configurado, ejecuta `session.rollback()` (no deja la cuenta bloqueada a mitad de registro) y devuelve `HTTP 503 Service Unavailable`.
- **Postcondición**: Cuenta creada en estado pendiente (`pending_verification`) y correo entregado.
- **Requerimientos relacionados**: `RF-002`, `RF-003`, `RF-004`, `RNF-003`.

#### `UC-003`: Verificar Propiedad de Correo Corporativo
- **Actor Principal**: Prospecto Empresarial (`Visitor`).
- **Precondición**: Existe un token activo no consumido y no expirado en `identity.email_verification_tokens`.
- **Flujo Principal**:
  1. El usuario abre el enlace recibido por correo y el cliente invoca `POST /api/v1/auth/verify` con `{"token": "..."}`.
  2. El sistema calcula el hash del token recibido, localiza el registro vigente, marca `consumed_at = now()` y actualiza `company.email_verified = True`.
  3. El sistema confirma la transacción (`session.commit()`) y devuelve `HTTP 200 OK` (`{"status": "verified"}`).
- **Flujo Alternativo (`FA-3A` · Token Inválido, Consumido o Vencido)**: El sistema ejecuta `session.rollback()` y devuelve `HTTP 400 Bad Request`.
- **Postcondición**: La cuenta empresarial queda habilitada (`verified`) para autenticarse.
- **Requerimientos relacionados**: `RF-005`, `RNF-004`.

#### `UC-004`: Autenticar Sesión Corporativa y Emitir Bearer JWT
- **Actor Principal**: Analista / Ejecutivo de Empresa Verificada (`CompanyUser`).
- **Precondición**: La empresa tiene `email_verified == True`.
- **Flujo Principal**:
  1. El usuario ingresa `corporate_email` y `password` en `/login` (`POST /api/v1/auth/login`).
  2. El sistema recupera la empresa, verifica el hash PBKDF2 en tiempo constante (`hmac.compare_digest`) y comprueba `email_verified == True`.
  3. El sistema firma un token JWT con claims `sub` (`company.id`), `email` (`corporate_email`) y `exp` (`60 minutos`).
  4. El cliente almacena el token y redirige a `/dashboard`.
- **Flujo Alternativo (`FA-4A` · Credenciales Inválidas)**: Devuelve `HTTP 401 Unauthorized`.
- **Flujo Alternativo (`FA-4B` · Correo No Verificado)**: Devuelve `HTTP 403 Forbidden` (*"Confirma tu correo antes de iniciar sesión"*).
- **Postcondición**: Sesión autenticada activa para consumir `/api/v1/dashboards/*` y `/api/v1/agent/*`.
- **Requerimientos relacionados**: `RF-006`, `RF-007`, `RNF-004`.

---

### 2.2 Entidad: `ReferenceAnalyticsRepository` & Tablas de Hechos Gold (`D1–D8` y `OLAP`)

#### `UC-005`: Consultar Estado de Fuentes y Sincronizar Filtros Territoriales DIVIPOLA
- **Actor Principal**: Usuario Corporativo Autenticado (`CompanyUser`).
- **Precondición**: El usuario porta un Bearer JWT válido.
- **Flujo Principal**:
  1. Al cargar `/dashboard`, el frontend invoca `GET /api/v1/dashboards/status` y `GET /api/v1/dashboards/filters?dashboard_id=d1`.
  2. `ReferenceAnalyticsRepository` detecta si existe importación local o conexión activa a Databricks SQL (`agro_lakehouse.gold_star`) y retorna el estado de cada vista (`available` o `empty`) junto con su tabla fuente y conteo de registros.
  3. El usuario selecciona un departamento DIVIPOLA (ej. `05` Antioquia) o un cultivo (ej. `Aguacate`), y el sistema recarga dinámicamente la lista de municipios y variedades asociadas.
- **Postcondición**: Barra de filtros y chips de contexto sincronizados con el catálogo oficial DIVIPOLA.
- **Requerimientos relacionados**: `RF-008`, `RF-009`, `R-004`.

#### `UC-006`: Analizar Tableros Ejecutivos `D1` a `D7`
- **Actor Principal**: Usuario Corporativo Autenticado (`CompanyUser`).
- **Precondición**: Sesión JWT activa; tablero seleccionado entre `D1` y `D7`.
- **Flujo Principal**:
  1. El usuario selecciona una pestaña (`D1` Oferta, `D2` Territorio, `D3` Abastecimiento, `D4` Precios/Arbitraje, `D5` Riesgo Climático, `D6` Canasta Insumos, `D7` Valor Agregado).
  2. El frontend solicita `GET /api/v1/dashboards/{dashboard_id}` pasando los parámetros de filtrado (`period_from`, `period_to`, `territory_level`, `department_code`, `municipality_code`, `crop`, `variety`, `plaza`, `include_imputed`).
  3. `ReferenceAnalyticsRepository` ejecuta la consulta agregada parametrizada sobre `agro_lakehouse.gold_star` (o esquema `reference`) y devuelve el contrato estandarizado `DashboardView` con `state`, `reason`, `meta` (fuente, período, unidad, cobertura, calidad) y `data` (series, KPIs, rankings).
  4. `plotly_renderers.js` valida el esquema recibido y renderiza el gráfico interactivo con paleta institucional OKLCH.
- **Flujo Alternativo (`FA-6A` · Subconjunto Sin Datos)**: Si el filtro elegido no arroja filas, el backend devuelve `state: "empty"` con una explicación clara (`reason`) y el frontend despliega el estado vacío informativo sin inventar trazos ni ceros artificiales.
- **Postcondición**: Visualización ejecutiva renderizada con procedencia, período y advertencias metodológicas visibles.
- **Requerimientos relacionados**: `RF-010` a `RF-016`, `RNF-001`, `RNF-009`, `RNF-010`.

#### `UC-007`: Ejecutar Torneo Machine Learning y Pronóstico a 12 Meses en Tablero `D8`
- **Actor Principal**: Usuario Corporativo Autenticado (`CompanyUser`).
- **Precondición**: Selección de serie de precios en `D8` (`GET /api/v1/dashboards/d8`).
- **Flujo Principal**:
  1. El repositorio extrae la serie histórica mensual de `fact_mercadeo_precios` para el cultivo y plaza seleccionados.
  2. El motor `forecast_with_sklearn_ml` (`src/dataops/analytics/forecasting.py`) verifica que existan al menos 8 observaciones mensuales positivas, construye la matriz supervisada $(X, y)$ de **15 features** (retardos $L_1, L_2, L_3, L_6, L_{12}$, medias/desviaciones móviles de 3 y 6 meses, momentum, armónicos de Fourier $\sin/\cos$ y tendencia).
  3. El motor entrena y evalúa mediante backtest recursivo fuera de muestra a 5 estimadores: `RandomForestRegressor`, `GradientBoostingRegressor`, `Ridge + RobustScaler`, `HuberRegressor / TheilSenRegressor` y `Ensemble Stacking` (ponderado por el inverso del RMSE).
  4. El sistema selecciona el modelo campeón con menor RMSE/WAPE en backtest, proyecta 12 meses hacia adelante con bandas de confianza al 95% y devuelve la tabla comparativa del torneo ML.
- **Flujo Alternativo (`FA-7A` · Serie Insuficiente $< 8$ meses)**: El motor retorna `state: "blocked"` explicando la restricción estadística (`R-006`).
- **Postcondición**: Pronóstico a 12 meses, curva de backtest y métricas de error (`RMSE`, `MAE`, `MAPE/WAPE`, $R^2$) visualizadas en `D8`.
- **Requerimientos relacionados**: `RF-017`, `RNF-008`, `R-006`.

#### `UC-008`: Auditar Microdatos en Explorador OLAP y Exportar CSV Sanitizado
- **Actor Principal**: Auditor de Datos / Analista B2B (`CompanyUser`).
- **Precondición**: Sesión JWT activa en pestaña `OLAP`.
- **Flujo Principal**:
  1. El usuario elige una de las 12 tablas del Lakehouse en `#matrix-source` (ej. `fact_abastecimiento` o `vw_directorio_b2b_insumos_ica`) y aplica filtros de período, código DIVIPOLA o búsqueda textual.
  2. El sistema consulta `GET /api/v1/dashboards/olap` y presenta la página solicitada junto con el conteo total de registros en el servidor.
  3. Cuando el usuario pulsa *"⬇ Exportar CSV completo"*, el navegador invoca `GET /api/v1/dashboards/olap/export.csv`.
  4. El servidor transmite en streaming bloques de 2.000 filas con BOM UTF-8 (`\ufeff`) y neutraliza cualquier celda potencialmente peligrosa (`=+-@\t\r`).
- **Postcondición**: Archivo `dagrobi_<dataset_id>.csv` descargado íntegramente y seguro para apertura en Excel.
- **Requerimientos relacionados**: `RF-018`, `RF-019`, `RNF-005`.

---

### 2.3 Entidad: `DataMasterAgentPython` & `StatsEnginePython` (Agente IA)

#### `UC-009`: Activar Demostración Gratuita o Acceso Administrador de `DataMaster-AI`
- **Actor Principal**: Ejecutivo / Administrador de Empresa Verificada (`CompanyUser` / `AdminUser`).
- **Precondición**: Empresa autenticada con JWT.
- **Flujo Principal**:
  1. El usuario accede a la pestaña `IA · Agente Chatbot`; el frontend consulta `GET /api/v1/agent/status`.
  2. Si la cuenta no está activa, el sistema presenta las capacidades del agente y habilita el inicio de demostración gratuita (`POST /api/v1/agent/demo-activate`), sin simular cobros ni pasarelas inexistentes (`POST /api/v1/agent/activate` retorna `HTTP 410 Gone`).
  3. El sistema registra el acceso `mode: "demo"` en `_ACTIVE_LICENSES` con marca temporal UTC y desbloquea la consola cognitiva ReAct.
- **Flujo Alternativo (`FA-9A` · Cuenta Administradora `statsfirmco@gmail.com`)**: `GET /api/v1/agent/status` reconoce el correo en `ADMIN_EMAILS` y otorga automáticamente la licencia permanente `ADMIN-FULL-ACCESS` (`mode: "admin"`).
- **Postcondición**: Consola de `DataMaster-AI` desbloqueada en modo demostración o administrador.
- **Requerimientos relacionados**: `RF-020`.

#### `UC-010`: Ejecutar Consulta Cognitiva ReAct, Pruebas Bifurcadas y Solver Simplex
- **Actor Principal**: Usuario Licenciado o Administrador (`CompanyUser` / `AdminUser`).
- **Actor Secundario**: Databricks SQL Warehouse (`agro_lakehouse.gold_star`).
- **Precondición**: Licencia `DataMaster-AI` activa.
- **Flujo Principal**:
  1. El usuario envía una consulta en lenguaje natural (`POST /api/v1/agent/chat`), por ejemplo: *"Compara estadísticamente los precios de Papa en Corabastos vs. Central Mayorista de Medellín y optimiza mi compra de insumos"*.
  2. El motor NLU (`src/chatbot_agent/agent.py`) extrae entidades (cultivos, departamentos, municipios, plazas, insumos, intención analítica) y fusiona el contexto con el historial multi-turno (`history`).
  3. **Fase `THOUGHT`**: El agente formula el plan analítico bajo CRISP-DM.
  4. **Fase `ACTION`**: El agente ejecuta consultas SQL parametrizadas en vivo sobre `agro_lakehouse.gold_star` y llama a `StatsEnginePython` (`execute_hypothesis_test`, `train_predictive_model` o `solve_linear_optimization` con Simplex `HiGHS`).
  5. **Fase `OBSERVATION`**: El agente recibe las filas reales, verifica normalidad (Shapiro-Wilk) y homocedasticidad (Levene), selecciona la ruta Paramétrica o No Paramétrica y sintetiza un informe ejecutivo en Markdown con tablas, métricas y recomendación de negocio.
- **Postcondición**: Respuesta estructurada con traza ReAct verificable, tablas de datos reales y opción de exportación Markdown.
- **Requerimientos relacionados**: `RF-021`, `RF-022`, `RNF-014`.

---

### 2.4 Entidad: `DatabricksClient`, `SharedCache` & `AccountingFacade` (Lakehouse, CRM y Finanzas PUC)

#### `UC-011`: Gobernar Pipeline Medallion Exclusivamente en Databricks Lakehouse
- **Actor Principal**: Equipo DataOps (`DO`) / Workflows de Databricks.
- **Actor Secundario**: Fuentes Oficiales (DANE SIPSA, UPRA EVA, IDEAM, ICA, DANE CSAA) y Databricks Unity Catalog.
- **Precondición**: Pipeline Medallion desplegado en el Workspace Databricks (`agro_lakehouse`).
- **Flujo Principal**:
  1. La ingesta primaria desde fuentes gubernamentales, la curaduría Silver (Rubin 1976, DIVIPOLA, imputación controlada) y los notebooks analíticos corren exclusivamente en Databricks (separados del repositorio web/API en `v3.2.0`, `ADR-006`).
  2. Databricks publica las 12 tablas y vistas certificadas en `agro_lakehouse.gold_star` (`2.842.625` filas) con versionado ACID Delta Lake.
- **Flujo Alternativo (`FA-11A` · Caída de Fuente Externa)**: El pipeline de Databricks conserva intacta la última versión Delta Lake válida en `gold_star` y evita publicar registros sintéticos.
- **Postcondición**: Capa Gold actualizada con linaje completo y cero código legacy de ingesta en la app web.
- **Requerimientos relacionados**: `RF-023`, `RF-024`, `RNF-007`.

#### `UC-012`: Consultar en Vivo el Lakehouse Databricks SQL con Caché Multinivel `L1 + Redis 7 L2`
- **Actor Principal**: `ReferenceAnalyticsRepository` / `DataMasterAgentPython` / `dashboard_router.py`.
- **Actor Secundario**: Redis 7 Alpine (`redis:6379`) y Databricks Cloud SQL Warehouse (`34dd3bbc3113d516`).
- **Precondición**: `DATABRICKS_TOKEN` configurado en `.env`.
- **Flujo Principal**:
  1. El consumidor solicita datos vía `shared_cache.get_or_compute(namespace, key, ttl, compute_fn)` (`src/api/cache.py`).
  2. El sistema busca primero en **L1** (memoria local acotada `128` entradas, tope `30s`) y luego en **L2** (**Redis 7** compartido entre los 4 workers Uvicorn con descompresión `zlib`).
  3. En caso de *cache miss*, un bloqueo **single-flight** permite que una única hebra invoque `query_agrostats_db` (driver nativo Thrift/Arrow o fallback REST API con *HTTPAdapter* keep-alive de 64 sockets), comprime payloads $\ge 2\text{ KB}$ y pobla L2/L1.
- **Flujo Alternativo (`FA-12A` · Redis Inaccesible)**: Se dispara el *circuit breaker* de `15s` y el sistema opera en degradación transparente `memory-l1` sin bloquear peticiones.
- **Postcondición**: Respuesta servida en `13–280 ms` en caché caliente soportando hasta **400 usuarios concurrentes**.
- **Requerimientos relacionados**: `RF-025`, `RNF-001`, `RNF-002`, `RNF-015`.

#### `UC-013`: Registrar Solicitud Comercial CRM desde Landing y Continuar por WhatsApp Business
- **Actor Principal**: Prospecto Empresarial (`Visitor`).
- **Actor Secundario**: PostgreSQL 16 / Google Cloud SQL (`finance.service_requests`) y WhatsApp Business.
- **Precondición**: Portal `/` cargado; `GET /api/v1/public/config` devuelve `ga4_measurement_id` y `whatsapp_number` si están configurados.
- **Flujo Principal**:
  1. El visitante abre el Modal Inteligente de Solicitud Comercial (`#service-request-dialog`) desde el Hero o tarjetas Bento de servicios (`S01`–`S05`, `diagnostico_b2b`, `demo_suite`, `datamaster_ai`).
  2. Completa nombre/cargo, empresa, correo corporativo, WhatsApp, línea de servicio y mensaje; el navegador envía `POST /api/v1/leads/request`.
  3. `AccountingFacade.create_service_request()` persiste el lead en `finance.service_requests` con estado `nuevo` y código único `DBI-REQ-XXXXXXXX`.
  4. La UI muestra el radicado generado (`HTTP 201`) y ofrece el botón de continuidad directa a WhatsApp Business (registrando evento sin PII en GA4).
- **Postcondición**: Solicitud comercial persistida en BD corporativa lista para seguimiento en `GET /api/v1/finance/leads`.
- **Requerimientos relacionados**: `RF-026`, `RNF-018`.

#### `UC-014`: Gestionar Clientes B2B, Facturación DIAN, Gastos FinOps y Contabilidad por Partida Doble PUC
- **Actor Principal**: Administrador Financiero DagroBI (`AdminUser` — `statsfirmco@gmail.com`).
- **Actor Secundario**: PostgreSQL 16 / Google Cloud SQL (`schema finance`, migración `0006`).
- **Precondición**: Bearer JWT válido perteneciente a `ADMIN_EMAILS` (`require_finance_admin`).
- **Flujo Principal**:
  1. El administrador inicializa idempotentemente las 36 cuentas del Plan Único de Cuentas (`POST /api/v1/finance/puc/seed`) y registra clientes B2B (`POST /api/v1/finance/clients`), calculando automáticamente el dígito de verificación NIT DIAN módulo-11.
  2. Registra contratos (`POST /api/v1/finance/contracts`), emite facturas electrónicas (`POST /api/v1/finance/invoices`), aplica recaudos (`POST /api/v1/finance/invoices/{id}/payments`) o registra gastos FinOps (`POST /api/v1/finance/expenses`).
  3. `AccountingFacade` selecciona la estrategia tributaria (`StandardVatTaxStrategy` 19% IVA o `ExemptTaxStrategy`) en `Decimal` exacto y genera automáticamente el asiento contable balanceado en `finance.journal_entries` y `finance.journal_entry_lines`.
  4. Al hacer `commit()`, el *Constraint Trigger* diferido `trg_journal_entries_balanced` valida que $\sum\text{Débito} = \sum\text{Crédito} > 0$.
  5. El administrador consulta KPIs ejecutivos (`GET /api/v1/finance/summary`) y los 4 estados financieros (`GET /api/v1/finance/reports/{trial-balance|income-statement|cash-flow|ar-aging}`).
- **Flujo Alternativo (`FA-14A` · Usuario No Administrador)**: `require_finance_admin` rechaza con `HTTP 403 Forbidden`.
- **Flujo Alternativo (`FA-14B` · Asiento Descuadrado)**: `validate_double_entry()` y el trigger PostgreSQL rechazan la transacción con `HTTP 400` / rollback ACID.
- **Postcondición**: Libros auxiliares, cartera y estados financieros PUC actualizados de forma atómica.
- **Requerimientos relacionados**: `RF-027`, `RF-028`, `RF-029`, `RF-030`, `RNF-004`, `RNF-006`.

---

## 3. Diagrama de Actividad UML — Flujo Principal End-to-End del Usuario B2B

```mermaid
flowchart TD
    Start(["Inicio: Empresa B2B visita DagroBI"]) --> Visit["Explorar Portal Corporativo y 5 Servicios B2B"]
    Visit --> HasAccount{"Tiene cuenta corporativa?"}
    
    HasAccount -->|"No"| Reg["Completar Registro B2B: Razon Social, Correo, Volumen Ton, Operacion"]
    Reg --> CheckSMTP{"Envio SMTP Exitoso?"}
    CheckSMTP -->|"No"| Rollback["Rollback Transaccional · HTTP 503: Reintentar mas tarde"]
    Rollback --> Reg
    CheckSMTP -->|"Si"| WaitVerify["Cuenta en estado PENDING · Token Single-Use SHA-256 enviado"]
    WaitVerify --> ClickLink["Usuario abre enlace de confirmacion · POST /api/v1/auth/verify"]
    ClickLink --> ValidToken{"Token valido y menor a 24h?"}
    ValidToken -->|"No"| ErrToken["HTTP 400: Enlace invalido o vencido"]
    ValidToken -->|"Si"| Activated["Cuenta VERIFIED: email_verified = True"]
    
    HasAccount -->|"Si"| Login["Iniciar Sesion Corporativa · POST /api/v1/auth/login"]
    Activated --> Login
    
    Login --> CheckAuth{"Hash PBKDF2 OK y Verificada?"}
    CheckAuth -->|"No"| ErrLogin["HTTP 401 o 403: Acceso Denegado"]
    CheckAuth -->|"Si"| IssueJWT["Emitir Bearer JWT TTL 60 min y Redirigir a /dashboard"]
    
    IssueJWT --> ChooseMod{"Seleccionar Modulo en Suite B2B"}
    
    ChooseMod -->|"Tableros D1-D7"| FilterBI["Aplicar Filtros DIVIPOLA, Cultivo y Plaza"]
    FilterBI --> QueryGold["Consultar agro_lakehouse.gold_star o Almacen Relacional"]
    QueryGold --> RenderPlotly["Renderizar Grafico Plotly.js OKLCH con Metadatos de Procedencia"]
    
    ChooseMod -->|"Tablero D8"| RunML["Ejecutar Torneo 5 Regresores scikit-learn + Stacking + Backtest 12M"]
    RunML --> RenderForecast["Renderizar Cono 95% y Tabla del Torneo"]
    
    ChooseMod -->|"Matriz OLAP"| FilterOLAP["Filtrar entre las 12 Tablas Certificadas"]
    FilterOLAP --> ExportCSV["Streaming CSV UTF-8 con Sanitizacion Anti-Injection"]
    
    ChooseMod -->|"Agente DataMaster-AI"| CheckLic{"Demo Activa o Admin?"}
    CheckLic -->|"No"| Checkout["Activar Demostracion Gratuita · POST /api/v1/agent/demo-activate"]
    Checkout --> RunReAct["Ejecutar Bucle ReAct Multi-Turno: SQL + Cache Redis L2 + SciPy + Simplex HiGHS"]
    CheckLic -->|"Si"| RunReAct
    
    RenderPlotly & RenderForecast & ExportCSV & RunReAct --> FinSesion(["Fin de Sesion: Decision Ejecutiva Respaldada"])
```

---

## 4. Diagrama de Máquina de Estados UML — Ciclo de Vida de Cuenta, Datos y Tableros

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Unregistered: Prospecto visita /register

    state "Dominio 1: Ciclo de Vida de Cuenta Empresarial" as AuthLifecycle {
        Unregistered --> PendingVerification: POST /auth/register (SMTP OK)
        PendingVerification --> Unregistered: Fallo SMTP (Rollback Atomico)
        PendingVerification --> TokenExpired: Transcurren mas de 24 horas
        PendingVerification --> VerifiedActive: POST /auth/verify (Token Single-Use)
        VerifiedActive --> AuthenticatedSession: POST /auth/login (JWT emitido)
        AuthenticatedSession --> VerifiedActive: POST /auth/logout o Expiracion JWT
        AuthenticatedSession --> LicensedAI: POST /agent/demo-activate o Admin Email
    }

    state "Dominio 2: Estado de Publicacion de Tableros (D1-D8)" as DashboardState {
        [*] --> Loading: Peticion GET /dashboards/id
        Loading --> AvailableReady: Datos validados en Gold Lakehouse
        Loading --> PartialCoverage: Cobertura parcial o serie con is_imputed
        Loading --> StaleData: Fallo en ultima ingesta (conserva carga previa)
        Loading --> EmptyBlocked: Sin filas para el filtro o serie corta en D8
        Loading --> ErrorState: Error de red o HTTP 502/503
    }
```
