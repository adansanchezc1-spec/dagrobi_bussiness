# Continuidad, Gestión de Riesgos y Mantenimiento (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Incorpora riesgos de auditoría BPMN, fórmulas KPI y conectores del cliente) |
| **Fecha** | 2026-12-24 |
| **Fase PDCO** | `OPERATIONS` |

---

## 1. Continuidad de Negocio y Recuperación ante Desastres (DR)
Antes del paso a producción (`P-13`) se formalizarán con Gerencia y TI:
- **RPO / RTO** diferenciados por criticidad (Núcleo + `P01`/`P02`/`P07` prioridad máxima).
- **Respaldos cifrados automáticos** de PostgreSQL (con PITR si aplica) y **ensayos periódicos documentados de restauración**.
- **Contingencia ante caída de herramientas del cliente:**
  - Si **Odoo** no responde: `SP-04` retiene eventos en Outbox/RabbitMQ y reprocesa automáticamente al restablecerse sin detener la captura operativa en la plataforma.
  - Si **WhatsApp o Outlook** falla: `SP-02` aplica canal alterno (fallback) y registra trazabilidad para reintento controlado.
  - Si el **proveedor LLM** falla: el portal y los 17 procesos BPMN continúan operando al 100%; el chatbot activa transferencia directa a asesor humano.

---

## 2. Matriz de Riesgos Actualizada y Mitigación

| Riesgo | Impacto | Mitigación Concreta |
|---|---|---|
| **10 fórmulas KPI erróneas del Anexo A en `P05`** | Alto | Bloqueante de Sprint 0: validar y firmar correcciones con QHSE (`QHSE-F-71`) antes de codificar el motor BI; pruebas unitarias dimensionales. |
| **Incertidumbre del sistema maestro de RRHH (`Buk` vs. `Odoo` en `P04`)** | Medio | Abstracción `EmployeeDirectoryPort` (patrón `Adapter`); no acoplar `P04` a Buk hasta confirmar `P-02`. |
| **APIs de Odoo / M365 / WhatsApp / RRSS limitadas o con permisos tardíos** | Alto | Spikes técnicos en Sprint 0; adaptadores desacoplados con mocks y reproceso idempotente vía `SP-04`. |
| **Incumplimiento Ley 1581 / `CP-PO-01` en envíos masivos (`P01B`)** | Crítico | Compuerta obligatoria de filtro previo en `P01B`, bitácora de consentimiento y actualización inmediata de opt-out en `COM-F-02`. |
| **Bloqueo de facturación (`P01`↔`P02`↔`P07`) por retraso de soportes** | Alto | Alertas preventivas y escalamientos `SP-05` sobre cierre Post-Job (`OP-F-05` + `COM-F-01`) y conciliación `OP-F-15/16`. |
| **Fuga de datos confidenciales/sensibles por IA o documentos obsoletos** | Crítico | Pre-filtro ACL en `pgvector`, sincronización directa con `P09` (`QHSE-F-00`), exclusión total de datos sensibles y pruebas adversariales en CI. |
| **Auto-aprobación o evasión de matriz de autoridad** | Crítico | Regla técnica de bloqueo de auto-aprobación y auditoría obligatoria en `SP-01`. |

---

## 3. Plan de Mantenimiento y Evolución
- **Correctivo:** Atención por severidad (P1–P4) con runbooks de reproceso DLQ (`SP-04`), renovación de tokens OAuth (M365/WhatsApp) y soporte on-call.
- **Preventivo:** Revisión trimestral de roles RBAC/ABAC, rotación de secretos, auditoría de vigencias `SP-03`, actualización de dependencias y ensayos DR.
- **Evolutivo:** Incorporación controlada de mejoras Fase 2 (`P09`/`P10`), integración futura con Canva (si habilita API) y capacidades analíticas avanzadas bajo ciclo Scrum + PDCO.
