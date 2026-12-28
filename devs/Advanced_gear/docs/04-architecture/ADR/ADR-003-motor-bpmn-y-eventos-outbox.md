# ADR-003: Orquestación de 17 Modelos BPMN 2.0 y Subproceso SP-04 (Outbox + RabbitMQ + DLQ)

- **Fecha:** 2026-12-24
- **Estado:** Propuesto (Actualizado v2.0 post-auditoría BPMN)
- **Fase PDCO:** `PLAN → DEVELOPMENT`

## Contexto
La refactorización de `docs/03-processes/` consolidó **12 procesos de negocio** (10 Core Fase 1 + 2 Fase 2) y **5 subprocesos transversales** (`SP-01` a `SP-05`) que se comunican mediante `callActivity`, `intermediateCatchEvent` (ej. `P01` esperando cierre de `P02` antes de facturar en `P07`) y `messageFlow` hacia Pools externos (`Cliente`, `Contactos`, `Proveedor`, `Destinatario`). Además, las integraciones con Odoo, Microsoft 365 y WhatsApp pueden presentar indisponibilidades temporales.

## Decisión
1. Adoptar un **motor BPMN 2.0 estándar** (evaluando **Camunda 8** vs. **Flowable** en Sprint 0) capaz de ejecutar `callActivity`, timers límite no interruptivos, mensajes correlacionados y tablas de decisión/reglas.
2. Implementar **`SP-04` (Transactional Outbox + RabbitMQ + Backoff Exponencial + DLQ)** como único mecanismo estándar para integraciones asíncronas, garantizando idempotencia por `idempotencyKey` y trazabilidad por `correlationId`.
3. Implementar **`SP-02` (Notificaciones Multicanal)** usando WebSocket/SSE para tiempo real y fallback hacia Outlook/Teams/WhatsApp.

## Consecuencias
- **Positivas:** Cero pérdida de eventos hacia Odoo/M365/WhatsApp, eliminación de dead-ends mediante `SP-05`, reutilización estricta de reglas de aprobación (`SP-01`) y validación documental (`SP-03`).
- **Trade-offs:** Requiere pruebas automatizadas de correlación entre procesos (`P01↔P02↔P07`, `P03↔P03B`, `P05/P08→P06`) y monitoreo continuo de la cola DLQ.
