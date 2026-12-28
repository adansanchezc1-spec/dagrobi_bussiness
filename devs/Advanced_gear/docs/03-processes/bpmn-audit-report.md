# Informe Final de Auditoría BPMN 2.0 — Alcance de Automatización (Sección 4)

| Campo | Valor |
|---|---|
| **Proyecto** | Advanced Gear — Plataforma Empresarial Integrada |
| **Cliente** | Advanced Gear OFS S.A.S. |
| **Fase PDCO** | **CONTROL** (Auditoría de Modelado BPMN vs. Alcance de Automatización Fase 1) |
| **Skills Activas** | `01-requirements` + `02-architecture` |
| **Base de Contraste** | **Sección 4.1** (10 automatizaciones requeridas), **Sección 4.2** (26 formatos priorizados), **Anexo A** (Caracterizaciones SGI 2026) y estándar **BPMN 2.0 (OMG)** |
| **Fecha de Auditoría** | 2026-12-24 |

---

## 1. Veredicto Ejecutivo (Enfocado en lo que SÍ se va a Automatizar)

Al evaluar los **10 BPMN (`P01`–`P10`)** estrictamente contra el **alcance de automatización Fase 1** (Sección 4.1 y 4.2), el resultado es mucho más favorable en estructura general —los procesos cubren exactamente las áreas automatizables sin caer en *God Processes*—, **pero existen 4 brechas bloqueantes** que impiden pasar estos BPMN a implementación (`isExecutable="true"`):

| Dimensión Auditada | Cumplimiento | Diagnóstico |
|---|---:|---|
| **Sintaxis XML y BPMN DI** | **100%** | Los 10 archivos son XML válidos con diagramación DI completa. |
| **Semántica BPMN 2.0 (OMG)** | **65%** | 5 nodos *dead-end* en Timers SLA (`P01, P04, P06, P08, P10`), `Cliente` como Swimlane interno (`P01, P08`), 17 fusiones implícitas, 1 `serviceTask` en carril humano (`P10`). |
| **Sección 4.1 — 10 Automatizaciones Requeridas** | **45%** | 3 cubiertas bien, 3 parciales, **4 NO cubiertas** (Chatbot comercial, Envíos masivos Correo/WhatsApp Ley 1581, Auditoría documental automatizada de proveedores, Reporte de incumplimientos de proveedores). |
| **Sección 4.2 — 26 Formatos Priorizados** | **69%** | 18 con flujo real, **8 solo nombrados en anotaciones o ausentes** (`COM-F-02`, `CP-F-03`, `CP-F-06`, `CP-F-08`, `OP-F-15`, `ADM-F-32` sin cierre cliente, `ADM-F-21/22/30` mezclados en 1 flujo). |
| **Calidad de Datos KPIs (DAMA-BOK)** | **Riesgo Alto** | 10 fórmulas invertidas o con error dimensional en Anexo A del cliente que contaminarían `P05`. |

---

## 2. Auditoría de las 10 Automatizaciones Requeridas (Sección 4.1)

| # | Área | Automatización Requerida (Sección 4.1) | BPMN | Estado | Brecha Exacta a Corregir |
|---|---|---|---|---|---|
| 1 | **Todas las áreas** | Indicadores de gestión: recolección, cálculo, tablero y alertas | `P05` | 🟢 **90%** | `T05_Man` debe volver a `T05_Cal` (re-validación); `T05_Plan` debe ser `callActivity` a `P06`; corregir 10 fórmulas del Anexo A antes de codificar `T05_Calc`. |
| 2 | **Comercial** | Captura de leads desde redes sociales | `P01` | 🟢 **85%** | Especificar origen redes sociales, escritura en `COM-F-02` y referencia explícita a política **`CP-PO-01`** (hoy solo cita Ley 1581). Cerrar dead-end `T01_Esc`. |
| 3 | **Comercial** | Respuesta automática por chat (chatbot) | `P01` | 🔴 **0%** | **No existe** en `P01`. Falta flujo de respuesta automática por chatbot (FAQs/calificación inicial) y escalamiento a asesor humano (`T01_Cal`). |
| 4 | **Comercial** | Envío masivo por correo y WhatsApp (Ley 1581 + `CP-PO-01`) | Ninguno | 🔴 **0%** | **No existe** en ningún BPMN. Requiere subproceso o proceso dedicado (segmentación `COM-F-02` → compuerta obligatoria de autorización vigente Ley 1581 / `CP-PO-01` → envío Correo/WhatsApp → registro de opt-out). |
| 5 | **Compras** | Solicitud de documentación a proveedores y contratistas | `P03` | 🟢 **85%** | `T03_SolDoc` existe, pero carece de **Timer SLA** y escalamiento (bucle infinito `T03_SolDoc → T03_Comp` si el proveedor no responde). |
| 6 | **Compras** | Auditoría documental de proveedores | `P03` | 🔴 **25%** | `CP-F-08` solo está en una nota de texto (`Ann_P03_1`). Falta flujo automatizado de auditoría documental y monitoreo periódico de vigencias (no solo revisión manual al comprar). |
| 7 | **Compras** | Reporte de incumplimientos (proveedores) | `P03` | 🔴 **0%** | **No existe** en `P03`. Falta generación automática de reporte de incumplimientos, alerta/bloqueo de proveedor, solicitud de plan de acción y manejo de no conformidad/garantías (`COM-F-04`) tras recepción. |
| 8 | **RRHH** | Auditoría de la documentación de los colaboradores | `P04` | 🟡 **70%** | `T04_Val` está como `userTask` manual. Debe precederse de una **auditoría automática (`serviceTask`/`businessRuleTask`)** contra `ADM-F-03` y solo escalar excepciones a TH. |
| 9 | **RRHH** | Vigilancia del cumplimiento de registros del personal | `P04` | 🟢 **85%** | Bien modelado con `Start_P04` (Timer) y `T04_Evid`. **Validar Buk** (el cliente no lo menciona en sus documentos) y corregir carril de `T04_Form` (programar es de TH, no del Colaborador). |
| 10 | **RRHH** | Seguimiento al cumplimiento | `P04` | 🟡 **50%** | `Timer_P04_Doc → T04_Alert` es **dead-end** (no cierra, no genera reporte de cumplimiento ni tiene ciclo de recordatorios/cierre de incumplimiento). |

---

## 3. Auditoría de los 26 Formatos Priorizados (Sección 4.2)

| Área | Formato Oficial | BPMN | Estado en el Flujo | Observación / Ajuste Requerido |
|---|---|---|---|---|
| **Todas** | `QHSE-F-21` Matriz de objetivos y metas | `P05` | 🟡 Parcial | Solo en anotación; agregar carga/actualización de metas y umbrales para `GW05_Meta`. |
| **Todas** | `QHSE-F-71` Ficha de indicador | `P05` | 🟢 Cubierto | En `T05_Calc`. Validar fórmulas contra Anexo A (ver Sección 5). |
| **Admin/Fin** | `ADM-F-21` Relación de gastos | `P07` | 🟡 Mezclado | Comparte un flujo único con CxP y Facturación; separar por compuerta o subprocesos. |
| **Admin/Fin** | `ADM-F-22` Seguimiento cuentas por pagar | `P07` | 🟡 Mezclado | Falta disparador desde `P03` (OC recibida) y conciliación bancaria. |
| **Admin/Fin** | `ADM-F-30` Relación de gastos en campo | `P07` | 🟡 Mezclado | Requiere vínculo con orden operativa de `P02` (centro de costo/operación). |
| **Admin/Fin** | `ADM-F-32` Seguimiento facturas emitidas | `P07` | 🔴 Incompleto | Falta evento de entrada desde `P01` (`T01_Fact`) y registro de aprobación del cliente. |
| **RRHH** | `ADM-F-01` Matriz capacitación y formación | `P04` | 🟡 Carril errado | `T04_Form` está en carril `Colaborador`; programar es de TH, asistir es del Colaborador. |
| **RRHH** | `ADM-F-03` Lista de chequeo hoja de vida | `P04` | 🟢 Cubierto | Referenciado en `T04_Sol`; automatizar validación previa a `T04_Val`. |
| **Comercial** | `COM-F-01` Tiquete de servicio | `P01` | 🟡 Secuencia | `T01_Fact` corre sin esperar cierre de `P02` (debe esperar `OP-F-05` + `COM-F-01` firmado). |
| **Comercial** | `COM-F-02` Base de datos clientes | `P01` | 🔴 Ausente | **No aparece** en ninguna tarea ni anotación de `P01` (ni en flujo de envíos masivos). |
| **Comercial** | `COM-F-06` Propuesta económica | `P01` | 🟢 Cubierto | En `T01_Prop` y `Ann_P01_1`. |
| **Comercial** | `COM-F-07` Encuesta satisfacción servicios | `P01` / `P08` | 🟡 Flujo roto en P08 | En `P08`, si entra una encuesta positiva igual pasa por investigación PQR y vuelve a pedir encuesta. |
| **Comercial** | `COM-F-08` Encuesta satisfacción productos | `P01` / `P08` | 🟡 Flujo roto en P08 | Misma corrección que `COM-F-07`: bifurcar encuesta satisfactoria vs. insatisfactoria/PQR al inicio. |
| **Comercial** | `COM-F-11` Propuesta técnica | `P01` | 🟢 Cubierto | En `T01_Prop` y `Ann_P01_1` (marcar como opcional según 3.3 #4). |
| **Comercial** | `COM-F-12` Seguimiento de oportunidades | `P01` | 🟢 Cubierto | Agregar tarea de análisis post-mortem en rama `No` de `GW01_Gan`. |
| **Compras** | `CP-F-03` Registro de proveedores | `P03` | 🔴 Solo nota | No existe tarea explícita de registro/alta de proveedor antes de emitir OC. |
| **Compras** | `CP-F-06` Evaluación y reevaluación | `P03` | 🔴 Solo nota | Falta distinguir evaluación post-compra (`CP-F-11`) de reevaluación periódica (`CP-F-06`). |
| **Compras** | `CP-F-07` Criterios de selección | `P03` | 🟢 Cubierto | En `T03_Sel`. Validar si `GW03_ReqApr` puede omitir aprobación del **Director Ejecutivo** (3.4 #6). |
| **Compras** | `CP-F-08` Auditoría proveedores/contratistas | `P03` | 🔴 Solo nota | **Sin tarea ni flujo**; además es automatización explícita en Sección 4.1. |
| **Compras** | `CP-F-11` Seguimiento desempeño proveedores | `P03` | 🟢 Cubierto | En `T03_Eval`; añadir reporte de incumplimientos y solicitud de plan de acción. |
| **Operaciones** | `OP-F-05` Informe de operaciones | `P02` | 🟡 Incompleto | Solo en anotación; debe entregarse a `P01` Comercial para habilitar facturación. |
| **Operaciones** | `OP-F-15` Movimiento de material (entrada) | `P02` / `P03` | 🔴 Ausente en flujo | Solo está en `Ann_P02_1`. **No existe tarea de entrada de material** en `P02` ni en `P03` (nuevas adquisiciones). |
| **Operaciones** | `OP-F-16` Movimiento de material (salida) | `P02` | 🟢 Cubierto | En `T02_MatOut`; falta verificación cruzada firmada con `OP-F-15`. |
| **Operaciones** | `OP-F-42` Orden de trabajo mantenimiento | `P02` | 🟡 Carril errado | En `T02_Mant`, pero asignado a `QHSE / Mantenimiento` en vez de **Supervisor de Taller / Mantenimiento**. |
| **QHSE** | `QHSE-F-11` Plan de acción y hallazgos | `P06` | 🟢 Cubierto | Muy buen flujo; cerrar dead-end `T06_Esc` y agregar aprobación gerencial de planes (3.1 #14). |
| **QHSE** | `QHSE-F-84` Tarjeta de reporte | `P06` | 🟢 Cubierto | En `Start_P06` y `Ann_P06_1`. |

---

## 4. Clasificación de los 10 BPMN según Alcance Fase 1

- **Core Fase 1 (Automatización directa — Sección 4.1 y 4.2):** `P01`, `P02`, `P03`, `P04`, `P05`, `P06`, `P07`, `P08` (**8 procesos**).
- **Fuera de Sección 4.1/4.2 (Procesos Habilitadores / Fase 2):**
  - `P09_Gestion_Documental.bpmn`: No tiene formatos ni automatizaciones en Sección 4. Además tiene el **código de procedimiento errado** (`ADM-PO-03` en vez de **`QHSE-P-01`** y **`QHSE-F-00`**) y un bucle sin salida de rechazo.
  - `P10_Gestion_Gerencial.bpmn`: No tiene formatos en Sección 4 (consume tableros de `P05`). Tiene `T10_Cierre` como `serviceTask` en carril humano y `T10_Esc` como dead-end.
- **Proceso / Subproceso Faltante para Fase 1:**
  - **Envíos Masivos y Chatbot Comercial (`P01B` o subproceso en `P01`)** con control estricto de consentimiento **Ley 1581 de 2012 + `CP-PO-01`**.
  - **Auditoría Documental Periódica y Reporte de Incumplimientos de Proveedores (`P03B` o subproceso en `P03`)** cubriendo `CP-F-03`, `CP-F-06`, `CP-F-08` y `CP-F-11`.

---

## 5. Defectos Técnicos BPMN 2.0 y Calidad de Datos (Bloqueantes)

### 5.1 Defectos BPMN 2.0 (OMG)
1. **5 nodos *dead-end* (sin `endEvent`):** `T01_Esc` (`P01`), `T04_Alert` (`P04`), `T06_Esc` (`P06`), `T08_Esc` (`P08`), `T10_Esc` (`P10`).
2. **Actor externo `Cliente` como Swimlane interno:** `P01` y `P08` → extraer como Pool externo (Black Box) con `messageFlow`.
3. **17 fusiones implícitas** sin compuerta XOR de convergencia en `P01`–`P10`.
4. **Llamadas entre procesos:** Convertir `T01_Trans` (`P01→P02`), `T05_Plan` (`P05→P06`) y `T08_QHSE` (`P08→P06`) en `callActivity` o eventos de mensaje + agregar `intermediateCatchEvent` en `P01` para esperar cierre de `P02` antes de facturar.

### 5.2 Fórmulas de KPIs Erróneas en el Anexo A del Cliente (Riesgo Crítico para `P05`)
Antes de automatizar `QHSE-F-71` en `P05`, validar con Gerencia QHSE estas **10 fórmulas** del documento del cliente:

| Proceso | Indicador | Fórmula Actual (Anexo A) | Error | Fórmula Correcta Sugerida |
|---|---|---|---|---|
| Gerencial | Inspecciones Gerenciales | `(Realizadas / Programadas) * 1` | Truncado (`* 1`) | `(Realizadas / Programadas) * 100` |
| Administrativa | Programa de Bienestar | `(Programadas / Ejecutadas) * 100` | **Invertida** | `(Ejecutadas / Programadas) * 100` |
| Administrativa | Gestión Capacitaciones | `(Programadas / Ejecutadas) * 100` | **Invertida** | `(Ejecutadas / Programadas) * 100` |
| Comercial | Cumplimiento Facturación | `(Meta / Real) * 100` | **Invertida** | `(Real / Meta) * 100` |
| Operativa | Tiempo Respuesta Logística | `(T. alistamiento - T. solicitud) * 100` | **Error dimensional** | `T. alistamiento - T. solicitud` (h/días) |
| Operativa | Cumplimiento Mantto | `(Programadas / Ejecutadas) * 100` | **Invertida** | `(Ejecutadas / Programadas) * 100` |
| Operativa | Índice Ejec. Ingeniería | `(Recibidas / Ejecutadas) * 100` | **Invertida** | `(Ejecutadas / Recibidas) * 100` |
| QHSE | Acciones Correctivas | `(Reportados / Cerrados) * 100` | **Invertida** | `(Cerrados / Reportados) * 100` |
| QHSE | Programa Inspecciones | `(Programadas / Ejecutadas) * 100` | **Invertida** | `(Ejecutadas / Programadas) * 100` |
| QHSE | Tarjetas de Reportes | `(Recibidos / Gestionados) * 100` | **Invertida** | `(Gestionados / Recibidos) * 100` |
