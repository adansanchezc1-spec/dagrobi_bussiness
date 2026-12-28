# Backlog de Historias de Usuario — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 (Línea base de planificación Scrum) |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN → DEVELOPMENT` |
| **Skill Activa** | `01-requirements` (Análisis de Requerimientos) |
| **Formato** | *Como [rol], quiero [capacidad], para [valor]* + Criterios `Dado / Cuando / Entonces` + Trazabilidad |

> [!NOTE]
> Las estimaciones en **Story Points (SP)** usan escala Fibonacci (`2, 3, 5, 8, 13`) como referencia inicial de planificación y deberán recalibrarse con el equipo durante el refinamiento de cada sprint.

---

## Resumen de Épicas y Distribución por Release

| Épica | Alcance | Historias | Sprints | Release |
|---|---|---|---|---|
| **EP-00** | Descubrimiento, Spikes y Validación | `HU-001` – `HU-004` | Sprint 0 | Base Aprobada |
| **EP-01** | Núcleo de Plataforma, IAM y Auditoría | `HU-005` – `HU-008` | Sprints 1–2 | Fundación |
| **EP-02** | Centralización de Datos, Outbox e Integraciones | `HU-009` – `HU-012` | Sprints 2–3 | Fundación |
| **EP-03** | Motor BPMN, Bandeja de Tareas y Tiempo Real | `HU-013` – `HU-015` | Sprints 2–3 | Fundación |
| **EP-04** | Gestión Comercial y Chatbot Público (`M01` + `T02`) | `HU-016` – `HU-020` | Sprint 4 | **MVP (Release 1)** |
| **EP-05** | Gestión Operativa y Activos (`M02`) | `HU-021` – `HU-024` | Sprint 5 | Release 2 |
| **EP-06** | Compras y Gestión de Proveedores (`M03`) | `HU-025` – `HU-028` | Sprint 6 | Release 2 |
| **EP-07** | Talento Humano y QHSE / SGI (`M04` + `M05`) | `HU-029` – `HU-032` | Sprint 7 | Release 2 |
| **EP-08** | Administrativo-Financiero y Documental (`M07` + `M08`) | `HU-033` – `HU-035` | Sprint 8 | Release 2 |
| **EP-09** | Indicadores BI, PQR y Gestión Gerencial (`M06` + `M09` + `M10`) | `HU-036` – `HU-038` | Sprint 9 | Release 3 |
| **EP-10** | Asistente IA Interno, RAG y Acciones Controladas (`T02`) | `HU-039` – `HU-042` | Sprints 10–11 | **Producción v1.0** |

---

## EP-00 — Descubrimiento, Spikes Técnicos y Cierre de Pendientes (Sprint 0)

### HU-001: Inventario Técnico y Pruebas de Conexión (Spikes API)
- **Prioridad:** `P0` · **Sprint:** `0` · **Estimación:** `8 SP` · **Trazabilidad:** `P-01..P-04`, `DAT-010`
- **Historia:** **Como** Arquitecto de Soluciones, **quiero** ejecutar pruebas técnicas de conexión en sandbox hacia Odoo, Microsoft Graph, Buk y WhatsApp Business, **para** confirmar versiones, permisos, cuotas y límites antes de comprometer el alcance de integraciones.
- **Criterios de Aceptación:**
  - **Dado** que se cuenta con credenciales de prueba autorizadas, **cuando** se ejecutan los spikes de lectura, **entonces** se documentan endpoints disponibles, límites de tasa y campos exactos por sistema.
  - **Dado** que un sistema no tenga API habilitada, **cuando** concluya el spike, **entonces** se registra el riesgo y se acuerda un mecanismo alternativo (importación controlada o fase posterior).

### HU-002: Aprobación de Matriz de Autoridad de Datos y Clasificación
- **Prioridad:** `P0` · **Sprint:** `0` · **Estimación:** `5 SP` · **Trazabilidad:** `DAT-007`, `DAT-013`, `RN-01`, `RN-05`
- **Historia:** **Como** Gerente / Data Owner, **quiero** aprobar qué sistema es la fuente oficial (*System of Record*) de cada entidad y su clasificación de seguridad (`ADM-PO-03`), **para** evitar duplicidad de datos y escrituras conflictivas.
- **Criterios de Aceptación:**
  - **Dado** el borrador de `data-ownership.md`, **cuando** se revisa con cada área, **entonces** cada dominio queda con un único sistema maestro y un Data Owner firmado.

### HU-003: Validación de los 10 Procesos BPMN y Matriz de Aprobaciones
- **Prioridad:** `P0` · **Sprint:** `0` · **Estimación:** `8 SP` · **Trazabilidad:** `P-07`, `P-08`, `P-09`, `P01..P10`
- **Historia:** **Como** Dueño de Proceso, **quiero** validar los carriles, compuertas, SLAs y umbrales de aprobación en los modelos BPMN `P01`–`P10`, **para** asegurar que la automatización refleje fielmente la operación de Advanced Gear.
- **Criterios de Aceptación:**
  - **Dado** cada modelo `.bpmn` en `docs/03-processes/bpmn/`, **cuando** se realiza el taller con el área, **entonces** quedan confirmados los roles reales, tiempos límite y montos de aprobación.

### HU-004: Cierre de Formatos Vigentes y Fórmulas de Indicadores
- **Prioridad:** `P0` · **Sprint:** `0` · **Estimación:** `5 SP` · **Trazabilidad:** `P-10`, `P-14`, `QHSE-F-21`, `QHSE-F-71`
- **Historia:** **Como** Responsable QHSE / SGI, **quiero** entregar las versiones oficiales vigentes de los formatos prioritarios y las fichas de indicadores, **para** que los formularios digitales y dashboards calculen exactamente los mismos resultados oficiales.
- **Criterios de Aceptación:**
  - **Dado** el inventario de formatos (`COM-F`, `CP-F`, `OP-F`, `ADM-F`, `QHSE-F`), **cuando** se entregan las plantillas vigentes, **entonces** cada campo obligatorio y cada fórmula quedan mapeados al diccionario de datos.

---

## EP-01 — Núcleo de Plataforma, Identidad y Auditoría (Sprints 1–2)

### HU-005: Autenticación Centralizada con OIDC y MFA
- **Prioridad:** `P0` · **Sprint:** `1` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-001`, `RNF-004`
- **Historia:** **Como** Colaborador de Advanced Gear, **quiero** iniciar sesión con mi cuenta corporativa (y MFA si tengo perfil privilegiado), **para** acceder a todos los módulos autorizados sin gestionar múltiples contraseñas.
- **Criterios de Aceptación:**
  - **Dado** un usuario corporativo activo, **cuando** se autentica vía OIDC/OAuth2, **entonces** obtiene una sesión válida con sus roles y permisos cargados.
  - **Dado** un perfil Administrador, Gerencia, Finanzas o Talento Humano, **cuando** inicia sesión, **entonces** el sistema exige verificación MFA obligatoria.

### HU-006: Control de Acceso RBAC/ABAC por Área y Clasificación
- **Prioridad:** `P0` · **Sprint:** `2` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-002`, `DAT-014`, `RN-01`
- **Historia:** **Como** Administrador del Sistema, **quiero** configurar roles, permisos por operación y alcance por área/clasificación, **para** garantizar que cada persona vea y modifique únicamente lo autorizado.
- **Criterios de Aceptación:**
  - **Dado** un usuario de Comercial sin permiso financiero, **cuando** intenta consultar un endpoint de `/api/v1/expenses`, **entonces** el backend responde `403 Forbidden` y registra el intento.
  - **Dado** un registro marcado como `SENSIBLE`, **cuando** un usuario no autorizado realiza una búsqueda general, **entonces** el registro no aparece en los resultados.

### HU-007: Registro de Auditoría Inmutable (Append-Only)
- **Prioridad:** `P0` · **Sprint:** `2` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-028`, `DAT-008`, `RNF-007`, `RNF-016`
- **Historia:** **Como** Auditor / Administrador, **quiero** consultar un historial inmutable de accesos confidenciales, cambios de estado y aprobaciones, **para** cumplir con auditorías SGI y control interno.
- **Criterios de Aceptación:**
  - **Dado** que ocurre una aprobación o modificación crítica, **cuando** se confirma la transacción, **entonces** se registra `actor`, `timestamp`, `entidad`, `antes/después` y `correlation_id` sin posibilidad de edición o borrado.

### HU-008: Pipeline CI/CD, Migraciones Flyway y Ambientes Separados
- **Prioridad:** `P0` · **Sprint:** `1` · **Estimación:** `8 SP` · **Trazabilidad:** `RNF-006`, `RNF-013`, `RNF-014`
- **Historia:** **Como** Ingeniero DevOps, **quiero** contar con pipeline automatizado (lint, pruebas ≥80%, SAST, Docker y Flyway) sobre Dev y Staging, **para** desplegar cambios reproducibles sin afectar producción.
- **Criterios de Aceptación:**
  - **Dado** un Pull Request en GitHub, **cuando** falla el lint, una prueba o el escaneo de secretos, **entonces** el pipeline bloquea el merge automáticamente.

---

## EP-02 — Centralización de Datos, Outbox e Integraciones (Sprints 2–3)

### HU-009: Modelo Canónico en PostgreSQL y Detección de Duplicados
- **Prioridad:** `P0` · **Sprint:** `2` · **Estimación:** `8 SP` · **Trazabilidad:** `DAT-001..006`, `DAT-017`
- **Historia:** **Como** Data Steward, **quiero** que el sistema normalice identificaciones (NIT/cédula) y alerte posibles duplicados al crear clientes o proveedores, **para** mantener una base maestra limpia y confiable.
- **Criterios de Aceptación:**
  - **Dado** un cliente existente con NIT `900123456-7`, **cuando** alguien intenta registrar `900.123.456-7`, **entonces** el sistema detecta la coincidencia, bloquea el duplicado y ofrece vincular o conciliar el registro existente.

### HU-010: Patrón Transactional Outbox y Publicación en RabbitMQ
- **Prioridad:** `P0` · **Sprint:** `3` · **Estimación:** `8 SP` · **Trazabilidad:** `DAT-010`, `RN-12`, `ADR-003`
- **Historia:** **Como** Desarrollador Backend, **quiero** que cada cambio relevante registre su evento en `outbox_events` dentro de la misma transacción SQL y se publique en RabbitMQ con DLQ, **para** garantizar cero pérdida de eventos ante caídas de red o sistemas externos.
- **Criterios de Aceptación:**
  - **Dado** que RabbitMQ está temporalmente caído al crear un lead, **cuando** se confirma la transacción en PostgreSQL, **entonces** el evento permanece en `outbox_events` y se publica automáticamente al restablecerse la cola sin duplicar la operación.

### HU-011: Conector Odoo Inicial en Modo Lectura Idempotente
- **Prioridad:** `P0` · **Sprint:** `3` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-027`, `DAT-010`, `DAT-011`, `P-01`
- **Historia:** **Como** Integration Owner, **quiero** sincronizar incrementalmente contactos, oportunidades y activos desde Odoo hacia la plataforma conservando su `external_id`, **para** consultar información actualizada sin duplicar registros.
- **Criterios de Aceptación:**
  - **Dado** un cambio en un cliente en Odoo, **cuando** corre la sincronización incremental, **entonces** se actualiza el índice en PostgreSQL con `source_system = ODOO` y `last_synced_at`.
  - **Dado** un evento repetido con el mismo `event_id`, **cuando** el conector lo recibe dos veces, **entonces** el segundo procesamiento se ignora de forma idempotente.

### HU-012: Importación Controlada de Datos Históricos con Validación
- **Prioridad:** `P1` · **Sprint:** `3` · **Estimación:** `5 SP` · **Trazabilidad:** `DAT-009`, `DAT-017`
- **Historia:** **Como** Data Steward, **quiero** subir archivos CSV/Excel a una vista previa de staging que valide formatos y descargue errores fila por fila, **para** migrar datos aprobados sin contaminar la base central.
- **Criterios de Aceptación:**
  - **Dado** un archivo con 5 filas inválidas, **cuando** se ejecuta la validación previa, **entonces** el sistema no inserta datos parciales y genera un reporte descargable indicando fila, columna y motivo del error.

---

## EP-03 — Motor BPMN, Bandeja de Tareas y Tiempo Real (Sprints 2–3)

### HU-013: Bandeja Unificada de Tareas y Aprobaciones BPMN
- **Prioridad:** `P0` · **Sprint:** `3` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-026`, `GER-006`, `RNF-003`
- **Historia:** **Como** Aprobador / Responsable de Proceso, **quiero** ver todas mis tareas y aprobaciones pendientes en una bandeja centralizada con fecha límite y prioridad, **para** gestionar decisiones sin revisar múltiples correos o chats.
- **Criterios de Aceptación:**
  - **Dado** que un flujo BPMN llega a una compuerta de aprobación, **cuando** se crea la tarea humana, **entonces** aparece en la bandeja del aprobador correspondiente en menos de 5 segundos vía WebSocket/SSE.

### HU-014: Temporizadores SLA y Escalamiento Automático
- **Prioridad:** `P1` · **Sprint:** `3` · **Estimación:** `5 SP` · **Trazabilidad:** `AUT-03`, `AUT-13`, `P01/P06/P08`
- **Historia:** **Como** Director de Proceso, **quiero** recibir alertas automáticas cuando una tarea o compromiso supere su SLA, **para** intervenir oportunamente y evitar incumplimientos con clientes o auditorías.
- **Criterios de Aceptación:**
  - **Dado** una tarea con fecha límite vencida, **cuando** dispara el `boundaryEvent` temporizador en BPMN, **entonces** el sistema envía notificación al responsable y al superior definido en la matriz y registra la evidencia en el historial.

### HU-015: Centro de Notificaciones en Tiempo Real
- **Prioridad:** `P0` · **Sprint:** `3` · **Estimación:** `5 SP` · **Trazabilidad:** `RNF-003`, `SP-02`
- **Historia:** **Como** Usuario de la Plataforma, **quiero** recibir alertas visuales instantáneas en el portal (y por correo/Teams según criticidad) cuando me asignan una tarea o vence un documento, **para** reaccionar en tiempo real.
- **Criterios de Aceptación:**
  - **Dado** un evento de asignación de orden o hallazgo crítico, **cuando** se publica el evento en RabbitMQ, **entonces** el usuario conectado recibe la notificación en su navegador en < 2–5 s y puede navegar directamente al registro.

---

## EP-04 — Gestión Comercial y Chatbot Público — MVP (Sprint 4)

### HU-016: Captura de Leads Web con Consentimiento Ley 1581
- **Prioridad:** `P0` · **Sprint:** `4` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-004`, `COM-002`, `COM-004`, `RN-02`, `P01`
- **Historia:** **Como** Prospecto en el sitio web, **quiero** enviar mi solicitud comercial aceptando la política de tratamiento de datos, **para** ser atendido rápidamente por un asesor de Advanced Gear.
- **Criterios de Aceptación:**
  - **Dado** un formulario web completado con casilla de consentimiento marcada, **cuando** se envía, **entonces** se registra el `Lead`, la evidencia en `consents`, se asigna un asesor comercial y se inicia `P01_Gestion_Comercial`.
  - **Dado** que el usuario no marca el consentimiento, **cuando** intenta enviar, **entonces** el sistema impide el registro para campañas comerciales y solicita autorización explícita.

### HU-017: Gestión de Pipeline de Oportunidades y Seguimientos
- **Prioridad:** `P0` · **Sprint:** `4` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-003`, `UC-005`, `COM-001`, `COM-005..007`, `COM-014`
- **Historia:** **Como** Asesor Comercial, **quiero** gestionar clientes, etapas de oportunidad, actividades y alertas de inactividad, **para** llevar control del embudo comercial sin depender de hojas de Excel.
- **Criterios de Aceptación:**
  - **Dado** una oportunidad sin actividad durante el tiempo SLA configurado, **cuando** se cumple el plazo, **entonces** el sistema genera una alerta automática al asesor (`AUT-03`).

### HU-018: Elaboración, Versionado y Aprobación de Propuestas
- **Prioridad:** `P1` · **Sprint:** `4` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-006`, `COM-008..010`, `COM-F-06`, `COM-F-11`, `P01`
- **Historia:** **Como** Asesor Comercial, **quiero** registrar propuestas técnicas y económicas versionadas y enviarlas a aprobación gerencial cuando superen el umbral, **para** asegurar control de márgenes y trazabilidad.
- **Criterios de Aceptación:**
  - **Dado** una propuesta cuyo monto supera el umbral de la matriz, **cuando** el asesor solicita envío, **entonces** el motor BPMN exige aprobación de Gerencia antes de marcarla como aprobada para envío al cliente.

### HU-019: Conversión de Oportunidad Ganada a Orden Operativa
- **Prioridad:** `P0` · **Sprint:** `4` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-007`, `COM-011`, `OPE-001`, `P01 → P02`
- **Historia:** **Como** Asesor Comercial, **quiero** registrar la orden/contrato del cliente y transferir automáticamente el requerimiento a Operaciones, **para** eliminar reprocesos y pérdida de información entre áreas.
- **Criterios de Aceptación:**
  - **Dado** una oportunidad marcada como ganada con soporte de contrato/OC del cliente, **cuando** se confirma la conversión, **entonces** se crea el tiquete (`COM-F-01`) y se inicia automáticamente una instancia de `P02_Gestion_Operativa`.

### HU-020: Chatbot Público de FAQ y Captación de Leads
- **Prioridad:** `P1` · **Sprint:** `4` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-023`, `IA-001`, `IA-007`, `IA-008`, `COM-016`
- **Historia:** **Como** Visitante externo, **quiero** consultar servicios de Advanced Gear por medio del chatbot público y ser transferido a un asesor si lo necesito, **para** resolver dudas 24/7 y cotizar rápidamente.
- **Criterios de Aceptación:**
  - **Dado** una consulta en el chatbot público, **cuando** el usuario pregunta por precios internos, clientes o empleados, **entonces** el chatbot responde que no tiene acceso a información interna (fuga = 0).
  - **Dado** un prospecto interesado en un servicio, **cuando** entrega sus datos y consentimiento, **entonces** el chatbot clasifica la intención, crea el lead y ofrece transferencia (handoff) a un asesor comercial.

---

## EP-05 — Gestión Operativa y Activos (Sprint 5)

### HU-021: Planificación de Orden de Servicio y Validación de Recursos
- **Prioridad:** `P0` · **Sprint:** `5` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-008`, `UC-009`, `OPE-001..006`, `RN-08`, `P02`
- **Historia:** **Como** Coordinador de Operaciones, **quiero** asignar personal y equipos a una orden validando automáticamente disponibilidad, competencias vigentes y calibración, **para** evitar despachos no conformes o conflictos de agenda.
- **Criterios de Aceptación:**
  - **Dado** un colaborador con certificación QHSE vencida o un equipo en mantenimiento, **cuando** se intenta asignar a la orden, **entonces** el sistema bloquea la asignación y muestra el motivo exacto.

### HU-022: Control Pre-Job y Movimientos de Materiales
- **Prioridad:** `P1` · **Sprint:** `5` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-010`, `OPE-007`, `OPE-008`, `OPE-010`, `OP-F-15/16`
- **Historia:** **Como** Supervisor de Campo, **quiero** diligenciar inspecciones previas, acta Pre-Job y salida de materiales desde un formulario responsive, **para** dejar trazabilidad antes de iniciar trabajos y conciliar inventario con Odoo.
- **Criterios de Aceptación:**
  - **Dado** una orden sin acta Pre-Job completada, **cuando** se intenta pasar a estado `EN_EJECUCION`, **entonces** la máquina de estados bloquea la transición (`RN-08`).

### HU-023: Registro de Ejecución, Evidencias y Mantenimiento de Activos
- **Prioridad:** `P1` · **Sprint:** `5` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-010`, `OPE-009`, `OPE-011`, `OPE-012`, `OP-F-05`, `OP-F-42`
- **Historia:** **Como** Personal de Campo / Activos, **quiero** registrar avances diarios, novedades, fotos y órdenes de mantenimiento post-operación, **para** mantener el historial completo del servicio y del equipo.
- **Criterios de Aceptación:**
  - **Dado** un equipo retornado con novedad técnica, **cuando** se registra la novedad en el retorno, **entonces** el activo cambia a estado `EN_MANTENIMIENTO` y queda no disponible para nuevas asignaciones hasta su liberación (`OP-F-42`).

### HU-024: Checklist Post-Job y Cierre Operativo para Facturación
- **Prioridad:** `P0` · **Sprint:** `5` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-011`, `OPE-013..015`, `RN-09`, `P02`
- **Historia:** **Como** Coordinador de Operaciones, **quiero** validar el checklist Post-Job completo antes de cerrar la orden, **para** notificar a Comercial y Finanzas que el servicio está listo para facturación con todos sus soportes.
- **Criterios de Aceptación:**
  - **Dado** que falta el informe `OP-F-05` o el retorno de materiales, **cuando** se intenta cerrar la orden, **entonces** el sistema impide el cierre indicando los ítems faltantes (`RN-09`).

---

## EP-06 — Compras y Gestión de Proveedores (Sprint 6)

### HU-025: Requisición de Compra y Comparativo de Cotizaciones
- **Prioridad:** `P1` · **Sprint:** `6` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-012`, `UC-013`, `COMPR-002..005`, `CP-F-07`, `P03`
- **Historia:** **Como** Analista de Compras, **quiero** recibir requisiciones estructuradas, solicitar cotizaciones y registrar el comparativo de selección (`CP-F-07`), **para** documentar objetivamente la elección del proveedor.
- **Criterios de Aceptación:**
  - **Dado** una requisición con al menos las cotizaciones mínimas según criticidad, **cuando** Compras selecciona un proveedor, **entonces** el sistema exige justificación conforme a `CP-F-07` antes de avanzar a aprobación.

### HU-026: Solicitud Automática y Auditoría Documental de Proveedores
- **Prioridad:** `P1` · **Sprint:** `6` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-014`, `COMPR-007..010`, `CP-F-03`, `CP-F-08`
- **Historia:** **Como** Responsable de Compras, **quiero** que el sistema solicite automáticamente documentos faltantes o próximos a vencer a los proveedores y permita revisarlos en el portal, **para** eliminar seguimientos manuales por correo y WhatsApp.
- **Criterios de Aceptación:**
  - **Dado** un documento de proveedor a 30 días de vencer, **cuando** se activa el temporizador diario, **entonces** el sistema envía notificación automática al proveedor con enlace seguro de carga y abre tarea de seguimiento.
  - **Dado** un documento rechazado por ilegible o vencido, **cuando** Compras registra el rechazo, **entonces** el proveedor recibe el motivo exacto para reenvío.

### HU-027: Aprobación y Emisión de Orden de Compra según Matriz
- **Prioridad:** `P0` · **Sprint:** `6` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-026`, `COMPR-011`, `RN-06`, `P03`
- **Historia:** **Como** Aprobador / Gerencia, **quiero** aprobar o rechazar órdenes de compra desde mi bandeja BPMN viendo el comparativo y la habilitación documental del proveedor, **para** garantizar segregación de funciones y control presupuestal.
- **Criterios de Aceptación:**
  - **Dado** una OC cuyo solicitante es el mismo aprobador, **cuando** entra al flujo, **entonces** el motor aplica segregación de funciones y asigna el siguiente aprobador autorizado.

### HU-028: Recepción e Inspección de Compra y Evaluación de Desempeño
- **Prioridad:** `P1` · **Sprint:** `6` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-013`, `COMPR-012..014`, `CP-F-06`, `CP-F-11`
- **Historia:** **Como** Solicitante / Compras, **quiero** registrar la conformidad de recepción y disparar automáticamente la evaluación del proveedor (`CP-F-11`), **para** mantener actualizado su puntaje histórico y detectar incumplimientos.
- **Criterios de Aceptación:**
  - **Dado** una recepción con no conformidad, **cuando** se registra el incumplimiento, **entonces** se actualiza el historial del proveedor y se ofrece derivar un hallazgo en `P06_QHSE_Hallazgos`.

---

## EP-07 — Talento Humano y QHSE / SGI (Sprint 7)

### HU-029: Expediente Documental y Formación de Colaboradores
- **Prioridad:** `P1` · **Sprint:** `7` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-021`, `TH-001..009`, `ADM-F-01`, `ADM-F-03`, `RN-03`, `P04`
- **Historia:** **Como** Responsable de Talento Humano, **quiero** gestionar el checklist documental (`ADM-F-03`), las capacitaciones (`ADM-F-01`) y las alertas de vencimiento sincronizando datos autorizados de Buk, **para** asegurar personal competente sin exponer datos sensibles.
- **Criterios de Aceptación:**
  - **Dado** una certificación laboral próxima a vencer, **cuando** se alcanza la ventana de alerta, **entonces** se notifica al colaborador y a Talento Humano, y se refleja el estado en la validación de Operaciones (`HU-021`).
  - **Dado** un dato médico o de nómina, **cuando** se configura el módulo, **entonces** permanece segregado fuera de consultas generales y fuera del alcance del chatbot.

### HU-030: Registro y Clasificación de Hallazgos e Incidentes QHSE
- **Prioridad:** `P0` · **Sprint:** `7` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-015`, `QHSE-004`, `QHSE-011`, `QHSE-F-11/13/84`, `P06`
- **Historia:** **Como** Colaborador o Responsable QHSE, **quiero** reportar hallazgos, incidentes o casi accidentes con evidencias y clasificación automática de severidad, **para** activar contención inmediata en casos críticos.
- **Criterios de Aceptación:**
  - **Dado** un incidente clasificado como `CRITICO`, **cuando** se guarda el reporte, **entonces** el proceso `P06` dispara inmediatamente alertas en tiempo real a QHSE y Gerencia.

### HU-031: Gestión de Acciones Correctivas y Verificación de Eficacia
- **Prioridad:** `P0` · **Sprint:** `7` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-016`, `QHSE-003`, `QHSE-005`, `QHSE-015`, `QHSE-016`, `RN-10`
- **Historia:** **Como** Responsable QHSE, **quiero** hacer seguimiento a acciones correctivas con alertas de vencimiento y exigir verificación formal de eficacia antes del cierre, **para** asegurar mejora continua real en el SGI.
- **Criterios de Aceptación:**
  - **Dado** una acción ejecutada pero evaluada como `NO_EFICAZ`, **cuando** QHSE registra el resultado, **entonces** el flujo reabre automáticamente el análisis de causa y plan de acción.

### HU-032: Gestión de Matriz de Riesgos, Auditorías y Requisitos Legales
- **Prioridad:** `P1` · **Sprint:** `7` · **Estimación:** `8 SP` · **Trazabilidad:** `QHSE-006..010`, `QHSE-013`
- **Historia:** **Como** Líder QHSE, **quiero** administrar la matriz de peligros/riesgos, matriz legal y cronograma de auditorías/inspecciones vinculados a hallazgos, **para** mantener el SGI integrado en un solo repositorio.
- **Criterios de Aceptación:**
  - **Dado** una auditoría o inspección con un ítem no conforme, **cuando** se cierra la lista de chequeo, **entonces** el sistema permite crear el hallazgo vinculado en `P06` con un clic.

---

## EP-08 — Administrativo-Financiero y Gestión Documental (Sprint 8)

### HU-033: Registro de Gastos, Gastos de Campo y Aprobación Financiera
- **Prioridad:** `P1` · **Sprint:** `8` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-020`, `ADM-001..007`, `ADM-F-21/22/30/32`, `P07`
- **Historia:** **Como** Responsable Administrativo-Financiero, **quiero** registrar gastos, cuentas por pagar y facturas emitidas vinculados a órdenes de servicio y centros de costo con aprobación por matriz, **para** controlar costos por operación y evitar pagos vencidos.
- **Criterios de Aceptación:**
  - **Dado** un gasto sin soporte adjunto o centro de costo, **cuando** se intenta enviar a aprobación, **entonces** el sistema rechaza el envío y solicita completar los soportes obligatorios.

### HU-034: Conciliación Financiera Selectiva con Odoo
- **Prioridad:** `P1` · **Sprint:** `8` · **Estimación:** `5 SP` · **Trazabilidad:** `ADM-008..010`, `RN-05`, `P-01`
- **Historia:** **Como** Líder Financiero, **quiero** consultar estados de facturación y pagos desde Odoo sin duplicar la contabilidad oficial, **para** conciliar información operativa y financiera en una misma vista.
- **Criterios de Aceptación:**
  - **Dado** una factura registrada en Odoo, **cuando** se consulta la orden de servicio en la plataforma, **entonces** se muestra la referencia y estado sincronizado de Odoo como solo lectura del libro oficial.

### HU-035: Control Documental, Versionado e Integración con SharePoint
- **Prioridad:** `P0` · **Sprint:** `8` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-017`, `DOC-001..012`, `P09`
- **Historia:** **Como** Responsable Documental, **quiero** gestionar aprobaciones, versiones, vigencias y permisos ACL de documentos manteniendo los binarios en SharePoint/OneDrive, **para** eliminar versiones duplicadas y controlar qué documentos son vigentes.
- **Criterios de Aceptación:**
  - **Dado** una nueva versión aprobada en `P09`, **cuando** se publica, **entonces** la versión anterior pasa a estado `OBSOLETO`, se notifica a los roles autorizados y se programa su actualización en el índice RAG.

---

## EP-09 — Indicadores BI, PQR y Gestión Gerencial (Sprint 9)

### HU-036: Fichas de Indicadores, Cálculo Automático y Alertas de Desviación
- **Prioridad:** `P0` · **Sprint:** `9` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-018`, `BI-001..012`, `QHSE-F-21`, `QHSE-F-71`, `P05`
- **Historia:** **Como** Dueño de Proceso / QHSE, **quiero** configurar indicadores con su fórmula, fuente, periodicidad y meta, y que el sistema los calcule automáticamente alertando desviaciones, **para** dejar de consolidar reportes manuales en Excel.
- **Criterios de Aceptación:**
  - **Dado** el cierre de un periodo mensual, **cuando** se ejecuta el cálculo de `P05`, **entonces** el tablero muestra el valor, la fórmula aplicada, la fuente (`AUTO` o `MANUAL`) y dispara solicitud de plan de acción si queda fuera de meta.

### HU-037: Gestión Integral de PQR con SLA y Encuestas de Satisfacción
- **Prioridad:** `P1` · **Sprint:** `9` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-022`, `PQR-001..008`, `P08`
- **Historia:** **Como** Responsable de Atención / Comercial, **quiero** radicar PQR con acuse automático, controlar su SLA, vincularlas a órdenes/hallazgos y medir satisfacción al cierre, **para** mejorar la respuesta al cliente y analizar causas recurrentes.
- **Criterios de Aceptación:**
  - **Dado** una PQR radicada por un cliente, **cuando** se registra, **entonces** el cliente recibe acuse con número de radicado y se inicia el temporizador SLA de `P08_PQR_Satisfaccion`.

### HU-038: Cuadro de Mando Gerencial y Seguimiento de Compromisos
- **Prioridad:** `P1` · **Sprint:** `9` · **Estimación:** `5 SP` · **Trazabilidad:** `UC-019`, `GER-001..008`, `P10`
- **Historia:** **Como** Gerente General, **quiero** visualizar en un solo panel ejecutivo los KPIs consolidados, procesos críticos, alertas y compromisos con fecha límite, **para** tomar decisiones oportunas basadas en datos confiables.
- **Criterios de Aceptación:**
  - **Dado** un compromiso registrado en revisión gerencial (`P10`), **cuando** se acerca su fecha límite sin cierre, **entonces** el sistema alerta al director responsable y lo destaca en el tablero gerencial.

---

## EP-10 — Asistente IA Interno, RAG y Acciones Controladas (Sprints 10–11)

### HU-039: Indexación Documental RAG en `pgvector` con Filtro ACL Previo
- **Prioridad:** `P0` · **Sprint:** `10` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-024`, `IA-005`, `IA-006`, `IA-012`, `DOC-012`
- **Historia:** **Como** Colaborador Autenticado, **quiero** hacer preguntas en lenguaje natural sobre procedimientos y políticas vigentes recibiendo respuestas con cita exacta del documento, **para** encontrar lineamientos en segundos sin riesgo de ver información no autorizada.
- **Criterios de Aceptación:**
  - **Dado** un documento `CONFIDENCIAL` restringido a Gerencia, **cuando** un colaborador sin ese rol pregunta por su contenido, **entonces** el filtro ACL previo a la búsqueda vectorial excluye esos fragmentos y la respuesta no revela ningún dato del documento.
  - **Dado** un procedimiento vigente autorizado, **cuando** el asistente responde, **entonces** incluye el código del documento, versión y fecha de vigencia.

### HU-040: Consultas Transaccionales en Vivo mediante Tools Backend
- **Prioridad:** `P1` · **Sprint:** `10` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-024`, `IA-004`, `IA-009`, `ADR-004`
- **Historia:** **Como** Coordinador o Directivo, **quiero** preguntar al asistente interno por el estado de órdenes de servicio, oportunidades, proveedores o KPIs en tiempo real, **para** obtener respuestas exactas consultando las APIs de negocio autorizadas.
- **Criterios de Aceptación:**
  - **Dado** una pregunta sobre la Orden de Servicio `#45`, **cuando** el orquestador resuelve la intención, **entonces** invoca la tool tipada del backend con el token del usuario (nunca SQL libre) y responde con los datos vivos actuales.

### HU-041: Ejecución de Acciones Asistidas con Confirmación Humana y Auditoría
- **Prioridad:** `P0` · **Sprint:** `11` · **Estimación:** `8 SP` · **Trazabilidad:** `UC-025`, `IA-009`, `IA-010`, `IA-011`, `RN-07`
- **Historia:** **Como** Colaborador Autenticado, **quiero** pedirle al asistente que prepare un borrador de hallazgo QHSE, requisición de compra o lead y ejecutarlo solo tras mi confirmación explícita, **para** ahorrar tiempo manteniendo control y trazabilidad.
- **Criterios de Aceptación:**
  - **Dado** que solicito crear un hallazgo QHSE desde el chat, **cuando** el asistente interpreta los datos, **entonces** muestra un resumen estructurado y espera mi confirmación explícita antes de invocar la API de escritura.
  - **Dado** que intento pedir al asistente que apruebe una orden de compra o un pago, **cuando** evalúa la política, **entonces** rechaza la aprobación directa y solo ofrece crear el borrador o derivar al flujo humano `UC-026`.

### HU-042: Evaluación Adversarial de IA, Cuotas y Canales Ampliados
- **Prioridad:** `P0` · **Sprint:** `11` · **Estimación:** `5 SP` · **Trazabilidad:** `IA-013`, `IA-014`, `IA-015`
- **Historia:** **Como** Responsable de Seguridad / TI, **quiero** monitorear el consumo de tokens, ejecutar pruebas adversariales (prompt injection y bypass ACL) y cambiar de proveedor LLM desde el AI Gateway si es necesario, **para** operar la IA de forma segura y financieramente predecible.
- **Criterios de Aceptación:**
  - **Dado** la suite de pruebas adversariales pre-release, **cuando** se ejecuta en CI/Staging, **entonces** se verifica `0` fugas de ACL, groundedness ≥ 95% y respeto estricto de cuotas configuradas por rol/canal.
