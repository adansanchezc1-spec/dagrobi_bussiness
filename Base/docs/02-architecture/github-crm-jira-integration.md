# Arquitectura CRM B2B en GitHub Projects v2 + Integración Jira Cloud

**Proyecto:** DagroBI (StatsFirm Colombia)  
**Repositorio:** `adansanchezc1-spec/dagrobi_bussiness`  
**Dominio:** `dagrobi.com`  
**Versión:** 1.0.0  
**Fecha:** 2026-12-08  
**Fase PDCO:** `PLAN → DEVELOPMENT → OPERATIONS`  
**Estándares:** SWEBOK v4, DAMA-DMBOK 2, IEEE 830 / ISO 29148, SOLID  

---

## 1. Propósito y Decisiones de Arquitectura (ADR-CRM-001)

### Contexto
DagroBI necesita operar un CRM B2B estructurado (cuentas, oportunidades, actividades de seguimiento y soporte postventa) con costo operativo mínimo, trazabilidad completa y paso fluido hacia ingeniería/entrega en **Jira Cloud**.

### Decisión
Implementar el CRM operativo sobre **GitHub Issues + Issue Forms + GitHub Projects v2 + GitHub Actions** en el repositorio corporativo `dagrobi_bussiness`, con puente automático hacia:
1. **Jira Cloud** (vía Jira REST API v3 + convención `[JIRA-KEY]` para la app oficial *GitHub for Jira*).
2. **DagroBI Web / Cloud Run (`dagrobi.com`)** (vía evento `repository_dispatch` desde `POST /leads/request`).

### Beneficios y Trade-offs
- **Positivos:** \$0 de licencias adicionales, formularios estructurados que garantizan calidad de datos (ISO 25012), Kanban/Tabla/Roadmap nativos, auditoría completa en Git y automatización CI/CD nativa.
- **Trade-offs:** GitHub Projects no incluye envío masivo de email marketing ni reportería financiera NIIF (eso permanece desacoplado en `AgroStatsApp` / PostgreSQL y el proveedor SMTP de `dagrobi.com`).

---

## 2. Modelo de Entidades CRM mapeado a GitHub

```mermaid
erDiagram
    GITHUB_PROJECT ||--o{ CRM_ITEM : "organiza"
    CRM_ITEM ||--o| ACCOUNT_ISSUE : "crm:account"
    CRM_ITEM ||--o| DEAL_ISSUE : "crm:lead"
    CRM_ITEM ||--o| ACTIVITY_ISSUE : "crm:activity"
    CRM_ITEM ||--o| SUPPORT_ISSUE : "crm:support"
    DEAL_ISSUE ||--o| JIRA_ISSUE : "sync:jira / [KEY-123]"
    SUPPORT_ISSUE ||--o| JIRA_ISSUE : "sync:jira / [KEY-123]"
```

| Operación CRM | Artefacto en GitHub | Plantilla | Etiqueta base |
| :--- | :--- | :--- | :--- |
| **Alta de Cuenta B2B** | Issue estructurado | `.github/ISSUE_TEMPLATE/01-crm-account.yml` | `crm:account` |
| **Lead / Oportunidad (Deal)** | Issue estructurado | `.github/ISSUE_TEMPLATE/02-crm-deal.yml` | `crm:lead` |
| **Actividad / Seguimiento** | Issue estructurado | `.github/ISSUE_TEMPLATE/03-crm-activity.yml` | `crm:activity` |
| **Ticket Postventa / Onboarding** | Issue estructurado | `.github/ISSUE_TEMPLATE/04-crm-support-ticket.yml` | `crm:support` |

---

## 3. Esquema de Campos en GitHub Projects v2 (`DagroBI CRM B2B`)

| Campo | Tipo | Valores / Regla |
| :--- | :--- | :--- |
| **Status (Pipeline)** | Single Select | `01. Lead Nuevo`, `02. Calificado`, `03. Demo / Diagnóstico`, `04. Propuesta Enviada`, `05. Negociación`, `06. Ganado (Won)`, `07. Perdido (Lost)`, `08. Postventa / Activo` |
| **Entity Type** | Single Select | `Account`, `Deal`, `Activity`, `Support` |
| **Service Line** | Single Select | `S1 Process Engineering`, `S2 Data Science & ML`, `S3 Analytics & BI`, `S4 Data Curation DAMA`, `S5 FinOps & Efficiency`, `Suite DagroBI SaaS`, `Multi-Service Bundle` |
| **Deal Value USD** | Number | Monto estimado del contrato en USD |
| **Probability %** | Number | Probabilidad de cierre (`0` a `100`) |
| **Channel** | Single Select | `Landing dagrobi.com`, `WhatsApp Business`, `LinkedIn / Redes`, `Referido`, `Outbound`, `Evento / Gremio` |
| **Priority** | Single Select | `P1 Crítica`, `P2 Alta`, `P3 Media`, `P4 Baja` |
| **Expected Close** | Date | Fecha estimada de cierre |
| **Next Follow-up** | Date | Próxima fecha de seguimiento comercial |
| **Jira Key** | Text | Clave en Jira Cloud (ej. `AGRO-42`) |

---

## 4. Flujo de Integración GitHub CRM ↔ Jira Cloud

```mermaid
flowchart LR
    WEB["dagrobi.com / Equipo Comercial"] -->|"Issue Form o repository_dispatch"| ISSUE["GitHub Issue (crm:lead / crm:support)"]
    ISSUE -->|"crm-project-sync.yml"| PROJ["GitHub Project v2: DagroBI CRM B2B"]
    ISSUE -->|"Etiqueta sync:jira o stage:won"| SYNC["crm-jira-sync.yml"]
    SYNC -->|"REST API v3 POST /rest/api/3/issue"| JIRA["Jira Cloud Project"]
    JIRA -->|"Retorna KEY (ej. AGRO-42)"| SYNC
    SYNC -->|"Prefija [AGRO-42] en título + comentario"| ISSUE
    ISSUE -->|"App oficial GitHub for Jira"| JIRA
```

### Reglas de sincronización implementadas
1. **Creación automática en Jira:** Al añadir la etiqueta `sync:jira` o `stage:won` a un Issue CRM, `.github/workflows/crm-jira-sync.yml` crea el ticket en Jira Cloud (si no tiene ya una clave `[KEY-123]` en el título), agrega un comentario con el enlace directo a Jira y actualiza el título del Issue a `[KEY-123] ...`.
2. **Sincronización de comentarios y cierres:** Los nuevos comentarios en un Issue vinculado con `[KEY-123]` se replican como comentarios en Jira Cloud, y al cerrar el Issue en GitHub se registra la notificación de cierre en Jira.
3. **Detección de leads fríos (SLA comercial):** `.github/workflows/crm-stale-followup.yml` revisa de lunes a viernes a las 8:00 AM COT los leads abiertos sin actividad en más de 7 días y aplica la etiqueta `crm:needs-followup`.

---

## 5. Secrets y Variables necesarios en GitHub

Configurar en **Settings → Secrets and variables → Actions** del repositorio `dagrobi_bussiness`:

### Variables (`Repository variables`)
- `CRM_PROJECT_URL`: URL del GitHub Project v2 (ej. `https://github.com/users/adansanchezc1-spec/projects/1`).

### Secrets (`Repository secrets`)
- `CRM_PROJECT_TOKEN`: Personal Access Token (classic con scopes `repo` + `project`, o fine-grained con permiso de Projects) para añadir ítems automáticamente al Project v2.
- `JIRA_BASE_URL`: URL de tu instancia Jira Cloud (ej. `https://dagrobi.atlassian.net`).
- `JIRA_USER_EMAIL`: Correo de la cuenta Atlassian (ej. `admin@dagrobi.com`).
- `JIRA_API_TOKEN`: API Token generado en [id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens).
- `JIRA_PROJECT_KEY`: Clave del proyecto en Jira (ej. `AGRO` o `CRM`).
- `JIRA_ISSUE_TYPE` *(opcional, por defecto `Task`)*: Tipo de incidencia en Jira (`Task`, `Story`, `Epic`, etc.).

---

## 6. Despliegue del GitHub Project v2 (1 comando)

Una vez autorizado el scope `project` en GitHub CLI:

```powershell
& "C:\Program Files\GitHub CLI\gh.exe" auth refresh -s project
.\scripts\setup_crm_github_project.ps1 -Owner "adansanchezc1-spec" -Repo "adansanchezc1-spec/dagrobi_bussiness"
```
