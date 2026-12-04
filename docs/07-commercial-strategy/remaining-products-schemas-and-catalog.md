# Esquemas Arquitectónicos, Funcionales y Comerciales del Portafolio Extendido de Productos (`P6` a `P12`) · DagroBI

**Empresa**: DagroBI (StatsFirm Colombia · NIT `901.452.880-1`)  
**Plataforma Fuente**: `AgroStatsApp v3.0.0` (`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`)  
**Versión**: `3.1.0`  
**Fecha**: `2026-11-25`  
**Fase PDCO**: `PLAN → DEVELOPMENT → OPERATIONS`  
**Skill Activa**: `01-requirements` · `02-architecture` · `03-development`  

---

## 1. Mapa Completo del Ecosistema de 12 Productos Tecnológicos (`P1–P12`)

Además de los 5 productos principales de la aplicación web (`P1` a `P5`), la inspección profunda del repositorio `AgroStatsApp` revela **7 productos tecnológicos, analíticos y de gobernanza adicionales (`P6` a `P12`)** ya desarrollados en código, scripts generadores y especificaciones técnicas que pueden comercializarse de forma independiente o empaquetada:

```mermaid
flowchart TD
    subgraph ECOSISTEMA_12 ["Ecosistema Completo de 12 Productos Tecnologicos de DagroBI (P1 a P12)"]
        subgraph CORE_WEB ["Grupo I: Plataforma Web SaaS y Lakehouse Core (P1 a P5)"]
            P1["P1 · Portal B2B y Onboarding JWT (app/landing/ + auth_router.py)"]
            P2["P2 · Suite Analitica Ejecutiva D1-D8 (app/dash/ + plotly_renderers.js)"]
            P3["P3 · Explorador Multidimensional OLAP y Streaming CSV Anti-Injection"]
            P4["P4 · Agente Autonomo DataMaster-AI (ReAct + SciPy + ML + Simplex HiGHS)"]
            P5["P5 · Plataforma DataOps y Lakehouse (Databricks gold_star · 2,84M filas)"]
        end

        subgraph EXTENDED_PRODS ["Grupo II: Productos Especializados de Datos, BI, IA y Educacion (P6 a P12)"]
            P6["P6 · Suite de 80+ Notebooks Ejecutables CRISP-DM + Master Notebook A1-J1 (10 Datasets x 8 Fases)"]
            P7["P7 · Kit Modelo Semantico Estrella y Extractos Power BI / Fabric (8 Dim x 10 Hechos + DAX)"]
            P8["P8 · Paquete Gobernado de Prompt Engineering y Auditoria Adversarial B2B v1.0.0 (6 Flujos)"]
            P9["P9 · Cartografia Oficial DIVIPOLA MGN 2025 GeoJSON y Motor Haversine (1.104 Mpios)"]
            P10["P10 · Motor de Migracion Forense y Conciliacion SQLite a PostgreSQL (reference_migration.py)"]
            P11["P11 · Inteligencia Competitiva y Directorio B2B de Agroinsumos ICA (2.542 Empresas · 10.108 Insumos)"]
            P12["P12 · Motor de Telemetria Sub-Horaria (Heladas T<=0C y GDD) + Parser NLP WSDL/PDF"]
        end
    end

    P5 --> P2 & P3 & P4 & P6 & P7 & P11 & P12
    P9 --> P2 & P6 & P7
    P10 --> P5
    P8 --> P4
```

---

## 2. Esquemas Detallados de los 7 Productos Restantes (`P6` a `P12`)

---

### 2.1 Producto 6 (`P6`): Suite de 80+ Notebooks Ejecutables CRISP-DM & Cuaderno Maestro (`A1–J1`)
- **Archivos Fuente en `AgroStatsApp`**:
  - [`build_full_notebooks.py`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/build_full_notebooks.py) (Generador automatizado de **10 Datasets × 8 Fases CRISP-DM = 80 Notebooks `.ipynb`**).
  - [`build_master_notebook.py`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/build_master_notebook.py) (Generador del **Cuaderno Analítico Maestro** que resuelve en código Python/LaTeX las **25 preguntas de negocio `A1` a `J1`** bajo el Marco Dual Paramétrico vs. No Paramétrico Robusto).
  - Carpetas [`CRISPDM/`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/CRISPDM) y [`notebooks/`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/notebooks).
- **Público Objetivo**: Equipos de Ciencia de Datos de empresas agroindustriales, centros de investigación (AGROSAVIA, CIAT, CENICAFÉ, CENICAÑA, CENIPALMA), facultades de Ingeniería/Economía Agraria y analistas corporativos que requieren código Python reproducible en Jupyter, Google Colab o Databricks.
- **Precio Disruptivo de Penetración**:
  - **Licencia Individual / Académica / Investigador**: **`\$79.000 COP`** (pago único por versión) o incluido gratis en Plan Agroindustria & IA (`\$199.000/mes`).
  - **Licencia Corporativa / Semillero / Universidad (Hasta 25 asientos + Datos Parquet)**: **`\$390.000 COP`** (pago único) o taller In-Company guiado por **`\$1.490.000 COP`**.

#### Esquema Arquitectónico de la Matriz `10 Datasets × 8 Fases CRISP-DM` (`P6`)

```mermaid
flowchart LR
    subgraph GENERATORS ["Motores Generadores de Codigo (.py)"]
        G1["build_full_notebooks.py (73,9 KB · Motor Modular)"]
        G2["build_master_notebook.py (30,6 KB · 25 Preguntas A1-J1)"]
    end

    subgraph DATASETS_10 ["10 Dominios de Datos Agroindustriales Cubiertos"]
        DS1["01_sipsa_abastecimientos a 03_sipsa_insumos (Flujos O-D, Precios e Insumos)"]
        DS2["04_dane_ipc_ipp a 07_dane_satelite_csaa (IPC/IPP, Clima IDEAM, Telemetria y CSAA)"]
        DS3["08_boletin_pdf_webservice a 10_ica_inventario_pecuario (NLP PDF, Leads Ley 1581 e ICA)"]
    end

    subgraph PHASES_8 ["8 Fases Estandarizadas por cada Dataset (80 Notebooks + 1 Maestro)"]
        F1["Fase 1: Business Understanding"] --> F2["Fase 2: Data Understanding (Rubin)"]
        F2 --> F3["Fase 3: Data Preparation (DIVIPOLA / PCHIP / MICE)"]
        F3 --> F4["Fase 4: Exploratory Data Analysis (KDE, Lorenz)"]
        F4 --> F5["Fase 5: Feature Engineering (Lags, Fourier, Haversine)"]
        F5 --> F6["Fase 6: Dual Statistical Inference (Parametrico vs. Robusto)"]
        F6 --> F7["Fase 7: Predictive Modeling y ML (SARIMAX, Theil-Sen, RF)"]
        F7 --> F8["Fase 8: Deployment, Governance y Executive Synthesis"]
    end

    MASTER["Master_Notebook_25_Questions_A1_J1.ipynb (Jupyter / Colab / Databricks Repos)"]

    G1 --> DS1 & DS2 & DS3
    DS1 & DS2 & DS3 --> F1
    F8 --> MASTER
    G2 -->|"Integra los 10 dominios"| MASTER
```

---

### 2.2 Producto 7 (`P7`): Kit de Modelo Semántico Estrella & Extractos Certificados para Power BI / Microsoft Fabric
- **Archivos Fuente en `AgroStatsApp`**:
  - [`docs/powerbi_model.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/powerbi_model.md) y [`docs/data_model_and_diagrams.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/data_model_and_diagrams.md).
  - Script generador `scripts/build_powerbi_extracts.py` y carpeta `data/powerbi/`.
- **Propósito**: Muchas empresas medianas y grandes en Colombia ya tienen licencias de **Microsoft Power BI Pro / Fabric** y desean importar las tablas limpias del agro colombiano en su propio entorno sin sufrir sumas engañosas de granos incompatibles ni errores de codificación DIVIPOLA.
- **Precio Disruptivo de Penetración**:
  - **Descarga del Kit Power BI (Extractos CSV UTF-8 + Diccionario + Fórmulas DAX)**: **`\$129.000 COP`** (pago único) o **Incluido** en el Plan Gremio & Corporativo (`\$590.000/mes`).
  - **Implementación Asistida en el Tenant Power BI del Cliente**: **`\$1.490.000 COP`** (entrega en 1 semana).

#### Esquema del Modelo Estrella Semántico para Power BI (`P7`)

```mermaid
flowchart TD
    subgraph EXTRACTOR ["1. Motor de Preparacion Power BI (scripts/build_powerbi_extracts.py)"]
        SRC[("Lakehouse Silver / Gold (Parquet / SQLite / Databricks)")] --> CLEAN["Reglas de QA de Publicacion: UTF-8 e ISO-8601 · Codigos DIVIPOLA como Texto (5 dig.) · Unpivot · Exclusion total de PII"]
    end

    subgraph DIMS ["2A. 8 Dimensiones Conformadas (Relacion 1 a Muchos)"]
        D_CORE["DimFecha · DimMunicipio (DIVIPOLA 5 dig.) · DimProducto · DimMercado"]
        D_EXT["DimEstacion (IDEAM) · DimInsumo (SIPSA-I) · DimCadena (CSAA) · DimPregunta (A1-J1)"]
    end

    subgraph FACTS ["2B. 10 Tablas de Hechos por Proceso (Sin Relaciones Hecho-a-Hecho)"]
        F_MKT["FactAbastecimiento (kg) · FactPrecioSnapshot · FactProduccionAgricola (EVA) · FactInventarioPecuario (ICA)"]
        F_MAC["FactClima · FactIPC · FactInsumos · FactCSAA (VBP, CI, VAB) · FactExportacion · FactResultadoPregunta"]
    end

    subgraph PAGES ["3. Las 6 Paginas Normativas del Reporte Power BI"]
        PG_ALL["Pag 1: Resumen y Calidad · Pag 2: Flujos Abasto · Pag 3: Precios por Plaza · Pag 4: IPC vs. Insumos · Pag 5: Clima · Pag 6: Semaforo A1-J1"]
    end

    CLEAN --> D_CORE & D_EXT
    D_CORE & D_EXT -->|"Direccion unica 1:* con integridad referencial"| F_MKT & F_MAC
    F_MKT & F_MAC --> PG_ALL
```

---

### 2.3 Producto 8 (`P8`): Paquete Gobernado de Prompt Engineering & Auditoría Adversarial B2B (`v1.0.0`)
- **Archivos Fuente en `AgroStatsApp`**:
  - [`docs/prompts/README.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/prompts/README.md), [`docs/prompts/master-prompt.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/prompts/master-prompt.md), [`docs/prompts/task-prompts.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/prompts/task-prompts.md), [`docs/prompts/evaluation.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/prompts/evaluation.md).
- **Propósito**: Un framework de ingeniería de prompts corporativos con control de versiones semántico que blinda a las empresas contra alucinaciones de LLMs al momento de levantar procesos, diseñar matrices RACI, generar XML BPMN 2.0 y auditar documentación técnica. Exige 10 variables obligatorias por encargo y devuelve `NEEDS_INPUT` ante cualquier vacío crítico en lugar de inventar supuestos.
- **Precio Disruptivo de Penetración**:
  - **Licencia del Kit de Prompts Gobernados + Rúbrica de Evaluación**: **`\$89.000 COP`** (pago único) o **Incluido** en cualquier servicio de consultoría `S1–S5`.

#### Esquema de Flujo del Sistema de Prompt Engineering Gobernado (`P8`)

```mermaid
flowchart TD
    Vars(["10 Variables Obligatorias de Entrada: service_id · client_segment · problem_statement · authorized_data · expected_outcome · acceptance_criteria · constraints · evidence_paths · effective_date · reviewer"]) --> CheckVars{"Falta algun dato que cambie alcance o riesgo?"}
    
    CheckVars -->|"SI (Dato Ausente)"| StopInput["DETENCION SEGURA: Devuelve NEEDS_INPUT y formula preguntas de descubrimiento (Prohibido asumir o inventar precio/SLA/ahorro)"]
    
    CheckVars -->|"NO (Evidencia Completa)"| Master["Carga Contexto Normativo + Master Prompt (Separa estrictamente HECHO vs. SUPUESTO vs. VACIO)"]
    
    Master --> TaskRouter{"Selecciona Prompt de Tarea Especializado (task-prompts.md)"}
    
    TaskRouter -->|"Tarea 1"| T1["1. Levantamiento de Proceso AS-IS (Actores, permisos, riesgos, vacios)"]
    TaskRouter -->|"Tarea 2"| T2["2. Diseno de Servicio B2B (Fases, entradas/salidas, KPIs con formula)"]
    TaskRouter -->|"Tarea 3"| T3["3. Generador de Matriz RACI (1 sola A por decision · Cero auto-aprobacion)"]
    TaskRouter -->|"Tarea 4"| T4["4. Compilador BPMN 2.0 XML + BPMN-DI (Pools, lanes, gateways, message flows)"]
    TaskRouter -->|"Tarea 5"| T5["5. Auditoria Adversarial (Detecta datos sinteticos, loops o falta de dueno)"]
    TaskRouter -->|"Tarea 6"| T6["6. Sincronizacion Documental (Matriz Afirmacion -> Evidencia -> Cambio)"]
    
    T1 & T2 & T3 & T4 & T5 & T6 --> EvalGate{"Rubrica evaluation.md: Cada afirmacion cita evidencia y responsable humano?"}
    
    EvalGate -->|"Falla"| Reject["Rechaza Salida del Modelo"]
    EvalGate -->|"Aprueba"| Approved(["Artefacto Corporativo Versionado Listo para Firma del Revisor Funcional"])
```

---

### 2.4 Producto 9 (`P9`): Suite de Cartografía Oficial DIVIPOLA MGN 2025 GeoJSON & Motor Geoespacial Haversine
- **Archivos Fuente en `AgroStatsApp`**:
  - `src/dataops/geography.py` (`python -m src.dataops.geography`), `src/modeling/geospatial_engine.py`, [`app/dash/assets/geojson/divipola_departments_mgn-2025.geojson`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/dash/assets/geojson/divipola_departments_mgn-2025.geojson), tabla `dim_geografia_divipola` (`1.104` municipios).
- **Propósito**: Proveer a empresas logísticas, comercializadores y desarrolladores de BI los polígonos geográficos oficiales del Marco Geoestadístico Nacional (DANE MGN 2025) simplificados y normalizados con `Feature.id == cod_divipola`, junto con la matriz de distancias geodésicas **Haversine** entre municipios productores, estaciones climáticas IDEAM y centrales de abasto.
- **Precio Disruptivo de Penetración**:
  - **Licencia del Paquete GeoJSON MGN 2025 + Catálogo 1.104 Municipios + Matriz de Distancias Haversine**: **`\$69.000 COP`** (pago único) o **Incluido** en todos los planes SaaS de pago (`\$99.000+`).

#### Esquema del Pipeline Cartográfico y Geoespacial (`P9`)

```mermaid
flowchart LR
    DANE_MGN(["Servicio Oficial DANE · Marco Geoestadistico MGN 2025"]) --> GeoEngine["python -m src.dataops.geography (Validacion con Shapely)"]
    
    GeoEngine -->|"Poligonos Validos"| ArchBronze["1. Archiva Original en Bronze con Checksum SHA-256"]
    ArchBronze --> NormGeo["2. Normaliza Feature.id = Codigo DIVIPOLA (2 dig. Depto / 5 dig. Municipio) y simplifica topologia Web"]
    
    NormGeo --> GeoJSON[("divipola_departments_mgn-2025.geojson y dim_geografia_divipola (1.104 mpios)")]
    
    GeoJSON --> Haversine["GeospatialEngine (Formula Haversine): Distancia Municipio Origen a Central Mayorista y Asignacion Estacion IDEAM a Municipio DIVIPOLA"]
    
    GeoEngine -->|"Geometria Ausente"| FallbackTree["Fallback Honesto en Tablero D2: Muestra Treemap (%) y Pareto Top 15 (Prohibido inventar coordenadas)"]
```

---

### 2.5 Producto 10 (`P10`): Motor de Migración Forense y Auditoría de Bases de Datos (`SQLite → PostgreSQL`)
- **Archivos Fuente en `AgroStatsApp`**:
  - `src/dataops/reference_migration.py`, perfil Docker Compose `reference-import` ([`docs/04-dataops/reference-warehouse-and-maps.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/04-dataops/reference-warehouse-and-maps.md)).
- **Propósito**: Muchas empresas agroindustriales tienen bases de datos locales legadas (en SQLite, Access o archivos sueltos) con llaves duplicadas y referencias huérfanas. Este motor abre la base origen en modo estricto de solo lectura (`ro`), sella una copia forense SHA-256 en Bronze, migra en lotes controlados de 25.000 filas hacia PostgreSQL, concilia conteos tabla por tabla y deposita las anomalías en `reference.data_quality_findings` sin destruir ni alterar un solo dato original.
- **Precio Disruptivo de Penetración**:
  - **Servicio Express de Migración Forense a PostgreSQL + Reporte de Hallazgos**: **`\$1.290.000 COP`** por base de datos (hasta 20 tablas / 5 millones de filas).

#### Esquema del Proceso de Migración Forense (`P10`)

```mermaid
flowchart TD
    LegacyDB[("Base de Datos Legada (SQLite + sidecars -wal / -shm) · Montaje Docker Read-Only")] --> DryRun["Fase 1: Inspeccion sin --apply · Verifica esquema, integridad y genera manifiesto previo"]
    
    DryRun --> SealBronze["Fase 2: Sellado Forense Bronze · Calcula SHA-256 del archivo bruto y guarda copia inmutable"]
    
    SealBronze --> BatchCopy["Fase 3: Copia por Lotes (25.000 filas/lote) · Transfiere las 19 tablas hacia PostgreSQL schema reference conservando llaves originales"]
    
    BatchCopy --> AuditQA["Fase 4: Auditoria No Destructiva · Detecta llaves repetidas, nulos y referencias huerfanas -> Registra en reference.data_quality_findings"]
    
    AuditQA --> Reconcile{"Fase 5: Conciliacion · Conteo Origen == Conteo Destino?"}
    
    Reconcile -->|"No"| RollbackMig["Marca corrida incompleta y aborta promocion"]
    Reconcile -->|"Si"| RecreateViews["Recrea Vistas SQL Versionadas e inserta manifiesto status = complete"]
```

---

### 2.6 Producto 11 (`P11`): Inteligencia Competitiva & Directorio B2B de Agroinsumos ICA
- **Archivos Fuente en `AgroStatsApp`**:
  - Tablas en `agro_lakehouse.gold_star`: `dim_ica_empresa` (`2.542` empresas), `dim_ica_producto_insumo` (`10.108` insumos registrados), `vw_directorio_b2b_insumos_ica` (`10.108` cruces B2B) y `fact_precios_insumos` (`1.334.701` registros de precios municipales + moléculas `Urea 46%`, `DAP 18-46`, `KCl 0-0-60`, `15-15-15`, `Glifosato`, etc. en `sipsa_insumos`).
- **Propósito**: Producto de datos B2B especializado para fabricantes, importadores, distribuidores de fertilizantes/plaguicidas y centrales de compras agrícolas que necesitan conocer quién tiene qué registro ICA en Colombia y cómo evolucionan los precios municipales y los **Términos de Intercambio ($TOT$)** frente a las cosechas.
- **Precio Disruptivo de Penetración**:
  - **Suscripción al Módulo de Inteligencia de Agroinsumos ICA (`D6` + Directorio 2.542 Empresas + Precios Municipales)**: **`\$99.000 COP / mes`** (incluido desde el Plan Comercializador Esencial) o **Reporte Anual Descargable del Mercado de Insumos ICA** por **`\$249.000 COP`**.

#### Esquema de Datos y Cruce Analítico del Producto Agroinsumos ICA (`P11`)

```mermaid
flowchart LR
    subgraph FUENTES_ICA ["Activos Certificados en agro_lakehouse.gold_star"]
        E_ICA[("dim_ica_empresa · 2.542 Empresas Titulares (NIT, Razon Social, Tipo)")]
        P_ICA[("dim_ica_producto_insumo · 10.108 Insumos Registrados (Registro ICA, Ingrediente Activo)")]
        F_INS[("fact_precios_insumos · 1.334.701 Precios Municipales (Fertilizantes, Plaguicidas, NPK)")]
        F_PRE[("fact_mercadeo_precios · 274.683 Precios de Cosecha")]
    end

    E_ICA & P_ICA --> V_DIR["vw_directorio_b2b_insumos_ica (Directorio Relacional B2B: Quien fabrica o importa cada molecula)"]
    
    F_INS & F_PRE --> TOT_ENG["Motor de Terminos de Intercambio (TOT): TOT = Indice Precio Cosecha / Indice Costo Insumo · TOT >= 1.0 Paridad favorable"]
    
    V_DIR & TOT_ENG --> OUT_B2B(["Salidas Comerciales B2B: 1. Mapa municipal de precios de insumos · 2. Inteligencia por ingrediente activo · 3. Prospeccion sobre 2.542 empresas"])
```

---

### 2.7 Producto 12 (`P12`): Motor de Telemetría Agroclimática Sub-Horaria (Heladas & GDD) + Parser NLP de Boletines PDF/WSDL
- **Archivos Fuente en `AgroStatsApp`**:
  - Especificación y código en [`build_full_notebooks.py`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/build_full_notebooks.py#L107-L157) (`06_ideam_telemetria_57sv` y `08_boletin_pdf_webservice`) y [`docs/dictionaries/data_catalog.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/dictionaries/data_catalog.md#L17-L18) (`ideam_telemetria_realtime`, `doc_webservice_chunks`).
- **Propósito**:
  1. **Módulo Agroclimático de Baja Latencia**: Procesa lecturas sub-horarias de sensores automáticos del IDEAM (`API 57sv-p2fu`), filtra ruido físico de transmisión (`-999°C`), calcula **Grados Día de Desarrollo ($\text{GDD}$)** para fenología de cultivos y detecta **Alertas de Heladas Nocturnas ($T \le 0^\circ\text{C}$)** críticas para sabana de Bogotá, Boyacá, Nariño y Oriente Antioqueño.
  2. **Módulo de Minería Textual Técnica (`doc_webservice_chunks`)**: Extrae, tokeniza y segmenta en *chunks* semánticos los manuales PDF y especificaciones WSDL del DANE/SIPSA mediante `pypdf` para mantener actualizados los conectores y alimentar búsquedas técnicas.
- **Precio Disruptivo de Penetración**:
  - **Incluido sin costo adicional** dentro del **Plan Agroindustria & IA Total (`\$199.000 COP/mes`)** y en la Suite de Notebooks `P6`.

#### Esquema del Motor de Telemetría Sub-Horaria y Parser Documental (`P12`)

```mermaid
flowchart TD
    subgraph TELEMETRY ["A. Pipeline de Telemetria Climatica en Tiempo Real (IDEAM 57sv-p2fu)"]
        S_IN(["Flujo Sub-Horario de Sensores (API Datos Abiertos 57sv-p2fu)"]) --> S_CLEAN["Filtro Fisico Anti-Ruido: Descarta lecturas corruptas (-999C) y homologa sensor -> Municipio DIVIPOLA"]
        S_CLEAN --> S_AGG["Agregacion Diaria: Extrae T_min, T_max y Precipitacion Horaria"]
        S_AGG --> S_GDD["Calculo Fenologico GDD: GDD = max((T_max + T_min)/2 - T_base, 0)"]
        S_AGG --> S_FROST{"T_min <= 0C?"}
        S_FROST -->|"Si"| ALERT["Emite Alerta de Helada Radiativa y Riesgo de Choque de Oferta"]
    end

    subgraph NLP_PARSER ["B. Pipeline de Mineria Textual de Boletines PDF y WSDL (08_boletin_pdf_webservice)"]
        PDF_IN(["Boletines PDF Institucionales y Manuales WSDL SOAP DANE"]) --> PYPDF["Extraccion Sintactica (pypdf) y Limpieza de Ruido Tipografico"]
        PYPDF --> CHUNK["Segmentacion Semantica (Chunking) -> Tabla Silver: doc_webservice_chunks"]
        CHUNK --> WSDL_IDX["Indexacion de Metodos y Parametros SOAP para Autogeneracion de Conectores DataOps"]
    end
```

---

## 3. Catálogo Consolidado de los 12 Productos Tecnológicos con Precios Mínimos de Mercado

| Código | Nombre del Producto | Tipo de Activo | Precio Individual de Penetración (COP + IVA) | Incluido Gratis dentro del Plan SaaS... |
|:---:|---|---|---:|---|
| **P1** | Portal Corporativo B2B & Onboarding JWT | SaaS Core (`app/landing/`) | **`\$0 COP`** *(Gratis)* | Todos los planes (`Explorador` en adelante) |
| **P2** | Suite Analítica Ejecutiva `D1–D8` (Plotly.js) | SaaS Core (`app/dash/`) | **`\$99.000 / mes`** (`D1–D7`) · **`\$199.000 / mes`** (`D1–D8`) | `Comercializador Esencial` / `Agroindustria & IA` |
| **P3** | Explorador Multidimensional `OLAP` & CSV Seguro | SaaS Data Audit | Incluido desde **`\$99.000 / mes`** | `Comercializador Esencial` (10 CSV) / `Agroindustria` (Ilimitado) |
| **P4** | Agente Cognitivo Autónomo `DataMaster-AI` | Add-on IA (ReAct + SciPy + Simplex) | **`\$149.000 / mes`** *(Add-on suelto)* | **Incluido gratis** en `Agroindustria & IA Total` (`\$199k/mes`) |
| **P5** | Plataforma DataOps & Lakehouse (`2,84M` filas) | Cloud DaaS (`agro_lakehouse.gold_star`) | **`\$590.000 / mes`** *(Acceso Corporativo 15 usuarios)* | `Gremio & Corporativo` y Retainers |
| **P6** | Suite de 80+ Notebooks CRISP-DM + Master `A1–J1` | Kit Código Ejecutable (`.ipynb`) | **`\$79.000`** *(Individual)* · **`\$390.000`** *(Corporativo/Univ.)* | **Incluido gratis** en `Agroindustria & IA Total` (`\$199k/mes`) |
| **P7** | Kit Modelo Estrella & Extractos Power BI / Fabric | Kit BI (`8 Dim × 10 Hechos + DAX`) | **`\$129.000`** *(Kit Descargable)* · **`\$1.490.000`** *(Implem.)* | **Incluido gratis** en `Gremio & Corporativo` (`\$590k/mes`) |
| **P8** | Paquete Gobernado de Prompt Engineering B2B | Kit Gobernanza IA (`docs/prompts/`) | **`\$89.000`** *(Pago único)* | **Incluido gratis** en cualquier servicio `S1–S5` |
| **P9** | Cartografía DIVIPOLA MGN 2025 & Motor Haversine | Kit Geoespacial (`.geojson` + Python) | **`\$69.000`** *(Pago único)* | **Incluido gratis** desde `Comercializador Esencial` (`\$99k/mes`) |
| **P10** | Motor de Migración Forense `SQLite → PostgreSQL` | Herramienta / Servicio DataOps | **`\$1.290.000`** *(Por base migrada y auditada)* | Incluido en proyectos `S4 · Curaduría DAMA-BOK` |
| **P11** | Inteligencia Competitiva & Directorio Insumos ICA | Producto de Datos B2B (`2.542 Empresas`) | **`\$99.000 / mes`** o **`\$249.000`** *(Reporte Anual)* | **Incluido gratis** desde `Comercializador Esencial` (`\$99k/mes`) |
| **P12** | Motor Telemetría Sub-Horaria (Heladas/GDD) & NLP | Módulo Climático y Minería PDF | Incluido en Suite y Notebooks | **Incluido gratis** en `Agroindustria & IA Total` (`\$199k/mes`) |
