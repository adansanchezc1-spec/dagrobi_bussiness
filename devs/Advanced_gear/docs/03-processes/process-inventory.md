# Inventario Maestro de Procesos BPMN 2.0 — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Post-Auditoría SGI 2026 & Sección 4) |
| **Fecha** | 2026-12-24 |
| **Notación** | BPMN 2.0 (con Pool, Swimlanes, Gateways, Tareas Tipadas, Timers SLA, Anotaciones y DI visual) |
| **Motor Candidato** | Camunda 8 / Flowable (evaluación técnica y comercial en Sprint 0) |

---

## 1. Catálogo de los 12 Procesos Principales (10 Core Fase 1 + 2 Fase 2)

Todos los archivos `.bpmn` están ubicados en `docs/03-processes/bpmn/` y cuentan con diagramación visual completa (`bpmndi:BPMNDiagram`), Pools externos con `messageFlow`, carriles por rol/sistema, compuertas de decisión y convergencia explícitas, eventos temporizadores con cierre formal y código de color estandarizado para abrir directamente en **Camunda Modeler**, **bpmn.io** o **Bizagi**.

| ID | Proceso | Fase | Carriles (Swimlanes) | Formatos Asociados | Archivo BPMN |
|---|---|---|---|---|---|
| **P01** | Gestión Comercial | Fase 1 | Plataforma/Chatbot · Comercial · Gerencia (+ Pool Cliente) | `COM-F-01`, `F-02`, `F-05`, `F-06`, `F-07/08`, `F-11`, `F-12` | [P01_Gestion_Comercial.bpmn](bpmn/P01_Gestion_Comercial.bpmn) |
| **P01B** | Envíos Masivos (Correo/WhatsApp) | Fase 1 | Comercial/Marketing · Plataforma (+ Pool Contactos) | `COM-F-02`, `CP-PO-01` (Ley 1581) | [P01B_Campanas_Envios_Masivos.bpmn](bpmn/P01B_Campanas_Envios_Masivos.bpmn) |
| **P02** | Gestión Operativa | Fase 1 | Operaciones · BPM/Odoo · Campo · Supervisor Taller | `OP-F-03/04/05/08/10/15/16/19/20/21/31/42` | [P02_Gestion_Operativa.bpmn](bpmn/P02_Gestion_Operativa.bpmn) |
| **P03** | Compras y Proveedores | Fase 1 | Solicitante · Compras · BPM · Dir. Ejecutivo · Bodega | `CP-F-01`, `F-03`, `F-05`, `F-07`, `F-11`, `OP-F-15`, `COM-F-04` | [P03_Compras_Proveedores.bpmn](bpmn/P03_Compras_Proveedores.bpmn) |
| **P03B** | Auditoría Documental Proveedores | Fase 1 | BPM · Compras · QHSE/Gerencia (+ Pool Proveedor) | `CP-F-03`, `CP-F-06`, `CP-F-07`, `CP-F-08`, `QHSE-F-11` | [P03B_Auditoria_Documental_Proveedores.bpmn](bpmn/P03B_Auditoria_Documental_Proveedores.bpmn) |
| **P04** | Talento Humano | Fase 1 | BPM/RRHH · Talento Humano · Colaborador | `ADM-F-01`, `ADM-F-03`, `QHSE-F-70` | [P04_Talento_Humano.bpmn](bpmn/P04_Talento_Humano.bpmn) |
| **P05** | Indicadores SGI | Fase 1 | Motor BI · Dueño Proceso · QHSE/Gerencia | `QHSE-F-21`, `QHSE-F-71` | [P05_Indicadores_SGI.bpmn](bpmn/P05_Indicadores_SGI.bpmn) |
| **P06** | QHSE: Hallazgos y Tarjetas | Fase 1 | Reportante · QHSE/SGI · Responsable · BPM/Gerencia | `QHSE-F-11`, `F-13`, `F-15`, `F-84` | [P06_QHSE_Hallazgos.bpmn](bpmn/P06_QHSE_Hallazgos.bpmn) |
| **P07** | Administrativo-Financiero | Fase 1 | Solicitante/P01 · Contabilidad · Gerencia · BPM/Odoo | `ADM-F-21`, `ADM-F-22`, `ADM-F-30`, `ADM-F-32` | [P07_Administrativo_Financiero.bpmn](bpmn/P07_Administrativo_Financiero.bpmn) |
| **P08** | PQR y Satisfacción | Fase 1 | BPM · Comercial · Área/QHSE (+ Pool Cliente) | `COM-F-03`, `F-04`, `F-07`, `F-08`, `F-10` | [P08_PQR_Satisfaccion.bpmn](bpmn/P08_PQR_Satisfaccion.bpmn) |
| **P09** | Gestión Documental | Fase 2 | Propietario · QHSE/Revisor · Aprobador · Repositorio/RAG | `QHSE-P-01`, `QHSE-F-00` | [P09_Gestion_Documental.bpmn](bpmn/P09_Gestion_Documental.bpmn) |
| **P10** | Gestión Gerencial | Fase 2 | Motor BI · Gerencia/Dirección · Directores/QHSE | `GER-F-01`, `F-02`, `F-04/05`, `QHSE-F-03` | [P10_Gestion_Gerencial.bpmn](bpmn/P10_Gestion_Gerencial.bpmn) |

---

## 2. Subprocesos Transversales Reutilizables (5 Archivos BPMN)

Además de los 12 procesos de negocio, el motor BPM expone 5 subprocesos estandarizados modelados en `docs/03-processes/bpmn/`:

| ID | Subproceso | Propósito | Archivo BPMN |
|---|---|---|---|
| **SP-01** | Aprobación por Matriz de Autoridad | Evalúa monto, criticidad y segregación de funciones (`P-08`) con escalamiento por timeout. | [SP01_Aprobacion_Matriz_Autoridad.bpmn](bpmn/SP01_Aprobacion_Matriz_Autoridad.bpmn) |
| **SP-02** | Notificaciones Multicanal | Envío trazable por Portal (WebSocket/SSE), Outlook, Teams y WhatsApp respetando preferencias, horarios y Ley 1581. | [SP02_Notificaciones_Multicanal.bpmn](bpmn/SP02_Notificaciones_Multicanal.bpmn) |
| **SP-03** | Validación Documental y Vigencias | Checklist automatizado, solicitud de correcciones con SLA y monitoreo continuo de vencimientos. | [SP03_Validacion_Documental_Vigencias.bpmn](bpmn/SP03_Validacion_Documental_Vigencias.bpmn) |
| **SP-04** | Integración Idempotente de Datos | Publicación vía Outbox → RabbitMQ con idempotencia, reintentos exponenciales y cola DLQ (`ADR-003`). | [SP04_Integracion_Idempotente_Outbox.bpmn](bpmn/SP04_Integracion_Idempotente_Outbox.bpmn) |
| **SP-05** | Escalamiento por SLA Vencido | Alertas preventivas, notificación automática al superior jerárquico y registro en auditoría (`HU-014`). | [SP05_Escalamiento_SLA_Vencido.bpmn](bpmn/SP05_Escalamiento_SLA_Vencido.bpmn) |

---

## 3. Vistas Rápidas de los Flujos Críticos

### P01 — Gestión Comercial (Lead → Propuesta → Orden → Facturación)
```mermaid
flowchart LR
    S([Lead recibido]) --> V["Validar datos y Ley 1581"]
    V --> G1{¿Válido?}
    G1 -->|No| SOL["Solicitar datos / consentimiento"] --> V
    G1 -->|Sí| ASIG["Asignar asesor"] --> CAL["Calificar oportunidad"]
    CAL --> PROP["Preparar propuesta COM-F-06/11"] --> G2{¿Requiere aprobación?}
    G2 -->|Sí| APR["Aprobación Gerencia"] --> ENV["Enviar propuesta"]
    G2 -->|No| ENV
    ENV --> G3{¿Aceptada?}
    G3 -->|No| PERD([Cerrada perdida])
    G3 -->|Sí| ORD["Registrar orden y transferir a P02"] --> FACT["Consolidar soportes y facturar"] --> FIN([Cerrada ganada])
```

### P03 — Compras y Proveedores (Requisición → Selección → Aprobación → Evaluación)
```mermaid
flowchart LR
    S([Requisición]) --> VAL["Validar y clasificar"] --> G1{¿Completa?}
    G1 -->|No| CORR["Solicitar corrección"] --> VAL
    G1 -->|Sí| COT["Solicitar y comparar cotizaciones"] --> G2{¿Docs vigentes?}
    G2 -->|No| DOC["Solicitar documentos UC-014"] --> COT
    G2 -->|Sí| SEL["Seleccionar proveedor CP-F-07"] --> G3{¿Supera umbral?}
    G3 -->|Sí| APR["Aprobación según matriz"] --> G4{¿Aprobada?}
    G4 -->|No| RECH([Rechazada])
    G4 -->|Sí| OC["Emitir OC"]
    G3 -->|No| OC
    OC --> REC["Recepción e inspección"] --> EVAL["Evaluar desempeño CP-F-11"] --> FIN([Cerrada])
```

### P06 — QHSE: Hallazgos, Incidentes y Verificación de Eficacia
```mermaid
flowchart LR
    S([Reporte / Auditoría]) --> CL["Clasificar severidad"] --> G1{¿Crítico?}
    G1 -->|Sí| CONT["Contención inmediata + Alerta Gerencia"] --> INV["Investigar causa raíz"]
    G1 -->|No| INV
    INV --> PLAN["Definir acción y responsable"] --> EJEC["Ejecutar y cargar evidencias"]
    EJEC --> VER["Verificar eficacia"] --> G2{¿Eficaz?}
    G2 -->|No| PLAN
    G2 -->|Sí| FIN([Cierre y lección aprendida])
```

---

## 4. Variables Estándar y Métricas de Proceso

### Variables Comunes en Toda Instancia BPMN
`processInstanceId`, `businessKey`, `sourceSystem`, `recordId`, `ownerUserId`, `ownerRole`, `dueAt`, `priority`, `classification`, `approvalStatus`, `evidenceIds`, `correlationId`, `integrationStatus`, `createdBy`, `updatedAt`.

### Métricas Operativas de Proceso
- Tiempo total de ciclo (*Lead Time*) y tiempo por etapa.
- Tiempo de espera en bandejas de aprobación.
- Porcentaje de tareas vencidas vs. cumplidas dentro de SLA.
- Tasa de retrabajo (retornos por rechazo o documentación incompleta).
- Porcentaje de expedientes cerrados con 100% de evidencias.
- Tasa de automatización y fallos de integración por proceso.

---

## 5. Checklist de Validación Antes de Automatización Productiva
Antes de cambiar `isExecutable="true"` en el motor BPM seleccionado, cada dueño de proceso debe aprobar:
- [ ] Roles exactos, suplentes y matriz RACI (`P-09`).
- [ ] Formularios digitales y campos obligatorios contra formatos vigentes (`P-10`).
- [ ] Matriz de aprobaciones y umbrales monetarios (`P-08`).
- [ ] Tiempos de SLA, recordatorios y escalamientos.
- [ ] Contratos de integración (Odoo, Buk, M365, WhatsApp) y pruebas de caminos felices, rechazo y timeout.
