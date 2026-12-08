# Atlas Maestro de Diagramas de Procesos Empresariales y de Productos · DagroBI

**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Plataforma**: `DagroBI · AgroStatsApp v3.2.0` (`dagrobi-app`, `C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL → OPERATIONS`  
**Skill Activa**: `01-requirements` · `02-architecture` · `03-development` · `04-testing` · `05-maintenance`  
**Estándares de Modelado**: OMG BPMN 2.0.2 · OMG UML 2.5.1 · ISO 9001:2015 · C4 Model · DAMA-DMBOK 2 · CRISP-DM 1.0 · Decreto 2650 (PUC)  

---

## Índice de Diagramas del Atlas (`17` Diagramas)

1. [Diagrama 1: Mapa Macro de Procesos Empresariales (ISO 9001:2015)](#1-diagrama-1-mapa-macro-de-procesos-empresariales-iso-90012015)
2. [Diagrama 2: Cadena de Valor B2B End-to-End (Colaboración Cliente ↔ DagroBI y Quality Gates)](#2-diagrama-2-cadena-de-valor-b2b-end-to-end-colaboración-cliente--agrostats-y-quality-gates)
3. [Diagrama 3: Proceso del Producto 1 — Portal B2B v2, Onboarding Corporativo, Verificación SMTP y JWT](#3-diagrama-3-proceso-del-producto-1--portal-b2b-onboarding-corporativo-verificación-smtp-y-jwt)
4. [Diagrama 4: Proceso del Producto 2 — Suite Analítica Ejecutiva `D1–D8` y Sincronización Territorial DIVIPOLA](#4-diagrama-4-proceso-del-producto-2--suite-analítica-ejecutiva-d1d8-y-sincronización-territorial-divipola)
5. [Diagrama 5: Mapa de Procesamiento Analítico por Tablero (`D1` a `D8` → Lakehouse → Preguntas `A1–J1` → Pruebas)](#5-diagrama-5-mapa-de-procesamiento-analítico-por-tablero-d1-a-d8--lakehouse--preguntas-a1j1--pruebas)
6. [Diagrama 6: Proceso del Producto 3 — Explorador Multidimensional OLAP y Streaming CSV Anti-Injection](#6-diagrama-6-proceso-del-producto-3--explorador-multidimensional-olap-y-streaming-csv-anti-injection)
7. [Diagrama 7: Proceso del Producto 4A — Acceso Demostración / Administrador de `DataMaster-AI`](#7-diagrama-7-proceso-del-producto-4a--adquisición-checkout-y-licenciamiento-corporativo-de-datamaster-ai)
8. [Diagrama 8: Proceso del Producto 4B — Motor Cognitivo ReAct y NLU Multi-Turno de `DataMaster-AI` en Vivo](#8-diagrama-8-proceso-del-producto-4b--motor-cognitivo-react-y-nlu-multi-turno-de-datamaster-ai-en-vivo)
9. [Diagrama 9: Proceso del Motor Estadístico Bifurcado (`StatsEnginePython`: Paramétrico vs. No Paramétrico)](#9-diagrama-9-proceso-del-motor-estadístico-bifurcado-statsenginepython-paramétrico-vs-no-paramétrico)
10. [Diagrama 10: Proceso del Torneo de Machine Learning en `scikit-learn` (`forecasting.py` para `D8` e IA)](#10-diagrama-10-proceso-del-torneo-de-machine-learning-en-scikit-learn-forecastingpy-para-d8-e-ia)
11. [Diagrama 11: Proceso del Motor de Investigación de Operaciones (Programación Lineal Simplex `HiGHS`)](#11-diagrama-11-proceso-del-motor-de-investigación-de-operaciones-programación-lineal-simplex-highs)
12. [Diagrama 12: Proceso del Producto 5 — Pipeline DataOps Medallion en Databricks (`Bronze SHA-256 → Silver → Gold`)](#12-diagrama-12-proceso-del-producto-5--pipeline-dataops-medallion-bronze-sha-256--silver--gold)
13. [Diagrama 13: Proceso de Curaduría de Nulos (Rubin 1976), Imputación PCHIP/MICE y Anomalías MAD](#13-diagrama-13-proceso-de-curaduría-de-nulos-rubin-1976-imputación-pchipmice-y-anomalías-mad)
14. [Diagrama 14: Flujos de Entrega de los 5 Servicios Profesionales de Consultoría B2B (`S1` a `S5`)](#14-diagrama-14-flujos-de-entrega-de-los-5-servicios-profesionales-de-consultoría-b2b-s1-a-s5)
15. [Diagrama 15: Proceso de Transporte Híbrido hacia Databricks Cloud Lakehouse + Caché `SharedCache` L1/Redis 7 L2](#15-diagrama-15-proceso-de-transporte-híbrido-hacia-databricks-cloud-lakehouse-databricks_clientpy)
16. [Diagrama 16: Proceso DevSecOps, CI/CD, Orquestación Docker Compose (5 Servicios + Cloud SQL) y Carga Locust](#16-diagrama-16-proceso-devsecops-cicd-orquestación-docker-compose-y-respuesta-a-incidentes)
17. [Diagrama 17: Proceso Back-Office ERP — Captura CRM (`DBI-REQ`), Facturación DIAN y Contabilidad por Partida Doble PUC](#17-diagrama-17-proceso-back-office-erp--captura-crm-facturación-dian-y-contabilidad-por-partida-doble-puc)

---

## 1. Diagrama 1: Mapa Macro de Procesos Empresariales (ISO 9001:2015)

```mermaid
flowchart TD
    REQ_IN(["Necesidades del Mercado Agroindustrial B2B (Comercializadores Mayoristas · Agroindustrias · Gremios)"])

    subgraph ESTRATEGICOS ["1. PROCESOS ESTRATEGICOS Y DE GOBERNANZA"]
        PE1["PE-01: Direccionamiento Estrategico y Gestion del Portafolio B2B (DA)"]
        PE2["PE-02: Gobierno de Datos DAMA-DMBOK 2 y Politica de Cero Datos Ficticios (DS)"]
        PE3["PE-03: Gestion de Calidad ISO 9001/25010 y Gobernanza de IA ISO 42001 (DS + CI)"]
        PE1 --> PE2 --> PE3
    end

    subgraph MISIONALES ["2. PROCESOS MISIONALES / CORE (PRODUCTOS SAAS Y SERVICIOS B2B)"]
        subgraph CORE_PROD ["A. Operacion de Productos Tecnologicos (AgroStatsApp v3.0)"]
            PM1["PM-01: Ingesta DataOps y Lakehouse Medallion (2,84M registros Gold)"]
            PM2["PM-02: Onboarding Corporativo y Control de Identidad JWT"]
            PM3["PM-03: Provision de Suite Analitica D1-D8 y Explorador OLAP"]
            PM4["PM-04: Ejecucion Cognitiva ReAct DataMaster-AI (SciPy/ML/Simplex)"]
            PM1 --> PM2 --> PM3 --> PM4
        end

        subgraph CORE_SRV ["B. Entrega de los 5 Servicios de Consultoria B2B"]
            PS1["PS-01: Ingenieria de Procesos (S1)"]
            PS2["PS-02: Ciencia de Datos Agro (S2)"]
            PS3["PS-03: Analitica y BI Nacional (S3)"]
            PS4["PS-04: Curaduria DAMA-BOK (S4)"]
            PS5["PS-05: FinOps y Eficiencia (S5)"]
        end
    end

    subgraph SOPORTE ["3. PROCESOS DE SOPORTE Y HABILITACION"]
        SP1["SP-01: Infraestructura Cloud, Docker Compose, Nginx y Databricks SQL Warehouse (DO)"]
        SP2["SP-02: Seguridad de la Informacion ISO 27001, Respaldos pg_dump y Continuidad DRP (DO)"]
        SP3["SP-03: Gestion Comercial, Contratos, Licenciamiento y Facturacion (DA)"]
    end

    VAL_OUT(["Decisiones Agroempresariales Respaldadas por Evidencia (Arbitraje · Pronostico · Optimizacion · Eficiencia FinOps)"])

    REQ_IN --> PE1
    PE3 -->|"Directrices, Reglas y Quality Gates"| PM1 & PS1
    SP1 & SP2 & SP3 -->|"Disponibilidad, Seguridad y Recursos"| PM1 & PS1
    PM4 & PS1 & PS2 & PS3 & PS4 & PS5 --> VAL_OUT
```

---

## 2. Diagrama 2: Cadena de Valor B2B End-to-End (Colaboración Cliente ↔ DagroBI y Quality Gates)

```mermaid
sequenceDiagram
    autonumber
    actor CL as Empresa Cliente B2B (Patrocinador / Dueno Dato / Validador)
    participant DA as Direccion Comercial (DA)
    participant DS as Data Steward (DS Independiente)
    participant DO as Ingenieria DataOps (DO)
    participant CI as Ciencia de Datos y Procesos (CI / PF)
    participant BI as Analitica BI y UX (BI)

    CL->>DA: Solicita servicio B2B o suscripcion corporativa DagroBI
    DA->>CL: Levanta problema, patrocinador, dueno del dato y criterio de aceptacion
    DA->>DS: Solicita auditoria previa de viabilidad de datos (QG-1)
    DS->>CL: Verifica autorizacion legal, procedencia, sensibilidad y cobertura
    alt Datos No Autorizados o Insuficientes
        DS-->>DA: Bloquea o acota alcance (Prohibido inventar estimaciones)
        DA-->>CL: Informa limite tecnico o pausa encargo
    else QG-1 Aprobado: Datos Autorizados y Suficientes
        DA->>CL: Emite Propuesta Formal (Alcance, Exclusiones, Cronograma, Precio)
        CL->>DA: Firma Contrato / Orden de Trabajo y Autorizacion de Datos
        DA->>DO: Inicia ejecucion con Plan, Riesgos y Linea Base
        DO->>DO: Extrae fuentes, sella Bronze (SHA-256) y cura Silver/Gold
        DO->>DS: Solicita auditoria de Calidad de Datos (QG-2)
        DS-->>DO: Aprueba completitud Rubin, DIVIPOLA y varianza (menor a 0.10)
        DO->>CI: Disponibiliza tablas certificadas en Gold Lakehouse
        CI->>BI: Entrega modelos validados (Backtest / Simplex / BPMN)
        BI->>DS: Solicita Revision Tecnica Independiente por Par No Autor (QG-3)
        DS-->>BI: Certifica cumplimiento metodologico y trazabilidad
        BI->>CL: Ejecuta Prueba Funcional UAT con Usuarios Validadores (QG-4)
        CL->>DA: Firma Acta de Aceptacion Formal del Entregable (QG-5)
        DA->>CL: Entrega paquete reproducible, manuales, soporte y mide KPIs
    end
```

---

## 3. Diagrama 3: Proceso del Producto 1 — Portal B2B, Onboarding Corporativo, Verificación SMTP y JWT

```mermaid
flowchart TD
    A(["Inicio: Prospecto B2B accede a http://localhost:8080 (app/landing/index.html)"]) --> B["Navega Catalogo de 5 Servicios B2B, Fuentes Oficiales y Seccion DataMaster-AI"]
    B --> C["Abre /register y envia formulario: POST /api/v1/auth/register"]
    
    C --> D["Validacion Pydantic CompanyRegisterDTO: legal_name, corporate_email, password, monthly_volume_tons, operation_type"]
    
    D --> E{"Correo ya existe en identity.companies?"}
    E -->|"Si (IntegrityError)"| ERR409["session.rollback() · HTTP 409 Conflict: Ya existe una cuenta con ese correo"]
    
    E -->|"No"| F["1. Deriva hash PBKDF2-HMAC-SHA256 · 2. Inserta Company (email_verified = False) · 3. Genera raw_token y guarda token_hash (TTL 24h)"]
    
    F --> G["Invoca _send_verification_email() via SMTP / Mailpit (:1025 / :587)"]
    
    G --> H{"Despacho SMTP Exitoso?"}
    H -->|"No (Excepcion SMTP)"| ERR503["session.rollback() ATOMICO (No deja cuenta bloqueada) · HTTP 503 Service Unavailable"]
    
    H -->|"Si"| I["session.commit() · HTTP 202 Accepted: Revisa el correo corporativo"]
    
    I --> J["Usuario abre correo y sigue enlace: POST /api/v1/auth/verify (token)"]
    
    J --> K{"Token existe, no fue consumido y menor a 24h?"}
    K -->|"No"| ERR400["session.rollback() · HTTP 400 Bad Request: Enlace no valido o vencido"]
    
    K -->|"Si"| L["Marca token consumed_at = now() · Actualiza company.email_verified = True · session.commit() -> HTTP 200 OK"]
    
    L --> M["Usuario inicia sesion en /login: POST /api/v1/auth/login"]
    
    M --> N{"Contrasena coincide con hash PBKDF2?"}
    N -->|"No"| ERR401["HTTP 401 Unauthorized: Correo o contrasena incorrectos"]
    
    N -->|"Si"| O{"company.email_verified == True?"}
    O -->|"No"| ERR403["HTTP 403 Forbidden: Confirma tu correo antes de iniciar sesion"]
    
    O -->|"Si"| P["create_access_token(company.id, email) · Emite Bearer JWT (TTL 60 min) y Redirige a /dashboard"]
```

---

## 4. Diagrama 4: Proceso del Producto 2 — Suite Analítica Ejecutiva `D1–D8` y Sincronización Territorial DIVIPOLA

```mermaid
flowchart TD
    Start(["Ejecutivo autenticado abre /dashboard (app/dash/index.html)"]) --> Init["dashboard_router_v3.js inicializa: 1. GET /api/v1/dashboards/status · 2. GET /api/v1/dashboards/filters?dashboard_id=d1"]
    
    Init --> CheckBearer{"Middleware FastAPI: Bearer JWT Valido?"}
    CheckBearer -->|"No / Expirado"| RedirectLogin["Limpia sesion local y redirige a /login (HTTP 401)"]
    
    CheckBearer -->|"Si"| LoadMeta["Actualiza badge de disponibilidad y puebla selects DIVIPOLA, Cultivo, Variedad y Plaza"]
    
    LoadMeta --> UserAction["Usuario selecciona Pestana (D1..D8) o modifica Filtros Analiticos"]
    
    UserAction --> Cascade{"Cambio Departamento o Cultivo?"}
    Cascade -->|"Si"| ReloadFilters["GET /api/v1/dashboards/filters · Actualiza cascada de Municipios (5 dig.) y Variedades del cultivo"]
    Cascade -->|"No"| FetchView["GET /api/v1/dashboards/d1..d8 con Query Params validados"]
    ReloadFilters --> FetchView
    
    FetchView --> CheckDates{"period_from <= period_to y formato YYYY-MM?"}
    CheckDates -->|"No"| Err422["HTTP 422 Unprocessable Entity"]
    
    CheckDates -->|"Si"| RepoRead["ReferenceAnalyticsRepository.read(dashboard_id, filters)"]
    
    RepoRead --> SourceChoice{"_use_databricks() activo?"}
    SourceChoice -->|"Si (Cloud Lakehouse)"| QueryDBX["Consulta SQL parametrizada sobre agro_lakehouse.gold_star (2,84M filas)"]
    SourceChoice -->|"No (Local Postgres)"| QueryPG["Consulta SQL parametrizada sobre schema reference / analytics"]
    
    QueryDBX & QueryPG --> HasRows{"Resultado contiene registros validos?"}
    
    HasRows -->|"No (0 filas)"| EmptyEnv["Construye DashboardView: state = empty, reason = Explicacion auditable"]
    HasRows -->|"Si"| PopEnv["Construye DashboardView: state = available o partial, meta y data con Series y KPIs"]
    
    EmptyEnv --> RenderEmpty["UI muestra Estado Vacio Accesible (Sin inventar trazos ni ceros)"]
    PopEnv --> RenderPlot["plotly_renderers.js dibuja grafico con paleta OKLCH, chips de filtro y nota metodologica"]
```

---

## 5. Diagrama 5: Mapa de Procesamiento Analítico por Tablero (`D1` a `D8` → Lakehouse → Preguntas `A1–J1` → Pruebas)

```mermaid
flowchart LR
    subgraph LAKEHOUSE ["Tablas Gold (agro_lakehouse.gold_star)"]
        T_EVA[("fact_produccion_eva (109.878 filas)")]
        T_DIV[("dim_geografia_divipola (1.104 municipios)")]
        T_ABA[("fact_abastecimiento (1.073.168 filas)")]
        T_PRE[("fact_mercadeo_precios (274.683 filas)")]
        T_CLI[("fact_clima_municipal (15.150 filas)")]
        T_INS[("fact_precios_insumos (1.334.701 filas)")]
        T_ICA[("dim_ica_producto_insumo (10.108 insumos)")]
        V_PCL[("vw_produccion_y_clima_municipal (109.878 filas)")]
    end

    subgraph DASHBOARDS ["Suite Analitica Ejecutiva (D1-D8)"]
        D1["D1 · Panorama de Oferta Nacional · Preguntas: B1, B2, B3 · Metodo: Theil-Sen, Media vs. Mediana"]
        D2["D2 · Territorio y Concentracion · Preguntas: C1, C2 · Metodo: HHI, Gini Espacial, CR5 · Visual: GeoJSON + Treemap"]
        D3["D3 · Abastecimiento Mayorista · Preguntas: D1, D2, C2, F1 · Metodo: Grafo O-D, Haversine · Visual: Sankey Top 15"]
        D4["D4 · Precios y Arbitraje · Preguntas: E1, E2, F2, OBJ-2 · Metodo: MAD/Mediana, Kruskal-Wallis (H)"]
        D5["D5 · Riesgo Climatico de Mercado · Preguntas: F1, OBJ-4 · Metodo: Gamma McKee a SPI-3, Spearman"]
        D6["D6 · Insumos y Canasta Agropecuaria · Preguntas: E3, I1 · Metodo: Terminos de Intercambio TOT, Paridad 1.0"]
        D7["D7 · Valor Agregado Agroindustrial · Preguntas: A1-A3, G1-G3 · Metodo: VBP = CI + VAB, Ratio VAB/VBP (%)"]
        D8["D8 · Tendencias y Proyecciones ML · Preguntas: E2, E3, I1, I2, J1 · Metodo: Torneo 5 Regresores scikit-learn + FDR"]
    end

    T_EVA --> D1 & D2
    T_DIV --> D2 & D3
    T_ABA --> D3
    T_PRE --> D4 & D8
    T_CLI --> D5
    T_INS & T_ICA --> D6
    V_PCL --> D7
```

---

## 6. Diagrama 6: Proceso del Producto 3 — Explorador Multidimensional OLAP y Streaming CSV Anti-Injection

```mermaid
flowchart TD
    U(["Auditor / Analista B2B abre pestana OLAP · Matriz de Datos"]) --> Sel["Selecciona Tabla entre las 12 del Lakehouse (GET /api/v1/dashboards/datasets)"]
    
    Sel --> Apply["Aplica filtros en matrix-card: dataset_id, period, search, department_code (2 dig.), municipality_code (5 dig.), crop, variety, page y page_size (25..500)"]
    
    Apply --> Mode{"Accion solicitada por el usuario?"}
    
    Mode -->|"1. Exploracion Tabular en Pantalla"| CallOLAP["GET /api/v1/dashboards/olap"]
    CallOLAP --> ExecPage["ReferenceAnalyticsRepository.table_page() · Ejecuta COUNT(*) + SELECT LIMIT page_size OFFSET"]
    ExecPage --> RenderTable["Renderiza tabla accesible con ordenamiento por columnas, chips de filtro y paginador"]
    
    Mode -->|"2. Descarga Masiva (Exportar CSV completo)"| CallCSV["GET /api/v1/dashboards/olap/export.csv"]
    CallCSV --> StreamInit["Inicializa generador StreamingResponse (media_type=text/csv; charset=utf-8) · page = 1, chunk_size = 2000"]
    
    StreamInit --> FetchChunk["Consulta bloque de 2.000 filas: repository.table_page(dataset_id, 2000, (page-1)*2000)"]
    FetchChunk --> HasRows{"Bloque contiene registros?"}
    
    HasRows -->|"No"| EndStream(["Cierra stream HTTP · Descarga completada"])
    
    HasRows -->|"Si"| Sanitize["Sanitizacion OWASP Anti-CSV Injection: Si celda inicia con =, +, -, @, tab o CR -> Antepone apostrofo"]
    
    Sanitize --> WriteBuf["Escribe encabezado (en pagina 1) + filas en StringIO y emite chunk con prefijo BOM UTF-8"]
    WriteBuf --> NextCheck{"(page - 1) * 2000 >= total?"}
    NextCheck -->|"No (Hay mas paginas)"| IncPage["page += 1 · Limpia buffer en memoria"] --> FetchChunk
    NextCheck -->|"Si"| EndStream
```

---

## 7. Diagrama 7: Proceso del Producto 4A — Adquisición, Checkout y Licenciamiento Corporativo de `DataMaster-AI`

```mermaid
flowchart TD
    OpenTab(["Usuario autenticado abre pestana IA · Agente Chatbot"]) --> CheckStatus["Frontend invoca: GET /api/v1/agent/status (Bearer JWT)"]
    
    CheckStatus --> ExtractEmail["Extrae claims(email) y claims(sub)"]
    ExtractEmail --> IsAdmin{"email in ADMIN_EMAILS? (statsfirmco@gmail.com)"}
    
    IsAdmin -->|"Si (Cuenta Administradora)"| GrantAdmin["Asigna ADMIN_DEFAULT_LICENSE: transaction_id ADMIN-FULL-ACCESS, NIT 901.452.880-1, amount_cop 0, status active"]
    
    IsAdmin -->|"No (Empresa Cliente B2B)"| HasLic{"company_key existe en _ACTIVE_LICENSES?"}
    
    HasLic -->|"Si"| ReturnActive["Retorna licensed: True + recibo de licencia"]
    
    HasLic -->|"No"| ShowGate["Muestra Paywall / Checkout Corporativo: Producto DataMaster-AI (490.000 COP) · SciPy, scikit-learn, Simplex HiGHS"]
    
    ShowGate --> FillPay["Empresa completa formulario de activacion: company_name, company_nit, billing_email, payment_method (card, pse, invoice)"]
    
    FillPay --> PostActivate["POST /api/v1/agent/activate"]
    PostActivate --> GenReceipt["Genera transaccion unica: tx_id = AGRO-AI-UUID8 y registra licencia activa en _ACTIVE_LICENSES"]
    
    GrantAdmin & ReturnActive & GenReceipt --> UnlockUI(["Desbloquea Consola Cognitiva ReAct de DataMaster-AI y Herramientas Matematicas"])
```

---

## 8. Diagrama 8: Proceso del Producto 4B — Motor Cognitivo ReAct y NLU Multi-Turno de `DataMaster-AI` en Vivo

```mermaid
flowchart TD
    MsgIn(["Usuario envia consulta en lenguaje natural: POST /api/v1/agent/chat (message, model, history)"]) --> Norm["1. Normalizacion Lexica (_strip_accents): Elimina diacriticos y pasa a minusculas"]
    
    Norm --> LexScan["2. Reconocimiento de Entidades con Lexicos Oficiales: DEPARTMENTS (33), PLAZAS (35+), CROPS (50+), INSUMOS (400+)"]
    
    LexScan --> MultiTurn{"3. Falta cultivo, territorio o plaza en el turno actual y existe history?"}
    MultiTurn -->|"Si"| Inherit["Fusion de Contexto Multi-Turno: Hereda entidades activas de turnos previos"]
    MultiTurn -->|"No"| Intent["4. Clasificacion de Intencion Analitica: Oferta EVA, Abasto SIPSA, Precios, Insumos ICA, Clima IDEAM, Pronostico ML o Simplex"]
    Inherit --> Intent
    
    Intent --> Thought["5. Fase (THOUGHT) Razonamiento CRISP-DM: Formula hipotesis, identifica tablas Gold requeridas y selecciona metodo matematico"]
    
    Thought --> ActionSQL["6. Fase (ACTION - Datos en Vivo): Ejecuta SQL parametrizado con TRANSLATE() contra agro_lakehouse.gold_star (2,84M registros)"]
    
    ActionSQL --> ActionMath{"7. Requiere Motor Cientifico Adicional?"}
    
    ActionMath -->|"Inferencia / Comparacion"| CallStats["Invoca StatsEnginePython: Shapiro-Wilk + Levene -> Student t / Welch t / Mann-Whitney U"]
    ActionMath -->|"Pronostico / Tendencia"| CallML["Invoca forecast_with_sklearn_ml: Torneo 5 Regresores + Stacking 12M"]
    ActionMath -->|"Optimizacion de Costos"| CallSimplex["Invoca solve_linear_optimization: Solver Simplex HiGHS"]
    ActionMath -->|"Descriptivo / Ranking"| Obs["8. Fase (OBSERVATION): Valida conteo de filas, p-valores, tamanos de efecto, intervalos al 95% y solucion optima"]
    
    CallStats & CallML & CallSimplex --> Obs
    
    Obs --> Synth(["9. Sintesis Ejecutiva Markdown: Entrega respuesta estructurada + Tablas + Traza ReAct listos para auditoria"])
```

---

## 9. Diagrama 9: Proceso del Motor Estadístico Bifurcado (`StatsEnginePython`: Paramétrico vs. No Paramétrico)

```mermaid
flowchart TD
    In(["Entrada: DataFrame df, group_col, metric_col, alpha = 0.05"]) --> Clean["Filtra nulos en (group_col, metric_col) y extrae vectores numericos G1 (n1) y G2 (n2)"]
    
    Clean --> CheckN{"Existen >= 2 grupos y n1 >= 3, n2 >= 3?"}
    CheckN -->|"No"| ErrSample["Lanza ValueError: Muestra insuficiente (menos de 3 observaciones por grupo)"]
    
    CheckN -->|"Si"| Shapiro["1. Prueba de Normalidad Shapiro-Wilk por Grupo: W1, p_norm1 = stats.shapiro(G1) · W2, p_norm2 = stats.shapiro(G2)"]
    
    Shapiro --> Levene["2. Prueba de Homocedasticidad de Levene: W_lev, p_lev = stats.levene(G1, G2)"]
    
    Levene --> IsNormal{"p_norm1 > alpha AND p_norm2 > alpha?"}
    
    IsNormal -->|"SI (Cumple Normalidad)"| RouteParam["RUTA 1: PARAMETRICA · Reporta Medias (mu1, mu2) y Desv. Estandar (s1, s2)"]
    
    RouteParam --> IsHomo{"p_lev > alpha? (Varianzas Iguales)"}
    
    IsHomo -->|"SI (Homocedastica)"| StudentT["Ejecuta Student t-test: stats.ttest_ind(G1, G2, equal_var=True) · gl = n1 + n2 - 2"]
    IsHomo -->|"NO (Heterocedastica)"| WelchT["Ejecuta Welch t-test (Satterthwaite): stats.ttest_ind(G1, G2, equal_var=False)"]
    
    StudentT & WelchT --> EffectParam["Calcula Tamano del Efecto Parametrico: Cohen d = (mu1 - mu2) / s_pooled y Hedges g"]
    
    IsNormal -->|"NO (Viola Normalidad)"| RouteNonParam["RUTA 2: NO PARAMETRICA ROBUSTA · Reporta Medianas y Rangos Intercuartilicos (IQR1, IQR2)"]
    
    RouteNonParam --> MannWhitney["Ejecuta Prueba Mann-Whitney U: U, p_val = stats.mannwhitneyu(G1, G2, alternative=two-sided)"]
    
    MannWhitney --> EffectNonParam["Calcula Tamano del Efecto No Parametrico: Correlacion Rango-Biserial / Cliff Delta r_rb = (2*U)/(n1*n2) - 1"]
    
    EffectParam & EffectNonParam --> Decision{"p_value < alpha?"}
    Decision -->|"Si"| RejectH0["Rechaza H0: Diferencia Estadisticamente Significativa"]
    Decision -->|"No"| KeepH0["No Rechaza H0: Sin evidencia de diferencia significativa"]
    
    RejectH0 & KeepH0 --> Out(["Retorna JSON completo con precondiciones, ruta elegida, estadistico, p-valor y tamano del efecto"])
```

---

## 10. Diagrama 10: Proceso del Torneo de Machine Learning en `scikit-learn` (`forecasting.py` para `D8` e IA)

```mermaid
flowchart TD
    SeriesIn(["Entrada: Serie mensual historica (periods, values, horizon = 12)"]) --> CleanS["1. Limpieza y Calendario Mensual Denso: Filtra precios > 0, agrupa por YYYY-MM y reindexa calendario continuo (PCHIP/Lineal)"]
    
    CleanS --> CheckLen{"Observaciones validas >= 8 meses?"}
    CheckLen -->|"No"| Block["Retorna estado blocked: Serie insuficiente para entrenamiento ML"]
    
    CheckLen -->|"Si"| BuildFeat["2. Ingenieria de Caracteristicas (_build_supervised_dataset): Matriz X (15 features): Lags L1..L12, Rolling 3M/6M, Momentum, Fourier sin/cos y Tendencia t/N"]
    
    BuildFeat --> SplitBT["3. Particion Temporal Entrenamiento / Backtest: Reserva ventana final fuera de muestra (hasta 12 meses) con Zero Data Leakage"]
    
    SplitBT --> Tournament["4. Entrenamiento del Torneo de 5 Regresores scikit-learn"]
    
    subgraph MODELS ["Modelos Competidores Evaluados en Backtest Recursivo"]
        M1["M1: RandomForestRegressor (120 arboles, max_depth=6)"]
        M2["M2: GradientBoostingRegressor (100 etapas, lr=0.06, max_depth=3)"]
        M3["M3: Pipeline RobustScaler + Ridge Regularized (alpha=1.5)"]
        M4["M4: Pipeline RobustScaler + HuberRegressor / TheilSenRegressor"]
        M5["M5: Ensemble Stacking ML (Mezcla ponderada por 1 / RMSE_k)"]
    end
    
    Tournament --> M1 & M2 & M3 & M4
    M1 & M2 & M3 & M4 --> M5
    
    M5 --> Eval["5. Evaluacion de Metricas Fuera de Muestra: Calcula RMSE, MAE, MAPE/WAPE y R2 para cada modelo"]
    
    Eval --> SelectChamp["6. Seleccion Automatica del Modelo Campeon (Menor RMSE en Backtest)"]
    
    SelectChamp --> FitFull["7. Re-entrenamiento sobre 100% de la Serie Observada y Proyeccion Recursiva a 12 Meses (_recursive_forecast)"]
    
    FitFull --> Cones["8. Calculo del Cono de Incertidumbre al 95%: Bandas (lower_95, upper_95) escaladas por RMSE * sqrt(h)"]
    
    Cones --> Output(["Retorna payload D8 / IA: Serie observada + Curva Backtest + Pronostico 12M + Bandas 95% + Tabla de 5 modelos"])
```

---

## 11. Diagrama 11: Proceso del Motor de Investigación de Operaciones (Programación Lineal Simplex `HiGHS`)

```mermaid
flowchart LR
    Problem(["Problema de Decision Agroempresarial: Compra multi-plaza, Mezcla de agroinsumos ICA y Asignacion logistica O-D"]) --> Formulate["1. Formulacion Matematica Lineal: Vector c, Desigualdades A_ub * x <= b_ub, Igualdades A_eq * x = b_eq y Cotas l <= x <= u"]
    
    Formulate --> Sense{"2. Objetivo es Maximizar o Minimizar?"}
    Sense -->|"Maximizar Margen"| NegC["Invierte signo del vector objetivo: c_eff = -c"]
    Sense -->|"Minimizar Costo"| PosC["Conserva vector objetivo: c_eff = c"]
    
    NegC & PosC --> HiGHS["3. Ejecucion del Solver Simplex / Interior-Point: scipy.optimize.linprog(c_eff, A_ub, b_ub, A_eq, b_eq, bounds, method=highs)"]
    
    HiGHS --> Feasible{"4. res.success == True?"}
    Feasible -->|"No (Infactible / No Acotado)"| ErrOpt["Retorna diagnostico de infactibilidad: Restricciones mutuamente excluyentes"]
    
    Feasible -->|"Si (Solucion Optima)"| Extract["5. Extraccion de Resultados: Valor optimo Z*, Vector de decision x*, Holguras (res.slack) e Iteraciones Simplex"]
    
    Extract --> ActionPlan(["6. Recomendacion Prescriptiva B2B: Cantidades exactas a comprar/asignar y ahorro frente a linea base"])
```

---

## 12. Diagrama 12: Proceso del Producto 5 — Pipeline DataOps Medallion (`Bronze SHA-256 → Silver → Gold`)

```mermaid
flowchart TD
    Cron(["Trigger del Worker DataOps: python -m src.dataops (Cada 86400s o Manual)"]) --> ReadCfg["Lee registro declarativo: config/sources.yaml y DAGROBI_SOURCES"]
    
    ReadCfg --> SelectAdapter{"Selecciona Adaptador por Fuente (Strategy)"}
    
    SelectAdapter -->|"SIPSA-P / SIPSA-A / SIPSA-I (Modo SOAP Vigente)"| SoapCall["Conector DANE SOAP (zeep): SrvSipsaUpraBeanService WSDL (promediosSipsaCiudad, promedioAbasSipsaMesMadr, consultarInsumosSipsaMesMadr)"]
    
    SelectAdapter -->|"IDEAM / SIPSA Historico (Modo Socrata)"| SocrataCall["Conector Socrata REST JSON: datos.gov.co/resource/id.json con Paginacion completa y Circuit Breaker"]
    
    SelectAdapter -->|"UPRA EVA / DANE CSAA (Archivos Oficiales)"| FileCall["Importador Explicito de Anexos Oficiales Auditados"]
    
    SoapCall & SocrataCall & FileCall --> NetCheck{"Extraccion Completa y Esquema Valido?"}
    
    NetCheck -->|"NO (Timeout / Caida / Esquema Roto)"| FailSafe["POLITICA DE CERO DATOS FICTICIOS: 1. Registra status=failed en analytics.source_runs · 2. NO toca Silver ni Gold · 3. Conserva ultima carga valida"]
    
    NetCheck -->|"SI"| Bronze["CAPA BRONZE (Inmutable): 1. Escribe payload original en /data/bronze/ · 2. Calcula hash SHA-256 · 3. Genera manifiesto JSON"]
    
    Bronze --> Silver["CAPA SILVER (Curaduria DAMA-DMBOK 2): 1. Tipado estricto e ISO · 2. Deduplicacion por llave logica · 3. Validacion DIVIPOLA (1.104 mpios) · 4. Imputacion marcada (_is_imputed)"]
    
    Silver --> QualityGate{"QG-2: Pasa Reglas de Calidad Silver?"}
    QualityGate -->|"No"| FailSafe
    
    QualityGate -->|"Si"| Gold["CAPA GOLD (Modelo Estrella Analitico): 1. Upsert transaccional en PostgreSQL analytics · 2. Sincronizacion con Databricks agro_lakehouse.gold_star · 3. Actualiza watermark complete"]
```

---

## 13. Diagrama 13: Proceso de Curaduría de Nulos (Rubin 1976), Imputación PCHIP/MICE y Anomalías MAD

```mermaid
flowchart TD
    RawCol(["Serie o Columna en Capa Silver"]) --> NullAudit["1. Diagnostico Empirico de Valores Faltantes segun Taxonomia de Rubin (1976)"]
    
    NullAudit --> Mechanism{"Mecanismo de Nulos Identificado?"}
    
    Mechanism -->|"100% Completitud (ej. sipsa_abastecimientos)"| NoImp["Sin imputacion: Conserva observaciones originales"]
    
    Mechanism -->|"MCAR / Huecos Internos Cortos (ej. ideam_telemetria)"| PCHIP["Interpolacion Monotona PCHIP (Preserva forma sin oscilaciones de Runge)"]
    
    Mechanism -->|"MAR en Series Multivariadas (ej. sipsa_precios inter-plaza)"| MICE["Imputacion Multivariada MICE (IterativeImputer con BayesianRidge)"]
    
    Mechanism -->|"MNAR Estructural (ej. sipsa_insumos no transados)"| ZeroFlag["No interpolar artificialmente: Marca ausencia estructural de mercado"]
    
    Mechanism -->|"Frontera Temporal t-12 (ej. rezagos YoY dane_ipc)"| Trunc["Truncamiento formal de ventana inicial (t >= 13 para variaciones anuales)"]
    
    PCHIP & MICE --> VarCheck{"Preserva varianza original? (cambio relativo < 0.10)"}
    
    VarCheck -->|"No (Distorsiona varianza)"| RejectImp["Rechaza imputacion: Conserva nulo original y registra alerta"]
    VarCheck -->|"Si"| TagImp["Etiquetado de Trazabilidad: col_is_imputed = True y revision_status = requires_review (Controlable en UI con include_imputed)"]
    
    NoImp & TagImp & ZeroFlag & Trunc --> OutlierScan["2. Deteccion Robusta de Anomalias (Outliers): Calcula Mediana y MAD · Modified Z-Score M_i = 0.6745 * |x_i - mediana| / MAD"]
    
    OutlierScan --> IsOutlier{"|M_i| > 3.5?"}
    IsOutlier -->|"Si"| FlagOutlier["Marca anomalia extrema (choque vial/climatico) y activa estimadores robustos (Theil-Sen / IQR)"]
    IsOutlier -->|"No"| CertGold(["Serie Curada y Certificada para Capa Gold"])
    FlagOutlier --> CertGold
```

---

## 14. Diagrama 14: Flujos de Entrega de los 5 Servicios Profesionales de Consultoría B2B (`S1` a `S5`)

```mermaid
flowchart TD
    Start(["Encargo B2B Contratado y Datos Autorizados (Post QG-1)"]) --> RouteSrv{"Linea de Servicio Contratada"}

    subgraph S1_FLOW ["Servicio 1: Ingenieria de Procesos Agroempresariales (Lider: PF)"]
        S1A["Levantamiento AS-IS con Dueno del Proceso"] --> S1B["Modelado BPMN 2.0 AS-IS y Deteccion de Cuellos"]
        S1B --> S1C["Diseno BPMN 2.0 TO-BE, Procedimientos y KPIs"]
    end

    subgraph S2_FLOW ["Servicio 2: Ciencia de Datos Agroempresarial (Lider: CI)"]
        S2A["Evaluacion de Suficiencia y EDA (CRISP-DM)"] --> S2B["Entrenamiento SARIMAX / ML scikit-learn y Solver Simplex"]
        S2B --> S2C["Backtest Fuera de Muestra y Ficha Metodologica"]
    end

    subgraph S3_FLOW ["Servicio 3: Analitica de Datos y BI de Mercado (Lider: BI)"]
        S3A["Definicion de Contrato Semantico y Preguntas"] --> S3B["Configuracion Suite D1-D8 + OLAP y Filtros DIVIPOLA"]
        S3B --> S3C["Guia de Adopcion Ejecutiva y Validacion WCAG 2.2 AA"]
    end

    subgraph S4_FLOW ["Servicio 4: Curaduria y Calidad de Datos DAMA (Lider: DS)"]
        S4A["Perfilado y Auditoria de Nulos (Rubin 1976)"] --> S4B["Deduplicacion, Normalizacion DIVIPOLA e Imputacion MICE"]
        S4B --> S4C["Catalogo DAMA-DMBOK 2 y Dataset Gold Curado"]
    end

    subgraph S5_FLOW ["Servicio 5: FinOps y Eficiencia Operativa (Lider: PF)"]
        S5A["Construccion de Linea Base con Datos Contables Autorizados"] --> S5B["Modelado de Terminos TOT, Compras e Inventarios"]
        S5B --> S5C["Plan de Eficiencia y Ahorro Verificado contra Linea Base"]
    end

    RouteSrv -->|"S1"| S1A
    RouteSrv -->|"S2"| S2A
    RouteSrv -->|"S3"| S3A
    RouteSrv -->|"S4"| S4A
    RouteSrv -->|"S5"| S5A

    S1C & S2C & S3C & S4C & S5C --> Gates["Puertas Finales Obligatorias: QG-2 (Calidad Datos DS) -> QG-3 (Revision Par Independiente) -> QG-4 (UAT Usuarios) -> QG-5 (Aceptacion Formal Cliente)"]
```

---

## 15. Diagrama 15: Proceso de Transporte Híbrido hacia Databricks Cloud Lakehouse (`databricks_client.py`)

```mermaid
flowchart TD
    Call(["Invocacion desde Repositorio o Agente: query_agrostats_db(sql_query, params, config)"]) --> LoadCfg["Carga DatabricksConfig.from_env(): Host dbc-3f97d9a3-1cce.cloud.databricks.com · Warehouse 34dd3bbc3113d516 · Catalog agro_lakehouse.gold_star"]
    
    LoadCfg --> TokenCheck{"config.is_configured? (DATABRICKS_TOKEN presente y distinto de dapiXXXX)"}
    TokenCheck -->|"No"| RaiseCfg["Lanza RuntimeError / HTTP 503: Configure su Personal Access Token en .env"]
    
    TokenCheck -->|"Si"| TryImport{"Esta instalado databricks-sql-connector?"}
    
    TryImport -->|"SI (Ruta 1: Conector Nativo)"| ThriftConn["Abre conexion Thrift / Apache Arrow: databricks.sql.connect(server_hostname, http_path, access_token) y cursor.execute(sql_query, parameters=params)"]
    ThriftConn --> ZipRows["Convierte cursor.fetchall() a lista de diccionarios"]
    
    TryImport -->|"NO (Ruta 2: Fallback Transparente REST)"| RestCall["Invoca query_agrostats_rest(): POST /api/2.0/sql/statements/ con warehouse_id, catalog, schema, statement, parameters y wait_timeout=30s"]
    
    RestCall --> StateCheck{"status.state en respuesta REST?"}
    StateCheck -->|"SUCCEEDED"| ParseManifest["Extrae nombres de columnas de manifest.schema.columns y empareja cada fila de result.data_array"]
    StateCheck -->|"PENDING / RUNNING o FAILED"| RaiseRest["Lanza RuntimeError / HTTP 502 con detalle de estado del SQL Warehouse"]
    
    ZipRows & ParseManifest --> TypeNorm["Normalizacion Tipologica en analytics_repository: Convierte strings numericos a float/int y booleanos"]
    TypeNorm --> Return(["Retorna lista de diccionarios tipados al consumidor"])
```

---

## 16. Diagrama 16: Proceso DevSecOps, CI/CD, Orquestación Docker Compose y Respuesta a Incidentes

```mermaid
flowchart LR
    subgraph CI_STAGE ["1. Integracion Continua, Pruebas Unitarias y Carga Locust"]
        G1["Codigo Fuente Python 3.11+ (src/ y tests/)"] --> G2["Analisis Estatico: compileall -q src · ruff check · mypy"]
        G2 --> G3["Suite Pytest (Finanzas PUC + Databricks + ML) + Locust 400 Usuarios"]
    end

    subgraph CD_STAGE ["2. Empaquetado y Orquestacion Docker Compose v3.2.0"]
        D1["Construccion Multi-Stage: api.Dockerfile (4 Workers) y web.Dockerfile (Nginx keepalive 128)"]
        D2["Arranque Ordenado: 1. postgres (o Cloud SQL Auth Proxy mTLS) · 2. redis 7 L2 · 3. mailpit · 4. api (/health/ready) · 5. web (:8080)"]
        D1 --> D2
    end

    subgraph OPS_STAGE ["3. Monitoreo Continuo y Continuidad de Negocio"]
        O1["Sondas cada 15s (database + cache redis-l2+memory-l1) y Circuit Breaker 15s"]
        O2["Backups Diarios pg_dump / Cloud SQL PITR + Delta Lake Time Travel"]
        O1 --> O2
    end

    G3 --> D1
    D2 --> O1
```

---

## 17. Diagrama 17: Proceso Back-Office ERP — Captura CRM, Facturación DIAN y Contabilidad por Partida Doble PUC

```mermaid
flowchart TD
    LeadIn(["Visitante abre Modal Comercial en Landing o WhatsApp B2B"]) --> PostLead["POST /api/v1/leads/request -> finance.service_requests (Radicado DBI-REQ-XXXXXXXX)"]
    PostLead --> AdminReview["Administrador DagroBI (Admin JWT · require_finance_admin) revisa GET /api/v1/finance/leads"]
    AdminReview --> CreateClient["POST /api/v1/finance/clients · Calcula Digito Verificacion NIT DIAN Modulo-11"]
    CreateClient --> Contract["POST /api/v1/finance/contracts · Suscripcion SaaS / DataMaster-AI / Consultoria S1-S5"]
    Contract --> Invoice["POST /api/v1/finance/invoices · TaxStrategy (IVA 19% / Exento + Retefuente/ReteICA en Decimal)"]
    Invoice --> AutoJE1["AccountingFacade contabiliza Asiento Automatico (130505 CxC vs 413505/415505/415510 + 240801)"]
    AutoJE1 --> TriggerDB{"Constraint Trigger Diferido PostgreSQL: SUM(Debito) == SUM(Credito) > 0?"}
    TriggerDB -->|"No"| RollbackACID["Rollback ACID Inmediato · HTTP 400"]
    TriggerDB -->|"Si"| Posted["Asiento POSTED en finance.journal_entries"]
    Posted --> Payment["POST /api/v1/finance/invoices/{id}/payments · Actualiza Cartera + Asiento 111005 vs 130505"]
    Posted --> Expense["POST /api/v1/finance/expenses · Gastos Cloud GCP/Databricks + Asiento 513505/240802"]
    Payment & Expense --> Reports(["4 Estados Financieros SQL en Tiempo Real: Balance de Prueba · PyG · Flujo de Caja · Aging Cartera"])
```
