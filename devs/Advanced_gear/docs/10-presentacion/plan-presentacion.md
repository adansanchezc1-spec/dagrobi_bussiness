# Plan Maestro y Guión Ejecutivo de la Presentación — Advanced Gear OFS S.A.S.

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada, Centralización de Datos, Automatización BPMN e IA |
| **Empresa** | Advanced Gear Oilfield Services S.A.S. |
| **Versión** | 2.0 (Alineada a 17 modelos BPMN 2.0 y Plan Maestro v2.0) |
| **Fecha** | 2026-12-24 |
| **Fase PDCO** | `PLAN → DEVELOPMENT` |
| **Skill Activa** | `02-architecture` + `01-requirements` (Síntesis Ejecutiva y Técnica) |
| **Formatos Entregados** | 1) Presentación Interactiva Web 16:9 (`presentacion-propuesta-advanced-gear.html`, exportable a PDF) · 2) Presentación Editable PowerPoint (`Propuesta_Plataforma_Advanced_Gear_v2.0.pptx`) |

---

## 1. Estrategia Narrativa y Audiencia

La presentación está diseñada para responder simultáneamente a **Gerencia / Dirección Ejecutiva** (valor de negocio, control, cumplimiento SGI/Ley 1581, despliegue sin frenar la operación) y a **Dueños de Proceso / TI** (17 modelos BPMN 2.0, arquitectura hexagonal, stack tecnológico, seguridad, IA segura y roadmap Scrum).

### Dirección Visual Aplicada (Branding Advanced Gear)
- **Identidad:** Industrial-precisa, inspirada en el ADN real de `advancedgear.com.co` y `docs/09-ux-ihc-frontend/01-branding-direccion-visual.md`.
- **Elemento distintivo:** *Precision Bracket* rojo (`┌` en `#FF0000`), acentos accesibles WCAG 2.2 AA (`#CC0000` / `#E52424`), ancla oscura `#101114`, superficies limpias `#FFFFFF` / `#F4F5F7`.
- **Tipografía:** `Plus Jakarta Sans` (títulos), `Inter` (cuerpo y tablas), `JetBrains Mono` (códigos BPMN, formatos SGI, KPIs).

---

## 2. Estructura de las 14 Diapositivas

| # | Diapositiva | Objetivo Comunicacional | Contenido Clave |
|---|---|---|---|
| **01** | **Portada Ejecutiva** | Posicionamiento inmediato y autoridad técnica | Plataforma Empresarial Integrada · 17 BPMN · 4 Pilares · 3 Releases (24–28 sem) · ISO 9001/14001/45001 · NORSOK |
| **02** | **Diagnóstico: Antes vs. Después y 4 Pilares** | Alinear el dolor actual con la visión unificada | Comparativa fragmentación actual vs. capa central inteligente + 4 Pilares (Datos, BPMN, BI, IA) |
| **03** | **Ecosistema Conectado y Gobierno de Datos** | Demostrar integración sin reemplazo disruptivo | Odoo, M365 (Outlook/Teams/SharePoint), WhatsApp, Web/RRSS, RRHH (`EmployeeDirectoryPort`) + System of Record + `SP-04` |
| **04** | **Procesos a Solucionar (1/2): Core Comercial y Operativo** | Mostrar alcance exacto de Fase 1 (parte A) | `P01`, `P01B`, `P02`, `P03`, `P03B`, `P04` con formatos reales (`COM-F`, `OP-F`, `CP-F`, `ADM-F`) |
| **05** | **Procesos a Solucionar (2/2): SGI, Finanzas, Fase 2 y Subprocesos** | Completar el catálogo de los 17 modelos BPMN 2.0 | `P05`, `P06`, `P07`, `P08` + Fase 2 (`P09`, `P10`) + 5 Subprocesos transversales (`SP-01`..`SP-05`) |
| **06** | **Recorrido Punta a Punta (End-to-End)** | Hacer tangible la operación diaria integrada | Viaje de un servicio real: Lead Web/WhatsApp → Propuesta → Orden → Campo/Pre-Post-Job → Compras/QHSE → Odoo → BI/Gerencia |
| **07** | **Arquitectura de Software (Monolito Modular Hexagonal)** | Sustentar escalabilidad, mantenibilidad y rigor técnico | Diagrama de capas, 12 bounded contexts, Outbox + RabbitMQ + WS/SSE, 4 ADRs y principios SOLID/GoF/GRASP |
| **08** | **Stack Tecnológico Completo** | Transparencia total de tecnologías y herramientas | Frontend (React 19/TS), Backend (Java 21/Spring Boot), BPMN (Camunda 8/Flowable), Datos (PostgreSQL 16+/`pgvector`/Redis), DevOps |
| **09** | **Inteligencia Artificial Segura (Chatbot + Asistente Interno)** | Diferenciar IA externa vs. interna con gobierno estricto | Chatbot Comercial (`P01`) vs. Asistente Interno RAG `pgvector` + Tools tipadas + ACL `QHSE-F-00` + Confirmación humana |
| **10** | **UX/UI, IHC y Sistema de Diseño** | Garantizar adopción real en oficina y campo (pozo) | 6 hubs adaptativos, 3 superficies, 32 pantallas (`SCR-001..032`), WCAG 2.2 AA, Modo Claro/Oscuro y Offline PWA |
| **11** | **Seguridad, Cumplimiento y Calidad (PDCO Control)** | Eliminar riesgos legales, cibernéticos y de calidad | OIDC/MFA, RBAC/ABAC `ADM-PO-03`, bloqueo auto-aprobación `SP-01`, Ley 1581/`CP-PO-01`, pirámide QA (≥80%, 0 fugas ACL) |
| **12** | **Roadmap Scrum + PDCO (Sprint 0 a Sprint 12)** | Mostrar entregas incrementales y valor temprano | 24–28 semanas en 3 Releases: MVP Comercial/IA (S0–S4), Core Operativo/SGI (S5–S8), BI/Doc/IA Interna/Prod (S9–S12) |
| **13** | **Operación, Continuidad y 18 Entregables** | Dar certeza de sostenibilidad post Go-Live | Dev/Staging/Prod, OpenTelemetry/Grafana, RPO/RTO con ensayo DR y matriz resumida de los 18 entregables |
| **14** | **Plan de Arranque Inmediato (Sprint 0)** | Cerrar con decisiones concretas para iniciar hoy | 5 acciones clave de desbloqueo (Spikes API `P-01..04`, Matriz `P-08`, 10 fórmulas KPI Anexo A, validación 17 BPMN, Kickoff) |
