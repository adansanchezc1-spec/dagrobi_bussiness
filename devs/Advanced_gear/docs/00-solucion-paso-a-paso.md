# Guía Integral: Cómo Será la Solución Propuesta Paso a Paso — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 (Guía ejecutiva y técnica de comprensión integral) |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN → DEVELOPMENT → CONTROL → OPERATIONS` |
| **Audiencia** | Gerencia, Dueños de Proceso, Product Owner y Equipo de Ingeniería |

---

## Propósito de Este Documento

Este documento explica **en lenguaje claro y paso a paso** qué estamos construyendo para Advanced Gear, **por qué se diseña así**, **cómo funcionará en la operación diaria** y **en qué orden se construirá y desplegará** sin interrumpir los sistemas que la empresa ya usa hoy (Odoo, Microsoft 365, Buk y WhatsApp).

---

## Paso 1 — Entender Qué Problema Resolvemos (Antes vs. Después)

Advanced Gear ya cuenta con herramientas valiosas (Odoo, Microsoft 365, Buk, WhatsApp, Excel/Word), pero la información está **fragmentada**. La solución **no pretende reemplazar todo de golpe**, sino crear una **capa central inteligente** que conecte todo bajo una sola verdad.

| Situación Actual (Fragmentada) | Solución Propuesta (Plataforma Integrada) |
|---|---|
| Datos repetidos en Odoo, Excel, correos y WhatsApp | **Registro único** en PostgreSQL con matriz clara de fuente oficial |
| Múltiples versiones de formatos y documentos | **Control documental único** (metadatos/versiones en plataforma + archivos en SharePoint) |
| Seguimientos manuales de vencimientos y aprobaciones | **Motor BPMN 2.0** con tareas automáticas, timers SLA y escalamientos |
| Indicadores armados manualmente al cierre de mes | **Dashboards en tiempo real** con fórmulas oficiales (`QHSE-F-71`) y alertas |
| Consultas lentas entre áreas y dependencia de personas | **Asistente IA interno** (respuestas con citas y permisos) + **Chatbot público** |

```mermaid
flowchart TB
    subgraph Hoy["Sistemas que Advanced Gear YA Usa"]
        O["Odoo\n(Ventas, Inv, Finanzas)"]
        M["Microsoft 365\n(SharePoint, Teams, Outlook)"]
        B["Buk\n(Talento Humano)"]
        W["WhatsApp / Web\n(Clientes y Prospectos)"]
    end

    subgraph Plataforma["NUEVA PLATAFORMA CENTRAL ADVANCED GEAR"]
        CORE["1. Núcleo de Datos y Seguridad\nPostgreSQL · Identidad · RBAC · Auditoría"]
        BPM["2. Motor de Procesos BPMN\n10 Procesos · Tareas · Aprobaciones · SLA"]
        MOD["3. 10 Módulos de Negocio\nComercial · Operaciones · Compras · TH · QHSE\nFinanzas · Documental · BI · PQR · Gerencia"]
        IA["4. Inteligencia Artificial Controlada\nChatbot Público · Asistente Interno · RAG + Tools"]
    end

    O <--> CORE
    M <--> CORE
    B <--> CORE
    W <--> IA
    CORE --> BPM --> MOD
    CORE --> IA
    MOD --> IA
```

---

## Paso 2 — Qué Hacemos Primero Antes de Programar (Sprint 0: Semanas 1–2)

Antes de escribir una sola pantalla, cerramos las bases para no construir sobre supuestos:

1. **Verificamos accesos reales (Spikes técnicos):** Probamos conexión a Odoo, Microsoft Graph, Buk y WhatsApp Business para confirmar exactamente qué APIs están disponibles (`P-01` a `P-04`).
2. **Definimos la "Fuente Oficial" de cada dato:** Por ejemplo, Odoo sigue siendo el libro contable oficial, Buk sigue siendo el maestro de ficha laboral y SharePoint almacena los archivos, mientras la plataforma central gobierna procesos, relaciones, metadatos e indicadores.
3. **Validamos los 10 procesos BPMN con cada área:** Revisamos en taller los diagramas `P01` a `P10` para confirmar cargos reales, montos de aprobación (`P-08`) y tiempos límite (SLA).
4. **Recolectamos formatos y fórmulas vigentes:** Cotejamos los formatos reales (`COM-F`, `CP-F`, `OP-F`, `ADM-F`, `QHSE-F`) y las fichas `QHSE-F-21 / F-71` (`P-10`, `P-14`).

**Resultado del Paso 2:** Todo el equipo y la Gerencia aprueban exactamente qué se va a construir, sin sorpresas ni reprocesos.

---

## Paso 3 — Cómo Construimos la Base Técnica (Sprints 1–3: Semanas 3–8)

En lugar de hacer 10 aplicaciones sueltas, primero construimos el **chasis común** sobre el que vivirán todos los módulos:

1. **Seguridad e Identidad Centralizada:** Un solo inicio de sesión corporativo (OIDC) con verificación MFA para cargos sensibles y permisos exactos por área, rol y nivel de confidencialidad (`Pública`, `Uso Interno`, `Confidencial`, `Sensible`).
2. **Base de Datos Central (`PostgreSQL`):** Guarda el modelo canónico de clientes, proveedores, órdenes, documentos, procesos e indicadores, con detección automática de duplicados (ej. NIT normalizado) y auditoría inmutable de cada cambio.
3. **Mensajería Confiable y Tiempo Real (`Outbox + RabbitMQ + WebSocket/SSE`):**
   - Cada vez que ocurre un evento importante (se aprueba una orden, vence un documento, entra un lead), el sistema lo guarda de forma segura en PostgreSQL y lo publica en RabbitMQ.
   - Si Odoo o WhatsApp fallan por unos minutos, el evento **no se pierde**: se reintenta automáticamente y, si persiste el error, alerta a TI en el panel de salud.
   - En paralelo, los usuarios conectados ven las actualizaciones en pantalla en menos de 5 segundos.
4. **Motor de Procesos BPMN 2.0 y Bandeja de Tareas:** Cada usuario tiene una bandeja unificada donde ve sus pendientes, aprobaciones y vencimientos.

---

## Paso 4 — Cómo Funcionará en la Vida Real (Recorrido Punta a Punta)

Para visualizar cómo se conectan todos los módulos, sigamos el recorrido completo de un servicio real en Advanced Gear:

```mermaid
flowchart LR
    A["1. Cliente escribe\nWeb / WhatsApp"] --> B["2. Chatbot Público\nCaptura Lead + Ley 1581"]
    B --> C["3. Comercial (P01)\nCalifica y Aprueba\nPropuesta"]
    C --> D["4. Operaciones (P02)\nValida Personal/Equipos\nPre-Job y Ejecución"]
    D --> E["5. Compras (P03)\nSi requiere insumos:\nOC y Docs Proveedor"]
    D --> F["6. Cierre y Finanzas (P07)\nChecklist Post-Job\nConciliación Odoo"]
    F --> G["7. BI y Gerencia (P05/P10)\nKPIs en vivo + PQR (P08)\nAsistente IA Interno"]
```

### Etapa A — Captación y Venta (`M01 Comercial` + `Chatbot Público` + `P01`)
1. Un cliente potencial escribe por **WhatsApp** o llena el formulario del **sitio web**.
2. El **Chatbot Público** responde sus dudas usando únicamente información pública aprobada, solicita su autorización de datos (**Ley 1581**), detecta si ya existe en el maestro y crea el **Lead**.
3. Al instante, el asesor comercial recibe la notificación en su portal, califica la oportunidad y elabora la propuesta técnica y económica (`COM-F-06 / F-11`).
4. Si la propuesta supera el monto límite, el motor BPMN la envía automáticamente a la bandeja de **Gerencia** para aprobación.
5. Cuando el cliente aprueba y envía su orden/contrato, Comercial convierte la oportunidad en **Orden de Servicio** con un clic — disparando automáticamente el proceso operativo.

### Etapa B — Planificación y Ejecución en Campo (`M02 Operaciones` + `M04 Talento Humano` + `P02`)
6. **Operaciones** recibe la orden y asigna cuadrilla y equipos.
7. El sistema valida automáticamente contra **Talento Humano (`M04`)** que las certificaciones del personal estén vigentes y contra **Activos/Odoo** que las herramientas estén disponibles y calibradas. **Si algo está vencido o en mantenimiento, el sistema bloquea el despacho y alerta.**
8. Se registra la salida de materiales (`OP-F-15`), la reunión **Pre-Job**, la ejecución diaria con evidencias (`OP-F-05`), el retorno de materiales y cualquier mantenimiento requerido (`OP-F-42`).
9. La orden **no puede cerrarse** hasta completar el **Checklist Post-Job**. Al cerrarse, notifica automáticamente a Comercial y Finanzas.

### Etapa C — Soporte Transversal en Paralelo (`Compras`, `QHSE`, `Documental`, `Finanzas`)
- **Si se necesitan insumos (`M03 Compras` / `P03`):** El área crea una requisición; Compras cotiza, selecciona (`CP-F-07`) y el sistema valida que el proveedor tenga sus documentos vigentes (si falta alguno, se los solicita automáticamente mediante `UC-014`). La OC se aprueba según matriz y al recibir se evalúa al proveedor (`CP-F-11`).
- **Si ocurre una novedad o hallazgo (`M05 QHSE` / `P06`):** Cualquier colaborador reporta el hallazgo/incidente (`QHSE-F-11/13`). Si es crítico, alerta de inmediato a Gerencia; se investiga causa raíz, se asignan acciones con temporizadores SLA y no se cierra hasta verificar eficacia.
- **Documentos controlados (`M08 Documental` / `P09`):** Todos los formatos, procedimientos y evidencias mantienen versión única y permisos en la plataforma, con los archivos físicos organizados en SharePoint/OneDrive.
- **Control financiero (`M07 Finanzas` / `P07`):** Gastos de campo (`ADM-F-30`), gastos administrativos (`ADM-F-21`) y cuentas por pagar (`ADM-F-22`) se vinculan a la orden de servicio y se concilian con Odoo sin duplicar la contabilidad.

### Etapa D — Indicadores, Gerencia y Asistente IA Interno (`M06`, `M09`, `M10`, `T02`)
10. Al cierre de cada operación o periodo, el **Motor BI (`P05`)** actualiza automáticamente los indicadores (`QHSE-F-21 / F-71`). Si un indicador sale de meta, alerta al dueño del proceso y solicita plan de acción.
11. El cliente recibe automáticamente su **encuesta de satisfacción** y cualquier **PQR (`P08`)** queda controlada con SLA y escalamiento.
12. **Gerencia (`P10`)** consulta el panel ejecutivo en tiempo real, aprueba solicitudes y controla compromisos.
13. **El Asistente IA Interno** permite a cualquier colaborador autenticado preguntar en lenguaje natural:
    - *"¿Qué dice el procedimiento vigente para inspección pre-job?"* → Responde usando **RAG (`pgvector`)** filtrando primero sus permisos (ACL) y citando código y versión exacta del documento.
    - *"¿Cuál es el estado de la orden #45 y qué documentos le faltan al proveedor X?"* → Consulta las **APIs de negocio** en vivo (nunca SQL libre).
    - *"Crea un borrador de hallazgo QHSE por fuga menor en equipo B-12"* → Prepara el borrador estructurado y **espera confirmación explícita del usuario** antes de guardarlo y auditarlo. *(Nunca aprueba pagos, compras ni cierres críticos por su cuenta).*

---

## Paso 5 — Despliegue Incremental por Releases (Sin Frenar la Empresa)

La entrega se divide en **3 Releases progresivos** durante ~24–28 semanas para generar valor temprano y reducir riesgo:

| Release | Sprints | Qué Recibe Advanced Gear en Operación |
|---|---|---|
| **MVP (Release 1)** | Sprints 0–4 | Base segura (IAM/RBAC), PostgreSQL maestro, lectura inicial Odoo, motor BPMN, **Módulo Comercial completo** y **Chatbot Público** captando leads. |
| **Release 2** | Sprints 5–8 | **Operaciones y Activos**, **Compras y Proveedores**, **Talento Humano**, **QHSE/SGI**, **Administrativo-Financiero** y **Gestión Documental** (SharePoint). |
| **Release 3 (Producción v1.0)** | Sprints 9–12 | **Indicadores BI**, **PQR**, **Panel Gerencial**, **Asistente IA Interno (RAG + Tools)**, integraciones ampliadas (WhatsApp/Buk/M365), pruebas integrales, capacitación y estabilización. |

---

## Paso 6 — Garantías de Calidad, Seguridad y Éxito

1. **Seguridad desde el diseño:** MFA, RBAC/ABAC, cifrado en tránsito y reposo, cumplimiento Ley 1581 de 2012 y exclusión total de datos médicos/nómina del chatbot.
2. **Calidad verificable:** Pruebas unitarias (≥ 80% en lógica crítica), pruebas de procesos BPMN (rechazos y timeouts), pruebas adversariales de IA (`0` fugas ACL) y firma UAT por cada dueño de proceso.
3. **Continuidad asegurada:** Respaldos cifrados automáticos con ensayo real de restauración antes de salir a producción, monitoreo 24/7 en Grafana y capacitación práctica a cada área.

---

### Documentos Relacionados para Profundizar
- **Historias de usuario detalladas:** [user-stories.md](01-requirements/user-stories.md)
- **Especificación formal de requerimientos:** [requirements.md](01-requirements/requirements.md)
- **Los 10 procesos BPMN visuales:** [process-inventory.md](03-processes/process-inventory.md)
- **Arquitectura técnica y ADRs:** [architecture.md](04-architecture/architecture.md)
- **Planificación Scrum detallada:** [roadmap-scrum.md](06-development/roadmap-scrum.md)
