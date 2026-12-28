# Índice y Guía Visual de Modelos BPMN 2.0 — Advanced Gear

**Versión:** 1.0 · **Fecha:** 2026-12-23 · **Estado:** Modelos de diseño visual completos (`isExecutable="false"`, listos para validación funcional y parametrización en Camunda / Flowable)

---

## 1. Archivos BPMN 2.0 Incluidos

| Código | Archivo | Proceso | Carriles |
|---|---|---|---|
| **P01** | `P01_Gestion_Comercial.bpmn` | Gestión Comercial (Lead a Servicio y Facturación) | 4 |
| **P02** | `P02_Gestion_Operativa.bpmn` | Gestión Operativa (Planificación, Ejecución y Cierre) | 4 |
| **P03** | `P03_Compras_Proveedores.bpmn` | Compras y Gestión de Proveedores | 4 |
| **P04** | `P04_Talento_Humano.bpmn` | Talento Humano (Expediente, Formación y Vigencias) | 3 |
| **P05** | `P05_Indicadores_SGI.bpmn` | Indicadores SGI y Business Intelligence | 3 |
| **P06** | `P06_QHSE_Hallazgos.bpmn` | QHSE: Hallazgos, Incidentes y Acciones Correctivas | 4 |
| **P07** | `P07_Administrativo_Financiero.bpmn` | Administrativo y Financiero (Gastos, CxP y Facturación) | 4 |
| **P08** | `P08_PQR_Satisfaccion.bpmn` | PQR y Satisfacción del Cliente | 4 |
| **P09** | `P09_Gestion_Documental.bpmn` | Gestión Documental y Control de Versiones | 4 |
| **P10** | `P10_Gestion_Gerencial.bpmn` | Gestión Gerencial y Revisión por la Dirección | 3 |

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
