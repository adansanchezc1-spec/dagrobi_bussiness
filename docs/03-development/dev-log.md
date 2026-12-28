# Registro de Desarrollo (Dev Log) — Hub Corporativo Unificado v3.1 & Suite Contable Dual
**Fase PDCO**: `DEVELOPMENT` | **Skill Activa**: `03-development` | **Fecha**: `2026-12-25`

---

## Bloque 1 — Suite Contable Independiente y Embebida (`HR_FIN/accounting-suite/`) — COMPLETADO

### Cambios implementados (Clean Code / SOLID)
1. **Assets autónomos** (`HR_FIN/accounting-suite/public/assets/`):
   - Copiados `dagrobi-logo-official.png` y `wompi-qr-pago.png` para garantizar operación 100% independiente (GitHub Pages) y embebida (`/accounting/`).
2. **Capa de Dominio (`public/js/domain/`)**:
   - `serviceCatalog.js`: periodicidad explícita `billingType: "ONE_TIME"` (`S1–S6` desarrollo/consultoría) vs. `"MONTHLY"` (`SAAS` / `AI`) + constantes `WOMPI_PAYMENT_INFO` (`https://checkout.wompi.co/l/VPOS_RzGW6s`).
   - `maintenanceCostEngine.js` *(nuevo)*: cálculo puro en centavos enteros de costos mensuales editables por app desplegada (Cloud, Dominio/DNS/SSL, APIs/LLM, Soporte/Horas, Licencias, Otros) y margen neto vs. tarifa cliente.
   - `invoiceLifecycle.js` *(nuevo — State Pattern)*: generación de código contable `CONT-YYYY-XXXX`, control de abonos parciales y compuerta estricta `assertCanEmitOfficialInvoice()` que bloquea la emisión oficial mientras `saldo_pendiente > 0`.
3. **Persistencia y Fachada (`sqliteStore.js`, `accountingFacade.js`)**:
   - Nueva tabla SQLite `app_maintenance_costs` y migración retrocompatible `_ensureV3Columns()` (`accounting_code`, `official_emitted`, `official_emitted_at`).
   - Métodos `emitOfficialInvoice()`, `getInvoiceGateStatus()`, `saveAppMaintenanceCost()`, `listAppMaintenanceCosts()`, `deleteAppMaintenanceCost()`.
4. **Presentación (`index.html`, `styles.css`, `presentation/app.js`)**:
   - Estética *glassmorphism* con transparencias, *hovers* suaves y animaciones (manteniendo `@media print` limpio).
   - **Botones rápidos de servicios ofrecidos** diferenciando `Pago Único` vs. `Mensual`.
   - Nueva pestaña **Costos Apps Desplegadas** con edición en vivo, tabla de rentabilidad y botón **Facturar →**.
   - Modal de **Abonos Parciales / Pago Total** (con Wompi como primer medio de pago), botón **✅ Emitir Oficial** desbloqueado únicamente al 100% pagado, y hoja de Pre-Factura / Factura Oficial con **Logo Oficial + QR y enlace Wompi**.
5. **Pruebas Unitarias (`tests/domain.test.mjs`)**:
   - Agregadas pruebas para `billingType`, `WOMPI_PAYMENT_INFO`, `MaintenanceCostEngine` e `InvoiceLifecycle` (pre-factura bloqueada, abono parcial bloqueado, pago 100% desbloqueado y prevención de re-emisión).

---

## Próximos Bloques
- **Bloque 2**: Backend BFF Hexagonal (`portal/bff/`) — RBAC 8 roles BPMN (`DIR` admin), aislamiento CRM (`crm:*`) vs Jira `DAG`, Linear CRUD, Correo `EmailProviderPort`, Pancha AI (DeepSeek/Qwen + HITL) y Monitor Proactivo de alertas Jira/GitHub.
- **Bloque 3**: Frontend Hub Corporativo (`portal/`) + Documentación Legal y Matriz 7 Normas ISO.


---

## Bloque 2 — Backend BFF Hexagonal (`portal/bff/`) — COMPLETADO

### Cambios implementados (PEP 8 / SOLID / Hexagonal)
- `portal/bff/auth.py`: matriz RBAC para los **8 roles BPMN oficiales** (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`) + área/equipo + `allowed_modules` + `bpmn_processes`, migración automática de tablas SQLite legacy y compatibilidad total con `ADMIN` y roles anteriores.
- `portal/bff/adapters/github_crm_adapter.py`: filtro estricto `crm_only=True` (solo etiquetas `crm:*`) + `list_dev_pull_requests()` para auditoría de PRs sin mezclar con CRM.
- `portal/bff/adapters/jira_cloud_adapter.py`: soporte multi-proyecto (`DAG` para ingeniería/IHC vs `CRM` solo comercial/soporte), listado de proyectos y campos extendidos (`assignee`, `priority`, `issuetype`).
- `portal/bff/adapters/linear_adapter.py` *(nuevo)*: CRUD completo contra Linear GraphQL API.
- `portal/bff/adapters/email_adapter.py` *(nuevo)*: `EmailProviderPort` con SMTP real y borradores locales mientras se configuran credenciales.
- `portal/bff/adapters/pancha_ai_adapter.py` *(nuevo)*: `DeepSeekLlmAdapter` (DeepSeek V3 / Qwen) + `PanchaOrchestrator` con aprobación obligatoria *Human-in-the-Loop* y log auditable ISO/IEC 42001.
- `portal/bff/adapters/compliance_monitor.py` *(nuevo)*: detección proactiva de tareas Jira vencidas/sin asignar y PRs GitHub sin revisor/estancados.
- `portal/bff/main.py`: nuevos endpoints `/admin-api/dashboard/deliverables`, `/admin-api/jira/projects`, `/admin-api/linear/*`, `/admin-api/mail/*`, `/admin-api/alerts/compliance`, `/admin-api/pancha/*`.


---

## Bloque 3 — Frontend Hub Corporativo v3.1 (`portal/`) & Documentación Legal/ISO — COMPLETADO

- `portal/index.html`, `portal/styles.css`, `portal/portal.js`:
  - Estética *glassmorphism* con transparencias, *hovers* fluidos y micro-animaciones.
  - **Dashboard de Entregables** como vista inicial tras autenticación.
  - **Jira Multi-Proyecto** (`DAG` ingeniería/IHC vs. `CRM` exclusivo comercial) y **Menú Linear CRUD**.
  - **Visor Interactivo de los 10 Procesos BPMN Separados** (`P-EST-01..02`, `P-MIS-01..04`, `P-APO-01..04`) con controles de zoom + **Organigrama Empresarial Interactivo**.
  - **Correos Corporativos & Advertencias Proactivas IA** (Jira/GitHub).
  - **Pancha AI Business** con el video oficial `/Base/social_networks/brand_assets/pancha-ai-avatar.mp4` y flujo interactivo **Aprobar/Rechazar (*Human-in-the-Loop*)**.
  - **Footer permanente** con Nombre de Usuario, Rol y Área + **RBAC estricto por BPMN** (`DIR` / `ADMIN` ve todo).
- `Base/docs/10-legal/`: completados `politica-privacidad-ley-1581.md`, `contrato-marco-b2b-y-sla-mantenimiento.md`, `terminos-condiciones-y-politica-ia-iso-42001.md` e `INDEX.md`, más Matriz de las **7 Normas ISO** en el portal.
