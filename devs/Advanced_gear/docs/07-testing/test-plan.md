# Plan de Pruebas y Aseguramiento de Calidad (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Cobertura de 17 modelos BPMN, conectores del cliente y calidad de KPIs) |
| **Fecha** | 2026-12-24 |
| **Fase PDCO** | `CONTROL` (Calidad continua desde Sprint 1) |
| **Estándares** | ISO/IEC 25010 · ISO/IEC/IEEE 29148 · BPMN 2.0 · OWASP ASVS / Top 10 · DAMA-DMBOK |

---

## 1. Pirámide y Estrategia de Pruebas

| Nivel | Alcance Específico v2.0 | Herramientas |
|---|---|---|
| **Unitarias** | Reglas de dominio, máquinas de estado, **validación dimensional de las 10 fórmulas KPI corregidas (`P05`)**, bloqueo de auto-aprobación (`SP-01`) y filtro `CP-PO-01` (`P01B`) | JUnit 5, Mockito, ArchUnit |
| **Integración** | PostgreSQL + `pgvector`, Flyway, `SP-04` (Outbox → RabbitMQ → backoff → DLQ) y adaptadores | Testcontainers |
| **Contratos API** | Conectores reales/sandbox: **Odoo** (`OP-F-15/16`, OC, `ADM-F-32`), **Microsoft Graph** (Outlook/Teams/SharePoint), **WhatsApp Business**, **RRSS** y **ERP/RRHH** | OpenAPI / Contract Tests / Postman-Newman |
| **Procesos BPMN (17 modelos)** | Caminos felices, rechazos, timeouts SLA (`SP-05`), correlación `P01↔P02↔P07` (`intermediateCatchEvent`), `P03↔P03B`, `P05/P08→P06`, bifurcación `P08` encuestas vs. PQR | Suite de pruebas del motor BPM (Camunda/Flowable) |
| **E2E (Navegador)** | Flujos críticos punta a punta: Lead RRSS/Chatbot → Propuesta → Orden `P02` → Factura Odoo `P07`; Auditoría `P03B` → Bloqueo proveedor; Campaña `P01B` → Opt-out | Playwright |
| **Rendimiento** | Concurrencia de bandejas `SP-01`, envíos `P01B`, notificaciones WebSocket `SP-02`, colas `SP-04` y dashboards `P05` | k6 |
| **Seguridad y Privacidad** | SAST, secret scan, DAST, RBAC/ABAC (`ADM-PO-03`), pruebas de opt-out Ley 1581 / `CP-PO-01` | OWASP tooling / Pentest |
| **Evaluación IA** | Aislamiento chatbot público `P01`, pre-filtro ACL en `pgvector` (`QHSE-F-00`), prompt injection, confirmación en escrituras | Dataset adversarial propio |
| **UAT y DR** | Aceptación firmada por dueño de cada proceso (`P01`–`P10`) + ensayo real de backup y restauración | Actas UAT + Runbook DR |

---

## 2. Casos de Prueba Críticos Derivados de la Auditoría BPMN

1. **Bloqueo de facturación prematura (`P01`↔`P02`↔`P07`):** Verificar que `P01` **no** dispare facturación (`ADM-F-32`) hasta recibir el evento de cierre `P02` con `OP-F-05` + `COM-F-01` firmado y conciliación `OP-F-15/16`.
2. **Filtro estricto de campañas (`P01B`):** Intentar enviar campaña a 100 contactos de `COM-F-02` donde 20 tienen `optOut = true` o sin autorización `CP-PO-01`; confirmar que solo 80 reciben mensaje y los 20 quedan en bitácora de exclusiones.
3. **Bifurcación de encuestas (`P08`):** Confirmar que una encuesta satisfactoria (`COM-F-07/08`) registra dato en BI y cierra sin abrir investigación PQR, mientras una insatisfactoria abre ticket `COM-F-03/04` y deriva `COM-F-10` a `P06` si aplica.
4. **Reporte de incumplimiento de proveedores (`P03B`):** Simular vencimiento de plazo de entrega documental; verificar generación automática de reporte, bloqueo de proveedor en `P03` y notificación vía `SP-02`/`SP-05`.
5. **Bloqueo de auto-aprobación (`SP-01`):** Simular que el mismo usuario solicita y trata de aprobar una OC o gasto; confirmar rechazo automático y evento `SelfApprovalBlocked` en auditoría.
6. **Idempotencia y DLQ (`SP-04`):** Reenviar el mismo evento de factura `ADM-F-32` hacia Odoo dos veces (solo se crea una factura); simular caída de Odoo hasta agotar reintentos y verificar envío a DLQ + alerta `SP-02` a Soporte.
7. **Exactitud de fórmulas KPI (`P05`):** Verificar con datasets de prueba que ninguna de las 10 fórmulas corregidas del Anexo A (ej. Capacitaciones, Mantenimiento, Acciones Correctivas, Tiempo Logístico) esté invertida o multiplicada erróneamente.

---

## 3. Puertas de Calidad (Quality Gates)
- Cobertura unitaria **≥ 80%** en líneas y **≥ 75%** en ramas en lógica crítica.
- **0** defectos críticos abiertos, **0** dead-ends en los 17 BPMN, **0** secretos en repositorio y **0** fugas ACL en IA.
- **100%** de endpoints OpenAPI documentados y **100%** de conectores críticos monitoreados en Grafana.
