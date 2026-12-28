# Diagramas de Secuencia — Flujos Críticos v3.1
**Fase PDCO**: `PLAN → DEVELOPMENT` | **Skill Activa**: `02-architecture`

## 1. Selección de Servicios → Abonos → Verificación Pago 100% → Emisión Factura Oficial

```mermaid
sequenceDiagram
    actor Usuario as HR-FIN / DA
    participant UI as Suite Contable (Standalone o Hub)
    participant Facade as AccountingFacade
    participant Lifecycle as InvoiceLifecycle
    participant Wompi as Wompi Checkout / QR
    participant Ledger as LedgerEngine (PUC)

    Usuario->>UI: Selecciona botones S1-S6 (Pago Único) + Mantenimiento (Mensual)
    UI->>Facade: build_prefactura(items, maint_cost)
    Facade->>Lifecycle: create(code="CONT-2026-0042", total_due)
    Lifecycle-->>UI: PRE_INVOICE (Emisión Oficial BLOQUEADA) + QR/Link Wompi
    Note over Usuario,Wompi: Cliente realiza abono parcial o pago total en Wompi
    Usuario->>UI: Registrar Abono ($X, ref Wompi)
    UI->>Facade: add_abono("CONT-2026-0042", $X)
    Facade->>Lifecycle: register_installment($X)
    Lifecycle->>Ledger: Asiento PUC Anticipo/Recaudo
    alt saldo_pendiente > 0
        Lifecycle-->>UI: PARTIALLY_PAID (Emisión sigue BLOQUEADA, muestra saldo)
    else saldo_pendiente == 0
        Lifecycle-->>UI: PAID_IN_FULL (Desbloquea botón Emitir Factura Oficial)
        Usuario->>UI: Clic en Emitir Factura Oficial
        UI->>Facade: issue_invoice_if_paid("CONT-2026-0042")
        Facade->>Ledger: Asiento PUC Ingreso Definitivo + IVA
        Facade-->>UI: FACTURA OFICIAL #DG-2026-0042 (Logo + QR Wompi)
    end
```

## 2. Pancha AI Business — Aprobación Human-in-the-Loop (ISO/IEC 42001)

```mermaid
sequenceDiagram
    actor Usuario as Rol BPMN
    participant Chat as Pancha AI UI (pancha-ai-avatar.mp4)
    participant BFF as PanchaOrchestrator
    participant LLM as DeepSeekLlmAdapter
    participant Jira as JiraCloudAdapter (DAG)

    Usuario->>Chat: "Crea tarea en DAG para corregir PR #42"
    Chat->>BFF: POST /admin-api/pancha/chat
    BFF->>LLM: Inferencia con contexto RBAC
    LLM-->>BFF: ToolCall(create_jira_issue, project="DAG")
    BFF-->>Chat: PendingAiAction (status=PENDING, requiere permiso)
    Usuario->>Chat: Clic en "Aprobar ejecución"
    Chat->>BFF: POST /admin-api/pancha/actions/{id}/approve
    BFF->>Jira: POST /rest/api/3/issue (project=DAG)
    Jira-->>BFF: DAG-XX creada
    BFF-->>Chat: Confirmación + Log de auditoría ISO 42001
```
