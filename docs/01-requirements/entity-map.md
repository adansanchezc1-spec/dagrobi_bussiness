# Mapa de Entidades del Dominio — Hub Corporativo Unificado v3.0
**Fase PDCO**: `PLAN` | **Skill Activa**: `01-requirements` | **Fecha**: `2026-12-25`

---

## 1. Entidades Principales

### 1.1 `TeamWorkspace` y `UserAccount` (Identidad, Equipos y Roles)
- **Descripción**: Modela los 4 equipos funcionales (`DIRECCION`, `COMERCIAL`, `INGENIERIA_DATOS`, `FINANZAS_LEGAL`) y los 8 roles corporativos (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`).
- **Atributos clave**: `user_id`, `full_name`, `email`, `password_hash`, `role_code`, `team_code`, `permissions[]`, `is_active`, `created_at`.
- **Use Cases**: `UC-AUTH-01`.

### 1.2 `AppMaintenanceCost` (Costos de Mantenimiento por Despliegue)
- **Descripción**: Registro mensual editable de costos operativos de una aplicación desplegada (Cloud, Dominio/DNS/SSL, APIs/LLM, Soporte/Horas, Licencias) comparado con la tarifa de mantenimiento facturada al cliente.
- **Atributos clave**: `id`, `app_name`, `client_name`, `unit` (`DAGROBI`/`STATSFIRMCO`), `period_yyyymm`, `cloud_cop`, `domain_ssl_cop`, `apis_llm_cop`, `support_hours_cop`, `third_party_licenses_cop`, `other_costs_cop`, `client_fee_cop`, `net_margin_cop`, `puc_cost_code`, `notes`.
- **Use Cases**: `UC-ACC-01`.

### 1.3 `Invoice` y `WompiPayment` (Facturación Automática y Pagos)
- **Descripción**: Factura corporativa con logo oficial, ítems S1–S6/SaaS/Mantenimiento, impuestos DIAN, QR y link de pago Wompi (`https://checkout.wompi.co/l/VPOS_RzGW6s`).
- **Atributos clave**: `invoice_number`, `unit`, `client_nit`, `client_name`, `subtotal_cents`, `iva_cents`, `total_cents`, `wompi_link`, `wompi_qr_asset`, `wompi_reference`, `payment_status`, `journal_entry_id`.
- **Use Cases**: `UC-ACC-02`, `UC-ACC-03`.

### 1.4 `CrmRecord`, `JiraIssue` y `LinearIssue` (Operación Separada)
- **Descripción**:
  - `CrmRecord`: Issue de GitHub estrictamente etiquetado `crm:*` (Account, Lead, Activity, Support).
  - `JiraIssue`: Ticket de Jira segregado por proyecto (`CRM` solo comercial/soporte CRM; `DAG` para ingeniería, producto e IHC).
  - `LinearIssue`: Incidencia gestionada vía API GraphQL de Linear (equipo, ciclo, estado, prioridad, comentarios).
- **Use Cases**: `UC-CRM-01`, `UC-JIRA-01`, `UC-LIN-01`.

### 1.5 `DiagramAsset` y `OrgNode` (Visor Interactivo y Organigrama)
- **Descripción**: Catálogo estructurado de diagramas BPMN/UML/Arquitectura y nodos interactivos del organigrama corporativo con matriz RACI.
- **Use Cases**: `UC-DIAG-01`, `UC-DIAG-02`.

### 1.6 `CorporateEmail` (Centro de Correo Corporativo)
- **Descripción**: Mensaje entrante o saliente gestionado mediante puerto `EmailProviderPort` (Gmail/IMAP-SMTP/Zoho).
- **Atributos clave**: `message_id`, `folder`, `from_addr`, `to_addrs[]`, `subject`, `body_sanitized`, `attachments[]`, `sent_at`, `provider`.
- **Use Cases**: `UC-MAIL-01`.

### 1.7 `PanchaSession` y `AiActionApproval` (Pancha AI Business)
- **Descripción**: Conversación con Pancha AI Business (DeepSeek/Qwen) y registro auditable de solicitudes de permiso humano (*Human-in-the-Loop*) antes de ejecutar acciones de escritura.
- **Atributos clave**: `session_id`, `user_id`, `model_id`, `action_type`, `action_payload`, `approval_status` (`PENDING`/`APPROVED`/`REJECTED`), `approved_at`.
- **Use Cases**: `UC-AI-01`, `UC-AI-02`.

### 1.8 `LegalDocument` e `IsoControl` (Legal y Cumplimiento ISO)
- **Descripción**: Documentos legales corporativos con vigencia y controles de las 7 normas ISO (`9001`, `25010`, `25012`, `27001`, `9241-210`, `42001`, `29148`).
- **Use Cases**: `UC-LEG-01`, `UC-ISO-01`.

---

## 2. Diagrama Entidad-Relación (Mermaid)

```mermaid
erDiagram
    TEAM_WORKSPACE ||--o{ USER_ACCOUNT : "agrupa"
    USER_ACCOUNT ||--o{ PANCHA_SESSION : "inicia"
    PANCHA_SESSION ||--o{ AI_ACTION_APPROVAL : "requiere_permiso"
    USER_ACCOUNT ||--o{ CORPORATE_EMAIL : "envia_recibe"
    USER_ACCOUNT ||--o{ CRM_RECORD : "gestiona"
    USER_ACCOUNT ||--o{ JIRA_ISSUE : "administra"
    USER_ACCOUNT ||--o{ LINEAR_ISSUE : "opera"
    APP_MAINTENANCE_COST ||--o{ INVOICE : "puede_facturar"
    INVOICE ||--o| WOMPI_PAYMENT : "se_paga_con"
    INVOICE ||--|| JOURNAL_ENTRY : "genera_asiento"
    TEAM_WORKSPACE ||--o{ ORG_NODE : "representa"
    ISO_CONTROL }o--o{ LEGAL_DOCUMENT : "evidencia"

    TEAM_WORKSPACE {
        string team_code PK
        string name
        string allowed_modules
    }
    USER_ACCOUNT {
        int id PK
        string email UK
        string role_code
        string team_code FK
        bool is_active
    }
    APP_MAINTENANCE_COST {
        string id PK
        string app_name
        string period_yyyymm
        int total_cost_cents
        int client_fee_cents
        int net_margin_cents
    }
    INVOICE {
        string invoice_number PK
        string unit
        string client_nit
        int total_cents
        string wompi_link
        string payment_status
    }
    WOMPI_PAYMENT {
        string reference PK
        string invoice_number FK
        string status
        string confirmed_at
    }
    AI_ACTION_APPROVAL {
        string approval_id PK
        string session_id FK
        string action_type
        string status
        string decided_at
    }
```
