# Índice y Guía Visual de Modelos BPMN 2.0 — Advanced Gear

**Versión:** 2.0 · **Fecha:** 2026-12-24 · **Estado:** Modelos BPMN 2.0 auditados y corregidos (`isExecutable="false"`, 0 dead-ends, 0 fusiones implícitas, Pools externos con `messageFlow`, 100% cobertura de Sección 4.1 y 4.2)

---

## 1. Archivos BPMN 2.0 Incluidos (12 Procesos)

| Código | Archivo | Proceso | Fase | Carriles (+ Pool Ext.) |
|---|---|---|---|---|
| **P01** | `P01_Gestion_Comercial.bpmn` | Gestión Comercial (Lead RRSS, Chatbot IA, Propuesta, Orden y Facturación) | Fase 1 | 3 (+ Cliente) |
| **P01B** | `P01B_Campanas_Envios_Masivos.bpmn` | Envíos Masivos por Correo y WhatsApp (Ley 1581 / `CP-PO-01`) | Fase 1 | 2 (+ Contactos) |
| **P02** | `P02_Gestion_Operativa.bpmn` | Gestión Operativa (Planificación, Ejecución, Materiales `OP-F-15/16` y Taller) | Fase 1 | 4 |
| **P03** | `P03_Compras_Proveedores.bpmn` | Compras y Proveedores (Requisición, Aprobación Dir. Ejecutivo y Recepción) | Fase 1 | 5 |
| **P03B** | `P03B_Auditoria_Documental_Proveedores.bpmn` | Auditoría Documental de Proveedores y Reporte de Incumplimientos (`CP-F-08`) | Fase 1 | 3 (+ Proveedor) |
| **P04** | `P04_Talento_Humano.bpmn` | Talento Humano (Auditoría Documental `ADM-F-03`, Vigencias y Formación `ADM-F-01`) | Fase 1 | 3 |
| **P05** | `P05_Indicadores_SGI.bpmn` | Indicadores SGI y Business Intelligence (`QHSE-F-21`, `QHSE-F-71`) | Fase 1 | 3 |
| **P06** | `P06_QHSE_Hallazgos.bpmn` | QHSE: Hallazgos, Tarjetas de Reporte y Acciones Correctivas (`QHSE-F-11`, `QHSE-F-84`) | Fase 1 | 4 |
| **P07** | `P07_Administrativo_Financiero.bpmn` | Administrativo y Financiero (`ADM-F-21`, `F-22`, `F-30`, `F-32`) | Fase 1 | 4 |
| **P08** | `P08_PQR_Satisfaccion.bpmn` | PQR, Reportes de Falla y Satisfacción del Cliente (`COM-F-07/08`, `COM-F-03/04`) | Fase 1 | 3 (+ Cliente) |
| **P09** | `P09_Gestion_Documental.bpmn` | Gestión Documental y Control de Versiones (`QHSE-P-01`, `QHSE-F-00`) | Fase 2 | 4 |
| **P10** | `P10_Gestion_Gerencial.bpmn` | Gestión Gerencial y Revisión por la Dirección (`GER-F-01/02/04/05`) | Fase 2 | 3 |

### 1.1 Subprocesos Transversales Reutilizables (5 Archivos)

| Código | Archivo | Subproceso | Invocado por | Carriles (+ Pool Ext.) |
|---|---|---|---|---|
| **SP-01** | `SP01_Aprobacion_Matriz_Autoridad.bpmn` | Aprobación por Matriz de Autoridad y Segregación (`P-08`) | `P01`, `P03`, `P06`, `P07` | 3 |
| **SP-02** | `SP02_Notificaciones_Multicanal.bpmn` | Notificaciones Multicanal (Portal WS/SSE, Outlook, Teams, WhatsApp) | Todos (`P01`–`P10`, `SP-01/03/04/05`) | 2 (+ Destinatario) |
| **SP-03** | `SP03_Validacion_Documental_Vigencias.bpmn` | Validación Documental y Monitoreo Continuo de Vigencias | `P03`, `P03B`, `P04`, `P09` | 2 |
| **SP-04** | `SP04_Integracion_Idempotente_Outbox.bpmn` | Integración Idempotente de Datos (Outbox → RabbitMQ → DLQ) | `P01`, `P02`, `P03`, `P04`, `P07` | 3 |
| **SP-05** | `SP05_Escalamiento_SLA_Vencido.bpmn` | Escalamiento Automático por SLA Preventivo / Vencido (`HU-014`) | `P01`, `P03`, `P04`, `P06`, `P08`, `P10` | 2 |

---

## 2. Convención Visual y Código de Colores (BPMN DI)

Todos los archivos incluyen coordenadas ortogonales (`bpmndi:BPMNDiagram`) y esquema de color estándar (`bioc` / `color`) para lectura inmediata por negocio y tecnología:

| Elemento BPMN | Color Visual | Significado |
|---|---|---|
| **Evento de Inicio** | Verde Esmeralda (`#1b5e20` / `#e8f5e9`) | Disparador de mensaje, temporizador o solicitud |
| **Tarea de Usuario (`userTask`)** | Azul Acero (`#1565c0` / `#e3f2fd`) | Actividad ejecutada por una persona en el portal |
| **Tarea de Servicio (`serviceTask`)** | Índigo (`#283593` / `#e8eaf6`) | Automatización backend, API, Odoo, Buk, SharePoint o IA |
| **Regla de Negocio (`businessRuleTask`)** | Ámbar (`#e65100` / `#fff3e0`) | Clasificación automática, SLA o matriz de autoridad |
| **Tarea de Envío (`sendTask`)** | Verde Azulado (`#00695c` / `#e0f2f1`) | Notificación, acuse o solicitud automática a cliente/proveedor |
| **Compuerta (`exclusiveGateway`)** | Dorado (`#f57f17` / `#fffde7`) | Punto de decisión o aprobación (`Sí` / `No`) |
| **Timer SLA / Escalamiento / Rechazo** | Rojo Corporativo (`#c62828` / `#ffebee`) | Evento límite de vencimiento, alerta crítica o rechazo |
| **Evento de Fin Exitoso** | Carbón (`#111827` / `#f3f4f6`) | Cierre conforme del proceso |
| **Anotación (`textAnnotation`)** | Gris Pizarra (`#475569` / `#f8fafc`) | Formatos oficiales (`COM-F`, `CP-F`, `OP-F`, `QHSE-F`, `ADM-F`) y políticas |

---

## 3. Cómo Abrir y Validar los Modelos
1. Abrir **Camunda Modeler** (o [demo.bpmn.io](https://demo.bpmn.io/)).
2. Seleccionar **File → Open File** y elegir cualquier archivo `P01`..`P10`.
3. Revisar carriles, compuertas, timers y formatos con el dueño del proceso en talleres de Sprint 0.
4. Antes de pasar a ejecución (`isExecutable="true"`): configurar formularios, `candidateGroups`, expresiones de condición, workers/conectores, políticas de reintento y pruebas automatizadas de proceso.
