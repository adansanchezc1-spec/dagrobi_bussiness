# Patrones de Diseño (GoF, GRASP), Validación SOLID y Antipatrones — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Alineada a 17 procesos BPMN y conectores del cliente) |
| **Fecha** | 2026-12-24 |
| **Fase PDCO** | `PLAN → DEVELOPMENT` · **Skill Activa:** `02-architecture` |

---

## 1. Catálogo de Patrones GoF Aplicados a los Procesos Refactorizados

| Patrón | Categoría | Proceso / Módulo | Problema Concreto que Resuelve |
|---|---|---|---|
| **Adapter** | Estructural | `integrations/{odoo,microsoft,whatsapp,social,hr}` | Aísla cambios de Odoo, Microsoft Graph, WhatsApp Business, RRSS y el proveedor RRHH (`Buk` u `Odoo RRHH`, pendiente `P-02`). |
| **Factory Method** | Creacional | `SP-02`, `SP-04`, `ai/` | Instancia conectores de canal (Portal WS/SSE, Outlook, Teams, WhatsApp) y proveedores LLM según configuración. |
| **Strategy** | Comportamiento | `P05`, `P07`, `SP-01`, `SP-03` | Intercambia fórmulas validadas de KPIs (`QHSE-F-71`), rutas de aprobación por monto/criticidad (`SP-01`), reglas por flujo financiero (`ADM-F-21/22/30/32`) y listas de chequeo (`ADM-F-03`, `CP-F-07/08`). |
| **Chain of Responsibility** | Comportamiento | `P01B`, `P03B`, `P04`, `SP-03` | Ejecuta validaciones secuenciales ordenables: consentimiento Ley 1581 / `CP-PO-01`, opt-out en `COM-F-02`, auditoría documental automática (`CP-F-08`, `ADM-F-03`). |
| **State** | Comportamiento | `P01`, `P02`, `P03`, `P03B`, `P06`, `P09` | Garantiza transiciones válidas: ej. bloqueo automático de proveedor en `P03B`, bloqueo de despacho sin Pre-Job ni conciliación `OP-F-15/16` en `P02`, retiro de versión obsoleta en `P09` (`QHSE-F-00`). |
| **Observer / Outbox** | Comportamiento | `SP-04`, `P01`↔`P02`↔`P07` | Desacopla eventos entre procesos (`P02` envía `OP-F-05 + COM-F-01` a `P01` para habilitar `P07`; `P03` dispara `P03B` y `ADM-F-22`). |
| **Command** | Comportamiento | `SP-01`, `ai/tools` | Encapsula aprobaciones firmadas, bloqueos de auto-aprobación y acciones asistidas por IA con confirmación explícita y auditoría. |
| **Decorator** | Estructural | `SP-04` y `ai/tools` | Añade idempotencia (`idempotencyKey`), trazabilidad (`correlationId`), métricas OpenTelemetry, rate limiting y retry/backoff sobre cualquier conector. |
| **Facade** | Estructural | `ProcessFacade`, `IntegrationFacade` | Unifica llamadas a `SP-01`..`SP-05` y conectores externos desde los servicios de aplicación. |
| **Builder** | Creacional | `P01`, `P03B`, `P10` | Construye propuestas (`COM-F-06/11`), reportes automáticos de incumplimiento de proveedores (`P03B`) e informes gerenciales (`P10`). |
| **Template Method** | Comportamiento | `SP-03` (`P03B`, `P04`, `P09`) | Estandariza el ciclo común de auditoría documental y vigilancia de vigencias, variando únicamente el checklist específico de cada dominio. |

---

## 2. Principios GRASP Aplicados

- **Information Expert:** `Indicador` valida y ejecuta su fórmula (`QHSE-F-71`); `ExpedienteProveedor` detecta vencimientos e incumplimientos (`P03B`); `Consentimiento` verifica vigencia Ley 1581 / `CP-PO-01` antes de `P01B`.
- **Creator:** `Oportunidad` crea versiones de `Propuesta`; `Hallazgo` crea `AccionCorrectiva` (`QHSE-F-11`); `Requisicion` crea solicitudes de cotización (`CP-F-01`).
- **Controller:** Casos de uso reciben peticiones REST y delegan orquestación al motor BPMN (`P01`..`P10`, `SP-01`..`SP-05`).
- **Low Coupling / High Cohesion:** Separación estricta de `P01` vs. `P01B`, `P03` vs. `P03B`, y extracción de los 5 subprocesos `SP-01`..`SP-05` para eliminar duplicación de lógica transversal.
- **Protected Variations:** Puertos hexagonales protegen al dominio frente a cambios de Odoo, Microsoft Graph, WhatsApp Business, RRSS, LLM y la definición pendiente del sistema RRHH (`Buk` vs. `Odoo`).

---

## 3. Validación SOLID por Componente

### Subprocesos Transversales (`SP-01` a `SP-05`)
- [x] **S:** Cada subproceso resuelve una única preocupación transversal (aprobación, notificación, validación documental, integración Outbox, escalamiento SLA).
- [x] **O:** Nuevos canales en `SP-02` o nuevos conectores en `SP-04` se agregan implementando la interfaz sin tocar los procesos `P01`–`P10`.
- [x] **L:** Todos los adaptadores cumplen el contrato de idempotencia y propagación de errores hacia DLQ.
- [x] **I:** Puertos segregados (`OdooInventoryPort`, `OdooFinancePort`, `GraphMailPort`, `SharePointPort`, `WhatsAppPort`, `EmployeeDirectoryPort`).
- [x] **D:** Los procesos BPMN y casos de uso dependen de puertos abstractos, nunca de SDKs concretos.

---

## 4. Radar de Antipatrones Evitados (Incluye Hallazgos de Auditoría BPMN)

| Antipatrón | Riesgo Detectado en Auditoría | Corrección Aplicada en v2.0 |
|---|---|---|
| **God Process** | Mezclar campañas masivas dentro de `P01` o auditorías periódicas dentro de `P03` | Extracción limpia en `P01B`, `P03B` y subprocesos `SP-01`..`SP-05` |
| **Dead-End / Bucles Infinitos** | Timers SLA sin evento fin o solicitud documental sin timeout en `P03` | Cierre formal mediante `SP-05` y `P03B` con reporte automático de incumplimiento |
| **Fórmulas Hardcodeadas Erróneas** | 10 fórmulas invertidas o con error dimensional en el Anexo A del cliente | Motor de fórmulas `Strategy` en `P05` con validación dimensional y firma QHSE obligatoria antes de activar |
| **Acoplamiento a Proveedor No Confirmado** | Asumir Buk obligatorio en `P04` cuando no figura en documentos SGI | Abstracción `EmployeeDirectoryPort` en `P04` (soporta Buk, Odoo o nativo) |
| **Auto-Aprobación / Bypass** | Solicitante aprobando su propia OC o gasto | Regla obligatoria de bloqueo de auto-aprobación en `SP-01` |
