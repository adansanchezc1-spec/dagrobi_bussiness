# Catálogo de Patrones de Diseño (GoF & GRASP) — Hub v3.1 & Suite Contable
**Fase PDCO**: `PLAN → DEVELOPMENT` | **Skill Activa**: `02-architecture` | **Fecha**: `2026-12-25`

---

## 1. Patrones GoF Aplicados (7 Patrones)

| Patrón | Categoría GoF | Componente(s) | Problema que Resuelve |
| :--- | :--- | :--- | :--- |
| **Adapter** | Estructural | `GitHubCrmAdapter`, `JiraCloudAdapter`, `LinearGraphQLAdapter`, `EmailProviderAdapter`, `DeepSeekLlmAdapter`, `WompiAdapter` | Encapsula APIs externas heterogéneas detrás de puertos estables (`Protocol`), aislando cambios de proveedores. |
| **State** | Comportamiento | `InvoiceLifecycle` (`HR_FIN/accounting-suite`) | Modela el ciclo estricto `DRAFT → PRE_INVOICE → PARTIALLY_PAID → PAID_IN_FULL → ISSUED`, impidiendo emitir la Factura Oficial si `saldo_pendiente > 0`. |
| **Strategy** | Comportamiento | `PricingStrategy` (Pago Único S1–S6 con descuento paquete vs. Recurrente Mensual) y `LlmProviderPort` (DeepSeek / Qwen / Gemini) | Permite combinar reglas de cobro distintas en una misma pre-factura y cambiar de motor LLM por configuración. |
| **Command (+ HITL)** | Comportamiento | `PendingAiAction` en `PanchaOrchestrator` | Encapsula cada acción de escritura solicitada a Pancha AI como un comando serializable que solo se ejecuta tras aprobación explícita del usuario (ISO/IEC 42001). |
| **Observer** | Comportamiento | `ComplianceMonitor` (Alertas Jira/GitHub) | Observa eventos/estados de tickets Jira (`DAG`/`CRM`) y PRs GitHub, disparando advertencias proactivas en el buzón cuando se incumple un SLA BPMN. |
| **Facade** | Estructural | `AccountingFacade` y `PortalHubFacade` | Expone una interfaz simple para la UI ocultando la coordinación entre precios, impuestos DIAN, abonos, SQLite y partida doble PUC. |
| **Factory Method** | Creacional | `AdapterFactory` (`portal/bff/adapters/factory.py`) | Instancia adaptadores reales o de respaldo configurado según las variables de entorno activas sin acoplar los endpoints. |

---

## 2. Patrones GRASP Aplicados (5 Patrones)

| Patrón GRASP | Aplicación Concreta |
| :--- | :--- |
| **Information Expert** | `PricingEngine` calcula descuentos S1–S6; `MaintenanceCostEngine` calcula margen por app; `InvoiceLifecycle` decide si la factura cumple 100% de pago para emitirse. |
| **Controller** | Routers FastAPI (`/admin-api/*`) y `AccountingFacade` reciben eventos de UI y delegan en servicios de dominio sin lógica de negocio pesada en la vista. |
| **Creator** | `InvoiceLifecycle` crea instancias de `PaymentInstallment` y delega a `LedgerEngine` la creación de asientos PUC cuadrados. |
| **Low Coupling & High Cohesion** | Cada módulo (Contabilidad, CRM, Jira, Linear, BPMN, Legal, Pancha AI) tiene fronteras claras y pruebas unitarias independientes. |
| **Protected Variations** | `EmailProviderPort` y `LlmProviderPort` protegen al sistema frente a cambios de proveedor de correo (pendiente de configuración) o de API de IA. |
