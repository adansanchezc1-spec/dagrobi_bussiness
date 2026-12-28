# Diagrama de Comunicación (Colaboración) — Monitor Proactivo de Cumplimiento & RBAC
**Fase PDCO**: `PLAN → DEVELOPMENT` | **Skill Activa**: `02-architecture`

```mermaid
graph LR
    User((":Usuario BPMN")) -->|1: GET /dashboard + /alerts| Router((":HubRouter"))
    Router -->|2: check(role, bpmn)| Policy((":BpmnRbacPolicy"))
    Router -->|3: scan_violations(role)| Monitor((":ComplianceMonitor"))
    Monitor -->|3.1: get_stale_issues(DAG/CRM)| Jira((":JiraCloudAdapter"))
    Monitor -->|3.2: get_unreviewed_prs()| GitHub((":GitHubCrmAdapter"))
    Monitor -->|4: format_warnings()| MailBox((":AlertsInbox"))
    MailBox -->|5: return alerts + deliverables| Router
```
