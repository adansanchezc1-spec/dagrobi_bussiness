# Diagrama de Componentes y Arquitectura Lógica (v2.0) — Advanced Gear

**Fase PDCO:** `PLAN → DEVELOPMENT` · **Skill Activa:** `02-architecture` · **Alineado a:** 17 Modelos BPMN y Herramientas del Cliente

```mermaid
flowchart TB
    subgraph Canales["Canales y Pools Externos"]
        WEB["Portal Web Interno (React + TS)"]
        PORTAL_EXT["Portal Proveedores (P03B) & Web Pública (P01)"]
        WA["WhatsApp Business Platform"]
        SOCIAL["Redes Sociales (Leads P01)"]
        M365_UI["Outlook / Teams"]
    end

    subgraph Plataforma["Plataforma Central Advanced Gear (Java 21 + Spring Boot Hexagonal)"]
        GW["API Gateway · OIDC/MFA · RBAC/ABAC (ADM-PO-03)"]
        MOD1["Fase 1 Core: P01 · P01B · P02 · P03 · P03B · P04 · P05 · P06 · P07 · P08"]
        MOD2["Fase 2 Habilitadores: P09 (QHSE-P-01) · P10 (Gerencial)"]
        BPM["Motor BPMN 2.0 + Subprocesos SP-01 · SP-02 · SP-03 · SP-04 · SP-05"]
        AIGW["AI Gateway · Chatbot P01 · RAG ACL · Tools Backend"]
        BI["Motor BI (Fórmulas Validadas QHSE-F-71 / Metas QHSE-F-21)"]
        INT["Hub de Adaptadores Idempotentes (SP-04)"]
    end

    subgraph Datos["Datos, Mensajería y Conocimiento"]
        PG[("PostgreSQL 16+\nDatos Maestros · Auditoría · Outbox")]
        VEC[("pgvector\nEmbeddings QHSE-F-00 + ACL")]
        REDIS[("Redis\nCaché · Presencia WS")]
        MQ[("RabbitMQ\nColas Durables · Backoff · DLQ")]
    end

    subgraph ClienteTools["Herramientas Existentes del Cliente"]
        ODOO["Odoo\nCRM · Activos · OP-F-15/16 · OC · ADM-F-32"]
        M365["Microsoft 365 (Graph API)\nOutlook · Teams · SharePoint · OneDrive"]
        HR["Sistema RRHH / ERP\n(Buk u Odoo — Validar P-02)"]
        LLM["Proveedor LLM Desacoplado"]
    end

    WEB --> GW
    PORTAL_EXT --> GW
    WA --> GW
    SOCIAL --> GW
    M365_UI --> GW

    GW --> MOD1
    GW --> MOD2
    GW --> AIGW
    MOD1 --> BPM
    MOD2 --> BPM
    MOD1 --> BI
    BPM --> PG
    AIGW --> MOD1
    AIGW --> VEC
    AIGW --> LLM

    PG -->|SP-04 Outbox| MQ
    MQ --> INT
    BPM -->|SP-02 WS/SSE| WEB
    MOD1 --> REDIS

    INT --> ODOO
    INT --> M365
    INT --> HR
    INT --> WA
```
