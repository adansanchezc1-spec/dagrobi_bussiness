# Advanced Gear OFS S.A.S.
# Documento 01. Análisis de requerimientos y alcance
**Versión:** 1.0 · **Fecha:** diciembre de 2026 · **Estado:** borrador para validación con stakeholders

## 1. Propósito y enfoque
Definir los requerimientos de una plataforma corporativa que centralice la información necesaria para gestionar los procesos de Advanced Gear, automatice flujos de trabajo, integre las herramientas existentes, proporcione indicadores oportunos y habilite asistentes de IA con controles de acceso. Este documento es una línea base preliminar construida a partir de la respuesta empresarial y sus caracterizaciones; debe validarse mediante talleres, observación y aprobación formal de responsables.

Se distingue entre:
- **Hecho levantado:** aparece en la información entregada por Advanced Gear.
- **Propuesta de solución:** recomendación de diseño del equipo de proyecto.
- **Pendiente de validación:** requiere decisión, evidencia técnica o aprobación del dueño del proceso.

## 2. Objetivos del negocio
1. Disminuir la dispersión de información en Odoo, Microsoft 365, Buk, WhatsApp y archivos Excel/Word.
2. Asegurar trazabilidad de punta a punta desde el lead o requerimiento hasta la prestación del servicio, cierre documental y facturación.
3. Automatizar actividades repetitivas, vencimientos, aprobaciones, solicitudes documentales y notificaciones.
4. Consolidar indicadores por proceso con fuente, fórmula, periodicidad, meta, responsable y evidencia.
5. Mejorar la oportunidad de la información operativa mediante actualizaciones en tiempo real o casi real.
6. Facilitar consultas y tareas asistidas por IA sin exponer información fuera de los permisos del usuario.
7. Preservar la continuidad de los sistemas existentes y evitar reemplazos innecesarios.

## 3. Alcance funcional propuesto
### Incluido
- Plataforma web interna autenticada y portal/chat público de captación.
- Modelo de datos corporativo y catálogo de datos maestros.
- Integraciones graduales con Odoo, Microsoft 365/SharePoint, Buk y WhatsApp Business Platform, sujetas a disponibilidad de API, permisos y contratos.
- Módulos de Comercial, Operaciones, Compras, Talento Humano, QHSE/SGI, Indicadores, Administrativo-Financiero, Gestión Documental, PQR y Gestión Gerencial.
- Motor de workflows BPMN, notificaciones, bandejas de tareas, aprobaciones y auditoría.
- Asistente IA público e interno, inicialmente con consultas y luego acciones controladas.
- Tableros, alertas, trazabilidad y reportes.

### Fuera del alcance inicial, salvo aprobación expresa
- Sustituir completamente Odoo o Buk.
- Reemplazar la contabilidad oficial o el sistema de nómina.
- Tomar decisiones autónomas de contratación, pagos, aprobación de compras, evaluación de desempeño o decisiones QHSE críticas.
- Ejecutar acciones de campo o de seguridad física sin validación humana.
- Migrar indiscriminadamente todos los archivos históricos sin clasificación, depuración y reglas de retención.
- Entrenar modelos fundacionales propios.

## 4. Actores y perfiles
| Actor/rol | Necesidad principal | Acceso propuesto |
|---|---|---|
| Asamblea / Comité Directivo | Visión estratégica, riesgos y resultados | Lectura ejecutiva agregada |
| Dirección Ejecutiva | Aprobar planes, presupuestos y decisiones | Aprobación y consulta transversal |
| Directores y gerentes de proceso | Controlar su proceso y recursos | Gestión de su dominio |
| Coordinadores y líderes | Ejecutar, asignar y verificar tareas | Operación y seguimiento |
| Comercial | Clientes, leads, oportunidades, propuestas y PQR | Comercial y datos autorizados |
| Compras | Requisiciones, proveedores, cotizaciones y órdenes | Compras/proveedores |
| Operaciones y activos | Servicios, personal, herramientas, materiales y mantenimiento | Operaciones/activos |
| QHSE/SGI | Riesgos, auditorías, incidentes, acciones e indicadores | QHSE y consulta transversal autorizada |
| Talento Humano | Colaboradores, documentos, formación y vencimientos | Datos de RRHH restringidos |
| Finanzas/contabilidad | Gastos, CxP, facturación y conciliaciones | Finanzas restringidas |
| TI/administradores | Identidad, integraciones, configuración y soporte | Administración técnica segregada |
| Colaboradores de campo | Consultar tareas y diligenciar registros | Acceso móvil limitado por asignación |
| Clientes/proveedores | Captura de datos, envío de documentos y consulta autorizada | Portal externo segregado |
| Auditor/revisor | Evidencias y trazabilidad | Lectura temporal y controlada |

Los cargos exactos, suplencias, segregación de funciones y matriz de aprobación deben validarse con el organigrama vigente. El organigrama entregado se describe como estructura proyectada.

## 5. Requerimientos funcionales
### 5.1 Plataforma y datos
- **RF-DAT-01:** mantener identificadores canónicos para clientes, proveedores, colaboradores, activos, servicios, documentos y procesos.
- **RF-DAT-02:** registrar fuente de origen, propietario, fecha de actualización, estado de sincronización y calidad de cada dato integrado.
- **RF-DAT-03:** detectar posibles duplicados y permitir conciliación supervisada.
- **RF-DAT-04:** mantener historial de cambios, usuario/servicio responsable y motivo.
- **RF-DAT-05:** permitir importaciones controladas con validación, vista previa, errores descargables y reversión cuando sea viable.
- **RF-DAT-06:** ofrecer catálogo/diccionario de datos y reglas de calidad.
- **RF-DAT-07:** definir sistema de registro por entidad; no asumir que la nueva plataforma será dueña de todos los datos.

### 5.2 Comercial
- **RF-COM-01:** registrar leads provenientes de formularios web, redes y canales autorizados.
- **RF-COM-02:** asociar lead, cliente, contacto, oportunidad, actividad, propuesta y resultado.
- **RF-COM-03:** gestionar etapas, responsables, fechas, probabilidad, valor y próximos pasos.
- **RF-COM-04:** preparar y versionar propuestas técnicas/económicas usando COM-F-06 y COM-F-11.
- **RF-COM-05:** registrar tiquetes/solicitudes de servicio y enlazarlos con órdenes operativas.
- **RF-COM-06:** registrar encuestas COM-F-07/08 y consolidar satisfacción.
- **RF-COM-07:** gestionar PQR y reportes de falla/no conformidad con derivación a QHSE/Operaciones/Compras.
- **RF-COM-08:** permitir campañas solo a contactos con consentimiento verificable, exclusión y trazabilidad de baja.

### 5.3 Compras y proveedores
- **RF-COMPR-01:** crear requisiciones, especificaciones, centro de costo y solicitante.
- **RF-COMPR-02:** solicitar y comparar cotizaciones con trazabilidad.
- **RF-COMPR-03:** registrar selección y justificación según CP-F-07.
- **RF-COMPR-04:** recopilar documentos de proveedor/contratista, vigencias y evidencias.
- **RF-COMPR-05:** automatizar recordatorios y auditoría documental con reglas explícitas.
- **RF-COMPR-06:** generar flujo de aprobación de orden según umbrales y matriz aprobada.
- **RF-COMPR-07:** registrar recepción, incumplimientos, evaluación y reevaluación (CP-F-06/08/11).
- **RF-COMPR-08:** conservar comunicación y evidencias asociadas a la compra.

### 5.4 Operaciones y activos
- **RF-OPS-01:** recibir requerimientos desde Comercial y crear orden de servicio.
- **RF-OPS-02:** planificar cronograma, personal, competencias, herramientas y logística.
- **RF-OPS-03:** verificar precondiciones de personal, equipos, documentos y sitio.
- **RF-OPS-04:** diligenciar reunión pre-job/post-job, informes y actas.
- **RF-OPS-05:** registrar movimientos de materiales de entrada/salida y conciliarlos con Odoo.
- **RF-OPS-06:** registrar mantenimiento, inspección, calibración y estado de activos.
- **RF-OPS-07:** permitir captura móvil con modo de conectividad limitada y sincronización controlada (por validar).
- **RF-OPS-08:** controlar checklist post-job y cierre documental antes de completar una orden.
- **RF-OPS-09:** generar alertas de conflicto de asignación, vencimiento o falta de evidencia.

### 5.5 Talento Humano
- **RF-TH-01:** consultar o sincronizar ficha de colaborador desde Buk según ownership aprobado.
- **RF-TH-02:** gestionar checklist documental ADM-F-03 y vencimientos.
- **RF-TH-03:** relacionar cargo, competencias y matriz de capacitación ADM-F-01/QHSE-F-70.
- **RF-TH-04:** alertar vencimientos y brechas de formación.
- **RF-TH-05:** restringir datos de salud, biométricos, nómina y expedientes a roles autorizados.
- **RF-TH-06:** registrar evidencia de capacitación y seguimiento.

### 5.6 QHSE / SGI
- **RF-QHSE-01:** gestionar objetivos y metas QHSE-F-21 y fichas QHSE-F-71.
- **RF-QHSE-02:** gestionar matriz de peligros/riesgos, aspectos ambientales y matriz legal.
- **RF-QHSE-03:** planificar auditorías, inspecciones, programas y capacitaciones.
- **RF-QHSE-04:** registrar incidentes, casi accidentes y reportes QHSE-F-13/F-84.
- **RF-QHSE-05:** gestionar hallazgos, análisis, responsables, fechas, evidencias y eficacia de acciones QHSE-F-11.
- **RF-QHSE-06:** mantener caracterizaciones y documentos controlados.
- **RF-QHSE-07:** generar alertas por acción vencida, riesgo crítico, auditoría próxima o indicador fuera de meta.
- **RF-QHSE-08:** mantener PHVA y relación entre entrada, actividad, salida, proveedor y cliente del proceso.

### 5.7 Indicadores y gerencia
- **RF-BI-01:** definir para cada indicador fórmula, unidad, fuente, frecuencia, responsable, meta, umbrales y evidencia.
- **RF-BI-02:** automatizar captura/cálculo donde exista fuente confiable; marcar explícitamente los datos manuales.
- **RF-BI-03:** ofrecer tableros por rol, proceso y nivel gerencial.
- **RF-BI-04:** permitir análisis temporal, filtros, exportación autorizada y drill-down con permisos.
- **RF-BI-05:** notificar desviaciones y solicitar plan de acción.
- **RF-GER-01:** registrar actas, compromisos, decisiones, responsables y seguimiento.
- **RF-GER-02:** presentar cuadro de mando con indicadores, riesgos, aprobaciones y compromisos.

### 5.8 Administrativo-financiero
- **RF-FIN-01:** digitalizar/automatizar ADM-F-21, ADM-F-22, ADM-F-30 y ADM-F-32 según definición del proceso.
- **RF-FIN-02:** consultar datos contables y de facturación desde Odoo sin duplicar libros oficiales.
- **RF-FIN-03:** habilitar aprobaciones y alertas sobre gastos/cuentas por pagar según matriz autorizada.
- **RF-FIN-04:** mantener trazabilidad de soportes, responsable y periodo.
- **RF-FIN-05:** restringir importes, datos bancarios y reportes financieros.

### 5.9 Gestión documental y PQR
- **RF-DOC-01:** controlar metadatos, versión, estado, aprobación, vigencia, clasificación, propietario y retención.
- **RF-DOC-02:** integrar SharePoint/OneDrive como repositorio documental candidato, sujeto a validación.
- **RF-DOC-03:** permitir búsqueda por metadatos y contenido, respetando ACL.
- **RF-PQR-01:** recibir, clasificar, asignar, medir SLA, responder y cerrar PQR.
- **RF-PQR-02:** vincular PQR con cliente, servicio, oportunidad, hallazgo y acción correctiva.
- **RF-PQR-03:** medir tiempos, recurrencia, causas y satisfacción.

### 5.10 IA y canales
- **RF-IA-01:** ofrecer chatbot público para preguntas generales, captación y calificación inicial de leads.
- **RF-IA-02:** ofrecer asistente interno autenticado con respuestas fundamentadas en documentos y datos autorizados.
- **RF-IA-03:** consultar datos transaccionales mediante APIs de dominio, no mediante SQL libre generado por el modelo.
- **RF-IA-04:** ejecutar acciones solo mediante herramientas backend autorizadas, validadas y auditadas.
- **RF-IA-05:** solicitar confirmación humana para acciones sensibles, irreversibles o con impacto económico/operativo.
- **RF-IA-06:** transferir conversación a un humano y conservar contexto autorizado.
- **RF-IA-07:** citar documentos fuente cuando responda desde repositorios.
- **RF-IA-08:** registrar feedback, latencia, costo, uso de herramientas y resultados.
- **RF-IA-09:** separar conocimiento público, interno y confidencial; filtrar por ACL antes de recuperar contenido.

## 6. Requerimientos no funcionales
Los siguientes valores son objetivos iniciales propuestos, no SLA aprobados:
- **RNF-01 Disponibilidad:** objetivo inicial 99,5% mensual para servicios centrales, excluyendo mantenimientos acordados.
- **RNF-02 Tiempo real:** cambios operativos críticos visibles normalmente en menos de 5 segundos dentro de la plataforma; sincronizaciones externas según límites de API y colas.
- **RNF-03 Rendimiento:** p95 inferior a 2 segundos para consultas comunes y p95 inferior a 5 segundos para operaciones de negocio típicas, sujeto a carga y datos.
- **RNF-04 Seguridad:** MFA para perfiles privilegiados, RBAC/ABAC, cifrado en tránsito y reposo, gestión de secretos y segregación de ambientes.
- **RNF-05 Auditoría:** trazabilidad de accesos, cambios, aprobaciones, exportaciones y llamadas IA relevantes.
- **RNF-06 Escalabilidad:** capacidad de escalar horizontalmente servicios stateless y consumidores de eventos.
- **RNF-07 Respaldo/DR:** backups automáticos, pruebas de restauración; RPO/RTO por acordar con dirección.
- **RNF-08 Usabilidad:** interfaz responsive, flujos simples, accesibilidad objetivo WCAG 2.2 AA donde aplique.
- **RNF-09 Mantenibilidad:** módulos desacoplados, contratos API versionados, migraciones de base de datos y pruebas automatizadas.
- **RNF-10 Observabilidad:** logs estructurados, métricas, trazas distribuidas y alertas.
- **RNF-11 Privacidad:** minimización, finalidad, retención, derechos del titular y controles sobre datos sensibles.
- **RNF-12 Portabilidad:** contenedores, infraestructura declarativa y exportación de datos en formatos interoperables.

## 7. Fuentes, sistemas y ownership
| Dominio | Sistema actual declarado | Propuesta inicial de registro maestro | Validación requerida |
|---|---|---|---|
| Contactos/clientes | Odoo | Odoo inicialmente; plataforma mantiene índice y relaciones | Campos, duplicados, API, reglas de edición |
| CRM/oportunidades/ventas | Odoo | Odoo inicialmente | Versión, módulos, permisos y eventos |
| Inventario/traslados/mantenimiento | Odoo | Odoo inicialmente | API, estados y granularidad |
| Contabilidad/pagos/facturación | Odoo | Odoo como libro/registro oficial | Límites de consulta/escritura |
| Colaboradores | Buk | Buk inicialmente | API, alcance de datos y consentimiento |
| Correo/calendario/Teams | Microsoft 365 | Microsoft 365 | Graph, scopes y tenant |
| Documentos | SharePoint/OneDrive y archivos | Repositorio definido tras inventario; SharePoint candidato | Estructura, permisos, retención |
| Mensajería | WhatsApp | Proveedor oficial y plataforma como registro de conversación de negocio | Business Account, opt-in, plantillas, webhooks |
| Formatos Excel/Word | Archivos | Migración gradual a formularios estructurados | Catálogo, versiones y formularios vigentes |
| Datos consolidados | Nueva plataforma | PostgreSQL central para dominios propios y vistas integradas | Modelo canónico y responsabilidades |

**Principio:** centralizar no significa copiar todo ni reemplazar todos los sistemas. Cada entidad debe tener un único sistema de registro acordado; los demás consumen vistas o réplicas con sincronización y resolución de conflictos definida.

## 8. Reglas de negocio y políticas
1. La clasificación oficial entregada usa **Pública, Uso interno y Confidencial** (ADM-PO-03). La equivalencia “privado/sensible” del formulario debe normalizarse con el responsable de seguridad.
2. Los envíos masivos se limitan a contactos con autorización verificable conforme a Ley 1581 de 2012 y política CP-PO-01.
3. Los datos sensibles requieren autorización expresa cuando corresponda y controles reforzados.
4. Credenciales, tokens y secretos nunca se almacenan en documentos, prompts, logs o repositorios de código.
5. Las propuestas, órdenes, aprobaciones y pagos respetan segregación de funciones y matriz de autoridad aprobada.
6. El chatbot no constituye aprobación ni modifica registros críticos sin autorización.
7. La operación no se considera cerrada hasta completar evidencias y checklist definidos por el proceso.
8. Todo indicador debe tener fórmula, dueño, periodicidad, fuente y regla para datos faltantes.
9. Los cambios a formatos controlados requieren versionado y aprobación QHSE/documental.
10. Las integraciones deben ser idempotentes y registrar fallos/reintentos.

## 9. Priorización MoSCoW
**Must:** identidad y permisos; modelo canónico; auditoría; integración inicial Odoo; maestros; CRM/leads; workflows base; compras/documentos; operaciones/activos; QHSE y acciones; indicadores prioritarios; backups y observabilidad.

**Should:** integración M365/Buk; portal de proveedores; captura móvil; PQR; asistente interno RAG; realtime avanzado; sincronización bidireccional selectiva.

**Could:** IA para análisis de tendencias, clasificación avanzada, extracción OCR masiva, automatización social multicanal ampliada.

**Won't (primera entrega):** reemplazo total de ERP/HRIS, decisiones autónomas críticas, migración indiscriminada de históricos, modelos IA propios.

## 10. BANT preliminar
- **Need:** alto y documentado: centralización, automatización, indicadores, canales IA y oportunidad de datos.
- **Authority:** responsables de proceso identificados en caracterizaciones; sponsor, aprobadores presupuestales y comité de decisión deben confirmarse.
- **Budget:** no informado; requiere estimación por escenarios de infraestructura, licencias, integraciones, desarrollo y soporte.
- **Timeline:** no existe fecha contractual confirmada; el roadmap de 26 semanas es estimación de planificación, no compromiso.

## 11. Criterios de aceptación globales
- Cada dato integrado identifica sistema fuente y política de sincronización.
- Los roles solo ven datos y acciones autorizadas.
- Los flujos principales conservan historial y evidencia.
- Los eventos duplicados no generan transacciones duplicadas.
- Los tableros muestran fórmula, periodo, fuente y fecha de actualización.
- Los cambios críticos aparecen en la interfaz dentro del objetivo de tiempo real acordado.
- El asistente IA no devuelve información fuera de ACL y no ejecuta acciones críticas sin confirmación.
- Se restaura una copia de seguridad en un ensayo documentado.
- UAT aprobada por dueños de proceso.

## 12. Pendientes de descubrimiento
1. Validar organigrama vigente y cargos efectivamente ocupados.
2. Obtener versiones vigentes y archivos originales de formatos priorizados.
3. Definir matriz de aprobación y límites monetarios.
4. Identificar versión, hosting y módulos Odoo; APIs, webhooks y límites.
5. Confirmar APIs, scopes y plan de Buk.
6. Confirmar tenant y permisos Microsoft Graph.
7. Confirmar WhatsApp Business Platform, proveedor, opt-in, plantillas y webhooks.
8. Inventariar SharePoint/OneDrive, permisos y retención.
9. Definir volúmenes: usuarios, registros, archivos, mensajes, transacciones y concurrencia.
10. Aprobar RPO/RTO, disponibilidad, residencia de datos y presupuesto.
11. Definir indicadores prioritarios y fórmulas oficiales.
12. Validar requerimientos móviles/offline y conectividad de campo.
