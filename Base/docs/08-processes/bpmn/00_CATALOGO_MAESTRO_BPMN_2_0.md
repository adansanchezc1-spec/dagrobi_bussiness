# Catálogo Maestro de Ingeniería de Procesos BPMN 2.0 — StatsFirmCo (StatsolBI & DagroBI)

**Estándar de Modelado**: OMG BPMN 2.0.2 XML ejecutable con geometría visual `BPMNDiagram` (Camunda / Bizagi / bpmn.io)  
**Marcos de Referencia**: BPMBOK v4 · SWEBOK v4 · ISO 9001:2015 · ISO/IEC 25010 · ISO/IEC 27001 · ISO/IEC 42001 · DAMA-DMBOK 2 · Ley 1581 de 2012  
**Integración Automatizada**: Portal Corporativo BFF (`CorporateOperations`) ↔ Generador Automático Word (`.docx`) / PDF ↔ **Google Drive API v3**

---

## 1. Mapa General de los 14 Procesos BPMN 2.0 y Automatización Documental en Google Drive

| Código | Categoría | Proceso BPMN 2.0 | Roles | Carpeta Google Drive | Documentos `.docx` Autogenerados | Archivo `.bpmn` |
|---|---|---|---|---|---|---|
| **P-CORE-00** | `CORE` | Ciclo Maestro del Expediente Corporativo y Sincronización Automática Google Drive | DIR · DA · PF · CI · DO · HR-FIN | `00_Raiz_Expediente_Cliente` | `registro_cliente`, `ficha_estetica`, `remision_cliente`, `contrato_servicio`, `orden_servicio`, `project_charter`, `requerimientos`, `plan_desarrollo`, `plan_sprint`, `control_desarrollo`, `pruebas`, `ficha_calidad`, `acta_aceptacion`, `sla`, `registro_factura`, `soporte` | [P-CORE-00_Ciclo_Integral_Expediente_y_Google_Drive.bpmn](./P-CORE-00_Ciclo_Integral_Expediente_y_Google_Drive.bpmn) |
| **P-EST-01** | `ESTRATEGICO` | Planeación Estratégica, Metas por Unidad y Presupuesto Anual FinOps | DIR · HR-FIN · DA · PF | `07_Financiero_y_Facturacion` | `pg`, `acta_compromisos` | [P-EST-01_Planeacion_Estrategica_y_Presupuesto.bpmn](./P-EST-01_Planeacion_Estrategica_y_Presupuesto.bpmn) |
| **P-EST-02** | `ESTRATEGICO` | Gobierno de Riesgos, Vigencias Legales y Cumplimiento Multi-Norma ISO | DIR · HR-FIN · DS · DO | `RRHH_Intern_Hub` | `trazabilidad`, `acta_problemas` | [P-EST-02_Gobierno_Riesgos_Legal_y_Cumplimiento_ISO.bpmn](./P-EST-02_Gobierno_Riesgos_Legal_y_Cumplimiento_ISO.bpmn) |
| **P-MIS-01** | `MISIONAL` | Captación Comercial, Calificación BANT y Apertura Automática de Expediente en Drive | DA · DIR | `01_Captacion_CRM` | `registro_cliente`, `acta_reunion` | [P-MIS-01_Captacion_Calificacion_BANT_y_Apertura_Expediente.bpmn](./P-MIS-01_Captacion_Calificacion_BANT_y_Apertura_Expediente.bpmn) |
| **P-MIS-02** | `MISIONAL` | Entrega de Ficha Estética de Marca y Remisión Comercial del Cliente | Mercadeo Transversal · DA · Gerencia Técnica | `02_Remision_y_Marca` | `ficha_estetica`, `remision_cliente` | [P-MIS-02_Identidad_Ficha_Estetica_y_Remision_Tecnica.bpmn](./P-MIS-02_Identidad_Ficha_Estetica_y_Remision_Tecnica.bpmn) |
| **P-MIS-03** | `MISIONAL` | Formalización Contractual B2B, Orden de Servicio (SOW), Habeas Data y Remisión Jira | DA · HR-FIN · DIR | `03_Contratacion_y_Habeas_Data` | `contrato_servicio`, `orden_servicio`, `tratamiento_datos` | [P-MIS-03_Formalizacion_Contractual_SOW_NDA_y_Habeas_Data.bpmn](./P-MIS-03_Formalizacion_Contractual_SOW_NDA_y_Habeas_Data.bpmn) |
| **P-MIS-04** | `MISIONAL` | Ingeniería de Software (S6) bajo Marco PDCO, SOLID, Sprints Scrum y DevOps | Gerencia Técnica · CI · DO · BI | `04_Planeacion_y_Charter / 05_Desarrollo_y_Sprints` | `project_charter`, `requerimientos`, `plan_desarrollo`, `plan_sprint`, `control_desarrollo` | [P-MIS-04_Ingenieria_Software_DevOps_PDCO_y_Sprints.bpmn](./P-MIS-04_Ingenieria_Software_DevOps_PDCO_y_Sprints.bpmn) |
| **P-MIS-05** | `MISIONAL` | Entrega de Ciencia de Datos, DataOps, Analítica BI y Consultoría Empresarial (S1–S5) | DS · CI · BI · PF · DO | `04_Planeacion_y_Charter / 05_Desarrollo_y_Sprints` | `acta_proceso`, `requerimientos`, `plan_servicio`, `control_servicio` | [P-MIS-05_Ciencia_Datos_DataOps_DAMA_y_BI.bpmn](./P-MIS-05_Ciencia_Datos_DataOps_DAMA_y_BI.bpmn) |
| **P-MIS-06** | `MISIONAL` | Aseguramiento de Calidad (QA), Pruebas UAT, Acta de Aceptación y Paso a Operación | Gerencia Técnica · DA · Cliente | `06_Calidad_y_Entrega` | `pruebas`, `ficha_calidad`, `acta_aceptacion`, `sla` | [P-MIS-06_Aseguramiento_Calidad_UAT_y_Aceptacion_Cliente.bpmn](./P-MIS-06_Aseguramiento_Calidad_UAT_y_Aceptacion_Cliente.bpmn) |
| **P-MIS-07** | `MISIONAL` | Órdenes de Cobro por Hitos (25% / 25% / 50%), Validación Tributaria, Wompi y PUC | DA · HR-FIN · DIR | `07_Financiero_y_Facturacion` | `prestacion_servicios`, `registro_factura` | [P-MIS-07_Facturacion_Hitos_25_25_50_Wompi_y_PUC.bpmn](./P-MIS-07_Facturacion_Hitos_25_25_50_Wompi_y_PUC.bpmn) |
| **P-APO-01** | `APOYO` | Gestión de Talento Humano, Contratación, RBAC Mínimo Privilegio, Evaluación y Retiro | HR-FIN · DO · DIR | `RRHH_Intern_Hub` | `contrato_personal`, `manual_funciones`, `acta_inicio`, `evaluacion` | [P-APO-01_Talento_Humano_Onboarding_RBAC_y_Offboarding.bpmn](./P-APO-01_Talento_Humano_Onboarding_RBAC_y_Offboarding.bpmn) |
| **P-APO-02** | `APOYO` | Compras, Proveedores, Gastos Cloud/Operativos y Tesorería con Segregación (SoD) | HR-FIN · DIR · PF | `07_Financiero_y_Facturacion` | `acta_mantenimiento` | [P-APO-02_Compras_Proveedores_Gastos_y_Tesoreria_SoD.bpmn](./P-APO-02_Compras_Proveedores_Gastos_y_Tesoreria_SoD.bpmn) |
| **P-APO-03** | `APOYO` | Soporte Postventa SLA (P1–P4), Resolución Técnica, Confirmación Comercial y Productos | Operador Técnico (DO/CI) · DA · Gerencia Técnica | `08_Operacion_y_Soporte` | `registro_soporte`, `soporte`, `producto` | [P-APO-03_Soporte_Postventa_SLA_y_Gobernanza_Productos.bpmn](./P-APO-03_Soporte_Postventa_SLA_y_Gobernanza_Productos.bpmn) |
| **P-APO-04** | `APOYO` | Protección de Datos Personales, Atención Derechos ARCO e Incidentes (Ley 1581 de 2012) | DS · HR-FIN · DO | `03_Contratacion_y_Habeas_Data` | `tratamiento_datos`, `trazabilidad` | [P-APO-04_Proteccion_Datos_Habeas_Data_y_ARCO_Ley1581.bpmn](./P-APO-04_Proteccion_Datos_Habeas_Data_y_ARCO_Ley1581.bpmn) |

---

## 2. Arquitectura de Carpetas del Expediente en Google Drive

Cada vez que se inicia un proceso con un cliente en el Portal Corporativo (desde **CRM**, **Jira Ventas** o **Expedientes y operación corporativa**), el sistema provisiona automáticamente la siguiente estructura estandarizada en Google Drive:

```text
📁 [EXP-<ID>] <Cliente> — <Unidad> (<Tipo de Servicio>)
 ├── 📁 01_Captacion_CRM               -> registro_cliente.docx, acta_reunion.docx
 ├── 📁 02_Remision_y_Marca            -> ficha_estetica.docx, remision_cliente.docx
 ├── 📁 03_Contratacion_y_Habeas_Data  -> contrato_servicio.docx, orden_servicio.docx, tratamiento_datos.docx
 ├── 📁 04_Planeacion_y_Charter        -> project_charter.docx / acta_proceso.docx, requerimientos.docx, plan_desarrollo.docx
 ├── 📁 05_Desarrollo_y_Sprints        -> plan_sprint_N.docx, control_desarrollo_N.docx / plan_servicio.docx, control_servicio.docx
 ├── 📁 06_Calidad_y_Entrega           -> pruebas.docx, ficha_calidad.docx, acta_aceptacion.docx
 ├── 📁 07_Financiero_y_Facturacion    -> prestacion_servicios.docx, registro_factura.docx, pg.docx, acta_mantenimiento.docx
 └── 📁 08_Operacion_y_Soporte         -> sla.docx, registro_soporte.docx, soporte.docx, producto.docx
```

---

## 3. Fichas Técnicas Detalladas por Proceso (SIPOC + Disparadores del Portal)

### P-CORE-00: Ciclo Maestro del Expediente Corporativo y Sincronización Automática Google Drive
- **Categoría**: `CORE` · **Responsables**: DIR · DA · PF · CI · DO · HR-FIN
- **Objetivo de Ingeniería**: Orquestar de punta a punta la apertura del expediente de cliente en el Portal Interno, la creación automática de subcarpetas en Google Drive y la emisión progresiva de documentos Word (.docx) conforme avanzan las tareas y fases.
- **Normativa y Estándares**: OMG BPMN 2.0 · ISO 9001:2015 · SWEBOK v4 · ISO/IEC 27001 · Ley 1581/2012
- **SLA / KPI de Control**: 100% expedientes con carpeta Google Drive y documentos por fase trazados
- **Disparador en Portal Interno**: Crear expediente / Avanzar fase / Remitir Jira / Completar sprint / Crear hito / Resolver soporte
- **Destino Google Drive**: `00_Raiz_Expediente_Cliente`
- **Documentos Autogenerados**: `registro_cliente.docx`, `ficha_estetica.docx`, `remision_cliente.docx`, `contrato_servicio.docx`, `orden_servicio.docx`, `project_charter.docx`, `requerimientos.docx`, `plan_desarrollo.docx`, `plan_sprint.docx`, `control_desarrollo.docx`, `pruebas.docx`, `ficha_calidad.docx`, `acta_aceptacion.docx`, `sla.docx`, `registro_factura.docx`, `soporte.docx`
- **Secuencia de Actividades**: 2. Iniciar Expediente en Portal (Cliente + Terceros) → 3. Crear Árbol de 8 Subcarpetas y Docs Iniciales en Google Drive → 4. Aprobar Ficha Estética, Contrato y Orden de Servicio → 5. Remitir a Jira + Aprobar Charter, SRS y Plan PDCO → 6. Ejecutar Sprints (Plan + Control) y Sincronizar Drive → 7. ¿Pruebas y Calidad Aprobadas? → 8. Registrar Acta de Aceptación y Activar SLA → 9. Emitir Órdenes 25/25/50, Factura DIAN y Sincronizar Drive
- **Modelo XML OMG BPMN 2.0**: [P-CORE-00_Ciclo_Integral_Expediente_y_Google_Drive.bpmn](./P-CORE-00_Ciclo_Integral_Expediente_y_Google_Drive.bpmn)

### P-EST-01: Planeación Estratégica, Metas por Unidad y Presupuesto Anual FinOps
- **Categoría**: `ESTRATEGICO` · **Responsables**: DIR · HR-FIN · DA · PF
- **Objetivo de Ingeniería**: Definir metas trimestrales/anuales separadas para StatsolBI y DagroBI, validar P&G y aprobar presupuesto cloud y de talento.
- **Normativa y Estándares**: ISO 9001:2015 Cap. 6 · ISO 9004:2018 · FinOps Framework
- **SLA / KPI de Control**: Revisión mensual 1er lunes · Margen operativo >= meta aprobada
- **Disparador en Portal Interno**: Registro P&G y Acta de Compromisos Estratégicos
- **Destino Google Drive**: `07_Financiero_y_Facturacion`
- **Documentos Autogenerados**: `pg.docx`, `acta_compromisos.docx`
- **Secuencia de Actividades**: 2. Definir Metas StatsolBI vs DagroBI → 3. Consolidar P&G, Flujo de Caja y Umbral Tributario → 4. Estimar Pipeline CRM y Costos Cloud/Capacidad → 5. ¿Margen y Caja Viables? → 6. Aprobar Presupuesto y Acta de Compromisos
- **Modelo XML OMG BPMN 2.0**: [P-EST-01_Planeacion_Estrategica_y_Presupuesto.bpmn](./P-EST-01_Planeacion_Estrategica_y_Presupuesto.bpmn)

### P-EST-02: Gobierno de Riesgos, Vigencias Legales y Cumplimiento Multi-Norma ISO
- **Categoría**: `ESTRATEGICO` · **Responsables**: DIR · HR-FIN · DS · DO
- **Objetivo de Ingeniería**: Auditar mensualmente vigencias societarias/DIAN, accesos RBAC, segregación de funciones (SoD) y trazabilidad ISO 9001/27001/42001.
- **Normativa y Estándares**: ISO 9001 · ISO/IEC 27001 · ISO/IEC 42001 · ISO 14001 · Ley 1581/2012
- **SLA / KPI de Control**: 0 documentos legales vencidos · Remediación hallazgos P1 < 24h
- **Disparador en Portal Interno**: Alertas Proactivas IA y Trazabilidad en Portal
- **Destino Google Drive**: `RRHH_Intern_Hub`
- **Documentos Autogenerados**: `trazabilidad.docx`, `acta_problemas.docx`
- **Secuencia de Actividades**: 2. Verificar Vigencias RUT, Cámara, Contratos y RNBD → 3. Auditar Accesos RBAC, Secret Manager, Backups e IA HITL → 4. ¿Hallazgo Crítico? → 5. Emitir Acta de Problemas y Ticket Correctivo Jira DAG → 6. Aprobar Cierre de Auditoría Mensual
- **Modelo XML OMG BPMN 2.0**: [P-EST-02_Gobierno_Riesgos_Legal_y_Cumplimiento_ISO.bpmn](./P-EST-02_Gobierno_Riesgos_Legal_y_Cumplimiento_ISO.bpmn)

### P-MIS-01: Captación Comercial, Calificación BANT y Apertura Automática de Expediente en Drive
- **Categoría**: `MISIONAL` · **Responsables**: DA · DIR
- **Objetivo de Ingeniería**: Registrar todo lead B2B en CRM/Jira Ventas, calificar BANT en <4h y abrir el expediente corporativo conectado a Google Drive con su Ficha de Registro de Cliente.
- **Normativa y Estándares**: ISO 9001 Cap. 8.2 · Código de Comercio Art. 845 · Ley 1581/2012
- **SLA / KPI de Control**: Primer contacto < 4h hábiles · 100% clientes con Terceros y carpeta Drive
- **Disparador en Portal Interno**: Botón 'Iniciar Expediente + Drive' en CRM / Jira Ventas / Operación Corporativa
- **Destino Google Drive**: `01_Captacion_CRM`
- **Documentos Autogenerados**: `registro_cliente.docx`, `acta_reunion.docx`
- **Secuencia de Actividades**: 2. Registrar Lead en CRM / Jira Ventas (Unidad y Servicio) → 3. Ejecutar Reunión Diagnóstica y Calificación BANT → 4. ¿Califica BANT? → 6. Crear Expediente + Carpeta Google Drive + Registro Cliente
- **Modelo XML OMG BPMN 2.0**: [P-MIS-01_Captacion_Calificacion_BANT_y_Apertura_Expediente.bpmn](./P-MIS-01_Captacion_Calificacion_BANT_y_Apertura_Expediente.bpmn)

### P-MIS-02: Entrega de Ficha Estética de Marca y Remisión Comercial del Cliente
- **Categoría**: `MISIONAL` · **Responsables**: Mercadeo Transversal · DA · Gerencia Técnica
- **Objetivo de Ingeniería**: Alinear identidad visual de la unidad contratada (StatsolBI, DagroBI o conjunta) y documentar la remisión formal de Comercial hacia Gerencia Técnica.
- **Normativa y Estándares**: ISO 9001 Cap. 8.2.3 · Sistema de Marca StatsolBI & DagroBI
- **SLA / KPI de Control**: Ficha estética y remisión aprobadas en < 24h desde calificación
- **Disparador en Portal Interno**: Avanzar a fase 'remision' en Expedientes Corporativos
- **Destino Google Drive**: `02_Remision_y_Marca`
- **Documentos Autogenerados**: `ficha_estetica.docx`, `remision_cliente.docx`
- **Secuencia de Actividades**: 2. Autogenerar Borradores Ficha Estética y Remisión en Drive → 3. Validar Logos de Unidad, Tipografía Montserrat y Paleta → 4. Revisar y Aprobar Remisión de Cliente hacia Ingeniería
- **Modelo XML OMG BPMN 2.0**: [P-MIS-02_Identidad_Ficha_Estetica_y_Remision_Tecnica.bpmn](./P-MIS-02_Identidad_Ficha_Estetica_y_Remision_Tecnica.bpmn)

### P-MIS-03: Formalización Contractual B2B, Orden de Servicio (SOW), Habeas Data y Remisión Jira
- **Categoría**: `MISIONAL` · **Responsables**: DA · HR-FIN · DIR
- **Objetivo de Ingeniería**: Emitir y aprobar el Contrato por Servicio vinculado a Terceros, la Orden de Servicio y Tratamiento de Datos Ley 1581, habilitando la remisión automática a Jira Ingeniería.
- **Normativa y Estándares**: Código de Comercio · Ley 1581/2012 · Decisión 486 CAN · Ley 527/1999
- **SLA / KPI de Control**: 100% proyectos con Contrato + Orden + Terceros aprobados antes de iniciar desarrollo
- **Disparador en Portal Interno**: Fase 'contratacion' + Botón 'Remitir a Ingeniería en Jira'
- **Destino Google Drive**: `03_Contratacion_y_Habeas_Data`
- **Documentos Autogenerados**: `contrato_servicio.docx`, `orden_servicio.docx`, `tratamiento_datos.docx`
- **Secuencia de Actividades**: 2. Autogenerar Contrato, SOW y Habeas Data con Datos del Cliente → 3. Validar Emisor, NIT, Terceros y Condiciones Económicas → 4. ¿Contrato y SOW Aprobados? → 5. Crear Ticket Técnico en Jira DAG y Sincronizar Carpeta Drive
- **Modelo XML OMG BPMN 2.0**: [P-MIS-03_Formalizacion_Contractual_SOW_NDA_y_Habeas_Data.bpmn](./P-MIS-03_Formalizacion_Contractual_SOW_NDA_y_Habeas_Data.bpmn)

### P-MIS-04: Ingeniería de Software (S6) bajo Marco PDCO, SOLID, Sprints Scrum y DevOps
- **Categoría**: `MISIONAL` · **Responsables**: Gerencia Técnica · CI · DO · BI
- **Objetivo de Ingeniería**: Planificar y construir soluciones de software bajo estándares SWEBOK v4, IEEE 830, arquitectura limpia/hexagonal, SOLID y control auditable por Sprint en Google Drive.
- **Normativa y Estándares**: SWEBOK v4 · IEEE 830 / ISO 29148 · SOLID · ISO/IEC 25010 · PEP 8
- **SLA / KPI de Control**: Cobertura unitaria >= 80% · 100% sprints con Plan + Control aprobados en Drive
- **Disparador en Portal Interno**: Fases 'planeacion' y 'desarrollo' + Botón 'Completar siguiente sprint'
- **Destino Google Drive**: `04_Planeacion_y_Charter / 05_Desarrollo_y_Sprints`
- **Documentos Autogenerados**: `project_charter.docx`, `requerimientos.docx`, `plan_desarrollo.docx`, `plan_sprint.docx`, `control_desarrollo.docx`
- **Secuencia de Actividades**: 2. Aprobar Project Charter (sin cobros), SRS y Plan de Desarrollo → 3. Autogenerar Planificación de Sprint N en Drive → 4. Implementar Código Clean/SOLID, Pruebas >80% y Control Sprint → 5. ¿Faltan Sprints del Plan? → 6. Desplegar en Staging / Cloud Run y Pasar a Calidad
- **Modelo XML OMG BPMN 2.0**: [P-MIS-04_Ingenieria_Software_DevOps_PDCO_y_Sprints.bpmn](./P-MIS-04_Ingenieria_Software_DevOps_PDCO_y_Sprints.bpmn)

### P-MIS-05: Entrega de Ciencia de Datos, DataOps, Analítica BI y Consultoría Empresarial (S1–S5)
- **Categoría**: `MISIONAL` · **Responsables**: DS · CI · BI · PF · DO
- **Objetivo de Ingeniería**: Ejecutar proyectos de datos (DataOps, DAMA-DMBOK 2, ML/Simplex, tableros BI) y consultoría empresarial BPMN/FinOps sin datos ficticios y con linaje auditable.
- **Normativa y Estándares**: DAMA-DMBOK 2 · ISO/IEC 25012 · CRISP-DM · BPMN 2.0 · WCAG 2.2 AA
- **SLA / KPI de Control**: 0 datos sintéticos no declarados · 100% fuentes con linaje validado por DS
- **Disparador en Portal Interno**: Expedientes tipo 'datos' o 'empresarial' en fases 'planeacion' y 'desarrollo'
- **Destino Google Drive**: `04_Planeacion_y_Charter / 05_Desarrollo_y_Sprints`
- **Documentos Autogenerados**: `acta_proceso.docx`, `requerimientos.docx`, `plan_servicio.docx`, `control_servicio.docx`
- **Secuencia de Actividades**: 2. Levantar Acta de Proceso, Linaje DAMA y Plan de Servicio → 3. Construir Pipeline ETL, Modelo ML/Simplex o Tablero BI → 4. Auditar Calidad de Datos ISO 25012 y Control del Servicio → 5. ¿Cumple Calidad DAMA? → 6. Sincronizar Evidencias y Entregables en Google Drive
- **Modelo XML OMG BPMN 2.0**: [P-MIS-05_Ciencia_Datos_DataOps_DAMA_y_BI.bpmn](./P-MIS-05_Ciencia_Datos_DataOps_DAMA_y_BI.bpmn)

### P-MIS-06: Aseguramiento de Calidad (QA), Pruebas UAT, Acta de Aceptación y Paso a Operación
- **Categoría**: `MISIONAL` · **Responsables**: Gerencia Técnica · DA · Cliente
- **Objetivo de Ingeniería**: Verificar pruebas técnicas y de usuario (UAT), aprobar la Ficha de Calidad y formalizar el Acta de Aceptación con el cliente para habilitar el Hito 3 (50%) y operación SLA.
- **Normativa y Estándares**: ISO/IEC 25010 · ISO 9001 Cap. 8.6 · Ley 527/1999
- **SLA / KPI de Control**: 0 defectos críticos P1 en entrega · Ventana revisión UAT <= 5 días hábiles
- **Disparador en Portal Interno**: Avanzar a fase 'entrega' -> aprobar Pruebas, Calidad y Acta -> fase 'operacion'
- **Destino Google Drive**: `06_Calidad_y_Entrega`
- **Documentos Autogenerados**: `pruebas.docx`, `ficha_calidad.docx`, `acta_aceptacion.docx`, `sla.docx`
- **Secuencia de Actividades**: 2. Autogenerar Protocolo de Pruebas, Ficha Calidad y Acta en Drive → 3. Ejecutar Pruebas y Aprobar Ficha de Calidad del Servicio → 4. Realizar Sesión de Transferencia y Validación UAT con Cliente → 5. ¿Cliente Acepta Entrega? → 6. Aprobar Acta de Aceptación y Activar SLA en Operación
- **Modelo XML OMG BPMN 2.0**: [P-MIS-06_Aseguramiento_Calidad_UAT_y_Aceptacion_Cliente.bpmn](./P-MIS-06_Aseguramiento_Calidad_UAT_y_Aceptacion_Cliente.bpmn)

### P-MIS-07: Órdenes de Cobro por Hitos (25% / 25% / 50%), Validación Tributaria, Wompi y PUC
- **Categoría**: `MISIONAL` · **Responsables**: DA · HR-FIN · DIR
- **Objetivo de Ingeniería**: Controlar la creación de órdenes de facturación según avance verificado (25% al 25%, 25% al 50%, 50% tras aceptación), validar impuestos en Suite Contable, recaudar por Wompi y archivar soporte en Drive.
- **Normativa y Estándares**: Estatuto Tributario Colombia · PUC Decreto 2650 · NIIF PyMEs · Wompi SHA-256
- **SLA / KPI de Control**: 100% órdenes conciliadas con factura DIAN y asiento PUC cuadrado
- **Disparador en Portal Interno**: Crear Orden de Hito + Vincular Factura Emitida en Expediente
- **Destino Google Drive**: `07_Financiero_y_Facturacion`
- **Documentos Autogenerados**: `prestacion_servicios.docx`, `registro_factura.docx`
- **Secuencia de Actividades**: 2. Registrar Orden de Hito en Expediente (Vinculada a Terceros) → 3. Validar Tratamiento Tributario y Emitir Factura en Suite Contable → 4. Enviar Link Wompi Monto Exacto SHA-256 y Verificar Recaudo → 5. Vincular Ref. Factura al Expediente y Guardar Soporte en Drive
- **Modelo XML OMG BPMN 2.0**: [P-MIS-07_Facturacion_Hitos_25_25_50_Wompi_y_PUC.bpmn](./P-MIS-07_Facturacion_Hitos_25_25_50_Wompi_y_PUC.bpmn)

### P-APO-01: Gestión de Talento Humano, Contratación, RBAC Mínimo Privilegio, Evaluación y Retiro
- **Categoría**: `APOYO` · **Responsables**: HR-FIN · DO · DIR
- **Objetivo de Ingeniería**: Formalizar contratos, manual de funciones, cesión de PI, acta de inicio, accesos RBAC en el Portal Corporativo y evaluaciones periódicas o retiro seguro en <4h.
- **Normativa y Estándares**: Ley 23/1982 Art. 20 · Ley 1450/2011 Art. 28 · ISO/IEC 27001 A.9 · Ley 1581/2012
- **SLA / KPI de Control**: 100% colaboradores con Contrato + Manual + RBAC · Revocación retiro < 4h
- **Disparador en Portal Interno**: Formulario 'Personal y productos' y 'Usuarios y Roles BPMN'
- **Destino Google Drive**: `RRHH_Intern_Hub`
- **Documentos Autogenerados**: `contrato_personal.docx`, `manual_funciones.docx`, `acta_inicio.docx`, `evaluacion.docx`
- **Secuencia de Actividades**: 2. ¿Incorporación o Retiro? → 3. Suscribir Contrato, Cesión PI, NDA y Manual de Funciones → 4. Crear Usuario PBKDF2 con Rol BPMN Mínimo Privilegio y Acta Inicio → 5. Registrar Asignación y Evaluación de Desempeño → 6. Desactivar Usuario RBAC, Rotar Tokens (<4h) y Paz y Salvo
- **Modelo XML OMG BPMN 2.0**: [P-APO-01_Talento_Humano_Onboarding_RBAC_y_Offboarding.bpmn](./P-APO-01_Talento_Humano_Onboarding_RBAC_y_Offboarding.bpmn)

### P-APO-02: Compras, Proveedores, Gastos Cloud/Operativos y Tesorería con Segregación (SoD)
- **Categoría**: `APOYO` · **Responsables**: HR-FIN · DIR · PF
- **Objetivo de Ingeniería**: Controlar compras, suscripciones cloud y pagos a terceros aplicando Segregación de Funciones (aprobación DIR obligatoria > $1.000.000 COP) y contabilización PUC.
- **Normativa y Estándares**: PUC Decreto 2650 · Estatuto Tributario (Documento Soporte) · SARLAFT
- **SLA / KPI de Control**: 100% gastos > $1M con aprobación DIR · Registro contable < 5 días
- **Disparador en Portal Interno**: Módulo Egresos y Costos de Mantenimiento en Suite Contable
- **Destino Google Drive**: `07_Financiero_y_Facturacion`
- **Documentos Autogenerados**: `acta_mantenimiento.docx`
- **Secuencia de Actividades**: 2. Radicar Cotización, RUT Proveedor y Justificación FinOps → 3. ¿Monto > $1.000.000 COP? → 4. Revisar Presupuesto y Emitir Aprobación Expresa DIR → 5. Validar Seguridad Social / RUT, Pagar y Contabilizar Egreso PUC
- **Modelo XML OMG BPMN 2.0**: [P-APO-02_Compras_Proveedores_Gastos_y_Tesoreria_SoD.bpmn](./P-APO-02_Compras_Proveedores_Gastos_y_Tesoreria_SoD.bpmn)

### P-APO-03: Soporte Postventa SLA (P1–P4), Resolución Técnica, Confirmación Comercial y Productos
- **Categoría**: `APOYO` · **Responsables**: Operador Técnico (DO/CI) · DA · Gerencia Técnica
- **Objetivo de Ingeniería**: Atender solicitudes e incidentes post-entrega bajo SLA, documentar la Ficha de Resolución Técnica por Ingeniería y exigir confirmación Comercial con el cliente antes del cierre.
- **Normativa y Estándares**: ISO/IEC 20000-1 · ISO/IEC 25010 · ISO 9001 Cap. 8.5.5
- **SLA / KPI de Control**: Respuesta P1 <= 2h, P2 <= 4h · 100% cierres confirmados con el cliente
- **Disparador en Portal Interno**: Crear solicitud -> Registrar resolución -> Cerrar tras confirmación en Expediente
- **Destino Google Drive**: `08_Operacion_y_Soporte`
- **Documentos Autogenerados**: `registro_soporte.docx`, `soporte.docx`, `producto.docx`
- **Secuencia de Actividades**: 2. Registrar Ticket de Soporte en Expediente / Slack Connect → 3. Diagnosticar, Desplegar Solución y Registrar Ficha Resolución → 4. Actualizar Inventario y Calidad de Producto (incl. Pancha) → 5. ¿Cliente Confirma Solución? → 6. Cerrar Ticket y Archivar Ficha de Resolución en Google Drive
- **Modelo XML OMG BPMN 2.0**: [P-APO-03_Soporte_Postventa_SLA_y_Gobernanza_Productos.bpmn](./P-APO-03_Soporte_Postventa_SLA_y_Gobernanza_Productos.bpmn)

### P-APO-04: Protección de Datos Personales, Atención Derechos ARCO e Incidentes (Ley 1581 de 2012)
- **Categoría**: `APOYO` · **Responsables**: DS · HR-FIN · DO
- **Objetivo de Ingeniería**: Garantizar la atención oportuna de consultas (<=10 días hábiles) y reclamos/supresiones ARCO (<=15 días hábiles), así como respuesta a incidentes <=48h ante RNBD/SIC.
- **Normativa y Estándares**: Constitución Art. 15 · Ley 1581 de 2012 · Decreto 1377 de 2013 · ISO/IEC 27001
- **SLA / KPI de Control**: Consultas <= 10 días hábiles · Reclamos <= 15 días hábiles · Brechas <= 48h
- **Disparador en Portal Interno**: Canal ARCO contacto@dagrobi.com y Acuerdo Tratamiento Datos en Expediente
- **Destino Google Drive**: `03_Contratacion_y_Habeas_Data`
- **Documentos Autogenerados**: `tratamiento_datos.docx`, `trazabilidad.docx`
- **Secuencia de Actividades**: 2. Verificar Identidad del Titular y Clasificar Trámite Legal → 3. ¿Consulta, Reclamo o Incidente? → 4. Consultar, Rectificar o Suprimir Datos en Sistemas Cloud → 5. Emitir Respuesta Formal al Titular / Reporte SIC en Plazo Legal → 6. Registrar Constancia sin PII en Auditoría y Drive Legal
- **Modelo XML OMG BPMN 2.0**: [P-APO-04_Proteccion_Datos_Habeas_Data_y_ARCO_Ley1581.bpmn](./P-APO-04_Proteccion_Datos_Habeas_Data_y_ARCO_Ley1581.bpmn)
