# Manual Corporativo, Estratégico y Modelo Operativo · DagroBI (StatsFirm Colombia)

**Razón Social / Marca Operativa**: DagroBI Colombia · StatsFirm Colombia (`AgroData Intelligence Platform`)  
**NIT Referencial de Administración**: `901.452.880-1`  
**Contacto Corporativo**: `statsfirmco@gmail.com` · `no-reply@dagrobi.co`  
**Versión Documental**: `3.2.0`  
**Fecha de Emisión**: `2026-12-02`  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL → OPERATIONS`  
**Skill Activa**: `01-requirements`, `02-architecture` & `05-maintenance`  
**Estándares de Referencia**: ISO 9001:2015 · DAMA-DMBOK 2 · SWEBOK v4 · ISO/IEC 25010 · ISO/IEC 27001 · OMG BPMN 2.0 · Decreto 2650 (PUC Colombia / NIIF PyMEs)  

---

## 1. Identidad Corporativa y Direccionamiento Estratégico

### 1.1 Naturaleza de la Empresa
**DagroBI** (operada bajo la firma **DagroBI Colombia · StatsFirm Colombia**) es una empresa colombiana de base tecnológica B2B (*Business-to-Business*) especializada en **Inteligencia de Mercados Agroindustriales, Ingeniería de Datos (DataOps / Lakehouse), Ciencia de Datos Robusta e Investigación de Operaciones**.

Su plataforma insignia, **DagroBI · AgroStatsApp v3.2.0** (paquete `dagrobi-app`), consume la capa Gold curada de fuentes estadísticas e hidroclimáticas oficiales de Colombia (DANE SIPSA, UPRA EVA, IDEAM, ICA, DANE CSAA e IPC) desde **Databricks SQL Lakehouse (`agro_lakehouse.gold_star`, con más de 2,84 millones de registros certificados)**, acelerada mediante **caché compartido multinivel (`L1 + Redis 7` comprimido con coalescencia *single-flight*)**, respaldada por **PostgreSQL 16 / Google Cloud SQL** (identidad corporativa, CRM comercial y contabilidad por partida doble PUC Colombia), **FastAPI (4 workers Uvicorn)**, **Plotly.js** y el **Agente Cognitivo ReAct (`DataMaster-AI`)**, con capacidad verificada de **400 usuarios concurrentes**.

### 1.2 Misión
Transformar los flujos de información pública y corporativa del sector agroindustrial colombiano en decisiones comerciales, logísticas y financieras verificables, proveyendo a comercializadores mayoristas, procesadores agroindustriales y gremios una plataforma de inteligencia de mercado con trazabilidad criptográfica, rigor estadístico dual (paramétrico y no paramétrico robusto) y cero fabricación de datos.

### 1.3 Visión
Consolidarse como el estándar nacional de referencia en inteligencia de datos agroempresariales y analítica prescriptiva B2B en América Latina, articulando gobierno de datos bajo **DAMA-DMBOK 2**, ingeniería de software **SOLID / ISO 25010** e inteligencia artificial auditable bajo **ISO/IEC 42001**.

### 1.4 Principios y Políticas Corporativas Innegociables

```mermaid
flowchart TD
    subgraph PILARES ["Pilares Corporativos de DagroBI"]
        P1["1. Integridad Cientifica y Evidencia Verificable (Cero datos inventados · SHA-256 en Bronze)"]
        P2["2. Rigor Estadistico Dual (Contraste de supuestos antes de inferir: Parametrico vs. Robusto)"]
        P3["3. Gobernanza y Segregacion de Funciones (Quien construye no aprueba su propio control de calidad)"]
        P4["4. Claridad Cognitiva e IHC Accesible (ISO 9241-210 · WCAG 2.2 AA · Paleta Perceptual OKLCH)"]
        P5["5. Frontera de Alcance Explicita (Mercadeo mayorista y agroindustria B2B; excluye finca y pecuario)"]
    end
    P1 --> P2 --> P3 --> P4 --> P5
```

1. **Política de Cero Fabricación de Datos (*Zero-Synthetic-Fallback Policy*)**: Si una fuente externa (SOAP DANE, Socrata o archivo oficial) falla o presenta caída de red, la plataforma registra el incidente técnico en `analytics.source_runs` y conserva la última carga válida verificada. Nunca se fabrican registros sintéticos ni se presentan cargas históricas como tiempo real.
2. **Política de Transparencia en Imputación**: Toda estimación estadística intermedia (PCHIP o MICE BayesianRidge) se ejecuta en una fase separada de la ingesta, exige preservar la varianza original ($|\Delta\sigma/\sigma| < 0.10$), porta la bandera explícita `_is_imputed = true` y permanece marcada como `requires_review` (el usuario decide mediante control explícito en UI si desea incluir estimaciones marcadas).
3. **Política de Exclusión de Alcance**: DagroBI atiende exclusivamente eslabones de **comercialización mayorista, abastecimiento regional, insumos agrícolas, transformación agroindustrial y gremios**. Excluye formalmente la administración interna de fincas, control de cuadrillas, sensores IoT de parcela, inventarios pecuarios y recolección manual en campo.

---

## 2. Ecosistema de Mercado y Segmentos de Clientes B2B

```mermaid
flowchart LR
    subgraph FUENTES ["Fuentes Oficiales de Datos"]
        F1["DANE SIPSA-P / SIPSA-A / SIPSA-I (Precios, Abasto, Insumos)"]
        F2["UPRA EVA Agricola (Produccion, Area, Rendimiento)"]
        F3["IDEAM Hidroclimatologia (Precipitacion, Estaciones, SPI-3)"]
        F4["ICA Registro B2B (2.542 Empresas · 10.108 Insumos)"]
        F5["DANE CSAA e IPC (Cuenta Satelite Agroindustria)"]
    end

    subgraph DAGROBI ["DagroBI (StatsFirm Colombia)"]
        CORE["Plataforma SaaS DagroBI v3.2.0 + Lakehouse 2,84M Registros + Redis L2 + DataMaster-AI + ERP Financiero PUC + 5 Lineas Consultoria B2B"]
    end

    subgraph CLIENTES ["Segmentos de Clientes B2B"]
        C1["Comercializadores Mayoristas (Arbitraje inter-plaza, compra y logistica O-D)"]
        C2["Empresas Agroindustriales (Planeacion de acopio, riesgo climatico y VAB)"]
        C3["Gremios y Federaciones (Monitoreo sectorial, concentracion HHI y politica)"]
        C4["Fabricantes y Distribuidores de Insumos (Terminos de intercambio TOT y directorio ICA)"]
    end

    F1 & F2 & F3 & F4 & F5 -->|"Pipeline Medallion en Databricks Lakehouse (gold_star)"| CORE
    CORE -->|"SaaS D1-D8 + OLAP + DataMaster-AI + CRM/PUC + Consultoria"| C1 & C2 & C3 & C4
```

---

## 3. Estructura Organizacional y Modelo de 6 Funciones Combinables

DagroBI opera bajo un diseño organizacional ágil de **seis funciones internas combinables** y **tres roles de contraparte en el cliente**. Este diseño garantiza agilidad operativa sin sacrificar el control interno: una misma persona puede desempeñar funciones complementarias en proyectos acotados (por ejemplo, `PF + BI` o `CI + BI`), pero **el Product Owner de Datos / Data Steward (`DS`) conserva independencia absoluta para auditar y aprobar la calidad de los datos**, y **quien elabora un entregable nunca aprueba su propio control de calidad**.

### 3.1 Organigrama Funcional y de Gobernanza

```mermaid
flowchart TD
    DIR["Junta Directiva / Direccion General StatsFirm Colombia (DagroBI)"]

    subgraph INTERNO ["Funciones Internas de DagroBI (6 Funciones Combinables)"]
        DA["1. Direccion Comercial y Responsable de Cuenta (DA)"]
        PF["2. Consultoria de Procesos y FinOps (PF)"]
        DS["3. Product Owner de Datos / Data Steward (DS · Auditoria Independiente DAMA-BOK)"]
        DO["4. Ingenieria DataOps y Plataforma (DO)"]
        CI["5. Ciencia de Datos y Econometria (CI)"]
        BI["6. Analitica BI y Experiencia de Usuario IHC (BI)"]
    end

    subgraph CLIENTE ["Gobernanza en la Empresa Cliente (CL)"]
        CL_SP["Patrocinador Ejecutivo (Autoriza presupuesto y contrato)"]
        CL_DO["Dueno del Proceso / Dato (Autoriza uso de datos y reglas)"]
        CL_UV["Usuarios Validadores (Prueban tableros y aceptan entrega)"]
    end

    DIR --> DA & PF & DS & DO & CI & BI
    DA <-->|"Propuesta, Alcance y Aceptacion"| CL_SP
    DS <-->|"Contrato de Datos y Permisos"| CL_DO
    BI & PF & CI <-->|"Validacion Funcional y UAT"| CL_UV
```

### 3.2 Manual de Funciones y Responsabilidades Internas

| Código | Función Corporativa | Responsabilidades y Decisiones Clave | Entregables Normativos (Salidas) |
|:---:|---|---|---|
| **DA** | **Dirección Comercial y Responsable de Cuenta** | Calificar oportunidades B2B, estructurar propuestas técnicas/económicas, pactar alcance y exclusiones, gestionar cambios de alcance, facturación, aceptación formal y renovación de cuenta. | Oportunidad calificada, Propuesta comercial, Acta de alcance, Control de cambios y Acta de cierre/aceptación. |
| **PF** | **Consultoría de Procesos y FinOps** | Levantar procesos AS-IS del cliente, modelar flujos TO-BE en BPMN 2.0, diseñar automatizaciones operativas y construir líneas base financieras de costos, compras e inventarios. | Modelos BPMN 2.0 AS-IS/TO-BE, Manuales de procedimiento, Línea base FinOps y Plan de eficiencia verificable. |
| **DS** | **Product Owner de Datos / Data Steward** | Definir diccionarios semánticos, verificar permisos legales y custodia de datos, dictar reglas DAMA-DMBOK 2, auditar completitud/nulos y emitir aceptación semántica independiente. | Contrato de datos, Catálogo DAMA-DMBOK, Reglas de validación, Reporte de calidad e Inventario de incidencias. |
| **DO** | **Ingeniería DataOps y Plataforma** | Operar el pipeline Medallion en Databricks (`agro_lakehouse.gold_star`), conector Databricks SQL, caché multinivel `L1 + Redis 7 L2`, API FastAPI (4 workers Uvicorn), seguridad JWT/PBKDF2, PostgreSQL 16 / Google Cloud SQL (`identity`, `analytics`, `finance`), Nginx keepalive y pruebas de carga Locust. | Tablas Gold certificadas, Endpoints REST `/api/v1/*`, Esquema `finance` PUC, Infraestructura Docker/GCP, Reportes Locust y Backups PITR. |
| **CI** | **Ciencia de Datos y Econometría** | Evaluar suficiencia muestral, ejecutar contrastes de hipótesis bajo el Marco Dual, entrenar torneos ML (`scikit-learn`) y modelos SARIMAX/Theil-Sen, y formular modelos Simplex HiGHS. | Ficha metodológica CRISP-DM, Modelos serializados/en vivo, Reporte de backtest fuera de muestra y Pruebas de hipótesis. |
| **BI** | **Analítica BI y Experiencia de Usuario (IHC)** | Traducir preguntas de negocio (`A1–J1`) en contratos visuales `D1–D8`, construir interfaces accesibles bajo ISO 9241-210 / OKLCH, diseñar exploradores OLAP y liderar pruebas con usuarios. | Contratos visuales `D1–D8`, Suite Plotly.js/OLAP, Guía de adopción ejecutiva y Registro de validación UAT. |

---

## 4. Matriz de Asignación de Responsabilidades (RACI Corporativa)

Convención normativa:
- **R (*Responsible*)**: Ejecuta directamente la actividad o construye el entregable.
- **A (*Accountable*)**: Aprueba finalmente y responde por la decisión ante la organización o el cliente.
- **C (*Consulted*)**: Aporta criterio experto o insumo obligatorio antes de la decisión.
- **I (*Informed*)**: Recibe notificación formal del resultado o cambio de estado.

| # | Actividad / Decisión del Ciclo de Vida | DA (Cuenta) | PF (Procesos/FinOps) | DS (Data Steward) | DO (DataOps) | CI (Data Science) | BI (BI/UX IHC) | CL (Cliente) |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | Calificar oportunidad comercial y emitir propuesta B2B | **A / R** | C | C | I | I | I | C |
| 2 | Autorizar alcance, acceso legal y uso de datos corporativos | C | I | **R** | I | I | I | **A** |
| 3 | Levantar y validar procesos AS-IS / TO-BE (BPMN 2.0) | C | **R** | C | I | I | C | **A** |
| 4 | Ejecutar ingesta, sellado SHA-256 Bronze, seguridad y linaje | I | I | **A** | **R** | C | I | C |
| 5 | Aprobar reglas de curaduría Silver y aptitud de calidad | I | C | **A / R** | C | C | I | C |
| 6 | Construir modelos estadísticos/ML, solver Simplex y backtest | I | I | **A** | C | **R** | C | C |
| 7 | Diseñar, conectar y validar tableros `D1–D8`, `OLAP` y `DataMaster-AI` | I | C | **A** | **R** | C | **R** | C |
| 8 | Aceptar entregables finales y aprobar cambios de alcance | **A / R** | C | C | I | C | C | **A** *(Aceptación)* |
| 9 | Operar soporte continuo, SLA, backups y renovación de cuenta | **A / R** | C | C | **R** | C | **R** | C |

---

## 5. Ciclo Operativo Estándar de un Encargo B2B y Puertas de Calidad (Quality Gates)

Toda relación comercial o despliegue de producto/servicio en DagroBI atraviesa **8 etapas secuenciales** controladas por **5 Puertas de Calidad (*Quality Gates* `QG-1` a `QG-5`)**:

```mermaid
flowchart LR
    E1["1. Calificacion Comercial (DA)"] --> E2["2. Descubrimiento y Alcance (DA+CL)"]
    E2 --> QG1{"QG-1: Datos Autorizados y Suficientes? (DS)"}
    QG1 -->|"No / Insuficientes"| PAUSA["Pausa, Limita o Rechaza Alcance (Cero Invencion)"]
    QG1 -->|"Si"| E3["3. Propuesta y Contrato (DA+CL)"]
    E3 --> E4["4. Plan, Riesgos y Linea Base"]
    E4 --> E5["5. Ejecucion Iterativa (DO / CI / BI / PF)"]
    E5 --> QG2{"QG-2: Puerta de Calidad de Datos DAMA-BOK (DS)"}
    QG2 -->|"Falla"| E5
    QG2 -->|"Aprueba"| QG3{"QG-3: Revision Tecnica Independiente (Par No Autor)"}
    QG3 -->|"Observaciones"| E5
    QG3 -->|"Aprueba"| QG4{"QG-4: Prueba UAT con Usuarios (BI+CL)"}
    QG4 -->|"Ajustes"| E5
    QG4 -->|"Aprueba"| QG5{"QG-5: Aceptacion Formal del Cliente (DA+CL)"}
    QG5 --> E6["6. Entrega Reproducible, Soporte y Medicion"]
```

### Detalle de las 5 Puertas de Calidad Corporativas
1. **`QG-1` · Puerta de Permiso, Procedencia y Suficiencia de Datos (`DS`)**: Ningún modelo predictivo, tablero o cálculo FinOps se inicia si el cliente no ha autorizado formalmente los datos o si la serie carece de cobertura mínima (ej. 36 meses para pronóstico SARIMAX formal o mínimo 8 meses para torneo ML exploratorio).
2. **`QG-2` · Puerta de Calidad de Datos DAMA-DMBOK (`DS` + `DO`)**: Verificación de checksum SHA-256 en Bronze, ausencia de códigos DIVIPOLA ficticios, preservación de varianza en imputación ($|\Delta\sigma/\sigma| < 0.10$) y etiquetado de registros imputados.
3. **`QG-3` · Puerta de Revisión Técnica Independiente**: Todo código Python (PEP 8 / SOLID), modelo econométrico o diagrama BPMN es revisado por un especialista distinto a quien lo elaboró.
4. **`QG-4` · Puerta de Validación Funcional y Usabilidad (`BI` + Usuarios Validadores)**: Verificación de estados de interfaz (`loading`, `ready`, `partial`, `empty`, `stale`, `error`), accesibilidad por teclado y contraste WCAG 2.2 AA.
5. **`QG-5` · Puerta de Aceptación del Cliente (`DA` + Patrocinador Cliente)**: Entrega del paquete reproducible, manuales, diccionarios y firma de aceptación.

---

## 6. Cuadro de Mando Integral (KPIs de Gobierno Empresarial)

DagroBI gobierna su operación mediante **10 Indicadores Clave de Desempeño (KPIs)** distribuidos en 4 perspectivas estratégicas. Siguiendo la política de rigor empírico de la compañía, todo KPI registra su fórmula exacta, dueño, fuente de verificación, frecuencia y regla de excepción:

| ID | Perspectiva | Indicador (KPI) | Fórmula Matemática | Dueño | Fuente de Datos | Frecuencia | Tratamiento de Excepciones |
|:---:|---|---|---|---|---|---|---|
| **KPI-01** | Comercial | **Tasa de Conversión de Oportunidades** | $(\text{Contratos Firmados} / \text{Oportunidades Calificadas}) \times 100$ | `DA` | Registro Comercial | Mensual | Excluye oportunidades descartadas en `QG-1` por falta de autorización legal de datos. |
| **KPI-02** | Comercial | **Tasa de Renovación y Continuidad B2B** | $(\text{Cuentas Renovadas} / \text{Cuentas Vencidas en Período}) \times 100$ | `DA` | Registro de Contratos | Trimestral | Documentar causa raíz si una cuenta no renueva por brecha de fuente pública. |
| **KPI-03** | Financiera | **Margen Operativo por Encargo** | $((\text{Ingreso Encargo} - \text{Costo Directo Horas e Infra}) / \text{Ingreso Encargo}) \times 100$ | `DA` | Contabilidad / FinOps | Por encargo | Alerta temprana si el consumo de horas supera el 85% antes de `QG-3`. |
| **KPI-04** | Operaciones | **Desviación de Alcance / Esfuerzo** | $(|\text{Horas Reales} - \text{Horas Estimadas}| / \text{Horas Estimadas}) \times 100$ | `DA` / Líder | Control de Proyectos | Por encargo | Cambios solicitados por cliente generan adenda formal y re-estiman la línea base. |
| **KPI-05** | Calidad | **Aceptación a la Primera (*First-Time-Right*)** | $(\text{Entregas Aprobadas en QG-5 sin Retrabajo} / \text{Total Entregas}) \times 100$ | `DS` | Actas de Aceptación | Mensual | Toda devolución en `QG-5` exige análisis de causa raíz en `QG-2` y `QG-3`. |
| **KPI-06** | Calidad de Datos | **Defectos de Datos Post-Publicación** | $\sum \text{Incidentes de Integridad o Esquema reportados en Producción}$ | `DS` | `dq_governance_audit_log` | Mensual | Meta estricta $= 0$; cualquier defecto activa rollback a la última carga válida. |
| **KPI-07** | Plataforma | **Disponibilidad y Frescura de Fuentes** | $(\text{Corridas DataOps Exitosas} / \text{Corridas Programadas}) \times 100$ | `DO` | `analytics.source_runs` | Diaria / Semanal | Fallos atribuibles a caída del servidor externo (DANE/IDEAM) se reportan como estado `stale`. |
| **KPI-08** | Plataforma | **Latencia Analítica API (P50 / P95)** | $\text{Percentiles 50 y 95 en } /api/v1/dashboards/* \text{ bajo carga concurrente}$ | `DO` | Logs FastAPI / Nginx / Locust | Continua / Mensual | Verificado a 400 usuarios concurrentes: P50 `14–56 ms` (tableros `13–280 ms` con caché L1+Redis L2); umbral $< 2.5\text{ s}$ en miss frío Databricks SQL. |
| **KPI-09** | Producto / IHC | **Adopción Activa de Suite y Agente IA** | $(\text{Empresas Verificadas con }\ge 3\text{ Sesiones/Semana} / \text{Empresas Activas}) \times 100$ | `BI` | Esquema `identity` / Logs | Mensual | Segmentar por uso de tableros `D1–D8`, exportaciones `OLAP` y consultas `DataMaster-AI`. |
| **KPI-10** | Valor Cliente | **Ahorro FinOps Verificado** | $\text{Costo Línea Base Autorizada} - \text{Costo Observado Post-Implementación}$ | `PF` | Auditoría FinOps Cliente | Trimestral | Prohibido publicar ahorros proyectados como realizados sin conciliación contable del cliente. |

---

## 7. Políticas de Seguridad, Privacidad y Cumplimiento Legal

1. **Protección de Credenciales y Autenticación Corporativa**:
   - Contraseñas corporativas almacenadas exclusivamente mediante derivación criptográfica **PBKDF2-HMAC-SHA256** (`600.000` iteraciones, `src/api/security/passwords.py`), optimizada bajo concurrencia con caché efímero en memoria firmado con clave HMAC por proceso (`_PROCESS_HMAC_KEY`) y bloqueo *single-flight* solo para credenciales válidas (nunca almacena contraseñas en texto plano).
   - Verificación obligatoria de propiedad de correo corporativo mediante token aleatorio de un solo uso con hash persistido y vencimiento de 24 horas (`ADR-002`).
   - Sesiones API autenticadas con **JSON Web Tokens (JWT)** firmados con clave secreta de mínimo 32 bytes (`JWT_SECRET_KEY`) y tiempo de vida acotado (`JWT_TTL_MINUTES=60`); endpoints administrativos de finanzas/contabilidad protegidos adicionalmente por RBAC (`require_finance_admin`).
2. **Aislamiento de Secretos, CSP Estricta y Telemetría Sin PII**:
   - Credenciales de PostgreSQL / Google Cloud SQL (`POSTGRES_PASSWORD`, `CLOUD_SQL_PASSWORD`, Service Account `cloudsql-sa.json` con mTLS), tokens de Databricks (`DATABRICKS_TOKEN`) y credenciales SMTP se inyectan exclusivamente por variables de entorno (`.env`), excluidas del control de versiones mediante `.gitignore`.
   - Cabeceras de seguridad en Nginx (`Content-Security-Policy` estricta, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy`, `frame-ancestors 'none'`) y analítica web **GA4 *privacy-first*** (`anonymize_ip: true`, `allow_google_signals: false`, cero envío de PII).
3. **Mitigación de Inyección de Fórmulas (OWASP CSV Injection)**:
   - Toda exportación masiva desde el explorador OLAP (`/api/v1/dashboards/olap/export.csv`, archivo `dagrobi_<dataset_id>.csv`) neutraliza automáticamente cualquier celda de texto que comience con caracteres ejecutables (`=`, `+`, `-`, `@`, `\t`, `\r`) anteponiendo un apóstrofo (`'`).
4. **Integridad Contable, Tributaria y Soberanía de Datos (Ley 1581 de 2012 / DIAN)**:
   - Los datos privados suministrados por una empresa cliente bajo acuerdos de consultoría (`S1` a `S5`) se procesan en esquemas aislados y jamás se mezclan sobre tableros públicos sectoriales sin autorización escrita.
   - Las operaciones financieras y contables (`schema finance`) operan en aritmética exacta `NUMERIC(18,2)` (`Decimal`), validan NIT con dígito de verificación DIAN módulo-11 y garantizan partida doble estricta a nivel de motor PostgreSQL (`trg_journal_entries_balanced`).
