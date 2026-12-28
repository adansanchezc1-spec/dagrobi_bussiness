# Plan Maestro de IHC, UX y Arquitectura Frontend — Advanced Gear OFS

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 (Línea base IHC / UX / Frontend previa a prototipado) |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN → DEVELOPMENT` |
| **Skills Activas** | `UX Lead (IHC / DCU / Frontend)` · `01-requirements` · `02-architecture` |
| **Estándares** | ISO 9241-210 (DCU) · WCAG 2.2 AA · Apple HIG · Material 3 · GOV.UK · Ley 1581 de 2012 · SWEBOK |

---

## 1. Recomendación Ejecutiva

Advanced Gear **no debe prototipar ni programar pantallas aisladas** copiando la estructura actual de sus formularios en Excel o replicando un menú plano de 13 módulos. El enfoque ganador es construir un **Sistema Operativo de Trabajo Unificado** basado en **3 superficies segregadas** (Portal Interno Corporativo, Portal/Chatbot Público y Portal Externo de Proveedores), con una **navegación adaptativa por rol de máximo 6 destinos primarios**, una **evolución accesible de su identidad rojo/negro/blanco** y un **protocolo estricto de prototipado en 3 niveles (Baja → Media → Alta)** acoplado a los 3 Releases del roadmap Scrum.

---

## 2. Brief del Producto (Base Única para los 3 Niveles de Prototipado)

| Dimensión | Definición |
|---|---|
| **Usuario principal** | Colaboradores internos de Advanced Gear en 4 perfiles operativos clave: (1) **Campo/Operaciones** (móvil/tableta en pozo, conectividad intermitente), (2) **Gestión/Oficina** (Comercial, Compras, QHSE, TH, Finanzas, Documental), (3) **Gerencia/Aprobadores** (decisiones y KPIs en vivo), más (4) **Actores externos** (Clientes/Prospectos y Proveedores). |
| **Tarea principal (Core JTBD)** | Ejecutar, aprobar y auditar el ciclo completo de un servicio petrolero (*Lead → Propuesta → Orden de Servicio → Pre-Job/Ejecución → Compras/QHSE → Cierre Post-Job → Facturación/BI*) desde una única fuente de verdad, eliminando la fragmentación entre Odoo, M365, Buk, WhatsApp y Excel. |
| **Contexto de uso** | Mixto: oficinas en Bogotá (escritorio 1280–1440 px) y locaciones de campo/pozos en Colombia y Latinoamérica (móviles Android gama media 360–412 px, luz solar directa, red 3G/4G inestable, uso con una mano o guantes). |
| **Objetivo de negocio** | Reducir tiempos de ciclo comercial y operativo, eliminar duplicidad de datos (`OBJ-01`), garantizar cumplimiento SGI/ISO 9001-14001-45001/NORSOK (`OBJ-02`, `OBJ-04`), automatizar indicadores `QHSE-F-21/F-71` (`OBJ-05`) e incorporar IA segura con `0` fugas ACL (`OBJ-07`). |
| **Restricciones técnicas y legales** | Backend Java 21 + Spring Boot (API REST `/api/v1/*`, WebSocket/SSE, PostgreSQL, Camunda/Flowable); el frontend **nunca** escribe directo a BD ni toma decisiones de permisos definitivas; cumplimiento estricto de **Ley 1581 de 2012** y política `ADM-PO-03`; exclusión total de datos médicos/nómina del asistente IA. |

### Supuestos Críticos a Validar (`[SUPUESTO]`)

| ID | Supuesto | Riesgo si es Falso | Cómo Validarlo (Sprint 0) |
|---|---|---|---|
| **SUP-UX-01** | `[SUPUESTO]` El personal de campo usa mayoritariamente teléfonos Android de gama media (360×800 px) con red móvil intermitente en pozo. | Formularios pesados o sin modo borrador local fallarían en campo. | Encuesta rápida de dispositivos + observación contextual en 1 jornada operativa. |
| **SUP-UX-02** | `[SUPUESTO]` El 80% de las tareas diarias de Gerencia y Directores se concentran en: aprobar solicitudes (`UC-026`), revisar alertas críticas y consultar KPIs. | Dashboard gerencial saturado de tablas operativas que no usan. | Entrevistas de 30 min con Gerencia y 3 directores de proceso + card sorting. |
| **SUP-UX-03** | `[SUPUESTO]` Los usuarios internos están familiarizados con la terminología técnica en inglés del sector (*Well Testing*, *Pre-Job*, *Post-Job*, *Workover*, *Memory Gauge*) mezclada con español de Colombia. | Etiquetas traducidas literalmente perderían naturalidad y confianza. | Tree testing de etiquetas de menú y glosario con 5 colaboradores de distintas áreas. |
| **SUP-UX-04** | `[SUPUESTO]` La paleta corporativa oficial admite un rojo accesible (`#CC0000` / `#D40000`) para texto y botones interactivos, reservando el `#FF0000` puro para el isotipo y acentos gráficos. | Incumplimiento WCAG 2.2 AA (`#FF0000` sobre blanco = 3.99:1) o rechazo de marca. | Presentación comparativa A/B de contraste con Dirección y responsable de marca. |
| **SUP-UX-05** | `[SUPUESTO]` Los proveedores externos cargan documentos principalmente desde escritorio/portátil, pero reciben notificaciones por correo o WhatsApp en el celular. | Flujo de carga documental inutilizable en móvil. | Prueba de usabilidad con 3 proveedores reales en móvil y escritorio. |

---

## 3. Ciclo Documental Completo de IHC, UX y Frontend

Toda la documentación de diseño e ingeniería de interfaz vive bajo `docs/09-ux-ihc-frontend/` con trazabilidad directa hacia `docs/01-requirements/` y `docs/04-architecture/`:

```text
docs/09-ux-ihc-frontend/
├── 00-plan-maestro-ihc-frontend.md          ← Este documento (Brief, estrategia, roadmap UX y plan de validación)
├── 01-branding-direccion-visual.md          ← Assets reales de advancedgear.com.co, auditoría y Design Tokens
├── 02-ihc-modelo-mental-conceptual.md       ← Personas, JTBD, Modelo Mental vs. Conceptual, principios IHC
├── 03-arquitectura-informacion-pantallas.md ← IA, navegación por rol, mapa de 32 pantallas (SCR-001..032) y flujos
├── 04-arquitectura-frontend-design-system.md← Stack React/TS, arquitectura modular, componentes, a11y, QA y métricas
└── prototypes/                              ← Carpeta para la siguiente fase (Protocolo 3 Niveles)
    ├── 1-baja.html                          ← Nivel 1: Wireframes grises + alternativas A/B/C
    ├── 2-media.html                         ← Nivel 2: Prototipo interactivo realista es-CO
    └── 3-alta.html                          ← Nivel 3: Producto casi final claro/oscuro + spec dev
```

---

## 4. Plan de Ejecución por Fases (Alineado a PDCO + Scrum + Protocolo 3 Niveles)

```mermaid
flowchart LR
    F1["Fase 1: Descubrimiento IHC\n(Sprint 0 · Sem 1)\nBranding · Personas · Modelo Mental\nIA · Mapa de Pantallas"]
    F2["Fase 2: Nivel 1 Baja Fidelidad\n(Sprint 0 · Sem 2)\nWireframes grises + Alt A/B/C\nCriterio: flujo sin dudas"]
    F3["Fase 3: Nivel 2 Media Fidelidad\n(Sprint 1 · Sem 3-4)\nHTML interactivo es-CO\nCriterio: ≥ 4/5 éxito en prueba"]
    F4["Fase 4: Nivel 3 Alta Fidelidad\n(Sprint 2 · Sem 5-6)\nTokens claro/oscuro + a11y\nSpec para desarrollo"]
    F5["Fase 5: Construcción Incremental\n(Sprints 2–12)\nDesign System React + TS\nReleases 1, 2 y 3"]

    F1 --> F2 --> F3 --> F4 --> F5
```

### Matriz de Priorización de Pantallas por Impacto / Esfuerzo (Releases)

| Prioridad | Oleada / Release | Pantallas y Flujos Clave | Impacto Negocio | Esfuerzo UI |
|---|---|---|---|---|
| **P0 — Oleada 1** | Fundación + **MVP (Release 1)** (Sprints 2–4) | Login OIDC/MFA (`SCR-001`), Shell + Navegación (`SCR-002`), Mi Bandeja BPMN (`SCR-003`), Dashboard Inicio (`SCR-004`), Pipeline Comercial (`SCR-006`–`SCR-009`), Chatbot Público y Formulario Web Ley 1581 (`SCR-029`–`SCR-030`). | **Muy Alto** | Medio |
| **P1 — Oleada 2** | **Release 2** (Sprints 5–8) | Operaciones: Órdenes, Recursos, Pre-Job/Campo móvil y Cierre Post-Job (`SCR-010`–`SCR-013`), Compras + Portal Proveedores (`SCR-014`–`SCR-016`, `SCR-031`), Talento Humano (`SCR-017`), QHSE Hallazgos/Acciones (`SCR-018`–`SCR-019`), Finanzas (`SCR-020`), Documental (`SCR-021`). | **Muy Alto** | Alto |
| **P1 — Oleada 3** | **Release 3 / v1.0** (Sprints 9–12) | Indicadores BI `QHSE-F-21/F-71` (`SCR-022`–`SCR-023`), PQR y Encuestas (`SCR-024`, `SCR-032`), Cuadro de Mando Gerencial (`SCR-025`), Asistente IA Interno con RAG + Confirmación Humana (`SCR-026`), Administración IAM/Auditoría/Integraciones (`SCR-027`–`SCR-028`). | **Alto** | Medio-Alto |

---

## 5. Plan de Validación y Métricas UX (Criterios de Salida)

No se avanza de nivel de prototipado ni se libera un Release sin evidencia medida con usuarios reales (**5 participantes por ronda** según Nielsen/Norman, cubriendo al menos 1 perfil de Operaciones/Campo, 1 Comercial, 1 Compras/QHSE, 1 Gerencia/Aprobador y 1 externo cuando aplique):

| Nivel / Etapa | Qué se Valida | Métrica Objetivo | Criterio de Avance (Gate) |
|---|---|---|---|
| **Nivel 1 (Baja)** | Estructura, orden de información, navegación y alternativas de layout (A/B/C). | Comprensión del primer paso y completitud conceptual del flujo. | 1 alternativa ganadora seleccionada; 0 dudas bloqueantes sobre "qué hacer primero". |
| **Nivel 2 (Media)** | Usabilidad real, microcopy en `es-CO`, validación de formularios y estados (vacío/error/carga). | **Tasa de éxito ≥ 80%** (≥ 4/5 usuarios), tiempo en tarea, tasa de errores críticos = 0, SEQ ≥ 5.5/7. | ≥ 4 de 5 personas completan las tareas críticas sin ayuda del moderador. |
| **Nivel 3 (Alta)** | Confianza de marca, contraste WCAG 2.2 AA, teclado, lector de pantalla, móvil 320 px y modo claro/oscuro. | **SUS ≥ 75**, 0 violaciones críticas `axe-core`, `LCP ≤ 2.5 s`, `INP ≤ 200 ms`, `CLS ≤ 0.1`. | Aprobación visual de Gerencia + QA de accesibilidad y rendimiento en verde. |
| **Producción (UAT)** | Adopción real por proceso (`P01`–`P10`) y reducción de retrabajo en Excel/WhatsApp. | Tasa de finalización de flujos, reducción de tiempo de aprobación y CSAT interno ≥ 4.2/5. | Firma UAT de dueños de proceso + 0 defectos críticos abiertos. |

---

## 6. Siguiente Paso del Ciclo

1. Revisar los documentos `01` a `04` de esta carpeta para cerrar supuestos (`SUP-UX-01` a `SUP-UX-05`) con Advanced Gear.
2. Iniciar el **Protocolo de Prototipado en 3 Niveles** sobre el flujo estrella del MVP + Operaciones críticas (`Login → Bandeja BPMN/Dashboard → Comercial → Orden Operativa / Pre-Job → Asistente IA`), arrancando con **Nivel 1 · Baja Fidelidad (`1-baja.html`)**.
