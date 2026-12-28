# Documento de Arquitectura de Software — Hub Corporativo Unificado v3.1 & Suite Contable Dual
**Proyecto**: DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Versión**: `3.1.0-arch`  
**Fecha**: `2026-12-25`  
**Fase PDCO**: `PLAN → DEVELOPMENT`  
**Skill Activa**: `02-architecture`  
**Estilo Arquitectónico**: **Hexagonal (Ports & Adapters) + Backend-for-Frontend (BFF) + Despliegue Dual de Suite Contable Independiente**  
**Estándares**: SWEBOK v4 · ISO/IEC 25010 · ISO/IEC 27001 · ISO/IEC 25012 · ISO/IEC 42001 · ISO 9241-210 · SOLID

---

## 1. Visión General

La arquitectura refactorizada divide el ecosistema en **dos aplicaciones cooperantes con núcleo de dominio compartido y cero acoplamiento circular**:

1. **Hub Corporativo Unificado (`portal/` + `portal/bff/`)**: FastAPI BFF con arquitectura Hexagonal que autentica usuarios bajo **RBAC estricto alineado a los 8 roles BPMN** (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`), expone puertos desacoplados para **GitHub CRM aislado (`crm:*`)**, **Jira multi-proyecto (`DAG` vs `CRM`)**, **Linear GraphQL CRUD**, **Correo Corporativo (`EmailProviderPort`)**, **Pancha AI Business (DeepSeek/Qwen + Human-in-the-Loop ISO 42001)**, **Monitor Proactivo de Cumplimiento Jira/GitHub**, **Dashboard de Entregables**, **Visor de los 10 Procesos BPMN + Organigrama** y **Acceso Legal & 7 Normas ISO**.
2. **Suite Contable y Facturación Independiente (`HR_FIN/accounting-suite/`)**: Aplicación Clean Architecture en ES Modules + SQLite 3 WASM + IndexedDB/Supabase que opera **tanto de forma autónoma** (GitHub Pages / ruta `/accounting/`) **como embebida** dentro del Hub. Incorpora botones de servicios ofrecidos (`S1–S6` Pago Único + SaaS/Mantenimiento Mensual), costos editables de mantenimiento por app desplegada, **abonos parciales**, **máquina de estados con compuerta de verificación de pago al 100%** antes de emitir la Factura Oficial con logo y **QR/Link Wompi** (`https://checkout.wompi.co/l/VPOS_RzGW6s`).

---

## 2. Decisiones de Arquitectura

| ID | Decisión | Alternativas Evaluadas | Justificación |
| :--- | :--- | :--- | :--- |
| **AD-001** | **Arquitectura Hexagonal (Ports & Adapters)** en BFF FastAPI | MVC acoplado, Microservicios distribuidos | Permite intercambiar proveedores (Email, LLM chino DeepSeek/Qwen, Linear, Jira, GitHub) sin tocar el dominio ni la UI, manteniendo 1 solo contenedor Cloud Run (`R-001`). |
| **AD-002** | **Despliegue Dual de Suite Contable** (Independiente + Embebida) | Reescribir contabilidad solo dentro del Hub | Preserva la operación autónoma en GitHub Pages (`HR_FIN/accounting-suite/`) y reutiliza el mismo dominio probado (`money.js`, `ledgerEngine.js`, `pricingEngine.js`, `paymentGate.js`). |
| **AD-003** | **Compuerta de Pago Total (`State Pattern`)** con Abonos Parciales | Emitir factura directamente sin verificar recaudo | Garantiza regla de negocio (`P-MIS-04`): solo cuando `total_abonado >= total_facturable` (`saldo == 0`) se desbloquea `ISSUED` y el asiento PUC final. |
| **AD-004** | **RBAC Guiado por Procesos BPMN** (`8 Roles` + `DIR` Admin Total) | 5 roles genéricos anteriores en `auth.py` | Cumple segregación de funciones (SoD / ISO 27001 / ISO 9001): cada rol accede únicamente a los módulos y acciones de sus fichas BPMN. |
| **AD-005** | **Aislamiento Estricto CRM vs. Ingeniería** (`CRM` vs `DAG` + `crm:*`) | Proyecto único `CRM` en Jira y issues mezclados | Elimina la contaminación entre ventas/soporte y desarrollo/IHC. |
| **AD-006** | **Pancha AI Business sobre DeepSeek/Qwen + HITL (`Command Pattern`)** | Ejecución autónoma directa por el LLM | Costo ultrabajo, independencia de proveedor (API compatible OpenAI) y cumplimiento obligatorio de **ISO/IEC 42001** (ninguna escritura sin permiso humano). |

---

## 3. Componentes y Capas del Sistema

### 3.1 Capas del Hub BFF (`portal/bff/`)
| Capa | Módulos | Responsabilidad |
| :--- | :--- | :--- |
| **Presentación** | `main.py`, `routers/*` (`auth`, `crm`, `jira`, `linear`, `mail`, `pancha`, `dashboard`, `legal`) | Endpoints REST `/admin-api/*`, validación Pydantic, control de permisos RBAC por endpoint. |
| **Aplicación** | `services/rbac_policy.py`, `services/deliverables_service.py`, `services/compliance_monitor.py`, `services/pancha_orchestrator.py` | Casos de uso, cálculo de KPIs de entregables, reglas de advertencias proactivas Jira/GitHub y flujo *Human-in-the-Loop*. |
| **Dominio** | `domain/ports.py`, `domain/models.py`, `domain/bpmn_roles.py` | Contratos abstractos (`Protocol`), entidades inmutables y matriz de permisos por rol BPMN. |
| **Infraestructura** | `adapters/github_crm_adapter.py`, `adapters/jira_cloud_adapter.py`, `adapters/linear_adapter.py`, `adapters/email_adapter.py`, `adapters/deepseek_llm_adapter.py`, `auth.py` | Comunicación HTTP/GraphQL/SMTP/IMAP/LLM y persistencia SQLite/JSON segura. |

### 3.2 Capas de la Suite Contable Independiente (`HR_FIN/accounting-suite/public/js/`)
| Capa | Módulos | Responsabilidad |
| :--- | :--- | :--- |
| **Dominio** | `money.js`, `nitValidator.js`, `serviceCatalog.js`, `pricingEngine.js`, `maintenanceCostEngine.js` *(nuevo)*, `invoiceLifecycle.js` *(nuevo — Abonos + Pago 100%)*, `ledgerEngine.js`, `taxEngine.js` | Reglas puras sin I/O: Pago Único vs. Mensual, costos de despliegue editables, abonos parciales, compuerta `saldo == 0` y partida doble PUC. |
| **Aplicación** | `accountingFacade.js`, `authService.js`, `invoiceRenderer.js` *(nuevo — Logo + QR/Link Wompi)* | Orquestación de pre-facturas (`CONT-YYYY-XXXX`), registro de abonos, emisión oficial y generación de factura imprimible/PDF. |
| **Infraestructura** | `sqliteStore.js`, `supabaseAdapter.js`, `csvExporter.js`, `wompiAdapter.js` *(nuevo)* | Persistencia local/nube y verificación de referencias Wompi. |
| **Presentación** | `presentation/app.js`, `index.html`, `styles.css` | UI *glassmorphism* responsive, botones de selección de servicios, costos editables y tablero de abonos/emisión. |

---

## 4. Validación SOLID por Componente

### `InvoiceLifecycle` & `MaintenanceCostEngine` (Contabilidad)
- [x] **S** - Single Responsibility: `MaintenanceCostEngine` calcula costos/márgenes de despliegue; `InvoiceLifecycle` gestiona exclusivamente abonos y la compuerta de pago total.
- [x] **O** - Open/Closed: Nuevos rubros de mantenimiento o métodos de pago (Wompi, transferencia) se agregan sin modificar la lógica de partida doble.
- [x] **L** - Liskov Substitution: Todos los adaptadores de almacenamiento (`sqliteStore`, `supabaseAdapter`) implementan el mismo contrato.
- [x] **I** - Interface Segregation: Motor de precios, motor tributario y motor contable están segregados en módulos pequeños.
- [x] **D** - Dependency Inversion: `AccountingFacade` depende de interfaces de dominio/puertos, no de detalles DOM ni HTTP.
- **Violaciones encontradas**: Ninguna.

### `BpmnRbacPolicy` & `HubAuthStore` (Seguridad e Identidad)
- [x] **S** - `HubAuthStore` persiste usuarios y firma tokens; `BpmnRbacPolicy` evalúa permisos por rol BPMN (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`).
- [x] **O** - Agregar un permiso o módulo nuevo solo actualiza el mapa declarativo BPMN.
- [x] **L / I / D** - Cumplidos; dependencias inyectables para pruebas unitarias.
- **Violaciones encontradas**: Se detectó en `portal/bff/auth.py` actual que solo existen 5 roles rígidos en el `CHECK` SQLite; **corrección**: migrar esquema a los 8 roles BPMN + `team_code`.

### `PanchaOrchestrator` & `ComplianceMonitor` (Pancha AI Business)
- [x] **S** - `DeepSeekLlmAdapter` solo invoca inferencia; `PanchaOrchestrator` gestiona propuestas de acciones HITL; `ComplianceMonitor` detecta incumplimientos Jira/GitHub.
- [x] **O** - Cambiar de DeepSeek V3 a Qwen o Gemini solo requiere otro `LlmProviderPort`.
- [x] **L / I / D** - Cumplidos mediante `Protocol` en `domain/ports.py`.
- **Violaciones encontradas**: Ninguna.

### `GitHubCrmAdapter`, `JiraCloudAdapter` & `LinearAdapter`
- [x] **S** - Cada adaptador encapsula exclusivamente su API externa.
- [x] **O / L / I / D** - Cumplidos; `GitHubCrmAdapter` separa explícitamente `list_crm_issues()` (solo `crm:*`) de `list_dev_issues()` (para monitor de cumplimiento GitHub).
- **Violaciones encontradas en código legacy**: `github_crm_adapter.py` actual no filtraba `crm:*` y `jira_cloud_adapter.py` fijaba `CRM`; **corrección**: filtrar por etiqueta `crm:*` y parametrizar `project_key` (`DAG` / `CRM`).

---

## 5. Antipatrones Detectados en el Código Actual y Plan de Eliminación

| Antipatrón Detectado | Ubicación Actual | Corrección Arquitectónica |
| :--- | :--- | :--- |
| **God File / Monolito UI** | `portal/portal.js` y `portal/index.html` monolíticos | Modularizar frontend en ES Modules por vista (`dashboard`, `accounting`, `ops`, `bpmnViewer`, `mailAlerts`, `legal`, `pancha`). |
| **Hard Coding de Proyecto Jira** | `portal/bff/adapters/jira_cloud_adapter.py` (`CRM` fijo) | Multi-proyecto configurable (`DAG` ingeniería/IHC vs. `CRM` exclusivo comercial). |
| **Mezcla de Dominios (Contaminación CRM)** | `portal/bff/adapters/github_crm_adapter.py` (`list_issues`) | Filtro obligatorio `labels=crm:*` en CRM; vista técnica separada para auditoría GitHub. |
| **Roles Desalineados (Lava Flow)** | `portal/bff/auth.py` (5 roles genéricos) | Migración limpia a los **8 roles BPMN oficiales** con área/equipo y `DIR` como ADMIN total. |

---

## 6. Stack Tecnológico

| Capa | Tecnología | Versión | Justificación |
| :--- | :--- | :--- | :--- |
| **Backend BFF** | Python + FastAPI + Uvicorn + Pydantic | 3.11+ / FastAPI 0.115+ | Rápido, tipado estricto, PEP 8, OpenAPI automático, contenedor ligero Cloud Run. |
| **Frontend Portal & Contabilidad** | HTML5 + CSS3 Glassmorphism + ES Modules | Estándar Web | Cero lock-in, funciona offline/standalone en GitHub Pages y embebido en Cloud Run. |
| **Base de Datos Contable** | SQLite 3 WASM + IndexedDB (+ Supabase opcional) | SQLite 3 | Operación local instantánea con respaldo nube. |
| **Motor IA Pancha** | DeepSeek V3 / Qwen (OpenAI-compatible REST) | API v1 | Alto razonamiento a fracción del costo, intercambiable por `LlmProviderPort`. |
| **Pagos** | Wompi Checkout Link + QR oficial | Producción | Cobro inmediato PSE/Tarjeta/Nequi con conciliación de abonos y pago total. |
| **Integraciones** | GitHub REST v3, Jira Cloud REST v3, Linear GraphQL, SMTP/IMAP/Gmail | Oficiales | Conectividad real con control de errores y caché corto. |

---

## 7. Diagramas y ADRs Asociados
- Patrones GoF/GRASP: [patterns.md](patterns.md)
- ADRs: [ADR-001.md](ADR/ADR-001.md), [ADR-002.md](ADR/ADR-002.md), [ADR-003.md](ADR/ADR-003.md)
- Diagramas UML: [class-diagram.md](diagrams/class-diagram.md), [sequence-diagram.md](diagrams/sequence-diagram.md), [component-diagram.md](diagrams/component-diagram.md), [communication-diagram.md](diagrams/communication-diagram.md)
