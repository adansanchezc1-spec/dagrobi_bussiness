# Manual Maestro de Funciones, Competencias y Perfiles de Cargo (MOF) · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 1019606600-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Estándares de Referencia**: ISO 9001:2015 (Cláusula 7.2 Competencia) · DAMA-DMBOK 2 · SWEBOK v4 · Código Sustantivo del Trabajo (Colombia)  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL`  
**Fecha**: `2026-11-30`  

---

## 1. Mapa de Cargos y Funciones Oficiales de DagroBI

Este Manual de Organización y Funciones (**MOF**) establece las responsabilidades, decisiones autorizadas, entregables normativos, requisitos técnicos y KPIs para los **8 perfiles oficiales** de la compañía (Dirección General, las 6 Funciones Operativas del modelo B2B y la Coordinación Administrativa/Talento Humano):

| Código | Denominación Oficial del Cargo | Unidad Organizacional | Rol en Matriz RACI | Puertas de Calidad donde Tiene Autoridad |
|:---:|---|---|:---:|---|
| **`DIR`** | **Director General / Managing Partner (CEO)** | Dirección General | `A` (Gobierno) | Supervisión ejecutiva `QG-1` a `QG-5` |
| **`DA`** | **Director Comercial y Responsable de Cuenta (*Account Owner*)** | Comercial y Cuentas B2B | `A / R` | Apertura comercial y cierre **`QG-5`** |
| **`PF`** | **Consultor Senior de Procesos BPMN y FinOps** | Procesos y Eficiencia | `R` | Líder de Servicios `S1` y `S5` · Par revisor **`QG-3`** |
| **`DS`** | **Product Owner de Datos / Chief Data Steward** | Auditoría y Gobierno DAMA-BOK | `A / R` | Autoridad de bloqueo/aprobación en **`QG-1`** y **`QG-2`** |
| **`DO`** | **Ingeniero Líder DataOps, Lakehouse y Plataforma** | Ingeniería y Plataforma | `R` | Operación `AgroStatsApp` y Lakehouse · Par revisor **`QG-3`** |
| **`CI`** | **Científico de Datos Senior e Investigador de Operaciones** | Ciencia de Datos e IA | `R` | Líder de Servicio `S2` y `DataMaster-AI` · Par revisor **`QG-3`** |
| **`BI`** | **Especialista Senior en Analítica BI y UX Perceptual (IHC)** | Analítica y Experiencia UX | `R` | Líder de Servicio `S3` y Suite `D1–D8` · Líder **`QG-4`** |
| **`HR-FIN`** | **Coordinador de Talento Humano, Finanzas, Legal y SG-SST** | Soporte Corporativo | `R` (Soporte) | Cumplimiento laboral, NDA `ISO 27001`, facturación y SST |

---

## 2. Fichas Descriptivas de Funciones por Cargo

---

### 2.1 Cargo `DIR`: Director General / Managing Partner (CEO)
- **Identificación**: Código `HR-MOF-001` | Reporta a: Asamblea de Socios / Junta Directiva | Supervisa a: `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`.
- **Propósito Principal**: Dirigir la estrategia corporativa, tecnológica y financiera de **StatsFirm Colombia (DagroBI)**, garantizando la sostenibilidad del modelo SaaS y de consultoría B2B, el cumplimiento de las 12 normas ISO/DAMA-BOK/SWEBOK y el respeto absoluto por la **Política de Cero Datos Ficticios**.
- **Funciones Específicas**:
  1. Presidir el Comité Mensual de Gobierno basándose en los 10 indicadores corporativos (`KPI-01` a `KPI-10`).
  2. Garantizar la independencia presupuestal y jerárquica del `Chief Data Steward (DS)` para que ninguna presión comercial comprometa las puertas `QG-1` y `QG-2`.
  3. Aprobar alianzas estratégicas con gremios agropecuarios, centrales mayoristas, universidades y proveedores cloud (Databricks).
  4. Representar legalmente a la sociedad (`NIT 1019606600-1`) y firmar contratos marco corporativos.
- **Perfil Requerido**:
  - **Educación**: Profesional en Ingeniería Industrial, Ingeniería de Sistemas, Economía, Estadística o Administración, con Posgrado/Maestría en Ciencia de Datos, Ingeniería de Software, Finanzas o MBA.
  - **Experiencia**: Mínimo 8 años liderando proyectos tecnológicos, analíticos o de consultoría B2B en el sector agroindustrial o empresarial.

---

### 2.2 Cargo `DA`: Director Comercial y Responsable de Cuenta (*Account Owner*)
- **Identificación**: Código `HR-MOF-002` | Reporta a: Dirección General (`DIR`) | Colabora con: `PF`, `DS`, `CI`, `BI` y Patrocinador del Cliente (`CL`).
- **Propósito Principal**: Liderar la adquisición de clientes B2B (comercializadores mayoristas, agroindustrias, las 2.542 empresas ICA y gremios), calificar oportunidades, estructurar propuestas técnicas y económicas con el motor de rebajas de [`prices/`](file:///c:/Users/ADAN/OneDrive/Documentos/Agrostatsbussiness/prices), gestionar cambios de alcance y asegurar la aceptación formal (`QG-5`) y renovación de las cuentas.
- **Funciones Específicas y Decisiones Autorizadas**:
  1. **Calificación de Oportunidades**: Evaluar cada lead registrado en `/register` (analizando `operation_type` y `monthly_volume_tons`) o recibido por WhatsApp Business y `statsfirmco@gmail.com`, verificando que esté dentro de la frontera normativa de DagroBI (excluyendo operación de fincas o ganadería).
  2. **Demostración Ejecutiva (Demo de 15 Minutos)**: Conducir sesiones demostrativas en vivo sobre la suite `D1–D8`, el explorador `OLAP` y el agente `DataMaster-AI`.
  3. **Estructuración de Propuestas y Combos Multi-Servicio**: Emitir propuestas formales especificando alcance, exclusiones, entregables, cronograma, matriz de responsabilidades y descuentos por volumen de servicios (`-12%`, `-20%`, `-28%`, `-35%`).
  4. **Gestión de Cambios y Cierre (`QG-5`)**: Documentar cualquier solicitud de cambio de alcance mediante adenda formal, conducir el acto de entrega reproducible y recabar la firma del Acta de Aceptación (`QG-5`).
- **Entregables Normativos**: Oportunidad calificada en CRM, Propuesta técnico-comercial, Acta de inicio y alcance, Adendas de cambio y Acta de aceptación `QG-5`.
- **Perfil Requerido**:
  - **Educación**: Profesional en Ingeniería Industrial, Ingeniería Agronómica, Administración de Agronegocios, Economía o carreras afines.
  - **Conocimientos Técnicos**: Comprensión sólida de mercados mayoristas (SIPSA), insumos ICA, interpretación de tableros BI (`D1–D8`), modelo operativo BPMN 2.0 y venta consultiva B2B.
  - **KPIs del Cargo**: `KPI-01` (Tasa de conversión de oportunidades $> 25\%$), `KPI-02` (Renovación B2B $> 85\%$) y `KPI-03` (Margen operativo por encargo $> 50\%$).

---

### 2.3 Cargo `PF`: Consultor Senior de Procesos BPMN y FinOps
- **Identificación**: Código `HR-MOF-003` | Reporta a: Dirección General (`DIR`) | Dueño de Entrega de: **Servicio `01` (`S1` Ingeniería de Procesos)** y **Servicio `05` (`S5` FinOps y Eficiencia Operativa)**.
- **Propósito Principal**: Diagnosticar, modelar y estandarizar los procesos operativos de las empresas clientes bajo el estándar **OMG BPMN 2.0.2** e **ISO 9001:2015**, y construir líneas base financieras auditadas (FinOps) que identifiquen sobrecostos en compras de materia prima, agroinsumos, fletes e inventarios.
- **Funciones Específicas**:
  1. Levantar en campo o remotamente la situación actual (`AS-IS`) de los procesos de compras, acopio, almacenamiento, transformación y despacho del cliente.
  2. Diseñar y validar los diagramas `TO-BE` en **BPMN 2.0.2 con información de diagramación ejecutable (`BPMN-DI`)**, matrices `RACI` y manuales de procedimiento.
  3. Construir la línea base FinOps del cliente cruzando sus facturas y costos autorizados contra las `1.334.701` observaciones de `fact_precios_insumos` y las `274.683` series de `fact_mercadeo_precios` en `agro_lakehouse.gold_star`.
  4. Certificar oportunidades de ahorro y eficiencia operativa **únicamente después de que el `Data Steward (DS)` y el área financiera del cliente hayan verificado los datos autorizados**.
- **Entregables Normativos**: Modelos `.bpmn` y `.svg` (`AS-IS` / `TO-BE`), Manual de procedimientos y riesgos ISO 9001, Matrices RACI, Línea base FinOps y Plan de captura de eficiencia.
- **Perfil Requerido**:
  - **Educación**: Ingeniero Industrial, Ingeniero de Procesos o Administrador con especialización en Gestión de Procesos, Calidad ISO 9001, Logística o Finanzas Corporativas.
  - **Stack Técnico**: Dominio de **OMG BPMN 2.0.2** (Camunda / Bizagi / XML BPMN-DI), ISO 9001:2015, análisis de costos ABC, FinOps, SQL intermedio y Excel/BI avanzado.
  - **KPIs del Cargo**: `KPI-04` (Desviación de esfuerzo $< 10\%$), `KPI-05` (*First-Time-Right* en `QG-5` $> 90\%$) y `KPI-10` (Ahorro FinOps verificado contra línea base).

---

### 2.4 Cargo `DS`: Product Owner de Datos / Chief Data Steward
- **Identificación**: Código `HR-MOF-004` | Reporta a: Dirección General (`DIR` — *con independencia funcional de auditoría*) | Dueño de Entrega de: **Servicio `04` (`S4` Curaduría y Calidad DAMA-DMBOK 2)** y Autoridad de las Puertas **`QG-1`** y **`QG-2`**.
- **Propósito Principal**: Custodiar la integridad semántica, legal y estadística de todos los datos que ingresan, se procesan o se publican en `AgroStatsApp v3.0.0` y en los encargos de consultoría, aplicando el marco **DAMA-DMBOK 2**, la norma **ISO/IEC 25012** y la **Política de Cero Datos Ficticios**.
- **Funciones Específicas y Autoridad de Veto**:
  1. **Autoridad en Puerta `QG-1` (Permiso y Suficiencia)**: Evaluar la autorización legal, procedencia, sensibilidad y cobertura temporal/geográfica de los datos antes de iniciar cualquier proyecto. **Tiene autoridad de veto** para pausar, limitar o rechazar un alcance si no existe permiso escrito del Dueño del Dato o si los datos son insuficientes.
  2. **Autoridad en Puerta `QG-2` (Calidad de Datos DAMA-BOK)**: Auditar los datasets en las capas `Bronze → Silver → Gold`, verificando los hashes `SHA-256`, la normalización a los `1.104` códigos municipales **DIVIPOLA (MGN 2025)** y el diagnóstico de datos faltantes bajo la taxonomía de **Rubin (1976: `MCAR`, `MAR`, `MNAR`)**.
  3. **Control de Imputación**: Verificar que toda imputación estadística (`PCHIP` o `MICE BayesianRidge`) preserve la varianza original ($|\Delta\sigma/\sigma| < 0.10$) y conserve las etiquetas `_is_imputed = true` y `requires_review`.
  4. **Gobierno del Catálogo y Bitácora**: Administrar `config/sources.yaml`, los contratos semánticos de dashboards (`dashboard-data-contracts.md`) y la tabla `dq_governance_audit_log` en Databricks.
- **Entregables Normativos**: Acta de validación `QG-1`, Contrato de datos, Catálogo DAMA-DMBOK 2, Reglas de calidad, Reporte de auditoría de nulos (Rubin 1976) y Certificado de aprobación `QG-2`.
- **Perfil Requerido**:
  - **Educación**: Profesional en Estadística, Ingeniería de Sistemas/Datos, Matemáticas o Economía con formación o certificación en Gobierno de Datos (**DAMA CDMP** / ISO/IEC 25012).
  - **Stack Técnico**: Python (`pandas`, `scipy`, `scikit-learn`), SQL avanzado (PostgreSQL y Databricks Unity Catalog), estándares geográficos DANE DIVIPOLA, Ley 1581 de 2012 y criptografía de integridad (`SHA-256`).
  - **KPIs del Cargo**: `KPI-06` (**Cero defectos de datos post-publicación** en producción) y `KPI-05` (Tasa de aceptación a la primera en `QG-5`).

---

### 2.5 Cargo `DO`: Ingeniero Líder DataOps, Lakehouse y Plataforma
- **Identificación**: Código `HR-MOF-005` | Reporta a: Dirección General (`DIR`) | Colabora en: `P1–P5` y Servicios `S2`, `S3`, `S4`, `S5`.
- **Propósito Principal**: Diseñar, construir, asegurar y mantener en alta disponibilidad la arquitectura hexagonal de `AgroStatsApp v3.0.0` (`FastAPI + PostgreSQL + Nginx + Docker Compose`) y la plataforma **Medallion Lakehouse en Databricks SQL (`agro_lakehouse.gold_star`)**.
- **Funciones Específicas**:
  1. Operar y evolucionar los conectores de ingesta oficial (`src/dataops/`: SOAP DANE SIPSA, Socrata UPRA/ICA, IDEAM), garantizando que ante caídas de la fuente externa el pipeline registre el incidente en `analytics.source_runs` y conserve la última carga válida sin generar datos sintéticos.
  2. Mantener la arquitectura Medallion: sellado inmutable `SHA-256` en `/data/bronze`, transformación tipada en `Silver` y sincronización con las 12 tablas/vistas de `agro_lakehouse.gold_star` (`2.842.625` registros) mediante `databricks_client.py` y `analytics_repository.py`.
  3. Administrar la seguridad de la API REST (`/api/v1/*`): hash de contraseñas **PBKDF2-HMAC-SHA256**, tokens de verificación SMTP de un solo uso, autenticación **JWT**, cabeceras CSP en Nginx y sanitización contra **OWASP CSV Formula Injection** en `/api/v1/dashboard/olap/export.csv`.
  4. Ejecutar el pipeline CI/CD (`ruff`, `pytest`, cobertura $>80\%$, migraciones `Alembic`) y los procedimientos de backup (`pg_dump` + Delta Lake Time Travel).
- **Entregables Normativos**: Manifiestos `SHA-256`, Tablas Gold en Databricks/PostgreSQL, Endpoints OpenAPI 3.1, Contenedores Docker saludables (`/api/v1/health/ready`) y Evidencia de backups.
- **Perfil Requerido**:
  - **Educación**: Ingeniero de Sistemas, Ingeniero de Software, Ciencias de la Computación o afines.
  - **Stack Técnico**: **Python 3.11+ (PEP 8 / SOLID)**, **FastAPI**, **SQLAlchemy / Alembic**, **PostgreSQL 16**, **Databricks SQL / Unity Catalog / Delta Lake**, **Docker & Docker Compose**, **Nginx**, **Git / CI-CD** y seguridad **ISO/IEC 27001 / OWASP ASVS**.
  - **KPIs del Cargo**: `KPI-07` (Disponibilidad y frescura del pipeline DataOps $> 99,5\%$) y `KPI-08` (Latencia API P95 $< 150\text{ ms}$ local y $< 2,5\text{ s}$ Databricks).

---

### 2.6 Cargo `CI`: Científico de Datos Senior e Investigador de Operaciones
- **Identificación**: Código `HR-MOF-006` | Reporta a: Dirección General (`DIR`) | Dueño de Entrega de: **Servicio `02` (`S2` Ciencia de Datos Agroempresarial)** y evolución cognitiva del **Agente `DataMaster-AI` (`P4`)**.
- **Propósito Principal**: Formular, entrenar, auditar y desplegar los motores de inferencia estadística dual (`SciPy`), aprendizaje automático (`scikit-learn`) y optimización matemática lineal (**Simplex `HiGHS`**) que potencian tanto al agente autónomo `DataMaster-AI` como a los proyectos predictivos y prescriptivos de los clientes.
- **Funciones Específicas**:
  1. Mantener y extender el **Motor Estadístico Bifurcado (`src/chatbot_agent/stats_engine.py`)**: verificación automática de normalidad (**Shapiro-Wilk**) y homocedasticidad (**Levene**) para decidir entre pruebas paramétricas (*t-Student*, *Welch*, *ANOVA*, *Pearson*) y pruebas robustas no paramétricas (*Mann-Whitney U*, *Kruskal-Wallis*, *Spearman*, *Cliff's Delta*).
  2. Operar y calibrar el **Torneo Automático de Machine Learning (`src/dataops/analytics/forecasting.py`)**: competencia con validación cruzada temporal (`KFold`) entre `Ridge`, `Lasso`, `RandomForestRegressor`, `GradientBoostingRegressor` y `ExtraTreesRegressor` (más `HuberRegressor` y `TheilSenRegressor`), reportando `RMSE`, `MAE`, `MAPE` y conos de incertidumbre al 95%.
  3. Formular modelos de **Investigación de Operaciones (`solve_linear_optimization`)** con el solver **Simplex / Interior-Point (`HiGHS`)** de `scipy.optimize.linprog` para minimizar costos de compra/transporte o maximizar margen sujeto a restricciones reales del cliente.
  4. Gobernar el motor NLU semántico multi-turno y la traza determinista **ReAct** de `DataMaster-AI` (`src/chatbot_agent/agent.py`) bajo la norma **ISO/IEC 42001:2023** (cero alucinación numérica).
- **Entregables Normativos**: Ficha metodológica CRISP-DM 1.0, Modelos validados fuera de muestra (*backtest*), Optimizadores Simplex parametrizados, Notebooks reproducibles y Auditoría `QG-3`.
- **Perfil Requerido**:
  - **Educación**: Profesional y Posgrado/Maestría en Estadística, Matemáticas Aplicadas, Ciencia de Datos, Investigación de Operaciones, Econometría o Ingeniería con énfasis cuantitativo.
  - **Stack Técnico**: **Python Científico (`SciPy`, `scikit-learn`, `statsmodels`, `numpy`, `pandas`)**, Programación Lineal (**Simplex `HiGHS`**), Series de Tiempo, Arquitectura de Agentes **ReAct / NLU**, SQL analítico y metodología **CRISP-DM**.
  - **KPIs del Cargo**: Precisión fuera de muestra en *backtesting* (`MAPE` dentro del umbral del contrato), 0 alucinaciones numéricas en tests de `DataMaster-AI` y aprobación en `QG-3` / `QG-5`.

---

### 2.7 Cargo `BI`: Especialista Senior en Analítica BI y Experiencia de Usuario (IHC)
- **Identificación**: Código `HR-MOF-007` | Reporta a: Dirección General (`DIR`) | Dueño de Entrega de: **Servicio `03` (`S3` Analítica de Datos y BI de Mercado Nacional)**, Suite `D1–D8` (`app/dash/`), Portal (`app/landing/`) y Puerta **`QG-4`**.
- **Propósito Principal**: Transformar las 25 preguntas de negocio agroindustrial (`A1–J1`) y los requerimientos de los clientes en interfaces analíticas de alta claridad cognitiva, accesibles (**ISO 9241-210 / W3C WCAG 2.2 AA**) y gobernadas por el sistema de diseño perceptual **OKLCH** ([`design_tokens.css`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/landing/assets/css/design_tokens.css)).
- **Funciones Específicas**:
  1. Mantener y evolucionar la **Suite Analítica Ejecutiva `D1–D8`** (`plotly_renderers.js`, `dashboard_router_v3.js`, `data_loader_v3.js`) y el **Explorador Multidimensional `OLAP`**, asegurando que cada gráfico exhiba fuente, período, unidad, cobertura y prueba estadística asociada.
  2. Garantizar el cumplimiento del sistema visual **OKLCH** y la paleta daltonismo-segura **Okabe-Ito** (`#186436`, `#1D5FA8`, `#B45309`, `#0F766E`, `#6D3FA0`), así como el manejo explícito de los 6 estados de interfaz (`loading`, `ready`, `partial`, `empty`, `stale`, `error`).
  3. Diseñar y entregar los tableros personalizados del **Servicio `S3`** (en Plotly.js o mediante el Kit Modelo Estrella en Power BI / Microsoft Fabric) cruzando los indicadores del cliente con `agro_lakehouse.gold_star`.
  4. Planear y dirigir las sesiones de **Pruebas de Aceptación con Usuarios (`UAT` — Puerta `QG-4`)** y elaborar las guías de adopción ejecutiva.
- **Entregables Normativos**: Contratos visuales `D1–D8`, Tableros interactivos Plotly/Power BI, Mapas coropléticos GeoJSON DIVIPOLA, Guía de usuario y Acta de validación UAT (`QG-4`).
- **Perfil Requerido**:
  - **Educación**: Ingeniero de Sistemas, Diseñador de Información / UX-UI, Ingeniero Industrial o Especialista en Business Intelligence.
  - **Stack Técnico**: **JavaScript ES6+**, **Plotly.js**, **HTML5 Semántico / CSS3 Moderno (OKLCH, Grid, Custom Properties)**, **Cartografía GeoJSON (DIVIPOLA)**, **Power BI / DAX (Modelo Estrella)**, estándares **W3C WCAG 2.2 AA / ISO 9241-210** y visualización científica (Tufte / IBCS).
  - **KPIs del Cargo**: `KPI-09` (Adopción activa de la suite $\ge 3$ sesiones/semana), cumplimiento 100% WCAG 2.2 AA y aprobación de usuarios validadores en `QG-4`.

---

### 2.8 Cargo `HR-FIN`: Coordinador de Talento Humano, Finanzas, Legal y SG-SST
- **Identificación**: Código `HR-MOF-008` | Reporta a: Dirección General (`DIR`) | Da soporte a: Todas las unidades (`DA`, `PF`, `DS`, `DO`, `CI`, `BI`).
- **Propósito Principal**: Administrar el ciclo integral del talento humano (selección, contratación CST/B2B, onboarding, nómina, evaluación de desempeño, bienestar y **SG-SST**), la facturación electrónica DIAN, el control presupuestal FinOps y el cumplimiento legal y de seguridad de la información (**ISO/IEC 27001** y **Ley 1581 de 2012**).
- **Funciones Específicas**:
  1. Coordinar los procesos de reclutamiento, verificación de antecedentes, firma de acuerdos de confidencialidad (**NDA**), contratos laborales o de prestación de servicios y afiliaciones al Sistema de Seguridad Social Integral en Colombia (EPS, AFP, ARL, Caja de Compensación).
  2. Administrar la liquidación puntual de nómina, seguridad social (PILA), prestaciones sociales, comisiones comerciales y bonos de calidad por encargo.
  3. Liderar la implementación y seguimiento del **Sistema de Gestión de Seguridad y Salud en el Trabajo (`SG-SST` — Decreto 1072 de 2015 y Resolución 0312 de 2019)**, el Comité de Convivencia Laboral y la política de trabajo remoto/desconexión laboral.
  4. Gestionar la facturación electrónica de las suscripciones SaaS y contratos de consultoría (`S1–S5`), el recaudo y la contabilidad de costos por proyecto para calcular el `KPI-03` (Margen operativo por encargo).
- **Entregables Normativos**: Expedientes laborales y NDAs firmados, Planilla PILA y nómina, Facturación electrónica DIAN, Reportes de ejecución FinOps por proyecto y Matriz anual del SG-SST.
- **Perfil Requerido**:
  - **Educación**: Profesional en Administración de Empresas, Psicología Organizacional, Ingeniería Industrial o Contaduría Pública, con licencia o curso de 50 horas en **SG-SST** y conocimientos en derecho laboral colombiano.

---

## 3. Catálogo Tecnológico por Rol para Servicios Adaptables

Este catálogo complementa los stacks técnicos de las fichas anteriores y mantiene una asignación explícita para los ocho cargos. Las recetas compatibles son módulos reutilizables de la fábrica de soluciones; su activación para cada cliente depende del alcance contratado y de la autorización correspondiente.

**Herramientas de diseño frontend comunes**: Figma y ChatGPT se usan para idear, diseñar y especificar interfaces. No son dependencias de ejecución. ChatGPT no debe recibir filas de datos de clientes, PII, datos de nómina ni información contable identificable.

| Cargo | Frontend y diseño | Backend / plataforma | Datos, analítica y herramientas de negocio | Módulos de servicio relacionados |
|---|---|---|---|---|
| `DIR` | Figma, ChatGPT, portal ejecutivo | CRM y flujos de aprobación | Power BI, Excel, KPIs, gobierno PDCO | BI ejecutivo, suite BI, hub de entregas |
| `DA` | Figma, ChatGPT, portal B2B, WhatsApp Business | CRM, oportunidades y propuestas | Power BI, Excel, SQL de consulta, venta consultiva | BI, pronóstico, segmentación, hub de entregas |
| `PF` | Figma, ChatGPT, Bizagi/Camunda Modeler | SQL, BPMN 2.0.2, XML BPMN-DI | Excel, Power BI, análisis ABC, FinOps | Salud de datos, BI, pronóstico, factores clave, requerimientos |
| `DS` | Figma, ChatGPT, catálogo de datos | Python, SQL, SHA-256 | pandas, SciPy, scikit-learn, PostgreSQL, Unity Catalog, DAMA-DMBOK | Salud de datos, diccionario de datos |
| `DO` | Figma, ChatGPT, HTML5, CSS3, JavaScript | Python 3.11+, FastAPI, SQLAlchemy, Alembic, PostgreSQL | Databricks SQL, Unity Catalog, Delta Lake, Docker, Nginx, CI/CD | Salud y diccionario de datos, estudio de requerimientos, hub de entregas |
| `CI` | Figma, ChatGPT, Jupyter | Python, SQL analítico, agente ReAct/NLU | NumPy, pandas, SciPy, scikit-learn, statsmodels, HiGHS, CRISP-DM | Pronóstico, segmentación, factores clave |
| `BI` | Figma, ChatGPT, HTML5, CSS3, JavaScript, Plotly.js | Contratos REST JSON, Streamlit, Gradio | Power BI, DAX, GeoJSON DIVIPOLA, WCAG 2.2 AA | Tablero ejecutivo, suite BI, estudio de requerimientos |
| `HR-FIN` | Figma, ChatGPT, portal interno | Suite contable/nómina y flujos documentales | Excel, Power BI agregado, DIAN, PILA, SG-SST | Suite BI corporativa |

El registro técnico del catálogo se mantiene en `CI/modelo_apps/dagrobi_platform/src/solutions/core/role_stacks.py`; las recetas concretas y su activación por tenant siguen gobernadas por la fábrica de soluciones y el manifiesto de cada cliente.
