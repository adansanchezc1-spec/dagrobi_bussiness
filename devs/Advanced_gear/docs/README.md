# Advanced Gear OFS S.A.S. — Documentación de Ingeniería y Plan Maestro v1.0

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada, Centralización de Datos, Automatización BPMN e IA |
| **Versión** | 1.0 (Línea base de ingeniería para validación) |
| **Fecha** | 2026-12-23 |
| **Marco Metodológico** | **PDCO** (`PLAN → DEVELOPMENT → CONTROL → OPERATIONS`) · **SDLC** · **Scrum** |
| **Estándares de Referencia** | ISO/IEC/IEEE 29148 · ISO/IEC 25010 · SWEBOK · DAMA-DMBOK · BPMN 2.0 · UML 2.x · OWASP ASVS · Ley 1581 de 2012 |

---

## Visión Ejecutiva de lo Propuesto

Advanced Gear **no necesita una aplicación más con formularios aislados**, sino una **plataforma empresarial integrada** que actúe como capa de centralización, orquestación, analítica e inteligencia artificial sobre sus sistemas actuales (**Odoo, Microsoft 365, Buk, WhatsApp y Web**), bajo cuatro pilares:

```mermaid
flowchart LR
    P1["1. Centralización de Datos\nPostgreSQL + Matriz de Autoridad\nRegistro único y sin duplicados"]
    P2["2. Automatización BPMN\n10 procesos + 5 subprocesos\nAprobaciones, SLA y alertas"]
    P3["3. Inteligencia de Negocio\nIndicadores QHSE-F-21 / F-71\nDashboards en tiempo real"]
    P4["4. Inteligencia Artificial\nChatbot público + Asistente interno\nRAG pgvector + Tools con ACL"]

    P1 --- P2 --- P3 --- P4
```

> [!IMPORTANT]
> **Prioridad arquitectónica:** Construir primero el núcleo común (identidad, PostgreSQL, modelo maestro, matriz de autoridad de datos, Outbox/RabbitMQ y motor BPMN) y desplegar los 10 módulos funcionales y la IA de manera incremental en **Sprint 0 + 12 Sprints (24–28 semanas)**.

---

## Mapa Navegable de la Documentación

### 0. Guía Integral de la Solución (Empezar Aquí)
- [00-solucion-paso-a-paso.md](00-solucion-paso-a-paso.md) — Explicación clara, ejecutiva y técnica de cómo será la solución paso a paso (antes vs. después, recorrido punta a punta de un servicio real y despliegue por releases).

### 1. Análisis de Requerimientos (`PDCO: PLAN`)
- [requirements.md](01-requirements/requirements.md) — Especificación SRS completa (`OBJ-01..09`, `M01..M10`, `DAT`, `COM`, `COMPR`, `OPE`, `TH`, `QHSE`, `ADM`, `DOC`, `BI`, `PQR`, `GER`, `IA`, `RNF-001..016`, MoSCoW, BANT y pendientes `P-01..P-14`).
- [user-stories.md](01-requirements/user-stories.md) — Backlog completo de **42 Historias de Usuario (`HU-001`–`HU-042`)** en 11 épicas con criterios `Dado / Cuando / Entonces`, Story Points y trazabilidad.
- [use-cases.md](01-requirements/use-cases.md) — Diagrama general, catálogo `UC-001..UC-028` y flujos detallados de los casos de uso críticos.
- [entity-map.md](01-requirements/entity-map.md) — Catálogo de entidades por dominio, diagrama ER conceptual y principios de modelado.
- [business-rules.md](01-requirements/business-rules.md) — Reglas de negocio (`RN-01..12`), clasificación `ADM-PO-03`, Ley 1581 y catálogo de 20 automatizaciones (`AUT-01..20`).
- [acceptance-criteria.md](01-requirements/acceptance-criteria.md) — Criterios de terminación v1.0, DoR/DoD y matriz maestra de trazabilidad.

### 2. Gobierno de Datos e Integraciones (`DAMA-DMBOK`)
- [data-catalog.md](02-data-governance/data-catalog.md) — Estrategia de consolidación en 5 pasos, dominios maestros y reglas de calidad de datos.
- [data-ownership.md](02-data-governance/data-ownership.md) — Matriz de autoridad de fuentes (*System of Record*), roles de gobierno y retención.
- [data-dictionary.md](02-data-governance/data-dictionary.md) — Columnas transversales obligatorias y diccionario conceptual por dominio en PostgreSQL.
- [integration-matrix.md](02-data-governance/integration-matrix.md) — Conectores Odoo, Microsoft 365, Buk, WhatsApp, Web y contrato técnico mínimo (idempotencia + DLQ).

### 3. Procesos Empresariales y Modelos BPMN 2.0
- [process-inventory.md](03-processes/process-inventory.md) — Catálogo de los 10 procesos (`P01`–`P10`), 5 subprocesos transversales, diagramas Mermaid y métricas.
- [00_INDICE_PROCESOS_BPMN.md](03-processes/bpmn/00_INDICE_PROCESOS_BPMN.md) — Guía visual, convención de colores y apertura en Camunda Modeler / bpmn.io:
  - `P01_Gestion_Comercial.bpmn` · `P02_Gestion_Operativa.bpmn` · `P03_Compras_Proveedores.bpmn` · `P04_Talento_Humano.bpmn` · `P05_Indicadores_SGI.bpmn`
  - `P06_QHSE_Hallazgos.bpmn` · `P07_Administrativo_Financiero.bpmn` · `P08_PQR_Satisfaccion.bpmn` · `P09_Gestion_Documental.bpmn` · `P10_Gestion_Gerencial.bpmn`

### 4. Arquitectura, Patrones, ADRs y Diagramas UML (`PDCO: PLAN → DEVELOPMENT`)
- [architecture.md](04-architecture/architecture.md) — Monolito modular hexagonal, stack tecnológico, comparativa PostgreSQL/Supabase/Firebase, tiempo real (Outbox + RabbitMQ + WS/SSE) e identidad visual.
- [patterns.md](04-architecture/patterns.md) — Patrones GoF, GRASP, validación SOLID por componente y radar de antipatrones.
- **ADRs:** [ADR-001 PostgreSQL](04-architecture/ADR/ADR-001-centralizacion-postgresql.md) · [ADR-002 Monolito Modular](04-architecture/ADR/ADR-002-monolito-modular-hexagonal.md) · [ADR-003 BPMN y Outbox](04-architecture/ADR/ADR-003-motor-bpmn-y-eventos-outbox.md) · [ADR-004 IA Segura](04-architecture/ADR/ADR-004-arquitectura-ia-segura-rag-tools.md).
- **Diagramas UML:** [Clases](04-architecture/diagrams/class-diagram.md) · [Secuencia](04-architecture/diagrams/sequence-diagram.md) · [Componentes](04-architecture/diagrams/component-diagram.md) · [Despliegue y CI/CD](04-architecture/diagrams/deployment-diagram.md).

### 5. Inteligencia Artificial, RAG y Herramientas Controladas
- [ai-architecture.md](05-ai/ai-architecture.md) — Chatbot externo vs. Asistente interno, AI Gateway y despliegue por etapas.
- [rag-design.md](05-ai/rag-design.md) — Pipeline RAG con `pgvector`, filtrado ACL pre-recuperación y citas obligatorias.
- [tools-catalog.md](05-ai/tools-catalog.md) — Herramientas por dominio, confirmación explícita y restricciones de seguridad.
- [ai-evaluation.md](05-ai/ai-evaluation.md) — Métricas de calidad (groundedness, fuga ACL = 0), pruebas adversariales y costos.

### 6. Planificación Scrum, Desarrollo y APIs (`PDCO: DEVELOPMENT`)
- [roadmap-scrum.md](06-development/roadmap-scrum.md) — Orden real de construcción, Sprint 0 a Sprint 12, releases, decisiones previas y plan de acción inmediato (10 pasos).
- [api-docs.md](06-development/api-docs.md) — Contratos REST `/api/v1/*`, API conversacional IA y catálogo de eventos de dominio.

### 7. Calidad, Pruebas y Seguridad (`PDCO: CONTROL`)
- [test-plan.md](07-testing/test-plan.md) — Pirámide de pruebas, pruebas BPMN/IA, puertas de calidad y UAT.
- [security-compliance.md](07-testing/security-compliance.md) — Seguridad transversal, RBAC/ABAC, MFA, cifrado y privacidad Ley 1581.

### 8. Despliegue, Observabilidad y Operación (`PDCO: OPERATIONS`)
- [deployment.md](08-operations/deployment.md) — Ambientes Dev/Staging/Prod, infraestructura y matriz de los 18 entregables finales.
- [monitoring.md](08-operations/monitoring.md) — Paneles OpenTelemetry/Grafana, KPIs técnicos y alertas críticas.
- [maintenance.md](08-operations/maintenance.md) — Continuidad (RPO/RTO), matriz de riesgos/mitigación y plan de soporte.

### 9. IHC, Diseño UX/UI y Arquitectura Frontend (`UX Lead · ISO 9241-210 · WCAG 2.2 AA`)
- [00-plan-maestro-ihc-frontend.md](09-ux-ihc-frontend/00-plan-maestro-ihc-frontend.md) — Brief único, supuestos (`SUP-UX-01..05`), protocolo de prototipado en 3 niveles y plan de validación con usuarios.
- [01-branding-direccion-visual.md](09-ux-ihc-frontend/01-branding-direccion-visual.md) — Auditoría real de `advancedgear.com.co`, evolución accesible del rojo `#FF0000`, Dirección Visual y elemento distintivo (*Precision Bracket*).
- [02-ihc-modelo-mental-conceptual.md](09-ux-ihc-frontend/02-ihc-modelo-mental-conceptual.md) — 5 arquetipos (Personas), JTBD, Modelo Mental vs. Modelo Conceptual, principios IHC y casos límite críticos.
- [03-arquitectura-informacion-pantallas.md](09-ux-ihc-frontend/03-arquitectura-informacion-pantallas.md) — Rediseño de navegación (13 ítems → 6 hubs adaptativos + 3 superficies), catálogo fijo de 32 pantallas (`SCR-001`–`SCR-032`) y flujos.
- [04-arquitectura-frontend-design-system.md](09-ux-ihc-frontend/04-arquitectura-frontend-design-system.md) — Stack React 19/TypeScript, arquitectura modular por dominio, Design Tokens CSS claro/oscuro, matriz de estados, a11y, rendimiento y QA.
- [05-especificacion-handoff-nivel3.md](09-ux-ihc-frontend/05-especificacion-handoff-nivel3.md) — Especificación de entrega a desarrollo, comparativa de los 3 niveles y criterios de aceptación (incluye **Jarvis** y prototipos `1-baja.html`, `2-media.html`, `3-alta.html`).

---

## Paquete Ejecutivo Original
El documento consolidado en Word (`Advanced_Gear_Plan_Maestro.docx`) se conserva intacto en [`docs/Advanced_Gear_Paquete_Ingenieria_v1.0/`](Advanced_Gear_Paquete_Ingenieria_v1.0/), con su carpeta `bpmn/` sincronizada con los 10 modelos BPMN 2.0 visuales actualizados.
