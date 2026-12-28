# Observabilidad, Monitoreo y Alertas Operativas (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Stack de Observabilidad** | OpenTelemetry (logs JSON, métricas, trazas) + Grafana + Alertmanager |
| **Versión** | 2.0 (Instrumentación por proceso BPMN `P01`..`P10`, `SP-01`..`SP-05` y conector externo) |
| **Fecha** | 2026-12-24 |

---

## 1. Paneles Técnicos y de Negocio Obligatorios

| Panel / Dominio | Métricas Monitoreadas | Umbral de Alerta Crítica |
|---|---|---|
| **Salud API y Tiempo Real (`SP-02`)** | Disponibilidad (99,5%), tasa 5xx, latencia P95/P99, conexiones WebSocket/SSE, tasa fallback Outlook/WA | 5xx > 1% por 5 min o caída de WebSocket |
| **Outbox y Colas (`SP-04`)** | Mensajes pendientes en `outbox_events`, retraso de publicación, reintentos backoff y **mensajes en DLQ** | Retraso Outbox > 60 s o **DLQ > 0** (dispara `SP-02` a Soporte) |
| **Conectores del Cliente** | Éxito/latencia/cuotas de **Odoo**, **Microsoft Graph** (Outlook/Teams/SharePoint), **WhatsApp Business**, **RRSS** y **ERP/RRHH** | 3 fallos consecutivos, HTTP 429 sostenido o token OAuth por expirar |
| **Motor BPMN (17 Modelos)** | Instancias activas, tiempo de ciclo por proceso, bloqueos en `intermediateCatchEvent` (`P01↔P02`), escalamientos `SP-05`, intentos bloqueados en `SP-01` | Incidentes BPM abiertos o pico anómalo de `SP-05` / `SelfApprovalBlocked` |
| **Cumplimiento `P01B` y `P03B`** | Envíos masivos vs. excluidos Ley 1581 / `CP-PO-01`, tasa opt-out, proveedores bloqueados por `CP-F-08` | Error en filtro Ley 1581 o fallo en webhook opt-out (P1 inmediato) |
| **Inteligencia Artificial (`T02`)** | Latencia LLM, consumo de tokens/costo diario, tasa de handoff en `P01`, errores de tools y estado de reindexación RAG (`QHSE-F-00`) | Consumo ≥ 80% de cuota mensual o fallo de AI Gateway |

---

## 2. Correlación de Punta a Punta
Cada petición REST, instancia BPMN, evento `SP-04` en RabbitMQ, notificación `SP-02` y llamada a Odoo/M365/WhatsApp/LLM propaga un `correlationId` único en logs estructurados (sin PII ni secretos), permitiendo rastrear cualquier transacción entre los 17 procesos en segundos.
