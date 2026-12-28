# Especificación de Requerimientos de Software (SRS) — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 (Base de trabajo para validación) |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN` |
| **Skill Activa** | `01-requirements` (Análisis de Requerimientos) |
| **Estándar de Referencia** | ISO/IEC/IEEE 29148 · SWEBOK Cap. 1 · DAMA-DMBOK |
| **Estado** | Borrador preliminar de ingeniería — pendiente de validación con stakeholders |

> [!IMPORTANT]
> **Distinción de madurez:** Esta especificación diferencia explícitamente entre:
> - **Hecho levantado:** información suministrada por Advanced Gear (herramientas, formatos, caracterizaciones PHVA, políticas).
> - **Propuesta de solución:** recomendación de ingeniería del proyecto.
> - **Pendiente de validación (`P-01` a `P-14`):** elementos que dependen de entrevistas, políticas internas, versiones de software, permisos o aprobaciones y **no se asumen como confirmados**.

---

## 1. Definición del Problema y Solución Propuesta

### 1.1 Situación Actual (Hechos Levantados)
Advanced Gear dispone de herramientas funcionales para diversas actividades operativas y administrativas:
- **Odoo:** contactos, CRM, ventas, alquileres, inventario, traslados, mantenimiento, pagos e ingresos.
- **Microsoft 365:** Outlook, Teams, OneDrive y SharePoint.
- **Buk:** procesos de talento humano.
- **WhatsApp:** comunicación con clientes, proveedores y colaboradores.
- **Excel y Word:** registros, formatos controlados, matrices, reportes e indicadores.
- **Canva y herramientas web:** comunicación, contenido y material comercial.

El problema central **no es la ausencia de herramientas**, sino la **fragmentación de información, procesos y responsabilidades** entre ellas, lo que genera:
1. Información duplicada entre archivos y sistemas.
2. Múltiples versiones de un mismo documento.
3. Dificultad para conocer el estado real de un proceso de punta a punta.
4. Seguimientos manuales de vencimientos y compromisos.
5. Captura repetida de datos y dependencia de personas para recordar tareas.
6. Elaboración manual de indicadores e informes.
7. Falta de trazabilidad completa desde la solicitud inicial hasta el cierre y facturación.

### 1.2 Problema Central
Advanced Gear necesita integrar sus fuentes de información y procesos empresariales en un ecosistema centralizado que permita **controlar, automatizar, consultar y analizar** las operaciones de la organización bajo el principio de **registro único y fuente oficial**.

### 1.3 Solución Propuesta
Desarrollar una **plataforma empresarial integrada** que actúe como capa de integración, gestión, automatización y analítica sobre los sistemas existentes (sin reemplazar prematuramente Odoo ni Buk), compuesta por:
- Base de datos empresarial central y modelo de datos unificado.
- 10 módulos funcionales por dominio + 3 capacidades transversales (Centralización de Datos, IA y Notificaciones/Gobierno).
- Motor de automatización de procesos BPMN 2.0.
- Conectores de integración controlados con Odoo, Microsoft 365, Buk, WhatsApp y canales web.
- Sistema de indicadores y Business Intelligence (BI).
- Asistente de IA interno autenticado y chatbot público con RAG y herramientas autorizadas.
- Capa transversal de seguridad, auditoría y gobierno de datos.

### 1.4 Alcance (Incluido vs. Fuera del Alcance Inicial)

| Incluido en el alcance propuesto | Fuera del alcance inicial (salvo aprobación expresa) |
|---|---|
| Portal web interno autenticado y portal/chat público de captación | Sustituir completamente Odoo o Buk |
| Modelo de datos corporativo, catálogo de datos maestros y matriz de autoridad | Reemplazar la contabilidad oficial o el sistema de nómina |
| Integraciones graduales (Odoo, M365/SharePoint, Buk, WhatsApp) sujetas a validación de API | Decisiones autónomas de IA sobre pagos, contratación, compras o cierres QHSE críticos |
| 10 módulos funcionales (`M01`–`M10`) + motor BPMN + centro de notificaciones | Acciones de campo o seguridad física sin validación humana |
| Asistente IA público e interno con ACL y confirmación humana | Migración indiscriminada de históricos sin clasificación ni retención |
| Dashboards, indicadores, alertas, auditoría y trazabilidad | Entrenamiento de modelos fundacionales propios |

---

## 2. Objetivos Generales

| ID | Objetivo | Resultado Esperado |
|---|---|---|
| **OBJ-01** | Centralizar datos | Información empresarial integrada, consistente y con fuente oficial definida. |
| **OBJ-02** | Estandarizar procesos | 10 procesos corporativos documentados, modelados en BPMN y controlados. |
| **OBJ-03** | Automatizar actividades | Reducción de tareas manuales, repetitivas y recordatorios dependientes de personas. |
| **OBJ-04** | Mejorar trazabilidad | Seguimiento completo de responsables, estados, tiempos y evidencias. |
| **OBJ-05** | Controlar indicadores | Mediciones reproducibles, dashboards actualizados y alertas de desviación. |
| **OBJ-06** | Integrar herramientas | Intercambio controlado, idempotente y monitoreado con sistemas actuales. |
| **OBJ-07** | Incorporar IA | Consultas y acciones asistidas en lenguaje natural con respeto estricto a permisos. |
| **OBJ-08** | Fortalecer seguridad | Acceso centralizado (RBAC/ABAC), clasificación de datos y auditoría inmutable. |
| **OBJ-09** | Facilitar decisiones | Información oportuna y confiable para la gerencia y directores de proceso. |

---

## 3. Dominios y Módulos Funcionales

| Código | Módulo | Propósito | Proceso BPMN Asociado |
|---|---|---|---|
| **M01** | Comercial | Clientes, leads, oportunidades, propuestas, tiquetes y seguimiento. | `P01_Gestion_Comercial` |
| **M02** | Operaciones | Órdenes de servicio, planificación, recursos, activos, ejecución, mantenimiento y cierre. | `P02_Gestion_Operativa` |
| **M03** | Compras y Proveedores | Requisiciones, proveedores, cotizaciones, selección, documentación, OC y evaluación. | `P03_Compras_Proveedores` |
| **M04** | Talento Humano | Colaboradores (datos mínimos autorizados), hojas de vida, formación y vencimientos. | `P04_Talento_Humano` |
| **M05** | QHSE / SGI | Objetivos, riesgos, matriz legal, incidentes, hallazgos, auditorías y acciones correctivas. | `P06_QHSE_Hallazgos` |
| **M06** | Indicadores y BI | Metas, fórmulas, periodicidad, mediciones, dashboards y alertas de desviación. | `P05_Indicadores_SGI` |
| **M07** | Administrativo-Financiero | Gastos administrativos/campo, cuentas por pagar, facturas emitidas y aprobaciones. | `P07_Administrativo_Financiero` |
| **M08** | Gestión Documental | Documentos, metadatos, versiones, vigencias, aprobaciones y repositorio integrado. | `P09_Gestion_Documental` |
| **M09** | PQR y Satisfacción | Peticiones, quejas, reclamos, SLA, respuestas y encuestas de satisfacción. | `P08_PQR_Satisfaccion` |
| **M10** | Gestión Gerencial | Consolidación ejecutiva, compromisos, aprobaciones estratégicas y toma de decisiones. | `P10_Gestion_Gerencial` |
| **T01** | Centralización y Gobierno de Datos | Datos maestros, integraciones, calidad, sincronización y catálogo corporativo. | Transversal |
| **T02** | Inteligencia Artificial | Chatbot público, asistente interno autenticado, RAG documental y tools controladas. | Transversal |
| **T03** | Notificaciones, BPM y Auditoría | Motor de procesos, bandejas de tareas, escalamientos, alertas y trazabilidad. | Transversal |

---

## 4. Actores y Stakeholders

> [!NOTE]
> Los cargos exactos, suplencias, segregación de funciones y matriz de aprobación deben validarse contra el organigrama vigente (`P-08`, `P-09`).

| Actor / Rol | Responsabilidad Principal en la Plataforma | Nivel de Acceso Propuesto |
|---|---|---|
| **Asamblea / Comité Directivo** | Visión estratégica, riesgos y resultados consolidados | Lectura ejecutiva agregada |
| **Gerencia / Dirección Ejecutiva** | Consulta de resultados, aprobaciones estratégicas y decisiones | Aprobación y consulta transversal |
| **Administrador del Sistema (TI)** | Configuración, usuarios, roles, permisos, integraciones y soporte | Administración técnica segregada |
| **Gestión Comercial** | Clientes, leads, oportunidades, propuestas, tiquetes y seguimiento | Dominio comercial y consulta autorizada |
| **Compras** | Proveedores, requisiciones, cotizaciones, selección y órdenes de compra | Dominio compras y proveedores |
| **Operaciones y Activos** | Órdenes de servicio, cuadrillas, herramientas, materiales, mantenimiento y cierre | Dominio operaciones y activos |
| **Talento Humano** | Colaboradores, documentos laborales, competencias y formación | Datos RRHH restringidos |
| **QHSE / SGI** | Riesgos, matriz legal, auditorías, incidentes, hallazgos, acciones e indicadores | QHSE y consulta transversal autorizada |
| **Administración y Finanzas** | Gastos, cuentas por pagar, facturación y conciliaciones | Datos financieros restringidos |
| **Responsable Documental** | Control de documentos, versiones, vigencias y aprobaciones | Gestión documental y metadatos |
| **Colaborador / Personal de Campo** | Consulta de tareas, solicitudes, capacitación y registros autorizados | Acceso web/móvil limitado por asignación |
| **Cliente** | Consulta de información pública, solicitudes, PQR y encuestas | Portal/chat externo segregado |
| **Proveedor** | Entrega de documentos, cotizaciones y seguimiento de solicitudes | Portal externo segregado |
| **Auditor / Revisor** | Consulta de evidencias y trazabilidad del SGI | Lectura temporal y controlada |
| **Asistente IA** | Interfaz conversacional asistida | **Sin privilegios propios:** hereda estrictamente identidad, permisos y contexto del usuario o canal |

---

## 5. Requerimientos Funcionales Detallados

**Escala de Prioridades:** `P0` = Fundacional / indispensable para la base · `P1` = Necesario para primera versión funcional · `P2` = Ampliación o mejora posterior.

### 5.1 Centralización de Datos (`P0 — Fundacional`)
| ID | Requerimiento | Prioridad |
|---|---|---|
| **DAT-001** | Disponer de una base de datos empresarial central (PostgreSQL). | P0 |
| **DAT-002** | Mantener un catálogo de entidades y datos maestros con identificadores canónicos. | P0 |
| **DAT-003** | Identificar registros duplicados y permitir conciliación supervisada. | P0 |
| **DAT-004** | Relacionar clientes, proveedores, colaboradores, documentos, procesos y operaciones. | P0 |
| **DAT-005** | Asignar un identificador único y estable (UUID) a cada registro. | P0 |
| **DAT-006** | Registrar sistema fuente, fecha de creación, última actualización y estado de sincronización. | P0 |
| **DAT-007** | Definir explícitamente la fuente oficial (System of Record) de cada dato. | P0 |
| **DAT-008** | Mantener trazabilidad e historial de cambios relevantes (usuario, fecha, motivo). | P0 |
| **DAT-009** | Soportar importación y exportación controlada con validación previa y reporte de errores. | P1 |
| **DAT-010** | Integrar información proveniente de sistemas externos (Odoo, M365, Buk, WhatsApp). | P0 |
| **DAT-011** | Permitir sincronización incremental (webhooks/eventos o polling controlado). | P1 |
| **DAT-012** | Detectar y gestionar conflictos de sincronización con reglas explícitas por entidad. | P1 |
| **DAT-013** | Clasificar y tratar datos según nivel: Pública, Uso Interno, Confidencial y Sensible. | P0 |
| **DAT-014** | Aplicar permisos de acceso por entidad, registro y atributo (RBAC/ABAC). | P0 |
| **DAT-015** | Permitir consultar información relacionada de forma transversal entre módulos. | P0 |
| **DAT-016** | Conservar historial de registros y estados cuando lo exija el negocio o auditoría. | P1 |
| **DAT-017** | Ofrecer mecanismos y reglas automáticas de calidad y validación de datos. | P1 |
| **DAT-018** | Gestionar reglas de retención, archivo y disposición documental. | P1 |
| **DAT-019** | Disponer de respaldos automatizados y pruebas periódicas de recuperación. | P0 |
| **DAT-020** | Proveer datos confiables, normalizados y reproducibles para indicadores y BI. | P1 |

### 5.2 Módulo Comercial (`M01`)
*Formatos asociados:* `COM-F-01` (Tiquete), `COM-F-02` (Clientes), `COM-F-06` (Propuesta económica), `COM-F-07 / COM-F-08` (Encuestas), `COM-F-11` (Propuesta técnica), `COM-F-12` (Oportunidades).

| ID | Requerimiento | Prioridad |
|---|---|---|
| **COM-001** | Registrar clientes y prospectos con validación de duplicados y consentimiento. | P0 |
| **COM-002** | Capturar leads automáticamente desde formularios web. | P1 |
| **COM-003** | Integrar canales digitales autorizados (WhatsApp, redes sociales con API oficial). | P1 |
| **COM-004** | Registrar origen, canal y campaña de cada lead. | P1 |
| **COM-005** | Clasificar oportunidades comerciales por etapa, probabilidad, valor y servicio. | P0 |
| **COM-006** | Asignar responsables comerciales de forma manual o por reglas automáticas. | P1 |
| **COM-007** | Gestionar actividades, bitácoras y seguimientos comerciales. | P1 |
| **COM-008** | Registrar y versionar propuestas técnicas (`COM-F-11`) y económicas (`COM-F-06`). | P1 |
| **COM-009** | Gestionar estados y flujos de aprobación de propuestas según matriz. | P1 |
| **COM-010** | Relacionar propuestas con clientes, oportunidades y órdenes resultantes. | P0 |
| **COM-011** | Gestionar tiquetes (`COM-F-01`) y solicitudes comerciales vinculadas a Operaciones. | P1 |
| **COM-012** | Registrar encuestas de satisfacción (`COM-F-07 / COM-F-08`). | P1 |
| **COM-013** | Registrar y derivar PQR y reportes de inconformidad comercial. | P1 |
| **COM-014** | Generar alertas automáticas por oportunidades sin seguimiento o próximas a vencer. | P1 |
| **COM-015** | Medir conversión, ventas, pipeline y tiempos de respuesta comerciales. | P1 |
| **COM-016** | Permitir asistencia IA para capturar, clasificar y resumir prospectos. | P1 |

### 5.3 Módulo de Compras y Proveedores (`M03`)
*Formatos asociados:* `CP-F-03` (Proveedores), `CP-F-06` (Evaluación), `CP-F-07` (Criterios de selección), `CP-F-08` (Auditoría de proveedores), `CP-F-11` (Desempeño).

| ID | Requerimiento | Prioridad |
|---|---|---|
| **COMPR-001** | Registrar proveedores y contratistas con datos maestros y clasificación de criticidad. | P0 |
| **COMPR-002** | Registrar requisiciones de compra con especificaciones, centro de costo y solicitante. | P1 |
| **COMPR-003** | Solicitar cotizaciones (RFQ) con trazabilidad de envíos y respuestas. | P1 |
| **COMPR-004** | Comparar ofertas recibidas en matriz estructurada. | P1 |
| **COMPR-005** | Aplicar criterios de selección y justificación (`CP-F-07`). | P1 |
| **COMPR-006** | Gestionar evaluación y reevaluación de proveedores (`CP-F-06`). | P1 |
| **COMPR-007** | Solicitar documentos automáticamente al registrar proveedor o ante vencimiento próximo. | P1 |
| **COMPR-008** | Validar documentos entregados, legibilidad y fechas de vigencia. | P1 |
| **COMPR-009** | Gestionar auditorías documentales de proveedores (`CP-F-08`). | P1 |
| **COMPR-010** | Generar alertas y escalamientos por incumplimientos o documentos vencidos. | P1 |
| **COMPR-011** | Gestionar órdenes de compra con aprobaciones según matriz de autoridad. | P1 |
| **COMPR-012** | Registrar recepción e inspección de productos o servicios. | P1 |
| **COMPR-013** | Evaluar desempeño del proveedor post-entrega (`CP-F-11`). | P1 |
| **COMPR-014** | Consultar historial integral de compras, documentos y evaluaciones por proveedor. | P1 |

### 5.4 Módulo de Operaciones (`M02`)
*Formatos asociados:* `OP-F-05` (Informe de operaciones), `OP-F-15 / OP-F-16` (Movimientos de materiales), `OP-F-42` (Mantenimiento).

| ID | Requerimiento | Prioridad |
|---|---|---|
| **OPE-001** | Registrar solicitudes y órdenes de servicio derivadas de Comercial. | P0 |
| **OPE-002** | Relacionar cada orden de servicio con el cliente, contrato y tipo de servicio. | P0 |
| **OPE-003** | Planificar cronograma y actividades operativas. | P1 |
| **OPE-004** | Asignar personal verificando competencias y vigencia documental. | P1 |
| **OPE-005** | Asignar equipos, activos y herramientas requeridos. | P1 |
| **OPE-006** | Verificar disponibilidad de recursos y alertar conflictos de asignación. | P1 |
| **OPE-007** | Registrar inspecciones previas y validaciones pre-despacho. | P1 |
| **OPE-008** | Gestionar actas de reuniones pre-job y post-job. | P1 |
| **OPE-009** | Registrar ejecución de trabajos en campo e informe de operaciones (`OP-F-05`). | P1 |
| **OPE-010** | Registrar movimientos de entrada/salida de materiales (`OP-F-15 / OP-F-16`) y conciliar con Odoo. | P1 |
| **OPE-011** | Gestionar mantenimiento preventivo/correctivo y calibración de activos (`OP-F-42`). | P1 |
| **OPE-012** | Registrar novedades, incidencias y evidencias fotográficas/documentales. | P1 |
| **OPE-013** | Gestionar checklist post-job y cierre operativo obligatorio antes de facturar. | P1 |
| **OPE-014** | Relacionar todos los documentos de ejecución al expediente de la orden. | P1 |
| **OPE-015** | Consultar historial completo de operaciones por cliente, activo o personal. | P1 |
| **OPE-016** | Generar alertas por actividades pendientes, vencimientos o falta de evidencias. | P1 |

### 5.5 Módulo de Talento Humano (`M04`)
*Formatos asociados:* `ADM-F-01` (Capacitación y formación), `ADM-F-03` (Hoja de vida / checklist documental).
> [!CAUTION]
> La información médica, de salud ocupacional, biométrica y de nómina tiene **controles de privacidad reforzados** y queda **estrictamente excluida** de consulta general mediante el chatbot.

| ID | Requerimiento | Prioridad |
|---|---|---|
| **TH-001** | Registrar y consultar colaboradores con datos básicos autorizados. | P0 |
| **TH-002** | Gestionar hojas de vida y perfiles de cargo (`ADM-F-03`). | P1 |
| **TH-003** | Controlar checklist documental de colaboradores. | P1 |
| **TH-004** | Gestionar vigencias y vencimientos de documentos laborales y certificaciones. | P1 |
| **TH-005** | Registrar programas y ejecuciones de capacitación (`ADM-F-01 / QHSE-F-70`). | P1 |
| **TH-006** | Hacer seguimiento al cumplimiento de formación y brechas de competencia. | P1 |
| **TH-007** | Gestionar evidencias y certificados de capacitación. | P1 |
| **TH-008** | Generar alertas automáticas por documentación pendiente o próxima a vencer. | P1 |
| **TH-009** | Restringir consulta de expedientes según rol y clasificación de datos. | P0 |
| **TH-010** | Integrarse con Buk previa validación de plan, API, scopes y autorización (`P-02`). | P1 |

### 5.6 Módulo QHSE / SGI (`M05`)
*Formatos asociados:* `QHSE-F-11`, `F-13`, `F-19`, `F-21`, `F-22`, `F-63`, `F-70`, `F-71`, `F-72`, `F-73`, `F-82`, `F-84`, `F-85` (cotejar versiones vigentes en `P-10`).

| ID | Requerimiento | Prioridad |
|---|---|---|
| **QHSE-001** | Gestionar matriz de objetivos y metas (`QHSE-F-21`). | P1 |
| **QHSE-002** | Gestionar indicadores del SGI (`QHSE-F-71`). | P1 |
| **QHSE-003** | Gestionar planes de acción y seguimiento por responsable. | P1 |
| **QHSE-004** | Registrar hallazgos de auditorías, inspecciones o PQR (`QHSE-F-11`). | P1 |
| **QHSE-005** | Gestionar acciones correctivas, preventivas y verificación de eficacia. | P1 |
| **QHSE-006** | Administrar planificación, ejecución e informes de auditorías internas/externas. | P1 |
| **QHSE-007** | Gestionar matriz de peligros, riesgos y aspectos ambientales. | P1 |
| **QHSE-008** | Gestionar matriz de requisitos legales y evaluación de cumplimiento. | P1 |
| **QHSE-009** | Gestionar capacitaciones QHSE vinculadas a Talento Humano (`QHSE-F-70`). | P1 |
| **QHSE-010** | Gestionar programas y planes del SGI bajo enfoque PHVA. | P1 |
| **QHSE-011** | Registrar incidentes, accidentes y casi accidentes (`QHSE-F-13 / F-84`). | P1 |
| **QHSE-012** | Gestionar protocolos y registros de emergencias y simulacros. | P2 |
| **QHSE-013** | Registrar inspecciones de seguridad, equipos y sitios. | P1 |
| **QHSE-014** | Controlar caracterizaciones y documentación del sistema de gestión. | P1 |
| **QHSE-015** | Medir porcentaje de cumplimiento y cierre eficaz de acciones. | P1 |
| **QHSE-016** | Generar alertas y escalamientos por acciones vencidas o riesgos críticos. | P1 |

### 5.7 Módulo Administrativo y Financiero (`M07`)
*Formatos asociados:* `ADM-F-21` (Gastos), `ADM-F-22` (Cuentas por pagar), `ADM-F-30` (Gastos de campo), `ADM-F-32` (Facturas emitidas).

| ID | Requerimiento | Prioridad |
|---|---|---|
| **ADM-001** | Registrar gastos administrativos con soportes (`ADM-F-21`). | P1 |
| **ADM-002** | Registrar y controlar cuentas por pagar (`ADM-F-22`). | P1 |
| **ADM-003** | Gestionar legalización de gastos de campo (`ADM-F-30`). | P1 |
| **ADM-004** | Registrar y consultar facturas emitidas (`ADM-F-32`). | P1 |
| **ADM-005** | Relacionar gastos y facturas con órdenes de servicio, proyectos y centros de costo. | P1 |
| **ADM-006** | Gestionar flujos de aprobación según umbrales y matriz de autoridad. | P1 |
| **ADM-007** | Generar alertas por fechas de vencimiento de pagos y obligaciones. | P1 |
| **ADM-008** | Consultar información financiera únicamente para roles autorizados. | P0 |
| **ADM-009** | Consolidar información de gastos y facturación para informes gerenciales. | P1 |
| **ADM-010** | Integrarse con Odoo respetando a Odoo como libro contable oficial (`P-01`). | P1 |

### 5.8 Gestión Documental (`M08`)
| ID | Requerimiento | Prioridad |
|---|---|---|
| **DOC-001** | Registrar documentos y sus metadatos (código, proceso, tipo, autor, fecha). | P0 |
| **DOC-002** | Clasificar documentos por proceso y nivel de confidencialidad (`ADM-PO-03`). | P0 |
| **DOC-003** | Gestionar control de versiones y reemplazo controlado de obsoletos. | P1 |
| **DOC-004** | Controlar vigencias, fechas de revisión periódica y vencimientos. | P1 |
| **DOC-005** | Asignar responsables y propietarios documentales. | P1 |
| **DOC-006** | Gestionar flujos de revisión técnica, QHSE y aprobación antes de publicación. | P1 |
| **DOC-007** | Relacionar documentos con clientes, proveedores, colaboradores y órdenes. | P0 |
| **DOC-008** | Controlar permisos de consulta, edición y descarga (ACL). | P0 |
| **DOC-009** | Mantener historial auditable de modificaciones y aprobaciones. | P1 |
| **DOC-010** | Integrarse con SharePoint y OneDrive como repositorio corporativo (`P-03`). | P1 |
| **DOC-011** | Permitir búsqueda rápida por metadatos y contenido respetando ACL. | P1 |
| **DOC-012** | Habilitar indexación selectiva y autorizada de documentos para el motor RAG de IA. | P1 |

### 5.9 Indicadores y Business Intelligence (`M06`)
*Formatos transversales:* `QHSE-F-21` (Matriz de objetivos y metas), `QHSE-F-71` (Ficha de indicador).

| ID | Requerimiento | Prioridad |
|---|---|---|
| **BI-001** | Registrar fichas de indicadores por proceso. | P1 |
| **BI-002** | Definir fórmula de cálculo, unidad y regla para datos faltantes. | P1 |
| **BI-003** | Definir periodicidad de medición (diaria, semanal, mensual, trimestral). | P1 |
| **BI-004** | Asignar responsable de medición y dueño del indicador. | P1 |
| **BI-005** | Configurar metas, umbrales de alerta y tolerancias. | P1 |
| **BI-006** | Recopilar datos automáticamente desde fuentes confiables (marcando datos manuales). | P1 |
| **BI-007** | Calcular resultados de forma reproducible y auditable. | P1 |
| **BI-008** | Presentar dashboards interactivos por rol, proceso y gerencia. | P1 |
| **BI-009** | Permitir filtros dinámicos por fecha, área, cliente y responsable. | P1 |
| **BI-010** | Generar alertas automáticas ante desviaciones de meta y disparar planes de acción. | P1 |
| **BI-011** | Consultar tendencias históricas y comparativos entre periodos. | P1 |
| **BI-012** | Exportar reportes en formatos estándar bajo control de permisos. | P1 |
| **BI-013** | Permitir análisis y resúmenes ejecutivos asistidos por IA. | P2 |

### 5.10 PQR y Satisfacción (`M09`)
| ID | Requerimiento | Prioridad |
|---|---|---|
| **PQR-001** | Registrar peticiones, quejas y reclamos con envío automático de acuse de recibo. | P1 |
| **PQR-002** | Asignar responsable de investigación y atención según tipología. | P1 |
| **PQR-003** | Definir prioridad, SLA y fecha límite de respuesta. | P1 |
| **PQR-004** | Gestionar respuestas formales, aprobaciones y evidencias de cierre. | P1 |
| **PQR-005** | Escalar automáticamente solicitudes próximas a vencer o vencidas. | P1 |
| **PQR-006** | Registrar encuestas de satisfacción post-servicio y post-PQR. | P1 |
| **PQR-007** | Analizar tendencias, recurrencia y causas raíz de inconformidades. | P2 |
| **PQR-008** | Relacionar PQR con clientes, servicios, órdenes operativas y hallazgos QHSE. | P1 |

### 5.11 Gestión Gerencial (`M10`)
| ID | Requerimiento | Prioridad |
|---|---|---|
| **GER-001** | Mostrar cuadro de mando con indicadores consolidados de toda la empresa. | P1 |
| **GER-002** | Consultar estado en tiempo real de procesos críticos y cuellos de botella. | P1 |
| **GER-003** | Registrar y dar seguimiento a actas, compromisos estratégicos y vencimientos. | P1 |
| **GER-004** | Destacar alertas críticas (desviaciones, incidentes QHSE, incumplimientos). | P1 |
| **GER-005** | Consultar desempeño comparativo por área y proceso. | P1 |
| **GER-006** | Gestionar bandeja unificada de aprobaciones gerenciales. | P1 |
| **GER-007** | Generar informes ejecutivos periódicos y bajo demanda. | P1 |
| **GER-008** | Consultar trazabilidad histórica de decisiones y aprobaciones. | P1 |

### 5.12 Inteligencia Artificial (`T02 — Transversal`)
| ID | Requerimiento | Prioridad |
|---|---|---|
| **IA-001** | Ofrecer chatbot público para web y WhatsApp (FAQ, servicios y captura de leads). | P1 |
| **IA-002** | Ofrecer asistente interno autenticado para colaboradores y directivos. | P1 |
| **IA-003** | Conservar contexto conversacional autorizado por sesión y canal. | P1 |
| **IA-004** | Consultar información transaccional exclusivamente mediante APIs/servicios controlados (nunca SQL directo). | P0 |
| **IA-005** | Recuperar información documental autorizada mediante RAG (PostgreSQL + `pgvector`). | P1 |
| **IA-006** | Citar documento fuente, versión y fecha cuando responda desde repositorios. | P1 |
| **IA-007** | Clasificar intención, prioridad y área de solicitudes conversacionales. | P1 |
| **IA-008** | Permitir transferencia (handoff) a asesor humano conservando el contexto autorizado. | P1 |
| **IA-009** | Ejecutar herramientas de negocio (tools) tipadas y autorizadas por dominio. | P1 |
| **IA-010** | Solicitar confirmación explícita antes de acciones de escritura y aprobación humana en acciones críticas. | P0 |
| **IA-011** | Registrar auditoría completa de prompts, fuentes, tool calls, confirmaciones y resultados. | P0 |
| **IA-012** | Aplicar filtros ACL antes de la recuperación RAG e impedir acceso a datos no autorizados. | P0 |
| **IA-013** | Controlar cuotas, rate limits, consumo de tokens y presupuesto de modelos. | P1 |
| **IA-014** | Medir calidad, groundedness, exactitud y utilidad mediante feedback y evaluación. | P1 |
| **IA-015** | Desacoplar el proveedor LLM mediante AI Gateway para permitir cambios sin rediseñar módulos. | P0 |

---

## 6. Requerimientos No Funcionales (RNF)

> [!NOTE]
> Los valores siguientes son **objetivos iniciales de diseño**, sujetos a validación mediante pruebas de carga, presupuesto e infraestructura aprobada (`P-05`, `P-06`, `P-12`, `P-13`).

| ID | Categoría | Requisito Propuesto | Métrica / Verificación |
|---|---|---|---|
| **RNF-001** | Disponibilidad | Objetivo inicial de 99,5% mensual en servicios centrales (excluyendo mantenimientos acordados). | Monitoreo uptime / SLA |
| **RNF-002** | Rendimiento | Consultas habituales con latencia P95 < 2 s; operaciones de negocio P95 < 5 s. | Pruebas k6 / APM |
| **RNF-003** | Tiempo real | Notificaciones y cambios críticos visibles normalmente en < 2–5 s vía WebSocket/SSE. | Telemetría de eventos |
| **RNF-004** | Seguridad | Autenticación centralizada (OIDC/OAuth2), MFA para perfiles privilegiados, RBAC/ABAC, cifrado TLS y reposo. | OWASP ASVS / Pentest |
| **RNF-005** | Escalabilidad | Escalamiento horizontal de servicios stateless y workers de eventos sin rediseño. | Pruebas de carga |
| **RNF-006** | Mantenibilidad | Monolito modular hexagonal, contratos API versionados y migraciones Flyway. | Revisión arquitectura |
| **RNF-007** | Trazabilidad | Registro append-only de cambios, aprobaciones, accesos y ejecuciones IA. | Auditoría de logs |
| **RNF-008** | Compatibilidad | Integración mediante APIs, conectores idempotentes y webhooks controlados. | Pruebas de contrato |
| **RNF-009** | Usabilidad | Interfaz responsive (escritorio, tableta, móvil) alineada a identidad visual Advanced Gear. | Pruebas UAT / UX |
| **RNF-010** | Recuperación | Respaldos cifrados automáticos y ensayos periódicos de restauración (RPO/RTO por aprobar). | Ensayo DR documentado |
| **RNF-011** | Interoperabilidad | APIs REST documentadas con OpenAPI 3.x y exportación en formatos estándar. | Validación OpenAPI |
| **RNF-012** | Privacidad | Cumplimiento de diseño con Ley 1581 de 2012, minimización, consentimiento y clasificación `ADM-PO-03`. | Revisión de privacidad |
| **RNF-013** | Observabilidad | Logs estructurados, métricas, trazas distribuidas (OpenTelemetry) y alertas en Grafana. | Dashboards técnicos |
| **RNF-014** | Calidad | Cobertura de pruebas unitarias ≥ 80% en componentes críticos y 0 defectos críticos abiertos al liberar. | Pipeline CI/CD |
| **RNF-015** | Accesibilidad | Buenas prácticas de accesibilidad web (objetivo WCAG 2.2 AA donde aplique). | Auditoría a11y |
| **RNF-016** | Auditoría | Historial consultable e inmutable de operaciones sensibles y descargas. | Consulta UC-028 |

---

## 7. Priorización MoSCoW y Análisis BANT

### 7.1 Priorización MoSCoW
- **Must Have (Indispensable):** Identidad/RBAC, modelo canónico PostgreSQL, auditoría, integración inicial Odoo (lectura), maestros, CRM/leads, motor BPMN base, compras/documentos, operaciones/activos, QHSE/acciones, indicadores prioritarios, backups y observabilidad.
- **Should Have (Importante):** Integración M365/Buk, portal documental de proveedores, captura móvil operativa, PQR, asistente interno RAG solo lectura, tiempo real avanzado, sincronización bidireccional selectiva.
- **Could Have (Deseable):** Análisis predictivo/tendencias con IA, OCR masivo, automatización ampliada en redes sociales.
- **Won't Have (Primera versión):** Reemplazo total de Odoo/Buk, decisiones autónomas críticas de IA, migración indiscriminada de históricos, modelos fundacionales propios.

### 7.2 BANT Preliminar
| Dimensión | Lectura Actual | Estado |
|---|---|---|
| **Budget** | Sin presupuesto global ni costos recurrentes (infraestructura, licencias, IA) confirmados. | Pendiente (`P-12`) |
| **Authority** | Dueños de proceso identificados en caracterizaciones; falta confirmar sponsor y comité aprobador. | Pendiente (`P-08`) |
| **Need** | Necesidad amplia y documentada de centralización, automatización, indicadores e IA. | Identificada |
| **Timeline** | Propuesta incremental de 24–28 semanas (Sprint 0 + 12 sprints de 2 semanas). | Propuesta |

---

## 8. Restricciones y Pendientes de Levantamiento (`P-01` a `P-14`)

> [!WARNING]
> Ninguno de estos puntos debe asumirse como cerrado antes de iniciar el Sprint 1. Son el insumo obligatorio del **Sprint 0 (Descubrimiento)**.

| ID | Pendiente de Validación | Impacto Directo en el Diseño |
|---|---|---|
| **P-01** | Inventario de módulos, versión, hosting y APIs de Odoo | Define integraciones reales y propiedad de datos. |
| **P-02** | Plan, APIs, scopes y permisos disponibles de Buk | Define alcance real del módulo de Talento Humano. |
| **P-03** | Licencias, tenant y permisos Microsoft 365 / Graph / SharePoint | Define acceso documental, correo y Teams. |
| **P-04** | Cuenta WhatsApp Business Platform, proveedor, plantillas y opt-in | Define habilitación del canal externo de chatbot y alertas. |
| **P-05** | Número de usuarios totales y concurrentes | Dimensionamiento de infraestructura y licencias. |
| **P-06** | Volumen estimado de registros, archivos y crecimiento anual | Dimensionamiento de PostgreSQL, almacenamiento y costos. |
| **P-07** | Priorización definitiva de procesos críticos | Orden exacto de sprints y definición del MVP. |
| **P-08** | Matriz de aprobaciones, montos y segregación de funciones | Configuración de compuertas en el motor BPMN. |
| **P-09** | Catálogo definitivo de cargos, roles y suplencias (organigrama vigente) | Diseño exacto de RBAC/ABAC y carriles BPMN. |
| **P-10** | Archivos originales y versiones vigentes de formatos oficiales | Diseño de formularios digitales y validaciones. |
| **P-11** | Políticas de retención, archivo y disposición documental | Diseño de ciclo de vida documental y auditoría. |
| **P-12** | Presupuesto aprobado para nube, licencias BPM y consumo de IA | Selección definitiva de proveedores y arquitectura de despliegue. |
| **P-13** | Objetivos aprobados de disponibilidad, RPO y RTO | Diseño de alta disponibilidad y plan de continuidad (DR). |
| **P-14** | Fórmulas oficiales (`QHSE-F-71`) y metas vigentes (`QHSE-F-21`) | Implementación exacta del módulo de Indicadores y BI. |

---

## 9. Glosario del Dominio
| Término | Definición |
|---|---|
| **System of Record (Fuente Oficial)** | Sistema designado como única autoridad de escritura para una entidad de negocio. |
| **SGI / QHSE** | Sistema de Gestión Integrado (Calidad, Salud, Seguridad y Medio Ambiente). |
| **PHVA** | Ciclo de mejora continua: Planear, Hacer, Verificar, Actuar. |
| **PQR** | Peticiones, Quejas y Reclamos de clientes o partes interesadas. |
| **Pre-Job / Post-Job** | Reuniones y checklists obligatorios antes de despachar y al cerrar una operación en campo. |
| **RAG** | *Retrieval-Augmented Generation*: recuperación semántica documental controlada por permisos para fundamentar respuestas de IA. |
| **Outbox Transaccional** | Patrón que registra eventos de dominio en la misma transacción SQL que el cambio de negocio para garantizar publicación confiable. |
| **Human-in-the-Loop** | Control que exige confirmación o aprobación humana antes de ejecutar acciones críticas propuestas por automatización o IA. |
