# Documento 07. Plan de implementación Scrum
**Versión 1.0 · Estimación de referencia**

## 1. Modelo de trabajo
Scrum con sprints de dos semanas. La estimación de referencia contempla Sprint 0 + 12 sprints (aprox. 26 semanas). Es una línea base de planificación; depende de disponibilidad de usuarios, APIs, calidad de datos, licencias, decisiones y alcance final.

## 2. Roles Scrum
- Product Owner: representante con autoridad para priorizar valor y aceptar entregas.
- Scrum Master: facilita el marco y remueve impedimentos.
- Equipo de desarrollo: backend, frontend, QA, UX, datos/integraciones, DevOps y BPM/analista de procesos.
- Dueños de proceso: validan reglas y UAT.
- Comité de dirección: resuelve presupuesto, alcance y decisiones transversales.

## 3. Roadmap
| Sprint | Objetivo y entregables |
|---|---|
| 0 | Discovery, mapa AS-IS/TO-BE, requisitos, stakeholders, inventario de datos, accesos, riesgos, UX y decisiones de arquitectura |
| 1 | Repositorios, CI/CD, ambientes, identidad, RBAC, auditoría, observabilidad y base de proyecto |
| 2 | PostgreSQL, modelo canónico, catálogo, maestros y primera integración Odoo en lectura |
| 3 | BPMN engine seleccionado, bandeja de tareas, notificaciones, gestión documental base |
| 4 | CRM/leads, pipeline comercial, formularios web y chatbot público inicial |
| 5 | Compras, proveedores, documentación y evaluación |
| 6 | Operaciones, órdenes, asignaciones, activos, movimientos y mantenimiento |
| 7 | Talento Humano, formación, documentos y QHSE base |
| 8 | Indicadores, tableros, alertas, auditorías, riesgos y acciones QHSE |
| 9 | Administrativo-financiero y PQR, integración selectiva Odoo |
| 10 | Asistente interno RAG de solo lectura e integración documental/M365 |
| 11 | Tools de escritura controlada, WhatsApp y automatizaciones ampliadas |
| 12 | Pruebas integrales, rendimiento, seguridad, UAT, capacitación, despliegue y estabilización |

## 4. Releases
- **MVP (Sprints 0–4):** base segura, datos maestros, primera integración, comercial, leads, workflows iniciales.
- **Release 2 (Sprints 5–8):** compras, operaciones, talento, QHSE e indicadores.
- **Release 3 (Sprints 9–12):** finanzas, PQR, IA interna, canales adicionales, hardening y salida a producción.

## 5. Ceremonias
- Sprint Planning: objetivo, capacidad y selección de backlog.
- Daily Scrum: progreso, plan y bloqueos.
- Refinement: criterios, dependencias y estimación.
- Sprint Review: demo con usuarios y feedback.
- Retrospective: mejoras del equipo.
- Comité quincenal de decisiones para dependencias, riesgos y alcance.

## 6. Definition of Ready
Historia con usuario/objetivo, reglas conocidas, criterios de aceptación, datos, permisos, dependencias, diseño y tamaño manejable.

## 7. Definition of Done
Código revisado, pruebas automatizadas, seguridad/permisos, documentación, telemetría, migraciones, aceptación del PO y despliegue en ambiente objetivo.

## 8. Dependencias críticas
- Accesos y APIs Odoo, M365, Buk y WhatsApp.
- Disponibilidad de dueños de proceso.
- Versiones oficiales de formatos y políticas.
- Matriz de aprobaciones y permisos.
- Reglas de datos maestros.
- Decisión de motor BPM y nube.
- Presupuesto de licencias, infraestructura, mensajería e IA.

## 9. Riesgos
- Accesos tardíos o API no disponible: prototipos con mocks y alcance alternativo.
- Datos inconsistentes: profiling y limpieza previa.
- Scope creep: backlog priorizado y control de cambios.
- Baja adopción: champions, formación y diseño con usuarios.
- Integraciones frágiles: outbox, reintentos y reconciliación.
- Fuga de información por IA: ACL, pruebas adversariales y despliegue por etapas.
- Costos IA/nube: cuotas, presupuestos y monitoreo.

## 10. Métricas de entrega
Lead time, throughput, defectos escapados, cobertura de pruebas crítica, cumplimiento de sprint goal, bloqueos externos, adopción, éxito de integración y aceptación UAT.
