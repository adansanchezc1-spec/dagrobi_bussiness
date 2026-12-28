# Especificación de Contratos API REST y Eventos de Dominio (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Versión** | 2.0 (Alineada a 12 procesos + 5 subprocesos BPMN y herramientas del cliente) |
| **Fecha** | 2026-12-24 |
| **Estándar** | OpenAPI 3.1 · OAuth2/OIDC (Bearer JWT) · `X-Correlation-Id` · `Idempotency-Key` |

---

## 1. Endpoints REST por Dominio y Proceso (`/api/v1/`)

| Proceso / Módulo | Rutas Base Propuestas | Operaciones Principales |
|---|---|---|
| **Identidad (`IAM`)** | `/api/v1/auth`, `/api/v1/users`, `/api/v1/audit` | Login OIDC/MFA, roles RBAC/ABAC (`ADM-PO-03`), consulta auditoría append-only |
| **Comercial (`P01`)** | `/api/v1/clients`, `/api/v1/consents`, `/api/v1/leads`, `/api/v1/opportunities`, `/api/v1/proposals` | Base `COM-F-02`, consentimiento `CP-PO-01`, leads RRSS/Web, propuestas `COM-F-06/11`, activación `P02` |
| **Campañas (`P01B`)** | `/api/v1/campaigns`, `/api/v1/campaigns/opt-out` | Segmentación `COM-F-02`, filtro obligatorio Ley 1581 / `CP-PO-01`, despacho Correo/WhatsApp y bajas |
| **Operaciones (`P02`)** | `/api/v1/service-orders`, `/api/v1/material-movements`, `/api/v1/maintenance-orders` | Planificación, `QHSE-F-70`, conciliación `OP-F-15/16` en Odoo, Pre/Post-Job, taller `OP-F-42` y `OP-F-05` |
| **Compras (`P03`)** | `/api/v1/requisitions`, `/api/v1/quotations`, `/api/v1/purchase-orders` | Requisición `CP-F-01`, comparativo `CP-F-07`, OC hacia Odoo y recepción en bodega |
| **Auditoría Prov. (`P03B`)** | `/api/v1/suppliers`, `/api/v1/supplier-audits`, `/api/v1/supplier-noncompliances` | Registro `CP-F-03`, auditoría automática `CP-F-08`, reporte de incumplimientos, bloqueo y planes de acción |
| **Talento Humano (`P04`)** | `/api/v1/employees`, `/api/v1/trainings`, `/api/v1/hr-audits` | Sincronización ERP/RRHH, auditoría automática `ADM-F-03`, matriz `ADM-F-01` y vigilancia continua |
| **Indicadores (`P05`)** | `/api/v1/indicators`, `/api/v1/indicator-goals`, `/api/v1/measurements` | Fichas `QHSE-F-71` (fórmulas validadas), metas `QHSE-F-21`, cálculo y alertas de desviación |
| **QHSE (`P06`)** | `/api/v1/qhse/findings`, `/api/v1/qhse/report-cards`, `/api/v1/qhse/actions` | Tarjetas `QHSE-F-84`, hallazgos `QHSE-F-11`, verificación de eficacia y lecciones `QHSE-F-15` |
| **Finanzas (`P07`)** | `/api/v1/expenses`, `/api/v1/accounts-payable`, `/api/v1/invoices` | Flujos separados `ADM-F-21`, `ADM-F-22`, `ADM-F-30` y facturación `ADM-F-32` en Odoo |
| **PQR (`P08`)** | `/api/v1/surveys`, `/api/v1/pqr` | Encuestas BI `COM-F-07/08`, tickets `COM-F-03/04`, SLA y derivación `COM-F-10` → `P06` |
| **Documental (`P09`)** | `/api/v1/documents`, `/api/v1/documents/master-list` | Control `QHSE-P-01`, listado maestro `QHSE-F-00`, SharePoint y reindexación RAG |
| **Gerencia (`P10`)** | `/api/v1/executive/dashboard`, `/api/v1/executive/reviews`, `/api/v1/executive/commitments` | Consolidado KPIs, inspecciones `GER-F-04/05`, actas `QHSE-F-03` y compromisos |
| **Subprocesos (`SP-01..05`)** | `/api/v1/approvals`, `/api/v1/notifications`, `/api/v1/document-validations`, `/api/v1/integrations/outbox`, `/api/v1/sla-escalations` | Bandeja `SP-01`, canales `SP-02`, checklists `SP-03`, reproceso DLQ `SP-04` y escalamientos `SP-05` |

---

## 2. API Conversacional de IA (`/api/v1/ai/`)

| Método | Endpoint | Propósito |
|---|---|---|
| `POST` | `/api/v1/ai/conversations` | Iniciar sesión pública (`P01` Web/WhatsApp/RRSS) o interna autenticada (Portal/Teams) |
| `POST` | `/api/v1/ai/conversations/{id}/messages` | Procesar mensaje, aplicar ACL/Ley 1581, invocar RAG/Tools y retornar citas o solicitud de confirmación |
| `POST` | `/api/v1/ai/conversations/{id}/confirm-action` | Confirmar explícitamente un borrador de escritura propuesto por el asistente |
| `POST` | `/api/v1/ai/conversations/{id}/handoff` | Transferir conversación a asesor humano vía `SP-02` conservando contexto autorizado |
| `POST` | `/api/v1/ai/feedback` | Registrar evaluación de exactitud, utilidad y trazabilidad |

---

## 3. Catálogo de Eventos de Dominio (`SP-04` Outbox → RabbitMQ)

Todo evento incluye `eventId`, `idempotencyKey`, `correlationId`, `eventType`, `version`, `occurredAt` y `sourceSystem`:

- **Comercial y Campañas (`P01`/`P01B`):** `LeadCapturedFromSocial`, `ConsentValidatedCpPo01`, `ProposalApproved`, `CampaignBatchQueued`, `ContactOptedOut`
- **Operaciones (`P02`):** `ServiceOrderActivated`, `MaterialOutSyncedOdoo` (`OP-F-16`), `MaterialInReconciled` (`OP-F-15`), `MaintenanceWorkOrderCreated` (`OP-F-42`), `OperationClosedForBilling` (`OP-F-05` + `COM-F-01` → desbloquea `P01`)
- **Compras y Proveedores (`P03`/`P03B`):** `PurchaseOrderApprovedOdoo`, `SupplierAuditFailed` (`CP-F-08`), `SupplierNonComplianceReported`, `SupplierBlocked`
- **RRHH, BI, QHSE y PQR (`P04`/`P05`/`P06`/`P08`):** `EmployeeDossierAudited` (`ADM-F-03`), `IndicatorOutOfTarget` (dispara `P06`), `QhseCriticalIncidentReported`, `LessonLearnedPublished` (`QHSE-F-15`), `PqrEscalatedToQhse` (`COM-F-10`)
- **Finanzas y Documental (`P07`/`P09`):** `InvoiceIssuedInOdoo` (`ADM-F-32`), `PayableScheduledInOdoo` (`ADM-F-22`), `DocumentVersionPublished` (`QHSE-F-00` → reindexa RAG)
- **Subprocesos (`SP-01`..`SP-05`):** `SelfApprovalBlocked`, `NotificationDispatched`, `OutboxMessageMovedToDlq`, `SlaEscalationTriggered`
