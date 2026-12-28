# Plan Maestro de Ejecución Scrum + PDCO (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Alineada a 12 procesos + 5 subprocesos BPMN y priorización Fase 1 / Fase 2) |
| **Fecha** | 2026-12-24 |
| **Horizonte Estimado** | 24–28 semanas (Sprint 0 + 12 Sprints de 2 semanas) |

> [!IMPORTANT]
> **Alineación con la Auditoría BPMN (`docs/03-processes/bpmn-audit-report.md`):**
> - **Fase 1 (Core de Automatización — Sección 4.1 y 4.2):** `P01`, `P01B`, `P02`, `P03`, `P03B`, `P04`, `P05`, `P06`, `P07`, `P08` + los 5 subprocesos transversales `SP-01`..`SP-05`.
> - **Fase 2 (Habilitadores SGI y Gerencia):** `P09` (`QHSE-P-01` / `QHSE-F-00`) y `P10` (`GER-F-01/02/04/05`, `QHSE-F-03`).
> - **Bloqueante de Sprint 0 para `P05`:** Corregir y firmar con QHSE las **10 fórmulas invertidas o con error dimensional del Anexo A** antes de implementar el motor de cálculo `QHSE-F-71`.

---

## 1. Orden Real de Construcción (Prioridad Técnica)

1. **Crítica — Núcleo, Seguridad y Subprocesos `SP-01`..`SP-05`:** IAM (OIDC/MFA/RBAC), PostgreSQL, `SP-04` (Outbox/RabbitMQ/DLQ), `SP-02` (Notificaciones WS/SSE + Outlook/Teams/WhatsApp), `SP-01` (Matriz de Autoridad sin auto-aprobación), `SP-03` (Validación documental) y `SP-05` (Escalamiento SLA).
2. **Alta — Comercial, Chatbot y Campañas (`P01` + `P01B`):** Captura RRSS/Web (`COM-F-02`), Chatbot IA comercial, consentimiento `CP-PO-01`, propuestas y envíos masivos con opt-out.
3. **Alta — Operaciones y Taller (`P02`):** Órdenes de servicio, personal (`QHSE-F-70`), activos y conciliación `OP-F-15/16` en Odoo, Pre/Post-Job, mantenimiento (`OP-F-42`) y cierre hacia `P01`.
4. **Alta — Compras y Auditoría Proveedores (`P03` + `P03B`):** Requisición `CP-F-01`, selección `CP-F-07`, aprobación Director Ejecutivo (`SP-01`), bodega, auditoría automática `CP-F-08` y reporte de incumplimientos con bloqueo.
5. **Alta — RRHH y QHSE (`P04` + `P06`):** Auditoría automática `ADM-F-03`, vigilancia continua de vigencias, formación `ADM-F-01`; tarjetas `QHSE-F-84`, hallazgos `QHSE-F-11`, eficacia y lecciones `QHSE-F-15`.
6. **Alta — Finanzas, BI y PQR (`P07` + `P05` + `P08`):** Flujos separados `ADM-F-21/22/30/32` con Odoo, motor de fórmulas validadas `QHSE-F-71/21` y bifurcación encuestas `COM-F-07/08` vs. PQR `COM-F-03/04`.
7. **Fase 2 y Transversal — Documental, Gerencial e IA Interna (`P09` + `P10` + `T02`):** `QHSE-P-01` / `QHSE-F-00` en SharePoint, RAG `pgvector` con ACL, tools backend y revisión gerencial `P10`.

---

## 2. Roadmap de Sprints (Sprint 0 a Sprint 12)

| Sprint | Enfoque y Entregables Alineados a los 17 BPMN | Release |
|---|---|---|
| **Sprint 0** | **Descubrimiento y Desbloqueo:** Spikes API (**Odoo, Microsoft Graph, WhatsApp Business, RRSS, sistema RRHH `P-02`**), firma de matriz de autoridad (`P-08`), validación de los 17 BPMN, formatos vigentes (`P-10`) y **corrección formal de las 10 fórmulas KPI del Anexo A**. | Base aprobada |
| **Sprint 1** | **Fundación e Infraestructura:** Repositorios, CI/CD, Docker, Dev/Staging, IAM (OIDC/MFA/RBAC `ADM-PO-03`), auditoría append-only, PostgreSQL + Flyway y estructura hexagonal. | Fundación |
| **Sprint 2** | **Subprocesos Transversales Core (`SP-01`, `SP-02`, `SP-04`, `SP-05`):** Motor BPMN 2.0, bandeja de aprobaciones con bloqueo de auto-aprobación (`SP-01`), notificaciones WS/SSE + Outlook (`SP-02`), Transactional Outbox + RabbitMQ + DLQ (`SP-04`) y escalamiento SLA (`SP-05`). | Fundación |
| **Sprint 3** | **Datos Maestros, `SP-03` y Conectores Base:** Modelo canónico (`COM-F-02`, `CP-F-03`), `SP-03` (Validación documental y vigencias), conector Odoo en lectura idempotente e importación controlada con staging. | Fundación |
| **Sprint 4** | **Comercial, Chatbot IA y Campañas (`P01` + `P01B`):** Captura RRSS/Web con `CP-PO-01`, Chatbot público precalificador, pipeline y propuestas (`COM-F-06/11/12`), y motor `P01B` de envíos masivos Correo/WhatsApp con filtro Ley 1581 y opt-out. | **MVP (Release 1)** |
| **Sprint 5** | **Gestión Operativa y Taller (`P02`):** Órdenes de servicio desde `P01`, validación personal (`QHSE-F-70`) y activos en Odoo, salida/entrada `OP-F-16/15` conciliadas, Pre/Post-Job, mantenimiento taller (`OP-F-42`) y cierre con `OP-F-05 + COM-F-01` hacia `P01`. | Release 2 |
| **Sprint 6** | **Compras y Auditoría Proveedores (`P03` + `P03B`):** Requisición `CP-F-01`, cotizaciones, `CP-F-07`, aprobación Director Ejecutivo (`SP-01`), registro OC en Odoo, bodega y portal externo `P03B` con auditoría automática `CP-F-08`, reporte de incumplimientos y bloqueo de proveedor. | Release 2 |
| **Sprint 7** | **Talento Humano y QHSE (`P04` + `P06`):** Auditoría documental automática `ADM-F-03`, vigilancia continua de vigencias, formación `ADM-F-01` (conector RRHH `EmployeeDirectoryPort`); tarjetas `QHSE-F-84`, hallazgos `QHSE-F-11`, eficacia y lecciones `QHSE-F-15`. | Release 2 |
| **Sprint 8** | **Administrativo-Financiero y PQR (`P07` + `P08`):** Flujos separados `ADM-F-21` (gastos), `ADM-F-22` (CxP desde `P03`), `ADM-F-30` (campo desde `P02`), `ADM-F-32` (facturación en Odoo desde `P01`); bifurcación `P08` encuestas `COM-F-07/08` vs. PQR `COM-F-03/04` + `COM-F-10` → `P06`. | Release 2 |
| **Sprint 9** | **Indicadores SGI (`P05`) + Fase 2 (`P09`, `P10`):** Motor BI con fórmulas validadas `QHSE-F-71` y metas `QHSE-F-21` (`callActivity` a `P06`); gestión documental `P09` (`QHSE-P-01` / `QHSE-F-00` en SharePoint); revisión gerencial `P10` (`GER-F-01/02/04/05`, `QHSE-F-03`). | Release 3 |
| **Sprint 10** | **Asistente IA Interno y RAG (`T02`):** Indexación `pgvector` sincronizada con `P09` (`QHSE-F-00`) y pre-filtro ACL, citas obligatorias y tools de consulta transaccional en vivo en Portal y Teams. | Release 3 |
| **Sprint 11** | **Tools Controladas, Integraciones Ampliadas y Hardening:** Borradores asistidos por IA con confirmación, suite adversarial IA, pruebas de carga k6, seguridad OWASP y correlación completa de los 17 BPMN. | Release 3 |
| **Sprint 12** | **Go-Live y Estabilización:** Migración aprobada, ensayo DR de backups, capacitación por área, manuales, observabilidad Grafana y soporte inicial en producción. | **Producción v1.0** |

---

## 3. Herramientas del Equipo de Ingeniería
- **Gestión y Diseño:** Jira / Linear · Notion / Confluence · Figma (UI/UX identidad Advanced Gear).
- **Modelado:** Camunda Modeler (17 archivos BPMN 2.0) · Mermaid / PlantUML (UML).
- **Código y Datos:** IntelliJ IDEA (Java 21 / Spring Boot) · VS Code (React / TypeScript) · GitHub · PostgreSQL · DBeaver · Flyway.
- **Calidad y Operación:** JUnit 5 / Mockito · ArchUnit · Testcontainers · Playwright · Postman/Newman · k6 · Docker · GitHub Actions · OpenTelemetry / Grafana.
