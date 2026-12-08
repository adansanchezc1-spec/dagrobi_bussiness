# Catálogo Maestro de Productos Tecnológicos y Servicios Profesionales B2B · DagroBI

**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Plataforma Tecnológica**: `DagroBI · AgroStatsApp v3.2.0` (`dagrobi-app`, [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp))  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `PLAN → DEVELOPMENT → OPERATIONS`  
**Skill Activa**: `01-requirements`, `03-development` & `05-maintenance`  

---

## 1. Mapa Integral del Portafolio de DagroBI

DagroBI articula una oferta híbrida **SaaS + Data-as-a-Service (DaaS) + Consultoría B2B**, compuesta por **5 Productos Tecnológicos de Software, Datos e Inteligencia Artificial**, un **Módulo Back-Office ERP de Clientes, CRM y Contabilidad PUC Colombia (`src/finance/`)** integrado en `DagroBI v3.2.0`, y **5 Líneas de Servicios Profesionales**:

```mermaid
flowchart TD
    subgraph PORTAFOLIO ["Portafolio Integral de DagroBI (StatsFirm Colombia · v3.2.0)"]
        subgraph PRODUCTOS ["A. Plataforma Tecnologica Core (DagroBI · AgroStatsApp v3.2.0)"]
            P1["Producto 1: Portal Corporativo B2B v2, Onboarding SMTP/JWT, Modal CRM, WhatsApp y GA4"]
            P2["Producto 2: Suite Analitica Ejecutiva D1-D8 (Plotly.js · 25 Preguntas A1-J1 · 10 Pruebas · Redis L2)"]
            P3["Producto 3: Explorador Multidimensional OLAP y Exportacion CSV Segura (dagrobi_*.csv · 2,84M filas)"]
            P4["Producto 4: Agente Cognitivo Autonomo DataMaster-AI (ReAct + SciPy + scikit-learn + Simplex HiGHS)"]
            P5["Producto 5: Lakehouse Gold en Databricks + Cache Multinivel L1/Redis 7 L2 (400 Usuarios)"]
            F1["Modulo Back-Office ERP: CRM Leads, Clientes NIT DIAN y Contabilidad Partida Doble PUC (PostgreSQL / Cloud SQL)"]
        end

        subgraph SERVICIOS ["B. Servicios Profesionales de Consultoria B2B"]
            S1["Servicio 1: Ingenieria de Procesos Agroempresariales (BPMN 2.0 y Automatizacion)"]
            S2["Servicio 2: Ciencia de Datos Agroempresarial (Modelos Predictivos y Prescriptivos)"]
            S3["Servicio 3: Analitica de Datos y BI de Mercado Nacional (Tableros a Medida)"]
            S4["Servicio 4: Curaduria y Calidad de Datos para el Agro (Gobierno DAMA-DMBOK 2)"]
            S5["Servicio 5: FinOps y Eficiencia Operativa (Optimizacion de Costos, Compras e Inventarios)"]
        end
    end

    P5 -->|"Acelera con Redis L2 y 2,84M registros certificados"| P2 & P3 & P4
    P1 -->|"Autentica JWT y captura leads en vivo"| P2 & P3 & P4 & F1
    P2 & P3 & P4 -->|"Habilitan entrega acelerada"| S1 & S2 & S3 & S4 & S5
    F1 -->|"Facturacion DIAN, Recaudos y FinOps PUC"| S1 & S2 & S3 & S4 & S5
```

---

## 2. Especificación Detallada de la Plataforma Core (`DagroBI · AgroStatsApp v3.2.0`)

### 2.1 Producto 1: Portal Corporativo B2B v2, Onboarding Verificado & Captura CRM
- **Ubicación en Código**: `app/landing/index.html`, `app/landing/register.html`, `app/landing/login.html`, `app/landing/assets/css/design_tokens.css`, `app/landing/assets/js/analytics.js`, `app/landing/assets/js/landing_ui.js`, `src/api/routers/auth_router.py`, `src/api/routers/leads_router.py`, `src/api/repositories/identity_repository.py`.
- **Propósito**: Canal digital de presentación del catálogo B2B, captura estructurada de solicitudes comerciales en PostgreSQL/Cloud SQL, verificación criptográfica de identidad corporativa y control de acceso seguro a la suite analítica.
- **Capacidades Técnicas (`v3.2.0`)**:
  1. **Sistema Visual *Bone & Emerald Editorial v2* (OKLCH)**: Alternancia tonal Hueso (`#F7F5EE`), Mineral Salvia (`#EEF4F0`) y Bosque Profundo (`#0A2317`) sin tonos naranjas/amarillos, wordmark editorial *Fraunces* `DagroBI`, métricas certificadas en Hero, banda de fuentes oficiales, **retícula Bento 6-col (`3+2`)** para los 5 servicios B2B y sección de **Testimonios y Validación Sectorial (`#testimonios`)**, cumpliendo contraste WCAG 2.2 AA.
  2. **Captura Comercial Omnicanal (`leads_router.py` + `analytics.js`)**: Modal inteligente de solicitud comercial (`#service-request-dialog`) conectado en vivo a `POST /api/v1/leads/request` (genera radicado `DBI-REQ-XXXXXXXX`), botón flotante de **WhatsApp Business** en landing y dashboard, y **Google Analytics 4 *privacy-first*** (cero PII, `anonymize_ip: true`) configurado dinámicamente desde `GET /api/v1/public/config` bajo CSP estricta en Nginx.
  3. **Registro Corporativo Atómico (`POST /api/v1/auth/register`)**: Captura Razón Social (`legal_name`), Correo Corporativo (`corporate_email`), Contraseña (`PBKDF2-HMAC-SHA256`, 600.000 iteraciones), Volumen Mensual en Toneladas (`monthly_volume_tons`) y Tipo de Operación (`operation_type`). Si el servidor SMTP (`no-reply@dagrobi.co`) falla, ejecuta `session.rollback()` para evitar cuentas huérfanas.
  4. **Verificación de Correo de Un Solo Uso (`POST /api/v1/auth/verify`)**: Enlace con token único válido por 24 horas. Solo las cuentas verificadas (`email_verified = True`) pueden obtener tokens de sesión.
  5. **Autenticación JWT Sin Estado y Alta Concurrencia (`POST /api/v1/auth/login` & `GET /api/v1/auth/me`)**: Emisión de Bearer JWT (`JWT_TTL_MINUTES=60`), reforzada en `v3.2.0` con caché efímero de verificación `PBKDF2` firmado con clave HMAC por proceso + lock *single-flight* que redujo la mediana de login bajo 400 usuarios concurrentes de `60.000 ms` a `750 ms`.

---

### 2.2 Producto 2: Suite Analítica Ejecutiva B2B (`Tableros D1–D8`)
- **Ubicación en Código**: `app/dash/index.html`, `app/dash/assets/dashboard/plotly_renderers.js`, `app/dash/assets/dashboard/dashboard_router_v3.js`, `app/dash/assets/dashboard/data_loader_v3.js`, `src/api/routers/dashboard_router.py`, `src/dataops/storage/analytics_repository.py`.
- **Propósito**: Monitoreo multidimensional de la cadena agroindustrial colombiana mediante 8 tableros especializados con filtros sincronizados (período desde/hasta, nivel territorial Departamento/Municipio DIVIPOLA, cultivo, variedad, plaza mayorista e inclusión opcional de estimaciones imputadas).
- **Catálogo de los 8 Tableros Analíticos**:

| Código | Nombre del Tablero | Tabla Fuente (Databricks Gold / Postgres) | Volumen Certificado | Preguntas (`A1–J1`) | Métodos Estadísticos y Visualización Plotly.js |
|:---:|---|---|---:|---|---|
| **D1** | **Panorama de Oferta Nacional** | `fact_produccion_eva` | `109.878` filas | `B1, B2, B3` | Evolución temporal de producción (Ton), área (Ha) y rendimiento (Ton/Ha) con pendiente robusta **Theil-Sen** ($\beta_{TS}$), media vs. mediana y $CV$ vs. $RSD$. |
| **D2** | **Territorio y Concentración** | `fact_produccion_eva` + `dim_geografia_divipola` | `109.878` filas + `1.104` mpios | `C1, C2` | Triple vista interactiva: **Mapa Cartográfico Coroplético GeoJSON** (`divipola_departments_mgn-2025.geojson`), **Treemap (%)** y **Ranking Pareto Top 15** con índice $HHI$, Gini espacial y ratio $CR_5$. |
| **D3** | **Abastecimiento Mayorista** | `fact_abastecimiento` (`sipsa_abastecimientos`) | `1.073.168` filas | `D1, D2, C2, F1` | **Diagrama Sankey** de los Top 15 corredores Origen-Destino, grafo dirigido ponderado $G=(V,E,W)$, distancias geodésicas Haversine y ranking de despensas municipales. |
| **D4** | **Precios Mayoristas y Arbitraje** | `fact_mercadeo_precios` (`sipsa_precios`) | `274.683` filas | `E1, E2, F2, OBJ-2` | Series comparativas multi-plaza (35+ centrales), volatilidad robusta ($MAD/\tilde{P}$), glifos de imputación MICE (`◇`) y prueba **Kruskal-Wallis ($H$)** para arbitraje espacial. |
| **D5** | **Riesgo Climático de Mercado** | `fact_clima_municipal` (`ideam_precipitacion`) | `15.150` filas | `F1, OBJ-4` | Gráfico hidroclimático de doble eje: Precipitación mensual (mm) + **Índice Estandarizado de Precipitación SPI-3** (ajuste Gamma de McKee) con umbral de sequía ($\le -1.5$) y correlación de Spearman. |
| **D6** | **Insumos y Canasta Agropecuaria** | `fact_precios_insumos` + `dim_ica_producto_insumo` | `1.334.701` filas + `10.108` insumos | `E3, I1` | Serie de **Términos de Intercambio ($TOT$)** con umbral de paridad $1.0$, análisis de presión inflacionaria de insumos y cruce con directorio B2B ICA (`2.542` empresas). |
| **D7** | **Valor Agregado Agroindustrial** | `vw_produccion_y_clima_municipal` / `fact_csaa_agroindustria` | `109.878` filas | `A1–A3, G1–G3` | Descomposición macroeconómica ($VBP = CI + VAB$), cuota agroindustrial y ranking de productividad del valor agregado ($VAB/VBP$ %). |
| **D8** | **Tendencias, Pruebas y Proyecciones** | `fact_mercadeo_precios` + Motor `forecasting.py` | `274.683` filas (series mensuales) | `E2, E3, I1, I2, J1, OBJ-3, OBJ-4` | **Torneo Machine Learning (`scikit-learn`)** de 5 regresores + Ensamble Stacking con backtest de 12 meses, cono de incertidumbre al 95% y significancia $-\log_{10}(p)$ de las 10 pruebas formales con control FDR Benjamini-Hochberg. |

---

### 2.3 Producto 3: Explorador Multidimensional OLAP & Motor de Exportación Segura
- **Ubicación en Código**: `src/api/routers/dashboard_router.py` (`/api/v1/dashboards/olap`, `/api/v1/dashboards/olap/export.csv`, `/api/v1/dashboards/datasets`), `app/dash/index.html` (`#matrix-card`).
- **Propósito**: Permitir a auditores, científicos de datos y analistas B2B inspeccionar y descargar microdatos curados directamente desde las 12 tablas/vistas del Lakehouse sin saturar la memoria del navegador.
- **Capacidades Técnicas**:
  - **Paginación y Filtrado Server-Side**: Selección dinámica entre las 12 tablas certificadas, filtro por año/período, búsqueda global de texto, código DIVIPOLA de departamento (2 dígitos) y municipio (5 dígitos), cultivo, grupo/categoría y tamaño de página configurable (`25`, `50`, `100`, `250`, `500` filas).
  - **Resumen de Contexto en Chips**: Visualización accesible de filtros activos con lectura de conteos totales.
  - **Exportación CSV en Streaming (`StreamingResponse`)**: Descarga paginada en bloques de 2.000 registros (`dagrobi_{dataset_id}.csv`) con codificación UTF-8 + BOM (`\ufeff`) para compatibilidad directa con Microsoft Excel y sanitización anti-inyección de fórmulas.

---

### 2.4 Producto 4: Agente Analítico Autónomo `DataMaster-AI`
- **Ubicación en Código**: `src/chatbot_agent/agent.py`, `src/chatbot_agent/stats_engine.py`, `src/chatbot_agent/database.py`, `src/api/routers/agent_router.py`.
- **Propósito**: Asistente cognitivo B2B capaz de responder preguntas de negocio en lenguaje natural ejecutando consultas SQL reales sobre los 2,84 millones de registros de Databricks SQL (acelerado con caché compartido `SharedCache` L1+Redis L2 de `180s` en consultas sin historial), aplicando pruebas de hipótesis bifurcadas, entrenando modelos predictivos en vivo y resolviendo problemas de optimización lineal.
- **Modelo de Acceso y Licenciamiento (`v3.2.0` — Política de Transparencia Sin Pasarela Simulada)**:
  - **Demostración Gratuita (`POST /api/v1/agent/demo-activate`)**: Permite a cualquier empresa verificada iniciar una sesión de demostración inmediata (`mode: "demo"`, `price_cop: null`). El antiguo endpoint de checkout simulado (`POST /api/v1/agent/activate`) retorna explícitamente **`HTTP 410 Gone`** (`billing_not_configured`) hasta integrar pasarela de pagos real, evitando simular cobros.
  - **Oferta Comercial B2B (Facturación Real en `schema finance`)**: Add-on Modular `DataMaster-AI` a precio de penetración de **`\$149.000 COP/mes + IVA`** (o incluido dentro del **Plan Agroindustria & IA Total de `\$199.000 COP/mes`**), facturado formalmente mediante el módulo contable `src/finance/` (cuenta PUC `415510 · Ingresos Licenciamiento Agente DataMaster-AI`).
  - Acceso administrativo permanente preconfigurado para `statsfirmco@gmail.com` (`ADMIN-FULL-ACCESS`, NIT `901.452.880-1`).

```mermaid
flowchart LR
    subgraph NLU ["1. Motor NLU Multi-Turno (agent.py)"]
        LEX["Lexicos Normalizados: 33 Deptos DIVIPOLA · 35+ Plazas · 50+ Cultivos · 400+ Insumos ICA"]
        MEM["Memoria Conversacional Multi-Turno (Herencia de Cultivo, Territorio y Plaza)"]
    end

    subgraph REACT ["2. Bucle Cognitivo ReAct"]
        TH["THOUGHT (Diagnostico de Intencion y Formulacion CRISP-DM)"]
        AC["ACTION (Ejecucion SQL parametrizada o Herramienta Matematica)"]
        OB["OBSERVATION (Validacion de Filas, Metricas y P-valores)"]
    end

    subgraph ENGINES ["3. Motores Matematicos Deterministas"]
        SQL["Databricks SQL Lakehouse (2,84M registros en vivo)"]
        STAT["StatsEnginePython (Ruta Parametrica vs. Ruta No Parametrica)"]
        ML["Torneo ML scikit-learn (RF, GBR, Ridge, Huber, Theil-Sen, Stacking)"]
        OPT["Solver Simplex HiGHS (scipy.optimize.linprog)"]
    end

    LEX & MEM --> TH
    TH --> AC
    AC --> SQL & STAT & ML & OPT
    SQL & STAT & ML & OPT --> OB
```

- **Capacidades Cognitivas y Matemáticas de `DataMaster-AI`**:
  1. **Comprensión de Lenguaje Natural (NLU) con Herencia de Contexto Multi-Turno**: Reconoce entidades sin importar tildes o variaciones léxicas y mantiene el estado conversacional entre turnos (ej. si el usuario pregunta por *"Aguacate Hass en Antioquia"* y luego dice *"¿y cuál es su pronóstico a 12 meses en Corabastos?"*, el agente fusiona ambas entidades).
  2. **Inferencia Estadística Bifurcada (`StatsEnginePython.execute_hypothesis_test`)**:
     - Evalúa normalidad con **Shapiro-Wilk** ($\alpha = 0.05$) y homocedasticidad con **Levene** ($\alpha = 0.05$).
     - Si ambos grupos son normales y homocedásticos $\to$ **Student t-test** + tamaño del efecto **Cohen's $d$** y **Hedges' $g$**.
     - Si ambos grupos son normales pero heterocedásticos $\to$ **Welch t-test (Satterthwaite)** + **Cohen's $d$ / Hedges' $g$**.
     - Si se viola la normalidad $\to$ **Mann-Whitney U** + **Correlación Rango-Biserial / Cliff's Delta** + Medianas e IQR.
  3. **Modelado Predictivo Supervisado (`StatsEnginePython.train_predictive_model` & `forecast_with_sklearn_ml`)**: Entrenamiento con validación cruzada 5-Fold (`KFold`) y torneo fuera de muestra con `RandomForestRegressor`, `GradientBoostingRegressor`, `Ridge`, `HuberRegressor` y `TheilSenRegressor`.
  4. **Investigación de Operaciones (`StatsEnginePython.solve_linear_optimization`)**: Programación lineal mediante el método **Simplex / Interior-Point (`HiGHS`)** de `scipy.optimize.linprog` para minimizar costos de transporte/insumos o maximizar margen sujeto a restricciones de capacidad y demanda.

---

### 2.5 Producto 5: Plataforma Lakehouse Gold (`agro_lakehouse.gold_star`) & Caché Multinivel `Redis 7 L2`
- **Ubicación en Código**: `src/dataops/storage/databricks_client.py`, `src/dataops/storage/analytics_repository.py`, `src/dataops/analytics/forecasting.py`, `src/api/cache.py`, `migrations/`.
- **Propósito**: Separar limpiamente responsabilidades (*Arquitectura Limpia v3.2.0*): la ingesta desde APIs gubernamentales (DANE, SIPSA, UPRA, IDEAM, ICA) y los notebooks analíticos corren exclusivamente en **Databricks Lakehouse**, mientras la aplicación web/API consume la capa Gold (`agro_lakehouse.gold_star`) con **caché compartido multinivel (`L1` local + `Redis 7 L2` comprimido `zlib`, coalescencia *single-flight* y *circuit breaker* de 15s)**, logrando respuestas de `13–280 ms` bajo **400 usuarios concurrentes**.
- **Inventario Certificado en Databricks Unity Catalog (`agro_lakehouse.gold_star`)**:

| # | Tabla / Vista en `agro_lakehouse.gold_star` | Tipo en Esquema Estrella | Registros Certificados | Dominio y Fuente Oficial |
|:---:|---|---|---:|---|
| 1 | `fact_precios_insumos` | Tabla de Hechos | `1.334.701` | Precios municipales de insumos agropecuarios (DANE SIPSA-I) |
| 2 | `fact_abastecimiento` | Tabla de Hechos | `1.073.168` | Flujos físicos de abastecimiento Origen-Destino en kg/ton (DANE SIPSA-A) |
| 3 | `fact_mercadeo_precios` | Tabla de Hechos | `274.683` | Series históricas de precios mayoristas por plaza y producto (DANE SIPSA-P) |
| 4 | `fact_produccion_eva` | Tabla de Hechos | `109.878` | Evaluaciones Agropecuarias Municipales: área, producción y rendimiento (UPRA EVA) |
| 5 | `vw_produccion_y_clima_municipal` | Vista Analítica Gold | `109.878` | Cruce armonizado por DIVIPOLA y año entre producción agrícola EVA y régimen climático |
| 6 | `fact_clima_municipal` | Tabla de Hechos | `15.150` | Precipitación mensual e indicadores hidroclimáticos por municipio (IDEAM) |
| 7 | `dim_ica_producto_insumo` | Dimensión Conformada | `10.108` | Catálogo oficial de insumos agrícolas registrados ante el ICA |
| 8 | `vw_directorio_b2b_insumos_ica` | Vista Analítica B2B | `10.108` | Directorio relacional de productos insumos cruzado con empresas fabricantes/titulares |
| 9 | `dim_ica_empresa` | Dimensión Conformada | `2.542` | Empresas productoras, importadoras y titulares de registros ICA |
| 10 | `dim_geografia_divipola` | Dimensión Conformada | `1.104` | Catálogo territorial oficial DANE DIVIPOLA (33 departamentos, 1.104 municipios) |
| 11 | `dim_tiempo` | Dimensión Conformada | `96` | Calendario analítico mensual/anual para alineación de series temporales |
| 12 | `dq_governance_audit_log` | Auditoría DAMA-DMBOK | `9` | Bitácora de auditoría de calidad de datos, completitud y reglas DAMA-DMBOK 2 |
| — | **TOTAL LAKEHOUSE CERTIFICADO** | **Esquema Estrella Gold** | **`2.842.625`** | **Cobertura Nacional Multi-Fuente (33 Departamentos · 1.104 Municipios)** |

---

### 2.6 Módulo Back-Office ERP: Clientes B2B, CRM Comercial y Contabilidad por Partida Doble (`src/finance/`)
- **Ubicación en Código**: `src/finance/models.py`, `src/finance/accounting_service.py`, `src/finance/tax_engine.py`, `src/finance/ledger_rules.py`, `src/finance/seed_puc.py`, `src/api/routers/finance_router.py`, `src/api/routers/leads_router.py`, `migrations/versions/0006_clients_finance_accounting.py`, `infra/docker-compose.gcp.yml`.
- **Propósito**: Soportar la operación comercial, facturación electrónica DIAN, recaudos, control de gastos FinOps (GCP/Databricks) y contabilidad oficial colombiana bajo **Partida Doble estricta** y **PUC Colombia (Decreto 2650 / NIIF PyMEs)** sobre PostgreSQL 16 / **Google Cloud SQL**.
- **Capacidades Clave**:
  - **10 Tablas Relacionales en Esquema `finance`**: `clients`, `service_requests`, `contracts`, `chart_of_accounts` (36 cuentas PUC SaaS/Consultoría/IA), `invoices`, `invoice_lines`, `payments`, `expenses`, `journal_entries`, `journal_entry_lines`.
  - **Motor Tributario Colombiano en `Decimal` Exacto (`NUMERIC(18,2)`)**: Cálculo automático del dígito de verificación NIT DIAN módulo-11 (`compute_dian_nit_dv`) y estrategias tributarias (`StandardVatTaxStrategy` 19% IVA + Retefuente/ReteICA y `ExemptTaxStrategy`).
  - **Garantía ACID de Partida Doble a Nivel de Base de Datos**: Función `finance.fn_enforce_balanced_journal()` y 2 *Constraint Triggers* diferidos (`DEFERRABLE INITIALLY DEFERRED`) que impiden confirmar cualquier asiento descuadrado ($\sum \text{Débito} \ne \sum \text{Crédito}$).
  - **4 Estados Financieros en Tiempo Real (Vistas SQL)**: Balance de Prueba (`vw_trial_balance`), Estado de Resultados (`vw_income_statement`), Flujo de Caja Mensual (`vw_cash_flow_monthly`) y Edades de Cartera (`vw_accounts_receivable_aging`).

---

## 3. Especificación de los 5 Servicios Profesionales B2B

| Código | Línea de Servicio B2B | Líder de Entrega | Colaboradores | Problema de Negocio que Resuelve | Entregables Normativos y Criterio de Aceptación |
|:---:|---|---|---|---|---|
| **S1** | **Ingeniería de Procesos Agroempresariales** | Consultoría de Procesos y FinOps (`PF`) | Responsable de Cuenta (`DA`), Dueño de Proceso del Cliente (`CL`) | Flujos operativos manuales, cuellos de botella en acopio/comercialización mayorista y falta de estandarización documental. | • Diagramas BPMN 2.0 AS-IS y TO-BE con BPMN-DI.<br/>• Manual de procedimientos estandarizados y matriz de riesgos.<br/>• **Aceptación**: Firma del Dueño del Proceso del cliente (`QG-5`). |
| **S2** | **Ciencia de Datos Agroempresarial** | Ciencia de Datos y Econometría (`CI`) | `DO`, `DS`, `BI`, Patrocinador del Cliente (`CL`) | Incertidumbre en precios mayoristas, estacionalidad de cosechas, riesgo hidroclimático ENSO y asignación subóptima de compras/rutas. | • Modelos predictivos (SARIMAX / Torneo ML `scikit-learn`) y prescriptivos (Simplex HiGHS).<br/>• Reporte de backtest fuera de muestra y ficha metodológica CRISP-DM.<br/>• **Aceptación**: Revisión técnica independiente (`QG-3`) y aprobación del cliente. |
| **S3** | **Analítica de Datos y BI de Mercado Nacional** | Analítica BI y UX (`BI`) | `DO`, `DS`, Usuarios Validadores (`CL`) | Ceguera ejecutiva sobre arbitraje entre plazas mayoristas, concentración territorial ($HHI$) y evolución de insumos. | • Configuración y despliegue de Suite `D1–D8` + `OLAP`.<br/>• Contrato semántico de datos, guía de adopción y cobertura explícita.<br/>• **Aceptación**: Validación de datos (`QG-2`) y prueba UAT con usuarios (`QG-4`). |
| **S4** | **Curaduría y Calidad de Datos para el Agro** | Product Owner de Datos / Data Steward (`DS`) | `DO`, Dueño del Dato del Cliente (`CL`) | Bases de datos corporativas con duplicados, códigos territoriales inconsistentes, valores nulos no diagnosticados y errores de unidad. | • Diagnóstico de nulos (Rubin 1976: MCAR/MAR/MNAR).<br/>• Pipeline de deduplicación, armonización DIVIPOLA e imputación controlada.<br/>• **Aceptación**: Aprobación de reglas y catálogo por el Dueño del Dato. |
| **S5** | **FinOps y Eficiencia Operativa** | Consultoría de Procesos y FinOps (`PF`) | `DS`, `DO`, Finanzas y Operaciones (`CL`) | Sobrecostos en compras de agroinsumos, erosión de términos de intercambio ($TOT$), merma logística y rotación ineficiente de inventarios. | • Línea base financiera auditada contra datos autorizados.<br/>• Tablero de indicadores de costo/tonelada y plan de ahorro.<br/>• **Aceptación**: Verificación contable de ahorros contra la línea base autorizada. |
