# Matriz Integral de Cumplimiento ISO y Estándares Internacionales · DagroBI (StatsFirm Colombia)

**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Plataforma Auditada**: `DagroBI · AgroStatsApp v3.2.0` (`dagrobi-app`, `C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`)  
**Versión de Auditoría**: `3.2.0`  
**Fecha de Verificación**: `2026-12-02`  
**Fase PDCO**: `CONTROL`  
**Skill Activa**: `04-testing` & `05-maintenance`  

---

## 1. Mapa General de Estándares Internacionales Aplicados en DagroBI

DagroBI estructura su sistema de gestión empresarial, su ingeniería de software, su gobierno de datos y su agente de inteligencia artificial sobre **12 normas ISO y estándares internacionales verificables**:

```mermaid
flowchart TD
    subgraph ISO_ECOSYSTEM ["Sistema Integrado de Normas ISO y Estandares de DagroBI"]
        subgraph CORP_QMS ["1. Gestion Empresarial y Procesos"]
            N1["ISO 9001:2015 · Sistema de Gestion de Calidad (6 Funciones, RACI, 5 Quality Gates)"]
            N2["OMG BPMN 2.0.2 · Modelado de Procesos de Negocio (agrostats-operating-model-v4.bpmn)"]
        end

        subgraph SWE_ARCH ["2. Ingenieria y Calidad de Software"]
            N3["ISO/IEC 25010:2023 · Calidad de Producto de Software (8 Caracteristicas)"]
            N4["ISO/IEC/IEEE 29148:2018 e IEEE 830 · Ingenieria de Requerimientos (RF, RNF, UC)"]
            N5["ISO/IEC/IEEE 42010:2022 y UML 2.5.1 · Descripcion Arquitectonica (C4, SOLID, GoF, ADRs)"]
            N6["ISO/IEC 12207:2017 y SWEBOK v4 · Ciclo de Vida del Software (Marco PDCO)"]
        end

        subgraph DATA_GOV ["3. Gobierno y Calidad de Datos"]
            N7["ISO/IEC 25012 y DAMA-DMBOK 2 · Calidad y Gobierno de Datos (Medallion, SHA-256, Rubin, DIVIPOLA)"]
            N8["CRISP-DM 1.0 · Mineria y Ciencia de Datos (Marco Dual, 25 Preguntas, 10 Pruebas, ML)"]
        end

        subgraph SEC_AI_IHC ["4. Seguridad, Ergonomia IHC e Inteligencia Artificial"]
            N9["ISO/IEC 27001:2022 y OWASP · Seguridad de la Informacion (PBKDF2, JWT, Anti-CSV Inj)"]
            N10["ISO 9241-210:2019 y WCAG 2.2 AA · Ergonomia e Interaccion Humano-Sistema (OKLCH)"]
            N11["ISO/IEC 42001:2023 e ISO/IEC 23894 · Gobernanza y Riesgos de IA (DataMaster-AI ReAct)"]
            N12["ISO/IEC 20000-1:2018 (ITIL v4) · Gestion de Servicios TI y Runbook (Docker, Backups)"]
        end
    end

    N1 --> N2 --> N3
    N3 --> N4 --> N5 --> N6 --> N7
    N7 --> N8 --> N9
    N9 --> N10 --> N11 --> N12
```

---

## 2. Verificación Detallada por Norma ISO y Estándar

### 2.1 ISO 9001:2015 — Sistema de Gestión de la Calidad (SGC)

| Cláusula ISO 9001:2015 | Requisito de la Norma | Implementación y Evidencia Verificada en DagroBI | Estado |
|:---:|---|---|:---:|
| **4.1 – 4.4** | Contexto de la organización y enfoque basado en procesos | Alcance B2B explícito (comercializadores mayoristas, agroindustrias y gremios; exclusión formal de operación de finca y sector pecuario). Procesos modelados en BPMN 2.0 (`docs/03-bpmn/agrostats-operating-model-v4.bpmn`). | ✅ **Conforme** |
| **5.3** | Roles, responsabilidades y autoridades en la organización | Modelo operativo de 6 funciones combinables (`DA`, `PF`, `DS`, `DO`, `CI`, `BI`) y matriz RACI formal (`docs/05-services/operating-model.md`). Segregación obligatoria: quien produce un resultado no aprueba su propio control de calidad. | ✅ **Conforme** |
| **7.5** | Información documentada y control de versiones | Trazabilidad transversal PDCO (`metadata.json`, `CHANGELOG.md`, `ADRs`, paquete versionado de prompts en `docs/prompts/`). | ✅ **Conforme** |
| **8.1 – 8.5** | Planificación y control operacional / Producción y provisión del servicio | Ciclo estandarizado de 8 pasos para los 5 servicios B2B con 5 puertas de calidad (`QG-1` Permiso/Datos, `QG-2` Calidad DAMA, `QG-3` Revisión Independiente, `QG-4` UAT, `QG-5` Aceptación Cliente). | ✅ **Conforme** |
| **8.7** | Control de las salidas no conformes | Política de Cero Fabricación de Datos: toda extracción fallida o archivo con esquema inválido es rechazado hacia registro de error, conservando la última carga válida; imputaciones marcadas como `requires_review`. | ✅ **Conforme** |
| **9.1** | Seguimiento, medición, análisis y evaluación | Cuadro de Mando de 10 KPIs corporativos con fórmula, dueño, fuente, frecuencia y tratamiento de excepciones (`corporate-manual.md`). | ✅ **Conforme** |

---

### 2.2 ISO/IEC 25010:2023 — Modelo de Calidad del Producto de Software

Evaluación de las **8 características de calidad** sobre el código fuente de `DagroBI · AgroStatsApp v3.2.0`:

| Característica ISO/IEC 25010 | Subcaracterísticas Evaluadas | Mecanismo Implementado y Evidencia en `AgroStatsApp v3.2.0` | Métrica / Umbral Verificado | Estado |
|---|---|---|---|---|
| **1. Adecuación Funcional** | Completitud, Corrección y Pertinencia Funcional | Cobertura de los 5 productos core + Módulo Back-Office ERP (`src/finance/`, 10 tablas PUC, 4 vistas financieras), 36 endpoints OpenAPI y 25 preguntas `A1–J1`. | 25/25 preguntas + contabilidad Partida Doble ACID | ✅ **Conforme** |
| **2. Eficiencia de Desempeño** | Comportamiento Temporal, Utilización de Recursos, Capacidad | **4 workers Uvicorn** (`480` slots AnyIO), **caché multinivel `L1 + Redis 7 L2`** (`zlib` >2 KB, *single-flight*), Nginx `keepalive 128`, pool PostgreSQL `20+30`/worker y caché HMAC efímero `PBKDF2`. Validado con **Locust 2.47.0 a 400 usuarios concurrentes**. | P50 global `14–56 ms`, `D1–D8` `13–280 ms`, `102–176 req/s`, `0.00%` fallos (ráfaga 30s), huella `~1.46 GiB` | ✅ **Conforme** |
| **3. Compatibilidad** | Coexistencia e Interoperabilidad | Contratos JSON estandarizados (`DashboardView`, `OLAPView`, `finance_schema`), exportación CSV UTF-8 con BOM (`dagrobi_*.csv`), adaptador triple a Databricks y soporte **Google Cloud SQL** vía Auth Proxy mTLS. | 3 protocolos Databricks + OpenAPI 3.1 + Cloud SQL mTLS | ✅ **Conforme** |
| **4. Usabilidad (Capacidad de Interacción)** | Reconocibilidad, Aprendizaje, Operabilidad, Accesibilidad | Diseño **Bone & Emerald Editorial v2** (OKLCH sin naranjas/amarillos), Bento `3+2`, testimonios, modal CRM, WhatsApp flotante, GA4 sin PII y 6 estados UI explícitos. | WCAG 2.2 AA + 10 Heurísticas de Nielsen + Cero PII GA4 | ✅ **Conforme** |
| **5. Fiabilidad** | Madurez, Disponibilidad, Tolerancia a Fallos, Recuperabilidad | Rollback atómico en registro SMTP, *circuit breaker* `15s` en Redis (fallback a `memory-l1`), `proxy_next_upstream` en Nginx, triggers diferidos de Partida Doble y healthchecks (`/health/ready` verifica PostgreSQL + caché). | Degradación controlada sin caída de API ni descuadre contable | ✅ **Conforme** |
| **6. Seguridad** | Confidencialidad, Integridad, No Repudio, Autenticidad | `PBKDF2-HMAC-SHA256` (`600k` iter), tokens single-use SHA-256 (24h), Bearer JWT (60m), RBAC `require_finance_admin` en `/api/v1/finance/*`, CSP estricta en Nginx y anti-CSV Formula Injection. | JWT Secret $\ge 32\text{ bytes}$ + RBAC Finanzas + CSP estricta | ✅ **Conforme** |
| **7. Mantenibilidad** | Modularidad, Reusabilidad, Analizabilidad, Modificabilidad, Testabilidad | Purga total de código muerto (*Lava Flow*) en `v3.2.0` (`refactoring-log.md`), separación estricta Databricks vs. App, `ruff` (PEP 8) y pruebas unitarias (`test_finance_accounting.py`, `test_databricks_client.py`, `test_forecasting_sklearn_ml.py`). | Cero código muerto legacy + suite `pytest` + `locustfile.py` | ✅ **Conforme** |
| **8. Portabilidad** | Adaptabilidad, Instalabilidad, Reemplazabilidad | `docker-compose.yml` unificado en raíz (5 servicios: `postgres`, `redis`, `mailpit`, `api`, `web`) + override `infra/docker-compose.gcp.yml` para Google Cloud SQL PostgreSQL 16. | Despliegue local o GCP en 1 comando `docker compose up` | ✅ **Conforme** |

---

### 2.3 ISO/IEC 25012 & DAMA-DMBOK 2 — Calidad y Gobernanza de Datos

Auditoría de las dimensiones de calidad de datos sobre el pipeline Medallion y las 12 tablas/vistas de `agro_lakehouse.gold_star` (`2.842.625` registros):

| Dimensión ISO/IEC 25012 | Regla de Gobernanza DAMA-DMBOK 2 en DagroBI | Evidencia Técnica en el Repositorio | Estado |
|---|---|---|:---:|
| **Exactitud (*Accuracy*)** | Prohibición de conversiones implícitas de magnitud o invención de registros; preservación de unidades originales publicadas por la fuente. | `src/dataops/`, `docs/02-architecture/dashboard-data-contracts.md`. | ✅ **Conforme** |
| **Completitud (*Completeness*)** | Auditoría empírica celda por celda clasificando mecanismos de faltantes según **Rubin (1976)**: `MCAR`, `MAR`, `MNAR` y frontera temporal ($t-12$). | `docs/statsdocs/03_data_inventory_and_null_audit.md` (100% completitud en `sipsa_abastecimientos`; MAR tratado con MICE en `sipsa_precios`; MNAR tratado en `sipsa_insumos`). | ✅ **Conforme** |
| **Consistencia (*Consistency*)** | Armonización territorial estricta contra el catálogo oficial **DANE DIVIPOLA** (`dim_geografia_divipola`: 33 departamentos, 1.104 municipios). Prohibido generar códigos `MUN_#####` sintéticos en producción. | `dim_geografia_divipola` (1.104 filas), `DEPARTMENTS_LEXICON` en `src/chatbot_agent/agent.py`. | ✅ **Conforme** |
| **Credibilidad (*Credibility*)** | Sellado criptográfico **SHA-256** de cada archivo crudo descargado en la capa Bronze junto con su manifiesto de extracción. | Volumen `/data/bronze`, tabla `analytics.source_runs`, `docs/04-dataops/lineage.md`. | ✅ **Conforme** |
| **Actualidad (*Currentness*)** | Separación explícita entre fecha de extracción (`extracted_at`), fecha de publicación (`published_at`) y período observado (`period`). Una extracción hoy de una serie 2024 jamás se etiqueta como dato 2026. | `ADR-001`, bloque `meta` en todos los contratos `D1–D8` y `OLAP`. | ✅ **Conforme** |
| **Trazabilidad (*Traceability*)** | Todo registro imputado con PCHIP o MICE porta bandera booleana `{col}_is_imputed = True`, exige preservar varianza $|\Delta\sigma/\sigma| < 0.10$ y puede excluirse con el filtro `include_imputed=false`. | `docs/statsdocs/04_curation_anomalies_standards.md`, parámetro `include_imputed` en `dashboard_router.py`. | ✅ **Conforme** |

---

### 2.4 ISO/IEC 27001:2022 — Seguridad de la Información y Controles Criptográficos

| Dominio ISO/IEC 27001:2022 | Control Aplicado en `AgroStatsApp` | Implementación en Código |
|---|---|---|
| **A.5.15 / A.8.3 · Control de Acceso** | Todos los endpoints analíticos (`/api/v1/dashboards/*`) y cognitivos (`/api/v1/agent/*`) exigen dependencia `Depends(get_current_claims)` con verificación de firma y expiración JWT. | `src/api/dependencies.py`, `src/api/security/jwt_handler.py` |
| **A.8.5 · Autenticación Segura** | Verificación obligatoria de propiedad de correo corporativo antes del primer login (`HTTP 403` si `email_verified == False`) y comparación de hashes en tiempo constante. | `src/api/routers/auth_router.py`, `src/api/security/passwords.py` |
| **A.8.24 · Uso de Criptografía** | Hashing de contraseñas con `PBKDF2-HMAC-SHA256`, tokens de verificación de un solo uso hasheados en base de datos y snapshots Bronze firmados con `SHA-256`. | `src/api/security/passwords.py`, `src/api/repositories/identity_repository.py` |
| **A.8.26 / A.8.28 · Codificación Segura** | Consultas SQL parametrizadas (prevención de SQL Injection), neutralización de fórmulas en exportación CSV (`=+-@\t\r` $\to$ `'...`) y manejador global de excepciones que oculta stacktraces internos (`unexpected_error`). | `src/api/main.py`, `src/api/routers/dashboard_router.py` (línea 165) |
| **A.8.9 · Gestión de Configuración y Secretos** | Ninguna contraseña ni token (`POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, `DATABRICKS_TOKEN`, `SMTP_PASSWORD`) reside en el código; `DatabricksConfig.is_configured` rechaza placeholders `dapiXXXX`. | `.env.example`, `docker-compose.yml`, `src/dataops/storage/databricks_client.py` |

---

### 2.5 ISO 9241-210:2019 & W3C WCAG 2.2 Nivel AA — Ergonomía e Interacción Humano-Computador (IHC)

| Principio ISO 9241-210 / WCAG 2.2 | Implementación en `app/landing/` y `app/dash/` | Evidencia Verificada |
|---|---|---|
| **Perceptibilidad y Espacio de Color OKLCH** | Sistema de tokens visuales basado en luminosidad perceptual uniforme OKLCH (`Pergamino #FAFAF7`, `Bosque Profundo #0A2317`, `Esmeralda #186436`, `Ámbar #B45309`, `Azul #1D5FA8`), seguro para deuteranopia/protanopia. | `app/landing/assets/css/design_tokens.css`, `app/dash/assets/dashboard/dashboard_ihc.css` |
| **Operabilidad por Teclado y Foco Visible** | Enlace de salto `<a class="skip-link" href="#contenido-principal">`, pestañas con `role="tablist"`, `role="tab"`, `aria-selected`, `aria-controls` y navegación por flechas/teclado. | `app/landing/index.html` (línea 17), `app/dash/index.html` (líneas 51–64) |
| **Comprensibilidad y Carga Cognitiva Mínima** | Revelación progresiva, migas de pan territoriales (`🇨🇴 Colombia › Departamento › Municipio`), barra de chips con filtros activos (`aria-live="polite"`) y notas metodológicas al pie de cada gráfico. | `app/dash/index.html` (líneas 93–127) |

---

### 2.6 ISO/IEC 42001:2023 & ISO/IEC 23894:2023 — Gobernanza y Gestión de Riesgos de Inteligencia Artificial (`DataMaster-AI`)

| Requisito ISO/IEC 42001 | Riesgo Mitigado (ISO/IEC 23894) | Control Implementado en `src/chatbot_agent/` |
|---|---|---|
| **Transparencia y Explicabilidad Cognitiva** | Cajas negras o respuestas sin justificación metodológica. | El agente estructura toda respuesta bajo el protocolo trazable **ReAct (`THOUGHT → ACTION → OBSERVATION`)** y expone la consulta SQL y las pruebas estadísticas ejecutadas. |
| **Determinismo Matemático y Prevención de Alucinación** | Invención de precios, volúmenes o p-valores por modelos generativos. | Todos los cálculos numéricos se ejecutan en motores deterministas (`Databricks SQL` sobre 2,84M de registros reales, `SciPy` para contrastes de hipótesis, `scikit-learn` para ML y `HiGHS` para programación lineal). |
| **Validación de Supuestos Estadísticos** | Conclusiones erróneas por aplicar pruebas gaussianas a datos asimétricos. | `StatsEnginePython.execute_hypothesis_test` verifica automáticamente Shapiro-Wilk y Levene antes de seleccionar la ruta paramétrica o no paramétrica. |
| **Control de Acceso y Trazabilidad de Uso** | Uso no autorizado de capacidades de cómputo intensivo. | Licenciamiento corporativo verificado por cuenta (`_ACTIVE_LICENSES` / `ADMIN_EMAILS`) en `src/api/routers/agent_router.py`. |

---

## 3. Declaración de Transparencia: Conformidades Verificadas vs. Brechas Auditadas

Siguiendo la **Regla de Oro de Integridad Documental de DagroBI**, la empresa distingue claramente entre las capacidades **100% verificadas en código y Lakehouse** y los elementos que tienen **límites auditados o dependencias externas pendientes**:

| Ámbito Auditado | Estado Verificado con Evidencia Real (`v3.2.0`) | Límite Auditado / Condición Operativa Declarada |
|---|---|---|
| **Lakehouse `agro_lakehouse.gold_star` en Databricks SQL** | **Verificado**: 12 tablas y vistas certificadas con **2.842.625 registros** accesibles vía `databricks_client.py` y aceleradas con `SharedCache` (`L1 + Redis 7 L2`). | Requiere `DATABRICKS_TOKEN` (`dapi...`) válido en `.env` y SQL Warehouse `34dd3bbc3113d516` activo; el pipeline de ingesta desde fuentes primarias corre exclusivamente en Databricks (`ADR-006`). |
| **Rendimiento y Concurrencia (Locust 2.47.0)** | **Verificado en carga**: 400 usuarios concurrentes con `0.00%` fallos en ráfaga 30s (`1.25%` en 60s), mediana `14–56 ms` y `102–176 req/s` en stack Docker de 5 servicios. | Para operación sostenida en producción a 400+ usuarios se recomienda VM de `4 vCPU / 8–16 GB RAM` + Redis `512 MB–1 GB` (en pruebas locales WSL2 ocurrió 1 reciclaje puntual de memoria bajo pico `~4 GiB`). |
| **ERP CRM, Finanzas y Contabilidad PUC (`schema finance`)** | **Verificado**: Migración `0006` con 10 tablas, 36 cuentas PUC, DIAN NIT DV, triggers diferidos de Partida Doble, 4 vistas SQL, 15 endpoints RBAC y kit Google Cloud SQL mTLS (`test_finance_accounting.py`). | La facturación electrónica DIAN almacena `cufe` y genera asientos PUC exactos; la transmisión XML firmada al webservice de la DIAN requiere conectar un proveedor tecnológico habilitado. |
| **Pronósticos en Tablero `D8`** | **Verificado**: Motor `forecasting.py` implementa el torneo de 5 regresores `scikit-learn` + Stacking con backtest fuera de muestra (`test_forecasting_sklearn_ml.py`). | Para series filtradas con menos de 8 observaciones mensuales válidas, el tablero bloquea explícitamente la proyección (`state: blocked/empty`). |
| **Acceso y Licenciamiento de `DataMaster-AI`** | **Verificado**: Modo demostración gratuita (`POST /api/v1/agent/demo-activate`) y acceso permanente administrador (`statsfirmco@gmail.com`); antiguo `/agent/activate` retorna `410 Gone` (`billing_not_configured`). | `_ACTIVE_LICENSES` opera en memoria del proceso; la activación comercial real se factura vía `schema finance` y en `v3.3.0` se recomienda persistir licencias en PostgreSQL/Redis para compartir estado entre workers. |
