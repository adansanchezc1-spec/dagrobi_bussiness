# Diagrama de Despliegue y Pipeline CI/CD (v2.0) — Advanced Gear

**Fase PDCO:** `PLAN → DEVELOPMENT` · **Skill Activa:** `02-architecture`

---

## 1. Arquitectura de Despliegue (Contenedores Docker)

```mermaid
flowchart TB
    Users["Usuarios Internos / Proveedores / Clientes"] --> WAF["WAF / Balanceador TLS 1.3"]
    WAF --> FE["Frontend Container\nReact + TypeScript + Nginx"]
    WAF --> API["Backend API Container\nSpring Boot (12 Dominios + AI Gateway)"]

    API --> BPM["Motor BPMN 2.0\nCamunda 8 / Flowable (17 Modelos)"]
    API --> PG[("PostgreSQL Administrado\n+ pgvector + Outbox")]
    API --> REDIS[("Redis Administrado")]
    API --> MQ[("RabbitMQ\nColas + Backoff + DLQ")]
    API --> LLM["API Proveedor LLM"]

    MQ --> W_INT["Workers Integración (SP-04)"]
    MQ --> W_NOTIF["Workers Notificación (SP-02)"]
    W_INT --> ODOO["Odoo API / Webhooks"]
    W_INT --> M365["Microsoft Graph (Outlook/Teams/SharePoint)"]
    W_INT --> HR["API RRHH (Buk / Odoo — P-02)"]
    W_NOTIF --> WA["WhatsApp Business Platform"]

    API --> OBS["OpenTelemetry → Grafana / Alertmanager"]
    W_INT --> OBS
    PG --> BKP["Backups Cifrados + Ensayos DR"]
```

---

## 2. Pipeline CI/CD con Validación BPMN, IA y Seguridad

```mermaid
flowchart LR
    C([Commit / PR]) --> L["Lint + Validación XML BPMN + ArchUnit"]
    L --> T["Unit Tests (≥80%) + Tests 17 BPMN"]
    T --> B["Build Docker + Migraciones Flyway"]
    B --> S["SAST + Secret Scan + Dependencias"]
    S --> STG["Despliegue Staging"]
    STG --> IT["Integration (Testcontainers) + E2E + Eval IA"]
    IT --> G{"¿Aprobación Release?"}
    G -->|Sí| PROD["Despliegue Producción + Monitoreo"]
    G -->|No| FIX["Corrección"] --> C
```
