# Diagrama de Componentes — Arquitectura Dual (Hub BFF + Suite Contable Independiente)
**Fase PDCO**: `PLAN → DEVELOPMENT` | **Skill Activa**: `02-architecture`

```mermaid
graph TB
    subgraph FRONT_HUB ["Hub Corporativo Unificado (/admin/)"]
        UI_DASH[Dashboard Entregables]
        UI_OPS[CRM · Jira DAG · Linear]
        UI_BPMN[Visor 10 BPMN & Organigrama]
        UI_MAIL[Correos & Alertas IA]
        UI_LEGAL[App/Archivos Legales & 7 ISO]
        UI_PANCHA[Pancha AI · pancha-ai-avatar.mp4]
    end

    subgraph FRONT_ACC ["Suite Contable Independiente (GitHub Pages & /accounting/)"]
        ACC_UI[Botones S1-S6 + Costos Apps + Abonos + Factura Wompi]
        ACC_DOM[Dominio: Pricing · Maintenance · InvoiceLifecycle · PUC]
        ACC_DB[(SQLite WASM / IndexedDB / Supabase)]
        ACC_UI --> ACC_DOM --> ACC_DB
    end

    subgraph BFF ["FastAPI BFF Hexagonal (portal/bff/)"]
        RBAC[BpmnRbacPolicy · 8 Roles + DIR Admin]
        ORCH[PanchaOrchestrator + ComplianceMonitor]
        PORTS[Puertos: GitHub · Jira · Linear · Email · LLM · Wompi]
        RBAC --> ORCH --> PORTS
    end

    subgraph EXT ["Servicios Externos"]
        GH[(GitHub API · crm:* vs Dev)]
        JIRA[(Jira Cloud · DAG vs CRM)]
        LIN[(Linear GraphQL)]
        LLM[(DeepSeek V3 / Qwen API)]
        MAIL[(SMTP/IMAP / Gmail API)]
        WOMPI[(Wompi Checkout & QR)]
    end

    FRONT_HUB --> RBAC
    UI_DASH -.->|Embed / Link| FRONT_ACC
    PORTS --> GH & JIRA & LIN & LLM & MAIL & WOMPI
    ACC_DOM -.-> WOMPI
```
