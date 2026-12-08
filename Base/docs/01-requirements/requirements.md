# Especificación de Requerimientos de Software y Datos (SRS) · DagroBI · AgroStatsApp 3.2

**Proyecto**: DagroBI · AgroData Intelligence Platform (`AgroStatsApp` / paquete `dagrobi-app`)  
**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `PLAN`  
**Skill Activa**: `01-requirements`  
**Estándar Normativo**: IEEE 830-1998 / ISO/IEC/IEEE 29148:2018 · SWEBOK v4 Cap. 1 · DAMA-DMBOK 2 · Decreto 2650 (PUC Colombia)  

---

## 1. Segmentación Formal del Problema de Negocio

### 1.1 ¿Qué problema resuelve?
El sector agroindustrial y de comercialización mayorista en Colombia enfrenta una **asimetría severa de información y fragmentación de fuentes oficiales**:
1. Los datos de oferta agrícola (UPRA EVA), flujos de abastecimiento (DANE SIPSA-A), precios mayoristas (DANE SIPSA-P), costos de insumos (DANE SIPSA-I e ICA), cuentas satélite agroindustriales (DANE CSAA) y anomalías hidroclimáticas (IDEAM) se publican en formatos heterogéneos (servicios SOAP WSDL, APIs Socrata, anexos Excel/ZIP) con granularidades espaciales y temporales incompatibles.
2. Las decisiones de arbitraje inter-plaza, compra de agroinsumos y planeación de acopio suelen apoyarse en promedios simples que colapsan ante valores atípicos (*outliers* por paros viales, heladas o fenómenos ENSO) o en series con valores faltantes no diagnosticados.
3. No existía una plataforma B2B que unificara estas fuentes bajo un **Lakehouse gobernado con trazabilidad criptográfica SHA-256**, expusiera **contrastes formales de hipótesis (Marco Dual Paramétrico vs. No Paramétrico Robusto)** y proveyera un **Agente Cognitivo ReAct (`DataMaster-AI`)** conectado en vivo a 2,84 millones de registros.

### 1.2 ¿Cómo lo resuelve?
Mediante **DagroBI · AgroStatsApp v3.2.0**, una plataforma modular B2B de arquitectura limpia compuesta por:
- **Portal Corporativo v2 & Onboarding Verificado**: Interfaz *Bone & Emerald Editorial v2* con retícula Bento `3+2`, testimonios validados, modal comercial CRM conectado a PostgreSQL/Cloud SQL (`POST /api/v1/leads/request`), botón flotante WhatsApp Business, telemetría GA4 sin PII y registro empresarial con confirmación SMTP single-use + sesiones JWT.
- **Lakehouse Gold en Databricks + Caché Multinivel `L1 + Redis 7 L2`**: La ingesta y curaduría desde APIs gubernamentales se ejecuta exclusivamente en el pipeline Medallion de **Databricks (`agro_lakehouse.gold_star`, 2.842.625 registros)**; la aplicación web/API consume la capa Gold acelerada con `SharedCache` (compresión `zlib`, coalescencia *single-flight* y *circuit breaker* de `15s`) soportando **400 usuarios concurrentes**.
- **Suite Analítica Ejecutiva (`D1–D8` + `OLAP`)**: 8 tableros interactivos en Plotly.js y un explorador multidimensional paginado en servidor con exportación CSV segura (`dagrobi_<dataset_id>.csv`).
- **Agente Autónomo `DataMaster-AI`**: Motor NLU semántico multi-turno con bucle cognitivo ReAct, inferencia estadística bifurcada (`SciPy`), torneo de Machine Learning (`scikit-learn`) y optimización lineal Simplex (`HiGHS`), habilitado mediante demostración gratuita (`POST /api/v1/agent/demo-activate`) y perfil administrador.
- **Back-Office CRM, Finanzas y Contabilidad por Partida Doble (`schema finance`)**: Gestión de clientes B2B (cálculo DIAN DV NIT), contratos, facturación electrónica (IVA/Retefuente/ReteICA en `NUMERIC(18,2)`), recaudos, gastos FinOps, Plan Único de Cuentas **PUC Colombia** y Libro Diario con *Constraint Triggers* diferidos de Partida Doble desplegable en **Google Cloud SQL PostgreSQL 16**.

### 1.3 Dominio del Problema
**Inteligencia de Mercados Agroindustriales, Comercialización Mayorista, Abastecimiento Alimentario, Agroinsumos y Riesgo Hidroclimático en Colombia (B2B)**.

### 1.4 Matriz de Stakeholders (Partes Interesadas)

| Rol / Stakeholder | Interés Principal en el Sistema | Nivel de Influencia |
|---|---|---|
| **Comercializadores Mayoristas B2B** | Identificar oportunidades de arbitraje espacial de precios (`D4`), corredores de abastecimiento (`D3`) y pronósticos a 12 meses (`D8`). | **Alto** |
| **Empresas Agroindustriales y Procesadoras** | Monitorear oferta física municipal (`D1/D2`), riesgo climático SPI-3 (`D5`) y eficiencia de transformación VAB/VBP (`D7`). | **Alto** |
| **Gremios y Federaciones Agropecuarias** | Evaluar concentración territorial ($HHI$, Gini, $CR_5$), términos de intercambio ($TOT$) y competitividad sectorial. | **Alto** |
| **Fabricantes y Comercializadores de Insumos** | Analizar presión inflacionaria de agroinsumos (`D6`) y consultar el directorio B2B de 10.108 registros ICA y 2.542 empresas. | **Medio-Alto** |
| **Product Owner de Datos / Data Steward (`DS`)** | Auditar linaje, completitud Rubin (MCAR/MAR/MNAR), preservación de varianza en imputación y cumplimiento DAMA-DMBOK 2. | **Alto** |
| **Equipo Ingeniería DataOps y Ciencia de Datos (`DO`/`CI`)** | Mantener la disponibilidad de conectores SOAP/Socrata, Databricks SQL Warehouse, pruebas unitarias y modelos ML/Simplex. | **Alto** |

---

## 2. Especificación de Requerimientos Funcionales (`RF-001` a `RF-030`)

| ID | Módulo | Descripción del Requerimiento Funcional (ISO/IEC/IEEE 29148) | Prioridad | Entidad Principal | Caso de Uso |
|:---:|---|---|:---:|---|---|
| **RF-001** | Portal B2B | El sistema debe presentar en la ruta raíz (`/`) el portal comercial B2B con el catálogo oficial de 5 servicios profesionales, áreas de análisis y acceso a registro/login. | Alta | `PortalLanding` | `UC-001` |
| **RF-002** | Identidad | El sistema debe permitir el registro de empresas (`POST /api/v1/auth/register`) capturando razón social, correo corporativo, contraseña, volumen mensual (ton) y tipo de operación. | Alta | `Company` | `UC-002` |
| **RF-003** | Identidad | El sistema debe generar un token criptográfico de verificación de un solo uso con vigencia de 24 horas, almacenar su hash y enviarlo por SMTP al correo corporativo registrado. | Alta | `EmailVerificationToken` | `UC-002` |
| **RF-004** | Identidad | El sistema debe revertir (`rollback`) la creación de la cuenta pendiente si el despacho del correo SMTP falla, garantizando atomicidad transaccional. | Alta | `Company` | `UC-002` |
| **RF-005** | Identidad | El sistema debe activar la cuenta corporativa (`POST /api/v1/auth/verify`) al consumir un token válido no expirado y marcarlo como consumido. | Alta | `EmailVerificationToken` | `UC-003` |
| **RF-006** | Identidad | El sistema debe autenticar empresas verificadas (`POST /api/v1/auth/login`) validando el hash PBKDF2 y emitiendo un Bearer JWT con tiempo de vida acotado. | Alta | `Company` | `UC-004` |
| **RF-007** | Identidad | El sistema debe bloquear el inicio de sesión (`HTTP 403`) a cualquier cuenta cuyo correo corporativo aún no haya sido verificado (`email_verified == False`). | Alta | `Company` | `UC-004` |
| **RF-008** | Analítica BI | El sistema debe exponer el estado de disponibilidad y procedencia de los tableros `D1–D8` y `OLAP` (`GET /api/v1/dashboards/status`) indicando fuente, estado y razón. | Alta | `DashboardStatus` | `UC-005` |
| **RF-009** | Analítica BI | El sistema debe proveer opciones dinámicas de filtrado territorial (departamento/municipio DIVIPOLA), cultivo, variedad y plaza mayorista (`GET /api/v1/dashboards/filters`). | Alta | `DashboardFilters` | `UC-005` |
| **RF-010** | Analítica BI | El tablero **D1** debe visualizar la evolución de producción (Ton), área (Ha) y rendimiento (Ton/Ha) con regresión robusta Theil-Sen sobre `fact_produccion_eva`. | Alta | `fact_produccion_eva` | `UC-006` |
| **RF-011** | Analítica BI | El tablero **D2** debe visualizar la concentración territorial mediante Mapa Coroplético GeoJSON DIVIPOLA, Treemap (%) y Ranking Pareto Top 15 con índice $HHI$. | Alta | `fact_produccion_eva` | `UC-006` |
| **RF-012** | Analítica BI | El tablero **D3** debe visualizar los corredores logísticos Origen-Destino de abastecimiento mayorista mediante Diagrama Sankey y ranking sobre `fact_abastecimiento` (1,07M filas). | Alta | `fact_abastecimiento` | `UC-006` |
| **RF-013** | Analítica BI | El tablero **D4** debe visualizar series de precios mayoristas por plaza/producto, volatilidad robusta ($MAD/\tilde{P}$) y brechas de arbitraje inter-plaza sobre `fact_mercadeo_precios`. | Alta | `fact_mercadeo_precios` | `UC-006` |
| **RF-014** | Analítica BI | El tablero **D5** debe visualizar el régimen de precipitación mensual (mm) y anomalías hidroclimáticas (SPI-3) sobre `fact_clima_municipal`. | Alta | `fact_clima_municipal` | `UC-006` |
| **RF-015** | Analítica BI | El tablero **D6** debe visualizar la evolución de precios de insumos agropecuarios, términos de intercambio ($TOT$) y directorio ICA sobre `fact_precios_insumos` (1,33M filas). | Alta | `fact_precios_insumos` | `UC-006` |
| **RF-016** | Analítica BI | El tablero **D7** debe visualizar el valor agregado agroindustrial y la relación producción-clima sobre `vw_produccion_y_clima_municipal` / `fact_csaa_agroindustria`. | Media-Alta | `vw_produccion_y_clima_municipal` | `UC-006` |
| **RF-017** | Ciencia de Datos | El tablero **D8** debe ejecutar en tiempo real un torneo de 5 regresores Machine Learning (`scikit-learn`) + Stacking con backtest fuera de muestra y cono de pronóstico al 95%. | Alta | `ForecastEngine` | `UC-007` |
| **RF-018** | OLAP | El explorador **OLAP** (`GET /api/v1/dashboards/olap`) debe paginar y filtrar en servidor cualquiera de las 12 tablas/vistas certificadas del Lakehouse. | Alta | `OLAPView` | `UC-008` |
| **RF-019** | OLAP / Seguridad | El motor de exportación (`GET /api/v1/dashboards/olap/export.csv`) debe transmitir el dataset filtrado en streaming CSV UTF-8 con BOM y neutralizar fórmulas ejecutables (`=+-@\t\r`). | Alta | `OLAPExport` | `UC-008` |
| **RF-020** | Agente IA | El sistema debe gestionar el estado de acceso del agente `DataMaster-AI` (`GET /api/v1/agent/status`, `POST /api/v1/agent/demo-activate`) habilitando demostración gratuita o acceso permanente para administradores (`statsfirmco@gmail.com`), y retornar `HTTP 410 Gone` en `/agent/activate` mientras no exista pasarela de pago real. | Alta | `AgentLicense` | `UC-009` |
| **RF-021** | Agente IA | El agente `DataMaster-AI` (`POST /api/v1/agent/chat`) debe procesar consultas en lenguaje natural con memoria multi-turno, caché compartido `SharedCache` (`180s` en consultas sin historial) y trazabilidad cognitiva ReAct (`THOUGHT → ACTION → OBSERVATION`). | Alta | `DataMasterAgent` | `UC-010` |
| **RF-022** | Agente IA | El motor estadístico del agente (`POST /api/v1/agent/tools/execute`) debe ejecutar contrastes de hipótesis bifurcados (Shapiro-Wilk + Levene $\to$ Student t / Welch t / Mann-Whitney U) y optimización lineal Simplex HiGHS. | Alta | `StatsEnginePython` | `UC-010` |
| **RF-023** | DataOps / Lakehouse | La ingesta y curaduría desde fuentes gubernamentales (DANE/SIPSA/UPRA/IDEAM/ICA) y notebooks analíticos deben ejecutarse exclusivamente en el pipeline Medallion de **Databricks Lakehouse (`agro_lakehouse.gold_star`)**, manteniendo la aplicación web/API libre de código legacy de ingesta local. | Alta | `DatabricksLakehouse` | `UC-011` |
| **RF-024** | Lakehouse / Resiliencia | Ante fallo de red o timeout en consultas externas, la aplicación debe fallar explícitamente sin fabricar datos sintéticos, degradar el caché a `memory-l1` si Redis no responde (circuit breaker `15s`) y preservar las cargas válidas previas. | Crítica | `SharedCache` / `DatabricksClient` | `UC-011` |
| **RF-025** | Lakehouse | El cliente `databricks_client.py` debe soportar consultas parametrizadas contra `agro_lakehouse.gold_star` mediante conector nativo Thrift/Arrow, SQLAlchemy o fallback transparente a SQL Statement Execution REST API, acelerado con caché `L1 + Redis 7 L2` (`300s`) y *HTTPAdapter* keep-alive de 64 sockets. | Alta | `DatabricksClient` | `UC-012` |
| **RF-026** | Portal / CRM | El sistema debe exponer configuración pública no secreta de GA4 y WhatsApp Business (`GET /api/v1/public/config`) y registrar solicitudes comerciales B2B desde el modal de la landing (`POST /api/v1/leads/request`) en `finance.service_requests` devolviendo radicado `DBI-REQ-XXXXXXXX`. | Alta | `ServiceRequest` | `UC-013` |
| **RF-027** | Finanzas / CRM | El módulo administrativo (`/api/v1/finance/clients`, `/contracts`, `/leads`, restringido a `ADMIN_EMAILS`) debe registrar clientes B2B calculando automáticamente el dígito de verificación NIT según algoritmo oficial DIAN módulo-11 (`compute_dian_nit_dv`) y vincular contratos recurrentes. | Alta | `Client` / `Contract` | `UC-014` |
| **RF-028** | Contabilidad PUC | El sistema debe mantener el Plan Único de Cuentas **PUC Colombia** (`finance.chart_of_accounts`, Decreto 2650 / NIIF PyMEs) mediante carga idempotente (`/api/v1/finance/puc/seed`) con cuentas de Activo, Pasivo, Patrimonio, Ingresos (SaaS/Consultoría/IA), Gastos FinOps y Costos. | Alta | `ChartOfAccount` | `UC-014` |
| **RF-029** | Facturación / Contabilidad | Al emitir facturas (`/api/v1/finance/invoices`), registrar recaudos (`/invoices/{id}/payments`) o registrar gastos FinOps (`/expenses`), `AccountingFacade` debe calcular impuestos en `Decimal` exacto (IVA/Retefuente/ReteICA) y contabilizar automáticamente el asiento balanceado en el Libro Diario (`journal_entries`). | Crítica | `Invoice` / `Payment` / `Expense` / `JournalEntry` | `UC-014` |
| **RF-030** | Estados Financieros | El motor PostgreSQL debe hacer cumplir la Partida Doble ($\sum\text{Débito} = \sum\text{Crédito} > 0$) mediante *Constraint Triggers* diferidos y exponer 4 reportes financieros vía `/api/v1/finance/reports/{report_name}` (`trial-balance`, `income-statement`, `cash-flow`, `ar-aging`). | Crítica | `JournalEntry` / Vistas SQL | `UC-014` |

---

## 3. Especificación de Requerimientos No Funcionales (`RNF-001` a `RNF-018`)

| ID | Categoría ISO 25010 | Descripción del Requerimiento No Funcional | Métrica / Criterio de Verificación |
|:---:|---|---|---|
| **RNF-001** | Eficiencia de Desempeño | Latencia y throughput sostenido bajo carga de **400 usuarios concurrentes** (`locustfile.py`). | Mediana global (P50) `14–56 ms`, tableros `D1–D8` `13–280 ms`, `OLAP` `18–130 ms`, throughput útil `102–176 req/s` y tasa de fallos `0.00%` (ráfaga 30s) / `< 1.5%` sostenido. |
| **RNF-002** | Eficiencia de Desempeño | Aceleración multi-worker mediante caché compartido multinivel `L1 + Redis 7 L2` (`src/api/cache.py`). | Redis `512 MB` (`allkeys-lru`), compresión `zlib` para payloads $\ge 2\text{ KB}$ (ej. `D6` `715 KB` $\to$ `~65 KB`), coalescencia *single-flight* y degradación automática a `memory-l1` con *circuit breaker* de `15s`. |
| **RNF-003** | Seguridad / Desempeño | Protección criptográfica de contraseñas corporativas en reposo sin estrangular CPU en logins masivos. | `PBKDF2-HMAC-SHA256` (`600.000` iteraciones) con caché efímero en memoria firmado con clave HMAC por proceso + lock *single-flight* solo para credenciales válidas (mediana login `750 ms` a 400 usuarios). |
| **RNF-004** | Seguridad | Autenticación de API sin estado con expiración estricta y RBAC para módulo financiero. | Bearer JWT firmado con `JWT_SECRET_KEY` ($\ge 32\text{ bytes}$), `JWT_TTL_MINUTES=60` y dependencia `require_finance_admin` (`HTTP 403` a no administradores) en `/api/v1/finance/*`. |
| **RNF-005** | Seguridad | Protección contra ejecución remota de comandos en hojas de cálculo (OWASP CSV Injection) y cabeceras HTTP seguras. | $100\%$ de celdas string iniciadas con `=`, `+`, `-`, `@`, `\t`, `\r` prefijadas con `'` en `dagrobi_<dataset_id>.csv`; Nginx con CSP estricta, `nosniff`, `frame-ancestors 'none'` y `server_tokens off`. |
| **RNF-006** | Fiabilidad / Integridad | Integridad monetaria exacta y Partida Doble inquebrantable en contabilidad (`schema finance`). | $100\%$ de montos en `NUMERIC(18,2)` / `Decimal` (`ROUND_HALF_UP`, prohibido `float`) y triggers `DEFERRABLE INITIALLY DEFERRED` en PostgreSQL que rechazan asientos descuadrados. |
| **RNF-007** | Calidad de Datos (ISO 25012) | Preservación de la estructura de varianza durante imputación estadística en capa Silver (Databricks). | Desviación relativa de desviación estándar $|\Delta\sigma/\sigma| < 0.10$ y columna booleana `_is_imputed`. |
| **RNF-008** | Exactitud Estadística | Control de tasa de falsos descubrimientos en pruebas múltiples de hipótesis (`D8`). | Nivel de significancia nominal $\alpha = 0.05$ ajustado mediante procedimiento **Benjamini-Hochberg (FDR $Q = 0.05$)**. |
| **RNF-009** | Usabilidad / Accesibilidad | Cumplimiento de diseño centrado en el humano, paleta *Bone & Emerald Editorial v2* y privacidad analítica. | Contraste visual **WCAG 2.2 Nivel AA**, navegación completa por teclado, roles ARIA, paleta OKLCH sin tonos naranjas y GA4 con `anonymize_ip: true` y cero PII. |
| **RNF-010** | Usabilidad / Transparencia | Visibilidad explícita de estados del sistema (Heurística #1 de Nielsen). | Los 6 estados de interfaz (`loading`, `ready`, `partial`, `empty`, `stale`, `error`) deben mostrarse explícitamente en cada panel. |
| **RNF-011** | Mantenibilidad | Calidad estructural del código fuente Python, ausencia de código muerto (*Lava Flow*) y pruebas automatizadas. | Cumplimiento 100% `ruff` (PEP 8, longitud de línea 100, Python 3.11+), dependencias mínimas de producción (`pyproject.toml`) y suite unitaria/carga (`pytest` + `locust`). |
| **RNF-012** | Mantenibilidad / Arquitectura | Desacoplamiento arquitectónico bajo principios SOLID. | Separación estricta entre Routers (`src/api/routers`), Schemas (`src/api/schemas`), Caché (`src/api/cache.py`), Repositorios (`src/dataops/storage`), Finanzas (`src/finance`) y Motores Analíticos (`src/chatbot_agent`, `src/dataops/analytics`). |
| **RNF-013** | Portabilidad / Despliegue | Empaquetado reproducible multi-servicio en Docker Compose y soporte Cloud SQL gestionado. | `docker-compose.yml` unificado en raíz con 5 servicios (`postgres`, `redis`, `mailpit`, `api` 4 workers, `web` Nginx keepalive 128) + override opcional `infra/docker-compose.gcp.yml` con **Cloud SQL Auth Proxy v2.14.1 (mTLS)**. |
| **RNF-014** | Gobernanza IA (ISO 42001) | Explicabilidad y determinismo en respuestas del agente `DataMaster-AI`. | Cada respuesta incluye traza explícita `THOUGHT → ACTION → OBSERVATION`, consulta SQL ejecutada y métricas verificables; cero alucinación numérica. |
| **RNF-015** | Disponibilidad | Tolerancia a fallos de Redis, Databricks y sobrecarga de conexiones. | Circuit breaker `15s` en Redis, `proxy_next_upstream` en Nginx, pool SQLAlchemy `pool_size=20` / `max_overflow=30` por worker y PostgreSQL `max_connections=300`. |
| **RNF-016** | Capacidad Cloud | Huella de memoria acotada para dimensionamiento rentable en producción. | Consumo estable medido `~1.46 GiB` (picos `~3.5–4.5 GiB` a 400 usuarios), operable sobre VM de `4 vCPU / 8–16 GB RAM` + Redis `512 MB–1 GB`. |
| **RNF-017** | Observabilidad | Sonda de liveness no bloqueante y readiness verificando BD + caché. | `GET /api/v1/health/live` (`async def`, P50 `7–44 ms`) y `GET /api/v1/health/ready` reportando `database: connected` y `cache: redis-l2+memory-l1`. |
| **RNF-018** | Privacidad | Protección de datos personales y corporativos en telemetría web (Ley 1581). | Cero envío de correo, teléfono, NIT o nombres propios a Google Analytics 4 (`analytics.js`). |

---

## 4. Restricciones del Sistema (`R-001` a `R-008`)

| ID | Tipo de Restricción | Descripción Normativa |
|:---:|---|---|
| **R-001** | Alcance de Dominio | El sistema excluye gestión interna de fincas, nómina de cuadrillas, sensores IoT de parcela e inventarios pecuarios/ganaderos. |
| **R-002** | Stack Tecnológico Backend | Python `>=3.11`, FastAPI `>=0.115`, Uvicorn `>=0.30` (4 workers), Redis `>=5,<7`, SQLAlchemy `>=2.0`, Alembic `>=1.13`, Pydantic `>=2.8`, SciPy `>=1.13`, scikit-learn `>=1.5`, statsmodels `>=0.14`, Locust `>=2.31`. |
| **R-003** | Almacenamiento Híbrido | PostgreSQL 16 local o **Google Cloud SQL PostgreSQL 16** (`identity`, `analytics`, `finance`), **Redis 7 Alpine** (caché L2 compartido) y **Databricks Unity Catalog (`agro_lakehouse.gold_star`)** para el Lakehouse nacional de 2,84M registros. |
| **R-004** | Estándar Territorial | Toda agregación geográfica municipal o departamental debe utilizar exclusivamente códigos oficiales **DANE DIVIPOLA** (2 dígitos departamento, 5 dígitos municipio). Prohibido inventar códigos territoriales. |
| **R-005** | Semántica Contable CSAA y PUC | En `D7` (CSAA), está prohibido sumar cuentas heterogéneas (`VBP = CI + VAB`); en el módulo `finance`, todo asiento `posted` debe cumplir estrictamente $\sum \text{Débito} = \sum \text{Crédito}$ usando cuentas válidas del PUC Colombia. |
| **R-006** | Umbral de Pronóstico Formal | El pronóstico econométrico/ML (`D8`) exige validación fuera de muestra (backtest) y reporta bloqueo explícito (`state: empty/blocked`) si la serie filtrada posee menos de 8 observaciones mensuales válidas. |
| **R-007** | Homologación Hidroclimática | En el tablero `D5`, no se debe inferir correlación causal clima-precio sin unión espaciotemporal DIVIPOLA validada y contraste de correlación por rangos de Spearman con rezago. |
| **R-008** | Rutas Canónicas y Separación Ingesta/App | Nginx sirve exclusivamente las rutas canónicas `app/landing/` y `app/dash/` (`ADR-003`). La ingesta primaria de fuentes gubernamentales reside exclusivamente en Databricks, no en la app web/API (`ADR-006`). |

---

## 5. Glosario Normativo del Dominio Agroindustrial y Estadístico

| Término / Sigla | Definición Oficial en DagroBI |
|---|---|
| **DANE SIPSA (P / A / I)** | Sistema de Información de Precios y Abastecimiento del Sector Agropecuario del DANE: Precios Mayoristas (`SIPSA-P`), Abastecimiento de Alimentos (`SIPSA-A`) e Insumos y Factores Asociados a la Producción (`SIPSA-I`). |
| **UPRA EVA** | Evaluaciones Agropecuarias Municipales publicadas por la Unidad de Planificación Rural Agropecuaria (área sembrada, área cosechada, producción en toneladas y rendimiento en Ton/Ha). |
| **DANE CSAA** | Cuenta Satélite Piloto de la Agroindustria del DANE: mide Valor Bruto de la Producción ($VBP$), Consumo Intermedio ($CI$) y Valor Agregado Bruto ($VAB$). |
| **DIVIPOLA** | División Político-Administrativa de Colombia (estándar DANE de codificación geográfica de 2 dígitos para los 33 departamentos/distrito capital y 5 dígitos para los 1.104 municipios). |
| **HHI (Herfindahl-Hirschman)** | Índice de concentración económica o territorial definido como $HHI = \sum_{i=1}^{N} s_i^2$, donde $s_i$ es la cuota de participación del territorio o plaza $i$. |
| **TOT (Términos de Intercambio)** | Relación entre el índice de precios al productor/mayorista del cultivo y el índice de costos de la canasta de insumos agrícolas: $TOT = (P_{\text{cultivo}}/P_0) / (I_{\text{insumo}}/I_0)$. Un valor $< 1.0$ indica deterioro del margen del productor. |
| **SPI-3** | *Standardized Precipitation Index* a escala de 3 meses, obtenido ajustando una distribución Gamma a la precipitación histórica y transformándola a una normal estándar $N(0,1)$. Valores $\le -1.5$ indican sequía severa/extrema. |
| **MAD** | *Median Absolute Deviation* ($\text{mediana}(|X_i - \tilde{X}|)$), estimador robusto de escala inmune hasta un 50% de puntos atípicos (*breakdown point* $= 50\%$). |
| **MCAR / MAR / MNAR** | Taxonomía de datos faltantes de Rubin (1976): *Missing Completely at Random*, *Missing at Random* y *Missing Not at Random*. |
| **ReAct** | Paradigma de agentes cognitivos (*Reasoning + Acting*) que estructura la ejecución en ciclos explícitos de Pensamiento (`THOUGHT`), Acción (`ACTION`) y Observación (`OBSERVATION`). |
