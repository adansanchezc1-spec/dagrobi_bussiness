# Diagrama de Casos de Uso — Hub Corporativo Unificado v3.0
**Fase PDCO**: `PLAN` | **Skill Activa**: `01-requirements`

```mermaid
graph LR
    DIR([DIR · Dirección General])
    COM([Equipo Comercial · DA])
    ING([Equipo Ingeniería/Datos · DO/CI/BI/PF/DS])
    FIN([Equipo Finanzas/Legal · HR-FIN])
    CLI([Cliente B2B])

    subgraph HUB ["Hub Corporativo Unificado v3.0"]
        UC_ACC1[UC-ACC-01: Costos Mantenimiento Apps]
        UC_ACC2[UC-ACC-02: Factura Automática + QR Wompi]
        UC_CRM[UC-CRM-01: CRM Aislado GitHub]
        UC_JIRA[UC-JIRA-01: Jira Multi-Proyecto DAG/CRM]
        UC_LIN[UC-LIN-01: Gestión Completa Linear]
        UC_DIAG[UC-DIAG-01/02: Visor Diagramas & Organigrama]
        UC_MAIL[UC-MAIL-01: Correo Corporativo]
        UC_AI[UC-AI-01/02: Pancha AI + Permiso Explícito]
        UC_ISO[UC-LEG/ISO: Legal + 7 Normas ISO]
    end

    DIR --> UC_ACC1 & UC_JIRA & UC_LIN & UC_DIAG & UC_AI & UC_ISO
    COM --> UC_CRM & UC_ACC2 & UC_MAIL & UC_AI
    ING --> UC_JIRA & UC_LIN & UC_DIAG & UC_ACC1 & UC_AI
    FIN --> UC_ACC1 & UC_ACC2 & UC_MAIL & UC_ISO
    CLI -->|Paga vía Wompi| UC_ACC2
    UC_AI -.->|requiere aprobación| UC_JIRA
    UC_AI -.->|requiere aprobación| UC_LIN
    UC_AI -.->|requiere aprobación| UC_MAIL
```
