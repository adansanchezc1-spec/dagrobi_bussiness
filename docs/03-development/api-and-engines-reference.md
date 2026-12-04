# Referencia Técnica de API REST, Motores Científicos, Finanzas PUC y Caché · DagroBI · AgroStatsApp 3.2

**Proyecto**: DagroBI · AgroData Intelligence Platform (`AgroStatsApp` / `dagrobi-app`)  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `DEVELOPMENT`  
**Skill Activa**: `03-development`  
**Estándares**: OpenAPI 3.1 · PEP 8 (`ruff`) · Clean Code · Principios SOLID · CRISP-DM 1.0 · Decreto 2650 (PUC Colombia)  

---

## 1. Catálogo Completo de Endpoints REST (`/api/v1/*`)

La API de **DagroBI v3.2.0** (`src/api/main.py`, título OpenAPI `DagroBI API`) está construida en **FastAPI** (ejecutada con **4 workers Uvicorn** y `120` tokens AnyIO por worker) y expone **6 dominios de rutas** (**36 endpoints activos en OpenAPI 3.1** + 2 rutas de compatibilidad/deprecación) bajo el prefijo versionado `/api/v1`:

```mermaid
flowchart LR
    API["DagroBI API v3.2.0 (/api/v1 · 4 Workers Uvicorn)"]

    subgraph HEALTH ["1. Health y Readiness"]
        H1["GET /api/v1/health/live (async)"]
        H2["GET /api/v1/health/ready (PG + Redis L2)"]
    end

    subgraph AUTH ["2. Identidad Corporativa (/auth)"]
        A1["POST /api/v1/auth/register (202)"]
        A2["POST /api/v1/auth/verify (200)"]
        A3["POST /api/v1/auth/login (200 JWT + Cache PBKDF2)"]
        A4["POST /api/v1/auth/logout (204)"]
        A5["GET /api/v1/auth/me (200 Bearer)"]
    end

    subgraph PUBLIC_CRM ["3. Config Publica y CRM Leads"]
        L1["GET /api/v1/public/config (GA4 + WhatsApp)"]
        L2["POST /api/v1/leads/request (201 DBI-REQ)"]
    end

    subgraph DASH ["4. Suite Analitica y Lakehouse (/dashboards)"]
        D1["GET /api/v1/dashboards/status y /datasets"]
        D2["GET /api/v1/dashboards/filters y /d1..d8"]
        D3["GET /api/v1/dashboards/olap y /olap/export.csv"]
        D4["GET /api/v1/dashboards/databricks/status y /produccion-clima"]
    end

    subgraph AGENT ["5. Agente Cognitivo DataMaster-AI (/agent)"]
        G1["GET /api/v1/agent/status"]
        G2["POST /api/v1/agent/demo-activate (Demo Gratuita)"]
        G3["POST /api/v1/agent/chat (ReAct + Cache Redis 180s)"]
        G4["POST /api/v1/agent/tools/execute"]
    end

    subgraph FINANCE ["6. Finanzas y Contabilidad PUC (/finance · Admin JWT)"]
        F1["GET /summary y /leads"]
        F2["GET/POST /clients (NIT DIAN) y POST /contracts"]
        F3["GET /puc y POST /puc/seed"]
        F4["GET/POST /invoices y POST /invoices/{id}/payments"]
        F5["GET/POST /expenses y GET/POST /journal (Partida Doble)"]
        F6["GET /reports/{trial-balance|income-statement|cash-flow|ar-aging}"]
    end

    API --> H1 & H2
    API --> A1 & A2 & A3 & A4 & A5
    API --> L1 & L2
    API --> D1 & D2 & D3 & D4
    API --> G1 & G2 & G3 & G4
    API --> F1 & F2 & F3 & F4 & F5 & F6
```

### 1.1 Especificación de Endpoints y Contratos HTTP (`36` OpenAPI + `2` Compatibilidad/Deprecación)

| Método | Ruta | Autenticación | Esquema Entrada / Query Params | Esquema Respuesta / Códigos HTTP | Descripción Operativa |
|:---:|---|---:|---|---|---|
| `GET` | `/api/v1/health/live` *(y `/api/v1/health`)* | Pública | — | `200 OK`: `{"status": "ok"}` | Sonda `async def` no bloqueante de liveness (`7–44 ms` P50 a 400u). |
| `GET` | `/api/v1/health/ready` | Pública | — | `200 OK` / `503`: `{"status": "ready", "database": "connected", "cache": "redis-l2+memory-l1", "schema_version": "3.0.0"}` | Verifica PostgreSQL (`SELECT 1`) y reporta backend activo de `SharedCache`. |
| `POST` | `/api/v1/auth/register` | Pública | `CompanyRegisterDTO` (`legal_name`, `corporate_email`, `password`, `monthly_volume_tons`, `operation_type`) | `202 Accepted`, `409 Conflict`, `503` | Crea cuenta pendiente, envía token single-use desde `no-reply@dagrobi.co` y ejecuta rollback si falla SMTP. |
| `POST` | `/api/v1/auth/verify` | Pública | `VerificationDTO` (`token`) | `200 OK` (`{"status": "verified"}`), `400` | Consume el token de un solo uso (<24h) y activa `email_verified = True`. |
| `POST` | `/api/v1/auth/login` | Pública | `CompanyLoginDTO` (`corporate_email`, `password`) | `200 OK` (`TokenDTO`), `401`, `403` | Verifica hash PBKDF2 (`600k` iter + caché HMAC efímero *single-flight*) y emite Bearer JWT (`60 min`). |
| `POST` | `/api/v1/auth/logout` | Pública | — | `204 No Content` | Cierre de sesión stateless (el cliente descarta el token JWT). |
| `GET` | `/api/v1/auth/me` | Bearer JWT | Header `Authorization: Bearer <token>` | `200 OK` (`{"corporate_email", "legal_name"}`), `401` | Devuelve la identidad corporativa activa sin exponer credenciales. |
| `GET` | `/api/v1/public/config` | Pública | — | `200 OK` (`PublicConfigDTO`: `brand`, `ga4_measurement_id`, `whatsapp_number`, `whatsapp_default_message`) | Sonda `async def` que expone configuración no secreta de GA4 y WhatsApp Business al frontend. |
| `POST` | `/api/v1/leads/request` | Pública | `ServiceRequestCreateDTO` (`contact_name`, `company_name`, `email`, `service_code`, `phone_whatsapp`, `monthly_volume_tons`, `message`, `source_channel`) | `201 Created` (`ServiceRequestResponseDTO` con `reference_code: DBI-REQ-*`), `400`, `503` | Persiste la solicitud comercial del modal de la landing en `finance.service_requests`. |
| `GET` | `/api/v1/dashboards/status` | Bearer JWT | — | `200 OK` (`list[DashboardStatus]`) | Informa estado (`available` / `empty`), razón y tabla fuente de `d1..d8` y `olap`. |
| `GET` | `/api/v1/dashboards/datasets` | Bearer JWT | — | `200 OK` (`list[dict]`) | Lista las 12 tablas y vistas certificadas en `agro_lakehouse.gold_star` con conteo de filas. |
| `GET` | `/api/v1/dashboards/filters` | Bearer JWT | `dashboard_id` (`d1..d8`), `department_code` (2 díg.), `crop` | `200 OK` (`dict` de dimensiones) | Retorna departamentos, municipios DIVIPOLA, cultivos, variedades y plazas disponibles. |
| `GET` | `/api/v1/dashboards/{dashboard_id}` | Bearer JWT | `period_from`, `period_to`, `territory_level`, `department_code`, `municipality_code`, `crop`, `variety`, `plaza`, `include_imputed` | `200 OK` (`DashboardView`), `404`, `422` | Devuelve el contrato analítico de `d1..d8` acelerado con `SharedCache` (`L1 + Redis L2`). |
| `GET` | `/api/v1/dashboards/olap` | Bearer JWT | `dataset_id`, `period`, `search`, `department_code`, `municipality_code`, `crop`, `variety`, `page`, `page_size` ($\le 500$) | `200 OK` (`OLAPView` paginado), `422` | Consulta paginada server-side sobre las 12 tablas/vistas de `agro_lakehouse.gold_star`. |
| `GET` | `/api/v1/dashboards/olap/export.csv` | Bearer JWT | Mismos filtros que `/olap` | `200 OK` (`dagrobi_{dataset_id}.csv` en streaming) | Exporta bloques de 2.000 filas con BOM UTF-8 (`\ufeff`) y sanitización anti-inyección de fórmulas (`=+-@\t\r`). |
| `GET` | `/api/v1/dashboards/databricks/status` | Bearer JWT | — | `200 OK` (`dict` de conexión) | Informa `server_hostname`, `warehouse_id`, `catalog`, `schema` y `token_configured`. |
| `GET` | `/api/v1/dashboards/databricks/produccion-clima` | Bearer JWT | `departamento`, `limit` ($1..500$) | `200 OK` (`records` de `vw_produccion_y_clima_municipal`), `502`, `503` | Consulta asíncrona en vivo sobre la vista integrada producción EVA + clima IDEAM. |
| `GET` | `/api/v1/agent/status` | Bearer JWT | — | `200 OK` (`mode: admin|demo`, `licensed`, `is_admin`, `price_cop: null`, `capabilities`) | Verifica acceso demo o administrador (`statsfirmco@gmail.com`) para `DataMaster-AI`. |
| `POST` | `/api/v1/agent/demo-activate` | Bearer JWT | — | `200 OK` (`licensed: True`, `mode: demo|admin`) | Inicia demostración gratuita del agente sin simular pasarela de pago. |
| `POST` | `/api/v1/agent/activate` *(deprecado)* | Bearer JWT | — | **`410 Gone`** (`billing_not_configured`) | Rechaza explícitamente el antiguo checkout simulado hasta integrar pasarela real. |
| `POST` | `/api/v1/agent/chat` | Bearer JWT | `AgentChatRequest` (`message`, `model`, `history`) | `200 OK` (`answer`, `react_trace`, `tables`, `metrics`, `sql_executed`) | Ejecuta bucle ReAct multi-turno; respuestas sin historial cacheadas `180s` en `SharedCache` (`agent_chat`). |
| `POST` | `/api/v1/agent/tools/execute` | Bearer JWT | `AgentToolRequest` (`tool_name`, `arguments`) | `200 OK` / `400` | Ejecuta directamente una herramienta matemática o estadística de `StatsEnginePython`. |
| `GET` | `/api/v1/finance/summary` | **Admin JWT** | — | `200 OK` (KPIs en `Decimal` exacto) | Resumen ejecutivo: clientes, leads abiertos, contratos activos, facturado, recaudado, cartera, gastos y flujo neto. |
| `GET` | `/api/v1/finance/leads` | **Admin JWT** | `status` (opcional) | `200 OK` (`list[dict]`, máx. 200) | Lista solicitudes comerciales capturadas desde la landing/canales sociales. |
| `GET` / `POST` | `/api/v1/finance/clients` | **Admin JWT** | `ClientCreateDTO` (`nit`, `legal_name`, `billing_email`, `tax_regime`, ...) | `200 OK` / `201 Created`, `400`, `409` | Lista o registra clientes B2B calculando automáticamente el dígito de verificación NIT DIAN módulo-11. |
| `POST` | `/api/v1/finance/contracts` | **Admin JWT** | `ContractCreateDTO` (`client_id`, `contract_code`, `service_line`, `monthly_value_cop`, ...) | `201 Created`, `404`, `409` | Registra contratos y suscripciones B2B recurrentes vinculados a un cliente. |
| `GET` / `POST` | `/api/v1/finance/puc` · `/puc/seed` | **Admin JWT** | — | `200 OK` (`list` o `{"inserted_accounts": n}`) | Consulta o siembra idempotentemente las 36 cuentas del **PUC Colombia** (`Decreto 2650`). |
| `GET` / `POST` | `/api/v1/finance/invoices` | **Admin JWT** | `InvoiceCreateDTO` (`client_id`, `invoice_number`, `issue_date`, `lines`, `retefuente_rate`, `reteica_rate`, `cufe`) | `200 OK` / `201 Created` (+ `journal_entry_number`), `400`, `409` | Lista facturas o emite factura DIAN en `Decimal` exacto contabilizando asiento automático en Libro Diario. |
| `POST` | `/api/v1/finance/invoices/{invoice_id}/payments` | **Admin JWT** | `PaymentCreateDTO` (`payment_date`, `amount_cop`, `payment_method`, `bank_reference`) | `201 Created` (+ `journal_entry_number`), `400` | Registra recaudo, actualiza `balance_due_cop` y `status` (`parcial`/`pagada`) y contabiliza `111005` vs `130505`. |
| `GET` / `POST` | `/api/v1/finance/expenses` | **Admin JWT** | `ExpenseCreateDTO` (`vendor_nit`, `vendor_name`, `puc_code`, `category`, `subtotal_cop`, `iva_amount_cop`, `withholding_cop`, `payment_status`) | `200 OK` / `201 Created` (+ `journal_entry_number`), `400` | Lista o registra gastos operativos y FinOps (GCP/Databricks) generando asiento automático de causación/pago. |
| `GET` / `POST` | `/api/v1/finance/journal` | **Admin JWT** | Query `period=YYYYMM` / `JournalEntryCreateDTO` (`entry_date`, `description`, `lines`) | `200 OK` / `201 Created`, `400` | Consulta últimos 100 asientos o registra asiento manual validado por Partida Doble estricta. |
| `GET` | `/api/v1/finance/reports/{report_name}` | **Admin JWT** | `report_name` $\in$ `{trial-balance, income-statement, cash-flow, ar-aging}`, `period=YYYYMM` | `200 OK` (`row_count`, `rows`), `404` | Consulta segura (allowlist) de las 4 vistas financieras SQL del esquema `finance`. |

---

## 2. Ingeniería del Motor Estadístico Bifurcado (`StatsEnginePython`)

Ubicado en `src/chatbot_agent/stats_engine.py`, implementa el **Marco Estadístico Dual** que impide aplicar pruebas paramétricas cuando los datos violan los supuestos distribucionales:

### 2.1 Algoritmo de Bifurcación para Contraste de Hipótesis (`execute_hypothesis_test`)

1. **Verificación de Tamaño Muestral**: Exige al menos 2 grupos en `group_col` y $n_1 \ge 3, n_2 \ge 3$ observaciones válidas en `metric_col`.
2. **Prueba de Normalidad por Grupo (Shapiro-Wilk)**:
   $$W = \frac{\left(\sum_{i=1}^{n} a_i x_{(i)}\right)^2}{\sum_{i=1}^{n} (x_i - \bar{x})^2}$$
   Se acepta normalidad conjunta (`is_normal = True`) si y solo si $p_{\text{Shapiro}}(G_1) > \alpha$ y $p_{\text{Shapiro}}(G_2) > \alpha$ (con $\alpha = 0.05$).
3. **Prueba de Homocedasticidad (Levene)**:
   Evalúa igualdad de varianzas entre grupos (`is_homoscedastic = True` si $p_{\text{Levene}} > \alpha$).
4. **RUTA 1 · PARAMÉTRICA (`if is_normal == True`)**:
   - **Caso 1A · Homocedástico (`is_homoscedastic == True`)**: Ejecuta **Student t-test** (`scipy.stats.ttest_ind(equal_var=True)`).
   - **Caso 1B · Heterocedástico (`is_homoscedastic == False`)**: Ejecuta **Welch t-test con aproximación de Satterthwaite** (`scipy.stats.ttest_ind(equal_var=False)`).
   - **Tamaño del Efecto Paramétrico**: Calcula **Cohen's $d$** sobre desviación estándar combinada ($s_{\text{pooled}}$) y aplica la corrección de muestra pequeña **Hedges' $g$**:
     $$d = \frac{\bar{x}_1 - \bar{x}_2}{s_{\text{pooled}}}, \quad g = d \cdot \left(1 - \frac{3}{4(n_1 + n_2) - 9}\right)$$
5. **RUTA 2 · NO PARAMÉTRICA ROBUSTA (`if is_normal == False`)**:
   - Ejecuta la prueba de suma de rangos **Mann-Whitney U** (`scipy.stats.mannwhitneyu(alternative='two-sided')`).
   - Reporta **Medianas ($\tilde{x}_1, \tilde{x}_2$)** y **Rangos Intercuartílicos ($\text{IQR}_1, \text{IQR}_2$)** en lugar de medias distorsionadas.
   - **Tamaño del Efecto No Paramétrico**: Calcula la **Correlación Rango-Biserial ($r_{rb}$)** / **Delta de Cliff ($\delta$)**:
     $$r_{rb} = \frac{2U}{n_1 n_2} - 1 \in [-1, 1]$$

---

## 3. Ingeniería del Torneo de Machine Learning para Pronósticos (`forecasting.py`)

Ubicado en `src/dataops/analytics/forecasting.py`, alimenta tanto al tablero **D8** como a las proyecciones del agente `DataMaster-AI`.

### 3.1 Matriz Supervisada de 15 Características Temporales (`_build_feature_row`)
Para cada instante mensual $t$, el motor construye un vector de características $\mathbf{x}_t \in \mathbb{R}^{15}$ sin fuga de información futura (*zero data leakage*):
1. **Retardos Autorregresivos (5 features)**: $L_1 = y_{t-1}$, $L_2 = y_{t-2}$, $L_3 = y_{t-3}$, $L_6 = y_{t-6}$, $L_{12} = y_{t-12}$.
2. **Estadísticos Móviles (3 features)**: Media móvil trimestral ($\mu_{3}$), desviación estándar móvil trimestral ($\sigma_{3}$) y media móvil semestral ($\mu_{6}$).
3. **Momentum de Corto y Mediano Plazo (2 features)**: $\Delta_1 = L_1 - L_2$ y $\Delta_3 = (L_1 - L_3)/2$.
4. **Armónicos Estacionales de Fourier (4 features)**:
   $$\sin\left(\frac{2\pi m_t}{12}\right), \quad \cos\left(\frac{2\pi m_t}{12}\right), \quad \sin\left(\frac{4\pi m_t}{12}\right), \quad \cos\left(\frac{4\pi m_t}{12}\right)$$
5. **Tendencia Secular Normalizada (1 feature)**: $\tau_t = t / N$.

### 3.2 Torneo de 5 Estimadores `scikit-learn` y Stacking Fuera de Muestra
El motor divide la serie temporal en entrenamiento y ventana de **Backtest fuera de muestra (hasta 12 meses)**, entrenando recursivamente 5 modelos competidores:
1. **`RandomForestRegressor`**: Ensamble de árboles de decisión por *bagging* (`n_estimators=120`, `max_depth=6`, `random_state=42`).
2. **`GradientBoostingRegressor`**: Boosting secuencial de gradiente (`n_estimators=100`, `learning_rate=0.06`, `max_depth=3`).
3. **`Ridge Regularized AR + Fourier`**: Pipeline con `RobustScaler()` (centrado en mediana y escalado por IQR) + regresión `Ridge(alpha=1.5)`.
4. **`Huber / Theil-Sen Robust ML`**: Pipeline con `RobustScaler()` + `HuberRegressor` (o `TheilSenRegressor`) resistente a choques atípicos de precios.
5. **`Ensemble Stacking ML`**: Combinación convexa de los mejores estimadores ponderada por el inverso de su error cuadrático medio en backtest ($w_k \propto 1 / \text{RMSE}_k$).

El sistema evalúa `RMSE`, `MAE`, `MAPE/WAPE` y $R^2$ sobre la ventana de backtest, elige automáticamente al campeón y proyecta $H = 12$ meses hacia adelante acotando predicciones dentro de bandas físicamente plausibles $[0.35 \cdot y_{\min}, 2.35 \cdot y_{\max}]$ con intervalo de confianza al 95%.

---

## 4. Motor de Investigación de Operaciones (`solve_linear_optimization`)

Implementado en `StatsEnginePython.solve_linear_optimization` sobre el solver **`HiGHS`** de `scipy.optimize.linprog`:
$$\min_{\mathbf{x}} \text{ o } \max_{\mathbf{x}} \quad \mathbf{c}^T \mathbf{x} \quad \text{sujeto a} \quad A_{ub}\mathbf{x} \le \mathbf{b}_{ub}, \quad A_{eq}\mathbf{x} = \mathbf{b}_{eq}, \quad \mathbf{l} \le \mathbf{x} \le \mathbf{u}$$
Permite a las empresas clientes resolver problemas reales de:
- **Asignación óptima de compras mayoristas multi-plaza** minimizando costo total y flete.
- **Formulación y mezcla de canasta de agroinsumos (fertilizantes/enmiendas)** al mínimo costo cumpliendo requerimientos nutricionales NPK.
- **Maximización de margen agroindustrial** sujeto a disponibilidad regional de materia prima EVA.

---

## 5. Motor Financiero, Tributario DIAN y Contabilidad por Partida Doble (`src/finance/`)

Introducido en `v3.1.0` y consolidado en `v3.2.0`, opera exclusivamente con aritmética decimal exacta (`Decimal`, redondeo `ROUND_HALF_UP`, columnas `NUMERIC(18,2)`):

1. **Cálculo de Dígito de Verificación NIT DIAN (`tax_engine.compute_dian_nit_dv`)**:
   - Aplica los pesos oficiales primos `(3, 7, 13, 17, 19, 23, 29, 37, 41, 43, 47, 53, 59, 67, 71)` de derecha a izquierda sobre los dígitos del NIT, calcula $r = (\sum d_i w_i) \bmod 11$ y retorna $r$ si $r \in \{0, 1\}$, o $11 - r$ en caso contrario.
2. **Estrategias Tributarias Colombianas (`TaxStrategy`)**:
   - `StandardVatTaxStrategy` (`responsable_iva`): calcula IVA (`19%` por defecto), anticipo Retefuente y ReteICA, con neto por cobrar $\text{Total} = \text{Subtotal} + \text{IVA} - \text{Retefuente} - \text{ReteICA}$.
   - `ExemptTaxStrategy` (`no_responsable_iva`, `exento`, `exterior`): tarifa IVA `0%`.
3. **Asientos Automáticos PUC Colombia (`AccountingFacade` + `seed_puc.py`)**:
   - **Facturación (`issue_invoice`)**: Débito a `130505` (Clientes B2B) + `135515` (Anticipo Retefuente) + `135518` (Anticipo ReteICA) contra Crédito a `413505` (SaaS) / `415505` (Consultoría) / `415510` (DataMaster-AI) + `240801` (IVA Generado).
   - **Recaudo (`record_payment`)**: Débito a `111005` (Bancos) contra Crédito a `130505` (Clientes B2B), actualizando `balance_due_cop` y estado (`parcial` / `pagada`).
   - **Gasto Operativo / FinOps (`record_expense`)**: Débito a cuenta de gasto/costo (`513505` Cloud GCP/Databricks, `510506` Nómina, `519530` Mercadeo, `613505` Costos Directos) + `240802` (IVA Descontable) contra Crédito a `111005` (Bancos) o `220505` (Proveedores) + `236540` (Retefuente por Pagar).
4. **Doble Validación de Partida Doble**: Verificada primero en dominio puro (`ledger_rules.validate_double_entry`) y reforzada a nivel de base de datos por los *Constraint Triggers* diferidos `trg_journal_entries_balanced` y `trg_journal_lines_balanced`.

---

## 6. Subsistema de Caché Multinivel Compartido (`src/api/cache.py` — `SharedCache`)

- **Jerarquía L1 + L2**:
  - **L1 (por worker Uvicorn)**: diccionario acotado (`CACHE_L1_MAX_ENTRIES=128`, tope de frescura `CACHE_L1_CAP_SECONDS=30`) que elimina latencia de red en micro-ráfagas.
  - **L2 (Redis 7 Alpine compartido)**: almacena claves con prefijo `dagrobi:v3:<namespace>:<sha256>` y comprime automáticamente con **`zlib` nivel 1** (`ZL1:`) todo payload $\ge 2.048\text{ bytes}$ (por ejemplo, el payload de `D6` se comprime de `~715 KB` a `~65 KB`).
- **Coalescencia *Single-Flight***: locks por clave con conteo de referencias (`_inflight`) garantizan que ante 400 solicitudes simultáneas sobre un mismo tablero o consulta de `DataMaster-AI`, solo 1 hebra consulta Databricks/ML mientras las restantes reutilizan el resultado.
- **Resiliencia (*Circuit Breaker*)**: si Redis presenta timeout (`0.75s`) o caída de conexión, `SharedCache` abre el circuito por `15s` y degrada de forma transparente a `memory-l1`, reportando su estado real en `GET /api/v1/health/ready`.
