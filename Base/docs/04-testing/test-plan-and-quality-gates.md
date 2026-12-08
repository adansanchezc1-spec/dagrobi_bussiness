# Plan Maestro de Pruebas, Carga Locust (400 Usuarios) y Puertas de Calidad · DagroBI · AgroStatsApp 3.2

**Proyecto**: DagroBI · AgroData Intelligence Platform (`AgroStatsApp` / `dagrobi-app`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `CONTROL`  
**Skill Activa**: `04-testing` & `05-maintenance`  
**Estándares**: SWEBOK v4 Cap. 4 (Software Testing) · ISO/IEC/IEEE 29119 · ISO/IEC 25010 · DAMA-DMBOK 2 · Decreto 2650 (PUC)  

---

## 1. Estrategia y Pirámide de Pruebas de DagroBI (`v3.2.0`)

```mermaid
flowchart TD
    subgraph PYRAMID ["Piramide de Verificacion, Carga y Calidad de DagroBI v3.2.0"]
        L5["Nivel 5: Pruebas de Carga y Estres a 400 Usuarios Concurrentes (Locust 2.47.0 · locustfile.py)"]
        L4["Nivel 4: Auditoria IHC Bone & Emerald v2, WCAG 2.2 AA, GA4 Sin PII y Aceptacion UAT (QG-4 / QG-5)"]
        L3["Nivel 3: Pruebas de Integracion API (36 Endpoints OpenAPI · JWT · RBAC Finanzas · CSV · Redis L2)"]
        L2["Nivel 2: Pruebas de Dominio Cientifico y Contable (Bifurcacion SciPy · Torneo ML · Simplex · Partida Doble PUC)"]
        L1["Nivel 1: Analisis Estatico, Tipado y Pruebas Unitarias (ruff · mypy · compileall · pytest)"]
    end

    L1 --> L2 --> L3 --> L4 --> L5
```

---

## 2. Matriz de Casos de Prueba por Dominio (`TC-001` a `TC-020`)

| ID Caso | Dominio | Objetivo de la Prueba | Precondición / Entrada | Resultado Esperado (Aserción) | Requerimiento |
|:---:|---|---|---|---|---|
| **TC-001** | Identidad (`auth`) | Registro corporativo exitoso con despacho SMTP | `POST /api/v1/auth/register` con correo nuevo y Mailpit activo | `HTTP 202`, empresa en BD con `email_verified=False` y token SHA-256 creado. | `RF-002`, `RF-003` |
| **TC-002** | Identidad (`auth`) | Rollback atómico ante fallo de servidor SMTP | `POST /api/v1/auth/register` con `SMTP_HOST` inalcanzable | `HTTP 503`, la empresa no queda persistida en `identity.companies` (puede reintentar). | `RF-004`, `RNF-005` |
| **TC-003** | Identidad (`auth`) | Bloqueo de login antes de verificar correo | `POST /api/v1/auth/login` con cuenta `email_verified=False` | `HTTP 403 Forbidden` (*"Confirma tu correo antes de iniciar sesión"*). | `RF-007` |
| **TC-004** | Identidad (`auth`) | Consumo único de token de verificación y login JWT | `POST /api/v1/auth/verify` dos veces con el mismo token + `/auth/login` | Primera llamada `HTTP 200`; segunda llamada `HTTP 400` (token ya consumido); login emite JWT válido. | `RF-005`, `RF-006` |
| **TC-005** | Seguridad (`jwt`) | Rechazo de peticiones sin Bearer JWT o con token expirado | `GET /api/v1/dashboards/d1` sin header `Authorization` o con firma inválida | `HTTP 401 Unauthorized`. | `RNF-004` |
| **TC-006** | Lakehouse (`dbx`) | Configuración inmutable y detección de token Databricks | `DatabricksConfig.from_env()` con token real vs. placeholder `dapiXXXX` | `is_configured == True` solo con token real; `sqlalchemy_url()` lanza `RuntimeError` si no está configurado. | `RF-025` |
| **TC-007** | Lakehouse (`dbx`) | Fallback transparente a SQL Statement Execution REST API | `query_agrostats_db()` cuando `databricks-sql-connector` no está instalado | Invoca automáticamente `POST /api/2.0/sql/statements/` y parsea `result.data_array` a `list[dict]`. | `RF-025`, `RNF-002` |
| **TC-008** | Analítica (`D1–D7`) | Envoltorio contractual `DashboardView` con y sin datos | `GET /api/v1/dashboards/d1..d7` con filtros válidos y con filtro sin coincidencias | Siempre devuelve `dashboard_id`, `state` (`available` o `empty`), `reason`, `meta` y `data`. | `RF-010`..`RF-016` |
| **TC-009** | Analítica (`D8`) | Torneo ML de 5 regresores `scikit-learn` y bloqueo por muestra corta | `forecast_with_sklearn_ml()` con serie de 36 meses vs. serie de 5 meses | Con 36 meses: retorna pronóstico 12M, backtest, cono 95% y tabla de 5 modelos; con 5 meses: retorna estado bloqueado. | `RF-017`, `R-006` |
| **TC-010** | OLAP (`olap`) | Paginación server-side y validación de parámetros DIVIPOLA | `GET /api/v1/dashboards/olap?dataset_id=fact_abastecimiento&department_code=05` | Retorna página acotada (`page_size <= 500`), `total` exacto y `has_more` booleano; `HTTP 422` si código depto no tiene 2 dígitos. | `RF-018`, `R-004` |
| **TC-011** | Seguridad (`csv`) | Sanitización contra OWASP CSV Formula Injection | `GET /api/v1/dashboards/olap/export.csv` con celdas iniciadas en `=CMD()`, `+1`, `-2`, `@SUM` | El stream CSV antepone `'` (`'=CMD()`, `'+1`, `'-2`, `'@SUM`) e incluye BOM UTF-8 `\ufeff`. | `RF-019`, `RNF-005` |
| **TC-012** | Agente IA (`license`) | Reconocimiento de administrador, demo gratuita y rechazo de checkout simulado | `GET /api/v1/agent/status`, `POST /agent/demo-activate` y `POST /agent/activate` | Admin recibe `ADMIN-FULL-ACCESS`; usuario estándar activa `mode: demo`; `/agent/activate` retorna `HTTP 410 Gone`. | `RF-020` |
| **TC-013** | Agente IA (`stats`) | Bifurcación estadística Paramétrica vs. No Paramétrica | `StatsEnginePython.execute_hypothesis_test()` con muestras Gaussianas vs. muestras Pareto/Asimétricas | Muestras normales $\to$ `Student t` o `Welch t` + `Cohen's d / Hedges' g`; muestras no normales $\to$ `Mann-Whitney U` + `Cliff's Delta`. | `RF-022`, `RNF-014` |
| **TC-014** | Agente IA (`simplex`) | Optimización lineal Simplex `HiGHS` | `StatsEnginePython.solve_linear_optimization()` con función objetivo y restricciones lineales | Retorna `status: "Optimal"`, `optimal_value`, `decision_variables` y holguras (`slack`). | `RF-022` |
| **TC-015** | Caché (`redis`) | Coalescencia *single-flight*, compresión `zlib` y *circuit breaker* de `SharedCache` | Peticiones concurrentes sobre la misma clave (`>= 2 KB`) y simulación de caída de Redis | Solo 1 invocación a `compute_fn`, payload comprimido `ZL1:` en Redis y degradación transparente a `memory-l1` por `15s` ante fallo de Redis. | `RF-024`, `RNF-002` |
| **TC-016** | CRM & Público (`leads`) | Captura comercial y configuración pública sin PII | `GET /api/v1/public/config` y `POST /api/v1/leads/request` con datos válidos | Retorna `brand: "DagroBI"` y crea registro en `finance.service_requests` con `HTTP 201` y radicado `DBI-REQ-XXXXXXXX`. | `RF-026`, `RNF-018` |
| **TC-017** | Finanzas (`tax`) | Cálculo DIAN módulo-11 DV NIT y estrategias tributarias en `Decimal` exacto | `compute_dian_nit_dv("860002964")` y `StandardVatTaxStrategy` / `ExemptTaxStrategy` (`test_finance_accounting.py`) | DV `"4"`/`"9"` exacto; IVA 19%, Retefuente 4%, ReteICA 0.966% calculados sin error binario `float`. | `RF-027`, `RF-029`, `RNF-006` |
| **TC-018** | Contabilidad (`puc`) | Ciclo completo factura → recaudo → gasto y rechazo de asiento descuadrado | `AccountingFacade` + `validate_double_entry()` + seed idempotente `seed_puc_accounts()` | Segunda siembra inserta `0` cuentas; asientos generados cuadran $\sum D = \sum C$; asiento descuadrado lanza `ValueError` / rollback en trigger diferido. | `RF-028`, `RF-029`, `RF-030` |
| **TC-019** | Seguridad (`rbac`) | Protección administrativa en `/api/v1/finance/*` | `GET /api/v1/finance/summary` con usuario corporativo normal vs. `statsfirmco@gmail.com` | Usuario estándar recibe `HTTP 403 Forbidden`; administrador recibe `HTTP 200 OK` con KPIs financieros exactos. | `RNF-004` |
| **TC-020** | Carga (`locust`) | Estrés y concurrencia sostenida con **400 usuarios simultáneos** | `locust -f locustfile.py --host=http://localhost:8080 --headless -u 400 -r 40 -t 60s` | Tasa de fallos `0.00%` (ráfaga 30s) / `< 1.5%` (60s), mediana global `< 60 ms`, throughput `> 100 req/s`. | `RNF-001`, `RNF-016` |

---

## 3. Resultados Verificados de Pruebas de Carga (`Locust 2.47.0` · 400 Usuarios Concurrentes)

Evidencia auditada directamente de `AgroStatsApp/docs/04-testing/test-results-locust.md` (`2026-12-02`) sobre el stack Docker Compose unificado (`http://localhost:8080`):

| Indicador Global (400 Usuarios Concurrentes) | Línea Base (`v3.0` · 1 Worker sin Caché) | Optimizado (`30s` · 400 u @ 50 u/s) | Optimizado Sostenido (`60s` · 400 u @ 40 u/s) | Mejora Lograda |
| :--- | :---: | :---: | :---: | :---: |
| **Total de Peticiones Procesadas** | `7.840` | `449` | **`10.364` / `6.080`** | Hasta **3x – 5x** throughput efectivo |
| **Tasa de Fallos HTTP** | `57.92%` (`4.541` fallos) | **`0.00%` (`0` fallos)** | **`1.25%`** (1 reciclaje WSL2 RAM) | **-97.8% a -100% errores** |
| **Latencia Mediana Global (P50)** | `48 ms` *(sesgada por `401`)* | `1.200 ms` *(caché frío)* | **`14 ms` – `56 ms`** | **Sub-60 ms real en `200 OK`** |
| **Latencia P95 Global** | `60.000 ms` *(timeouts)* | `12.000 ms` | **`900 ms` – `15.000 ms`** | **-75% a -98.5% latencia P95** |
| **Throughput Real Exitoso** | `13.9 req/s` exitosos | `26.6 req/s` (`100% OK`) | **`102.4 – 176 req/s`** | **+630% a +1.160% RPS útiles** |
| **Mediana `POST /api/v1/auth/login`** | `60.000 ms` (`85.7%` fallos) | `3.900 ms` (`0%` fallos) | **`750 ms`** | **-98.7% latencia login** |
| **Mediana `GET /api/v1/health/live`** | `22.000 ms` (`42%` fallos) | `690 ms` (`0%` fallos) | **`7 – 44 ms`** | **-99.8% latencia liveness** |
| **Mediana `GET /api/v1/dashboards/d1–d8`** | `940 – 3.000 ms` (`~53%` fallos) | `1.800 – 8.800 ms` (`0%` fallos) | **`13 – 280 ms`** (`0%–1.1%` fallos) | **-95% latencia tableros** |
| **Mediana `GET /api/v1/dashboards/olap`** | `4.100 ms` (`50.5%` fallos) | `6.500 ms` (`0%` fallos) | **`18 – 130 ms`** | **-97% latencia OLAP** |

---

## 4. Pipeline CI/CD y Comandos de Verificación Reproducible

```yaml
# Especificación del Pipeline Estándar CI/CD de DagroBI v3.2.0
stages:
  - stage: 1_static_analysis_and_lint
    commands:
      - python -m compileall -q src
      - ruff check src tests
      - mypy src
  - stage: 2_unit_statistical_and_accounting_tests
    commands:
      - python -m pytest tests/ -v --cov=src --cov-report=term-missing
  - stage: 3_container_and_compose_validation
    commands:
      - docker compose --env-file .env -f docker-compose.yml config
      - docker compose --env-file .env -f docker-compose.yml up -d --build --remove-orphans
  - stage: 4_health_readiness_and_load_verification
    commands:
      - curl -f http://localhost:8080/api/v1/health/live
      - curl -f http://localhost:8080/api/v1/health/ready
      - python -m locust -f locustfile.py --host=http://localhost:8080 --headless -u 400 -r 40 -t 60s
```

---

## 5. Criterios de Aceptación de las Puertas de Calidad (Quality Gates)

1. **Compilación y Estilo**: `python -m compileall -q src` y `ruff check src tests` con **0 errores** (cumplimiento estricto PEP 8, longitud 100, Python 3.11+).
2. **Pruebas Unitarias y Contables**: Suites limpias (`test_finance_accounting.py`, `test_databricks_client.py`, `test_forecasting_sklearn_ml.py` y contratos API) en **100% verde**, sin tests huérfanos de módulos eliminados.
3. **Capacidad y Rendimiento (ISO 25010)**: `GET /api/v1/health/ready` reportando `database: connected` y `cache: redis-l2+memory-l1`, con pruebas Locust a 400 usuarios dentro de los umbrales verificados.
4. **Integridad de Datos y Contabilidad**: Cero datos sintéticos; ningún código DIVIPOLA fuera de los 1.104 municipios oficiales; 100% de asientos contables `posted` balanceados en `NUMERIC(18,2)`.
5. **Accesibilidad e IHC**: Contraste mínimo `4.5:1` en texto normal y `3:1` en componentes gráficos (WCAG 2.2 AA), paleta *Bone & Emerald Editorial v2* sin tonos naranjas, GA4 libre de PII y visualización explícita de los 6 estados de interfaz.
