# Arquitectura de Información, Mapa de Pantallas y Flujos — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 (Catálogo de nombres fijos para los 3 Niveles de Prototipado) |
| **Fecha** | 2026-12-23 |
| **Regla del Protocolo** | Los IDs (`SCR-001`–`SCR-032`) y nombres de pantalla definidos aquí **no cambian** entre Baja, Media y Alta fidelidad. |

---

## 1. Rediseño de la Arquitectura de Información (De 13 Ítems Planos a 6 Hubs Adaptativos)

> [!WARNING]
> **Hallazgo UX Lead sobre `docs/04-architecture/architecture.md` §4.2:** La propuesta técnica inicial listaba **13 destinos planos** en el menú lateral (`Inicio, Comercial, Operaciones, Compras, Talento Humano, QHSE, Administración, Documentos, Indicadores, PQR, Gerencia, Asistente IA, Configuración`). Un menú plano de 13 ítems viola la **Ley de Hick**, excede el umbral cognitivo de 5–7 destinos principales y expone módulos irrelevantes a cada rol (ej. un supervisor de campo no necesita ver *Compras*, *Gerencia* ni *Configuración*).

### Solución de Arquitectura de Información (IA)
Se segregan **3 superficies independientes** y, dentro del Portal Interno, se agrupan las capacidades en **6 destinos primarios adaptativos por RBAC** + **2 utilidades globales** (Buscador/Comandos `Ctrl+K` y Drawer persistente del **Asistente IA**):

| Destino Primario (Rail Izquierdo) | Módulos Agrupados (Subnavegación Contextual) | Quién lo Ve (RBAC) |
|---|---|---|
| **1. Inicio y Mi Bandeja** | Dashboard por rol · Mis Tareas y Aprobaciones BPMN (`T03`) · Centro de Alertas | Todos los colaboradores |
| **2. Negocio y Clientes** | Comercial (`M01`: Leads, Clientes, Oportunidades, Propuestas) · PQR y Satisfacción (`M09`) | Comercial, Gerencia, Atención |
| **3. Operaciones y Activos** | Órdenes de Servicio (`M02`) · Planificación y Cuadrillas · Pre-Job / Campo · Activos y Mantenimiento (`OP-F-42`) | Operaciones, Campo, Activos, Gerencia |
| **4. Abastecimiento y Finanzas** | Compras y Proveedores (`M03`: Requisiciones, RFQ, OC, Docs Proveedor) · Administrativo-Financiero (`M07`: Gastos, CxP, Facturas) | Compras, Finanzas, Solicitantes, Gerencia |
| **5. SGI, Talento y Documentos** | QHSE / SGI (`M05`: Hallazgos, Incidentes, Riesgos, Auditorías) · Gestión Documental (`M08`) · Talento Humano (`M04`: Formación y Vigencias) | QHSE, TH, Documental, Auditores, Colaboradores (mis docs/reporte) |
| **6. Dirección e Indicadores** | Indicadores y BI (`M06`: `QHSE-F-21/F-71`) · Cuadro de Mando Gerencial (`M10`: Compromisos y Reportes) | Gerencia, Dueños de Proceso, QHSE |
| *Utilidad Global Superior* | **Buscador Global (`Ctrl+K`)** · **Asistente IA (Drawer lateral `T02`)** · **Notificaciones en vivo** · **Perfil / Administración (`TI`)** | Según permisos RBAC/ABAC |

> **Validación pendiente en Sprint 0:** Confirmar etiquetas y agrupación mediante **Card Sorting abierto/cerrado** y **Tree Testing** con 5 colaboradores de distintas áreas (`SUP-UX-03`).

---

## 2. Catálogo Maestro de Pantallas (`SCR-001` a `SCR-032`)

Todas las pantallas tienen un **ID inmutable**, nombre fijo, superficie, módulos/casos de uso asociados y release objetivo.

### A. Superficie 1 — Portal Interno Corporativo (Núcleo y Transversales)

| ID | Nombre Fijo de Pantalla | Módulo / UC / HU | Acción Primaria Única | Release |
|---|---|---|---|---|
| **SCR-001** | **Acceso Corporativo y MFA** | IAM · `UC-001` · `HU-005` | Iniciar sesión con Microsoft OIDC (+ código MFA si aplica) | **MVP (R1)** |
| **SCR-002** | **Shell Global, Navegación y Buscador (`Ctrl+K`)** | Núcleo · `UC-002` · `HU-015` | Navegar o buscar cualquier expediente/documento autorizado | **MVP (R1)** |
| **SCR-003** | **Mi Bandeja de Tareas y Aprobaciones BPMN** | `T03` · `UC-026` · `HU-013`, `HU-014` | Resolver o aprobar la tarea prioritaria con SLA más cercano | **MVP (R1)** |
| **SCR-004** | **Inicio / Panel Operativo por Rol** | Núcleo · `RNF-003`, `RNF-009` | Atender el bloque de acción prioritaria del rol activo | **MVP (R1)** |
| **SCR-005** | **Centro de Notificaciones y Alertas en Vivo** | `T03` · `HU-015` | Abrir el registro afectado por una alerta en tiempo real | **MVP (R1)** |

### B. Superficie 1 — Negocio y Clientes (`M01` + `M09`)

| ID | Nombre Fijo de Pantalla | Módulo / UC / HU | Acción Primaria Única | Release |
|---|---|---|---|---|
| **SCR-006** | **Directorio Maestro de Clientes y Prospectos** | `M01` · `UC-003` · `HU-009`, `HU-017` | Registrar nuevo cliente (con validación de NIT duplicado) | **MVP (R1)** |
| **SCR-007** | **Bandeja de Leads y Calificación** | `M01` · `UC-004` · `HU-016` | Calificar lead y convertir a oportunidad | **MVP (R1)** |
| **SCR-008** | **Pipeline de Oportunidades (Kanban / Lista)** | `M01` · `UC-005`, `UC-007` · `HU-017`, `HU-019` | Crear oportunidad o convertir ganada a Orden de Servicio | **MVP (R1)** |
| **SCR-009** | **Editor y Versionado de Propuestas (`COM-F-06 / F-11`)** | `M01` · `UC-006` · `HU-018` | Enviar propuesta a aprobación gerencial / cliente | **MVP (R1)** |
| **SCR-024** | **Gestión de PQR y Encuestas de Satisfacción** | `M09` · `UC-022` · `HU-037` | Registrar respuesta formal / cerrar PQR dentro de SLA | Release 3 |

### C. Superficie 1 — Operaciones y Activos (`M02`)

| ID | Nombre Fijo de Pantalla | Módulo / UC / HU | Acción Primaria Única | Release |
|---|---|---|---|---|
| **SCR-010** | **Tablero de Órdenes de Servicio** | `M02` · `UC-008` · `HU-021` | Planificar nueva orden de servicio | Release 2 |
| **SCR-011** | **Planificador de Recursos (Cuadrilla y Activos)** | `M02` · `UC-009` · `HU-021` | Confirmar asignación validada (sin vencimientos/conflictos) | Release 2 |
| **SCR-012** | **Ejecución en Campo: Pre-Job, Avance y Materiales (Móvil-First)** | `M02` · `UC-010` · `HU-022`, `HU-023` | Completar acta Pre-Job / registrar avance diario `OP-F-05` | Release 2 |
| **SCR-013** | **Checklist Post-Job, Mantenimiento (`OP-F-42`) y Cierre** | `M02` · `UC-011` · `HU-023`, `HU-024` | Cerrar orden de servicio para facturación (`RN-09`) | Release 2 |

### D. Superficie 1 — Abastecimiento y Finanzas (`M03` + `M07`)

| ID | Nombre Fijo de Pantalla | Módulo / UC / HU | Acción Primaria Única | Release |
|---|---|---|---|---|
| **SCR-014** | **Requisiciones y Comparativo de Cotizaciones (`CP-F-07`)** | `M03` · `UC-012`, `UC-013` · `HU-025` | Seleccionar proveedor justificado y enviar a aprobación OC | Release 2 |
| **SCR-015** | **Maestro y Auditoría Documental de Proveedores (`CP-F-03/08`)** | `M03` · `UC-014` · `HU-026` | Solicitar documentos faltantes o aprobar/rechazar carga | Release 2 |
| **SCR-016** | **Órdenes de Compra, Recepción y Evaluación (`CP-F-11`)** | `M03` · `UC-013`, `UC-026` · `HU-027`, `HU-028` | Registrar recepción conforme y evaluar desempeño | Release 2 |
| **SCR-020** | **Gastos, Legalización de Campo, CxP y Conciliación Odoo** | `M07` · `UC-020` · `HU-033`, `HU-034` | Registrar gasto con soporte y enviar a aprobación (`ADM-F-21/30`) | Release 2 |

### E. Superficie 1 — SGI, Talento Humano y Documental (`M04` + `M05` + `M08`)

| ID | Nombre Fijo de Pantalla | Módulo / UC / HU | Acción Primaria Única | Release |
|---|---|---|---|---|
| **SCR-017** | **Talento Humano: Competencias, Formación y Vigencias** | `M04` · `UC-021` · `HU-029` | Registrar capacitación (`ADM-F-01`) o actualizar vigencia | Release 2 |
| **SCR-018** | **Reporte Rápido y Bandeja de Hallazgos/Incidentes QHSE** | `M05` · `UC-015` · `HU-030` | Reportar hallazgo o incidente (`QHSE-F-11/13/84`) | Release 2 |
| **SCR-019** | **Planes de Acción, Verificación de Eficacia y Matrices SGI** | `M05` · `UC-016` · `HU-031`, `HU-032` | Verificar eficacia y cerrar acción correctiva (`RN-10`) | Release 2 |
| **SCR-021** | **Repositorio Documental Controlado (Versiones y SharePoint)** | `M08` · `UC-017` · `HU-035` | Publicar nueva versión controlada / consultar vigente | Release 2 |

### F. Superficie 1 — Dirección, BI, IA Interna y Administración (`M06` + `M10` + `T02` + `TI`)

| ID | Nombre Fijo de Pantalla | Módulo / UC / HU | Acción Primaria Única | Release |
|---|---|---|---|---|
| **SCR-022** | **Tablero de Indicadores SGI / BI (`QHSE-F-21 / F-71`)** | `M06` · `UC-018` · `HU-036` | Analizar desviación y crear plan de acción | Release 3 |
| **SCR-023** | **Configurador de Fichas de Indicador y Metas** | `M06` · `UC-018` · `HU-036` | Guardar ficha con fórmula, fuente y umbral de alerta | Release 3 |
| **SCR-025** | **Cuadro de Mando Gerencial y Compromisos (`P10`)** | `M10` · `UC-019` · `HU-038` | Exportar informe ejecutivo / registrar compromiso | Release 3 |
| **SCR-026** | **Asistente IA Interno (Drawer + Vista Completa RAG/Tools)** | `T02` · `UC-024`, `UC-025` · `HU-039`–`HU-041` | Consultar con citas ACL o confirmar borrador de acción | Release 3 |
| **SCR-027** | **Administración IAM: Roles, Permisos RBAC/ABAC y Cuotas IA** | TI · `UC-002` · `HU-006`, `HU-042` | Actualizar rol/alcance y guardar cambio auditado | **MVP (R1)** |
| **SCR-028** | **Monitor de Integraciones (Odoo/M365/Buk), DLQ y Auditoría** | `T01`/`T03` · `UC-027`, `UC-028` · `HU-007`, `HU-010`–`HU-012` | Reprocesar evento en DLQ o exportar traza de auditoría | **MVP (R1)** |

### G. Superficies 2 y 3 — Portales Externos Segregados

| ID | Nombre Fijo de Pantalla | Superficie / UC / HU | Acción Primaria Única | Release |
|---|---|---|---|---|
| **SCR-029** | **Widget de Chatbot Público (Web / WhatsApp Handoff)** | Superficie 2 · `UC-023` · `HU-020` | Consultar servicios o iniciar cotización con handoff | **MVP (R1)** |
| **SCR-030** | **Formulario Público de Cotización y Consentimiento Ley 1581** | Superficie 2 · `UC-004` · `HU-016` | Enviar solicitud comercial con autorización explícita | **MVP (R1)** |
| **SCR-031** | **Portal Externo de Carga Documental de Proveedores** | Superficie 3 · `UC-014` · `HU-026` | Subir documento requerido y ver estado de validación | Release 2 |
| **SCR-032** | **Portal Público de Radicación PQR y Encuesta de Satisfacción** | Superficie 2 · `UC-022` · `HU-037` | Radicar PQR (obtener radicado) o enviar calificación | Release 3 |

---

## 3. Mapa de Flujo Principal (Punta a Punta) y Flujo Estrella para Prototipado

Para el **Paquete de 3 Prototipos (Baja → Media → Alta)** priorizaremos el **Recorrido Estrella de Alto Valor** que cruza los momentos críticos de usabilidad del sistema:

```mermaid
flowchart LR
    S1["SCR-001\nLogin OIDC + MFA"] --> S4["SCR-004\nInicio por Rol"]
    S4 --> S3["SCR-003\nMi Bandeja BPMN\n(Aprobación OC/Propuesta)"]
    S4 --> S8["SCR-008\nPipeline Comercial\n(Convertir a Orden)"]
    S8 --> S11["SCR-011\nPlanificador Recursos\n(Bloqueo Cert. Vencida)"]
    S11 --> S12["SCR-012\nCampo Pre-Job Móvil\n(Offline + Evidencias)"]
    S4 -.->|"Drawer global"| S26["SCR-026\nAsistente IA Interno\n(RAG Citas + Borrador)"]
    EXT["SCR-029 / SCR-030\nChatbot + Lead Ley 1581"] -.->|"Entra a Comercial"| S8
```

### Pantallas Seleccionadas para Alternativas de Layout (A, B, C) en Nivel 1 (Baja Fidelidad)
1. **`SCR-004` + `SCR-003` (Inicio / Mi Bandeja BPMN):** Alternativa A (Bandeja dividida maestro-detalle estilo Linear), Alternativa B (Dashboard KPI arriba + tabla de tareas abajo), Alternativa C (Vista por pestañas de proceso).
2. **`SCR-011` / `SCR-012` (Planificación y Pre-Job en Campo):** Alternativa A (Checklist paso a paso tipo wizard móvil), Alternativa B (Acordeón en una sola página con estado por sección), Alternativa C (Tarjetas de recursos + panel lateral de alertas).
3. **`SCR-026` (Asistente IA Interno con Confirmación Humana):** Alternativa A (Drawer lateral persistente sin perder contexto de pantalla), Alternativa B (Modal centrado tipo Command Palette), Alternativa C (Vista dedicada a pantalla completa).
