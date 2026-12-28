# Plan de Despliegue, Infraestructura y Entregables Finales (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Alineada a 17 modelos BPMN y herramientas conectadas del cliente) |
| **Fecha** | 2026-12-24 |
| **Fase PDCO** | `OPERATIONS` |

---

## 1. Estrategia de Ambientes

| Ambiente | Uso | Integraciones Conectadas | Política de Datos |
|---|---|---|---|
| **Desarrollo (`dev`)** | Construcción diaria, pruebas unitarias y BPMN | Mocks / sandboxes locales | Datos sintéticos |
| **Staging (`qa/uat`)** | Integración, pruebas de los 17 BPMN, k6, evaluación IA y UAT | Sandbox Odoo, tenant pruebas M365, número pruebas WhatsApp | Datos enmascarados |
| **Producción (`prod`)** | Operación empresarial con monitoreo 24/7 y backups cifrados | Odoo, Microsoft 365, WhatsApp Business, RRSS y RRHH productivos | Datos reales (`ADM-PO-03`) |

---

## 2. Componentes de Infraestructura Desplegados
- **Frontend (`React + TypeScript`):** Portal interno + portal externo segregado para proveedores (`P03B`) y widget web (`P01`).
- **Backend API (`Java 21 + Spring Boot`):** 12 dominios + AI Gateway + API REST OpenAPI v1.
- **Motor BPMN 2.0 (`Camunda 8 / Flowable`):** Despliegue versionado de los **12 procesos** (`P01`..`P10`, `P01B`, `P03B`) y **5 subprocesos** (`SP-01`..`SP-05`).
- **Workers Asíncronos:** Consumidores de RabbitMQ para **`SP-04`** (Odoo, Microsoft Graph, WhatsApp, RRSS, RRHH) y **`SP-02`** (Notificaciones WS/SSE, Outlook, Teams, WhatsApp).
- **Datos y Mensajería:** PostgreSQL 16+ administrado (`pgvector` + `outbox_events` + Flyway), Redis (caché/presencia) y RabbitMQ (colas durables + DLQ).
- **Observabilidad y Seguridad:** OpenTelemetry, Grafana, Secret Manager y respaldos cifrados.

---

## 3. Catálogo de los 18 Entregables Finales (Actualizado v2.0)

| # | Entregable | Contenido Clave | Ubicación |
|---|---|---|---|
| **01** | Análisis de requerimientos | SRS, historias de usuario (`HU-001..042`) y pendientes `P-01..14` | `docs/01-requirements/` |
| **02** | Casos de uso y guía | `UC-001..028` y guía solución paso a paso | `docs/00-solucion-paso-a-paso.md`, `docs/01-requirements/use-cases.md` |
| **03** | Modelo de datos | Entidades, diagrama ER y diccionario PostgreSQL | `docs/01-requirements/entity-map.md`, `docs/02-data-governance/data-dictionary.md` |
| **04** | Gobierno de datos | Matriz de autoridad (Odoo/M365/RRHH) y calidad | `docs/02-data-governance/` |
| **05** | BPMN 2.0 (17 modelos) | 10 Core Fase 1 + 2 Fase 2 + 5 Subprocesos `SP-01..05` + Auditoría | `docs/03-processes/` |
| **06** | UML | Clases, secuencias (`P01↔P02↔P07`, `P03B`, `P01B`), componentes y despliegue | `docs/04-architecture/diagrams/` |
| **07** | Arquitectura | Monolito modular hexagonal, patrones GoF/GRASP/SOLID y 4 ADRs | `docs/04-architecture/` |
| **08** | APIs y Eventos | Contratos REST v1 y catálogo de eventos `SP-04` | `docs/06-development/api-docs.md` |
| **09** | Plataforma | Código fuente frontend/backend y migraciones Flyway | Repositorio de código |
| **10** | Integraciones | Adaptadores Odoo, M365 Graph, WhatsApp, RRSS y RRHH | `docs/02-data-governance/integration-matrix.md` |
| **11** | IA | Chatbot `P01`, RAG `pgvector` (`QHSE-F-00`), tools y evaluación | `docs/05-ai/` |
| **12** | Dashboards BI | Motor `P05` con fórmulas validadas `QHSE-F-71` y metas `QHSE-F-21` | `docs/03-processes/bpmn-audit-report.md`, `P05` |
| **13** | Pruebas | Plan de pruebas de 17 BPMN, calidad y UAT | `docs/07-testing/test-plan.md` |
| **14** | CI/CD | Pipeline lint/XML/ArchUnit/tests/SAST/Docker | `docs/04-architecture/diagrams/deployment-diagram.md` |
| **15** | Seguridad | `ADM-PO-03`, Ley 1581 / `CP-PO-01`, `SP-01` y auditoría | `docs/07-testing/security-compliance.md` |
| **16** | Operación | Despliegue, paneles OpenTelemetry/Grafana y runbooks | `docs/08-operations/` |
| **17** | Capacitación | Manuales y talleres por área (Comercial, Ops, Compras, TH, QHSE, Finanzas) | Sprint 12 |
| **18** | Soporte y Continuidad | RPO/RTO, gestión de riesgos y mantenimiento | `docs/08-operations/maintenance.md` |
