# Diagrama de Clases — Hub Corporativo Unificado v3.1 & Suite Contable
**Fase PDCO**: `PLAN → DEVELOPMENT` | **Skill Activa**: `02-architecture`

```mermaid
classDiagram
    class LlmProviderPort {
        <<interface>>
        +chat(messages, tools) LlmResponse
    }
    class EmailProviderPort {
        <<interface>>
        +list_inbox(limit) List~EmailMessage~
        +send_email(dto) EmailReceipt
    }
    class DeepSeekLlmAdapter {
        -api_key: str
        -base_url: str
        -model: str
        +chat(messages, tools) LlmResponse
    }
    class PanchaOrchestrator {
        -llm: LlmProviderPort
        -pending_actions: dict
        +handle_prompt(user, text) PanchaReply
        +approve_action(user, action_id) ExecutionResult
        +reject_action(user, action_id) void
    }
    class ComplianceMonitor {
        -jira: JiraCloudAdapter
        -github: GitHubCrmAdapter
        +scan_bpmn_violations(user) List~AiComplianceAlert~
    }
    class BpmnRbacPolicy {
        +ROLE_MATRIX: dict
        +can_access(role, permission) bool
        +allowed_modules(role) List~str~
    }
    class InvoiceLifecycle {
        -accounting_code: str
        -total_due_cents: int
        -installments: List~PaymentInstallment~
        -state: InvoiceState
        +register_installment(amount, ref) InvoiceState
        +balance_due_cents() int
        +can_emit_official() bool
        +emit_official_invoice() OfficialInvoice
    }
    class MaintenanceCostEngine {
        +calculate_monthly_cost(rubros) int
        +calculate_net_margin(fee, cost) MarginReport
    }
    class AccountingFacade {
        -pricing: PricingEngine
        -maintenance: MaintenanceCostEngine
        -lifecycle: InvoiceLifecycle
        -ledger: LedgerEngine
        +build_prefactura(services, maint_fee) PreInvoice
        +add_abono(code, amount, wompi_ref) PaymentStatus
        +issue_invoice_if_paid(code) OfficialInvoice
    }

    LlmProviderPort <|.. DeepSeekLlmAdapter
    PanchaOrchestrator --> LlmProviderPort
    PanchaOrchestrator --> BpmnRbacPolicy
    AccountingFacade --> InvoiceLifecycle
    AccountingFacade --> MaintenanceCostEngine
```
