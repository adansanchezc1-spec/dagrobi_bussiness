# Documento 03. Ingeniería de procesos y BPMN
**Versión 1.0 · Borrador de modelado**

## 1. Principios de modelado
Los procesos se estructuran con el ciclo PHVA que Advanced Gear declara para sus procesos del SGI. Los modelos BPMN de esta entrega son modelos de referencia iniciales: describen secuencias y decisiones de alto nivel; no constituyen todavía procesos desplegables en producción. Antes de automatizar deben completarse roles exactos, formularios, variables, reglas, integraciones, temporizadores, manejo de errores, escalamiento, aprobaciones y evidencias.

## 2. Catálogo de procesos
| ID | Proceso | Evento inicial | Resultado |
|---|---|---|---|
| P01 | Gestión comercial | Lead/requerimiento | Oportunidad, propuesta y orden/servicio transferido |
| P02 | Gestión operativa | Requerimiento operativo aceptado | Servicio ejecutado, materiales conciliados y cierre |
| P03 | Compras y proveedores | Requisición | Compra recibida y proveedor evaluado |
| P04 | Talento humano | Alta/cambio/vencimiento | Expediente y competencias al día |
| P05 | Indicadores SGI | Periodo de medición | Indicadores calculados, alertas y planes |
| P06 | QHSE: hallazgos/incidentes | Reporte o auditoría | Investigación, acciones y verificación de eficacia |
| P07 | Administrativo-financiero | Gasto/factura/cuenta | Registro, aprobación y seguimiento |
| P08 | PQR y satisfacción | PQR/encuesta | Respuesta, cierre y análisis |
| P09 | Gestión documental | Documento nuevo/revisión | Documento aprobado y controlado |
| P10 | Gestión gerencial | Ciclo de planeación/revisión | Decisiones, compromisos y seguimiento |

## 3. Flujos principales
### P01 Comercial
Capturar lead → validar duplicado/consentimiento → asignar responsable → calificar oportunidad → preparar propuesta económica y técnica → revisión/aprobación cuando aplique → recibir orden/contrato del cliente → crear requerimiento operativo → registrar tiquete y documentos → solicitar inicio de facturación → encuesta/PQR → análisis post mortem.

### P02 Operaciones
Recibir requerimiento → revisar alcance y disponibilidad → asignar personal competente y herramientas → validar documentación/inspecciones → alistamiento y movimiento de salida → reunión pre-job → ejecución en campo → reunión post-job → movimiento de retorno → mantenimiento requerido → checklist post-job → cierre documental y notificación a Comercial/Finanzas.

### P03 Compras
Crear requisición → clasificar categoría/criticidad → solicitar cotizaciones → comparar → verificar proveedor y documentos → seleccionar → aprobar según matriz → emitir orden → recibir producto/servicio → inspeccionar → registrar no conformidad si aplica → evaluar proveedor.

### P04 Talento humano
Evento de ingreso/cambio/vencimiento → validar perfil → solicitar documentos → verificar checklist → registrar en Buk o sincronizar → asociar cargo/competencias → planificar formación → notificar vencimientos → revisión de cumplimiento.

### P05 Indicadores
Inicio de periodo → recopilar fuentes → validar calidad/completitud → calcular fórmula → comparar meta/umbrales → publicar tablero → notificar desviación → solicitar plan de acción → verificar cierre.

### P06 QHSE
Reporte/hallazgo/incidente → clasificar severidad y proceso → activar notificación/contención según protocolo → investigar → determinar causa → definir acción y responsable → aprobar si corresponde → ejecutar → verificar eficacia → cerrar y documentar lección aprendida.

### P07 Administrativo-financiero
Registro de gasto/factura/cuenta → validar soporte → clasificar periodo/centro de costo → aprobación según matriz → registrar/consultar en Odoo → seguimiento y conciliación → cierre de periodo.

### P08 PQR
Recepción → acuse → clasificar tipo/criticidad → asignar SLA y responsable → investigar con áreas → aprobar respuesta si aplica → comunicar → encuesta → cerrar y analizar recurrencia.

### P09 Documental
Crear/revisar → clasificar → asignar propietario → revisión técnica/QHSE → aprobación → publicar versión → notificar → controlar vigencia → revisar/retener/archivar.

### P10 Gerencial
Consolidar resultados → reunión/revisión por dirección → analizar desviaciones y riesgos → decidir/aprobar → asignar compromisos → seguimiento → cierre y actualización del plan.

## 4. Eventos, reglas y controles comunes
- Timer de vencimiento para tareas, documentos, capacitaciones y acciones.
- Escalamiento a responsable superior según matriz aprobada.
- Gateway de aprobación para montos, criticidad, riesgo y publicación documental.
- Mensajes de integración con correlation ID e idempotency key.
- Tareas humanas para validación, investigación y decisiones.
- Tareas de servicio para consultas, cálculos, notificaciones y sincronizaciones.
- Error boundary, reintentos y cola de fallos para integraciones.
- Auditoría de cambios de estado y aprobaciones.

## 5. Variables de proceso sugeridas
`processInstanceId`, `businessKey`, `sourceSystem`, `recordId`, `ownerUserId`, `ownerRole`, `dueAt`, `priority`, `classification`, `approvalStatus`, `evidenceIds`, `correlationId`, `integrationStatus`, `createdBy`, `updatedAt`.

## 6. Métricas de proceso
Tiempo total y por etapa, tiempo de espera, tareas vencidas, tasa de retrabajo, cumplimiento SLA, porcentaje de expedientes completos, excepciones, tasa de automatización, fallos de integración y satisfacción.

## 7. Validación antes de ejecución
Cada dueño de proceso debe aprobar: alcance, evento inicial/final, roles, RACI, reglas, excepciones, formularios, datos obligatorios, aprobaciones, SLA, notificaciones, retención, evidencias, KPI y pruebas UAT.
