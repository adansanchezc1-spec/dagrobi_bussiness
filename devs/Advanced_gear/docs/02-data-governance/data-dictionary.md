# Diccionario de Datos Conceptual — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Motor Objetivo** | PostgreSQL 16+ (con extensión `pgvector`) |

---

## 1. Estándar de Columnas Transversales (Obligatorias en Todas las Entidades)

| Campo | Tipo PostgreSQL | Descripción |
|---|---|---|
| `id` | `UUID (PK)` | Identificador único interno e inmutable |
| `external_id` | `VARCHAR(128)` | ID del registro en el sistema fuente externo (nullable) |
| `source_system` | `VARCHAR(50)` | Sistema origen (`PLATFORM`, `ODOO`, `BUK`, `M365`, `WHATSAPP`) |
| `classification` | `VARCHAR(30)` | `PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `SENSITIVE` |
| `status` | `VARCHAR(40)` | Estado normalizado de la máquina de estados |
| `created_at` | `TIMESTAMPTZ` | Fecha y hora UTC de creación |
| `created_by` | `UUID` | Usuario o servicio creador |
| `updated_at` | `TIMESTAMPTZ` | Fecha y hora UTC de última actualización |
| `updated_by` | `UUID` | Usuario o servicio modificador |
| `sync_status` | `VARCHAR(30)` | `SYNCED`, `PENDING`, `CONFLICT`, `ERROR`, `LOCAL_ONLY` |
| `last_synced_at` | `TIMESTAMPTZ` | Última sincronización exitosa con el sistema fuente |

---

## 2. Entidades Core por Dominio

### 2.1 Identidad y Auditoría
- **`users`:** `id`, `email` (unique), `full_name`, `oidc_subject`, `area_id`, `is_active`, `mfa_enabled`.
- **`roles` / `permissions` / `user_roles`:** Modelo RBAC + atributos ABAC (`area_id`, `max_classification`, `process_scope`).
- **`audit_events` (append-only):** `id`, `occurred_at`, `actor_user_id`, `actor_type` (`USER`/`AI`/`SYSTEM`), `action`, `entity_type`, `entity_id`, `before_snapshot`, `after_snapshot`, `correlation_id`, `ip_address`.

### 2.2 Comercial (`M01`)
- **`clients`:** `id`, `tax_id` (NIT normalizado, unique), `legal_name`, `segment`, `owner_user_id`, `external_id` (Odoo).
- **`consents`:** `id`, `client_id` / `contact_id`, `purpose`, `channel`, `granted_at`, `revoked_at`, `evidence_ref`.
- **`leads`:** `id`, `client_id`, `source_channel`, `campaign`, `intent_summary`, `assigned_to`, `status`.
- **`opportunities`:** `id`, `lead_id`, `client_id`, `stage`, `estimated_value`, `currency`, `probability`, `expected_close_date`, `process_instance_id`.
- **`proposals`:** `id`, `opportunity_id`, `version`, `type` (`TECH`/`ECON`/`COMBINED`), `amount`, `approval_status`, `document_id`.

### 2.3 Operaciones y Activos (`M02`)
- **`service_orders`:** `id`, `code`, `client_id`, `opportunity_id`, `scope`, `scheduled_start`, `scheduled_end`, `pre_job_completed`, `post_job_completed`, `status`, `process_instance_id`.
- **`resource_assignments`:** `id`, `service_order_id`, `resource_type` (`EMPLOYEE`/`ASSET`), `resource_id`, `assigned_from`, `assigned_to`, `competency_verified`.
- **`assets`:** `id`, `asset_code`, `name`, `category`, `location`, `calibration_due_at`, `maintenance_status`, `external_id` (Odoo).
- **`material_movements`:** `id`, `service_order_id`, `direction` (`OUT`/`RETURN`), `item_code`, `quantity`, `reconciled_with_odoo`.

### 2.4 Compras y Proveedores (`M03`)
- **`suppliers`:** `id`, `tax_id`, `legal_name`, `criticality`, `qualification_status`, `last_evaluation_score`.
- **`purchase_requisitions`:** `id`, `requester_id`, `cost_center`, `description`, `criticality`, `estimated_amount`, `status`, `process_instance_id`.
- **`quotations`:** `id`, `requisition_id`, `supplier_id`, `amount`, `delivery_days`, `selection_score`, `is_selected`, `justification`.
- **`purchase_orders`:** `id`, `po_number`, `requisition_id`, `supplier_id`, `total_amount`, `approval_status`, `received_at`.

### 2.5 Talento Humano (`M04`) y QHSE (`M05`)
- **`employees`:** `id`, `document_number`, `full_name`, `position`, `area_id`, `buk_employee_id`, `employment_status` *(sin datos médicos ni nómina en tabla general)*.
- **`trainings`:** `id`, `employee_id`, `course_name`, `completed_at`, `expires_at`, `certificate_document_id`.
- **`qhse_findings`:** `id`, `code`, `type` (`FINDING`/`INCIDENT`/`NEAR_MISS`), `severity`, `source` (`AUDIT`/`INSPECTION`/`PQR`/`FIELD`), `root_cause`, `status`, `process_instance_id`.
- **`corrective_actions`:** `id`, `finding_id`, `description`, `owner_user_id`, `due_date`, `evidence_document_id`, `effectiveness_verified_at`, `status`.

### 2.6 Documental (`M08`), Indicadores (`M06`), Financiero (`M07`) y PQR (`M09`)
- **`documents` & `document_versions`:** `id`, `doc_code`, `title`, `process_code`, `version_number`, `storage_provider` (`SHAREPOINT`/`S3`), `storage_uri`, `valid_until`, `owner_user_id`, `acl_policy`, `rag_indexed_at`.
- **`indicators` & `indicator_measurements`:** `id`, `code`, `process_code`, `formula_expression`, `unit`, `periodicity`, `target_value`, `warning_threshold`, `data_source_type` (`AUTO`/`MANUAL`), `period`, `measured_value`, `evidence_ref`.
- **`expenses` / `accounts_payable` / `invoices`:** `id`, `service_order_id`, `cost_center`, `amount`, `currency`, `due_date`, `approval_status`, `odoo_ref`.
- **`pqr_tickets`:** `id`, `ticket_number`, `client_id`, `service_order_id`, `type` (`P`/`Q`/`R`), `priority`, `sla_due_at`, `owner_user_id`, `satisfaction_score`.

### 2.7 Automatización, Eventos e IA
- **`outbox_events`:** `id`, `aggregate_type`, `aggregate_id`, `event_type`, `payload_json`, `correlation_id`, `published_at`, `retry_count`.
- **`document_chunks` (`pgvector`):** `id`, `document_version_id`, `chunk_index`, `content`, `embedding` (`VECTOR(1536)`), `classification`, `acl_roles`, `acl_areas`.
- **`ai_conversations` / `ai_messages` / `ai_tool_invocations`:** Trazabilidad completa de sesiones, tokens, citas, confirmaciones humanas y feedback.
