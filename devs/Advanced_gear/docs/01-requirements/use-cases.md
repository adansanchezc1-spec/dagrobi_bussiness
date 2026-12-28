# Especificación de Casos de Uso — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN` · **Skill Activa:** `01-requirements` |

---

## 1. Diagrama General de Casos de Uso

```mermaid
flowchart LR
    Cliente([Cliente / Prospecto])
    Proveedor([Proveedor])
    Colaborador([Colaborador])
    Comercial([Gestión Comercial])
    Operaciones([Operaciones])
    Compras([Compras])
    TH([Talento Humano])
    QHSE([QHSE / SGI])
    Admin([Admin / Finanzas])
    Doc([Resp. Documental])
    Gerencia([Gerencia])
    Aud([Admin / Auditor])

    subgraph Plataforma["Plataforma Empresarial Advanced Gear"]
        UC_AUTH[UC-001/002: Autenticación y Consulta Autorizada]
        UC_COM[UC-003..007: Ciclo Comercial y Leads]
        UC_OPS[UC-008..011: Ciclo Operativo y Cierre]
        UC_COMP[UC-012..014: Compras y Documentos Proveedor]
        UC_QHSE[UC-015/016: Hallazgos y Acciones Correctivas]
        UC_DOC[UC-017: Control Documental]
        UC_BI[UC-018/019: Indicadores y Reportes]
        UC_FIN[UC-020: Registro de Gastos y Aprobación]
        UC_TH[UC-021: Formación y Competencias]
        UC_PQR[UC-022: Gestión de PQR]
        UC_AI_PUB[UC-023: Chatbot Público]
        UC_AI_INT[UC-024/025: Asistente IA y Acciones Autorizadas]
        UC_APPR[UC-026: Aprobación de Solicitudes]
        UC_SYNC[UC-027/028: Sincronización y Auditoría]
    end

    Colaborador --> UC_AUTH
    Colaborador --> UC_AI_INT
    Cliente --> UC_AI_PUB
    Cliente --> UC_PQR
    Proveedor --> UC_COMP
    Comercial --> UC_COM
    Comercial --> UC_PQR
    Operaciones --> UC_OPS
    Compras --> UC_COMP
    TH --> UC_TH
    QHSE --> UC_QHSE
    Admin --> UC_FIN
    Doc --> UC_DOC
    Gerencia --> UC_BI
    Gerencia --> UC_APPR
    Aud --> UC_SYNC
```

---

## 2. Catálogo Maestro de Casos de Uso (`UC-001` a `UC-028`)

| ID | Caso de Uso | Actor Principal | Módulo | Proceso BPMN | Requerimientos |
|---|---|---|---|---|---|
| **UC-001** | Autenticarse en la plataforma | Colaborador | Núcleo / IAM | Transversal | `RNF-004`, `DAT-014` |
| **UC-002** | Consultar información autorizada | Colaborador | Núcleo / Datos | Transversal | `DAT-014`, `DAT-015` |
| **UC-003** | Registrar cliente | Gestión Comercial | M01 Comercial | P01 | `COM-001`, `DAT-003` |
| **UC-004** | Capturar lead desde canal digital | Sistema / Chatbot | M01 Comercial | P01 | `COM-002`, `COM-003`, `COM-004` |
| **UC-005** | Gestionar oportunidad | Gestión Comercial | M01 Comercial | P01 | `COM-005`, `COM-006`, `COM-007`, `COM-014` |
| **UC-006** | Elaborar y aprobar propuesta | Gestión Comercial | M01 Comercial | P01 | `COM-008`, `COM-009`, `COM-010` |
| **UC-007** | Convertir oportunidad en servicio | Gestión Comercial | M01 Comercial | P01 → P02 | `COM-011`, `OPE-001` |
| **UC-008** | Planificar orden de servicio | Operaciones | M02 Operaciones | P02 | `OPE-001`, `OPE-002`, `OPE-003` |
| **UC-009** | Asignar recursos (personal y activos) | Operaciones | M02 Operaciones | P02 | `OPE-004`, `OPE-005`, `OPE-006` |
| **UC-010** | Registrar ejecución en campo | Operaciones | M02 Operaciones | P02 | `OPE-007`..`OPE-012` |
| **UC-011** | Cerrar orden de servicio | Operaciones | M02 Operaciones | P02 | `OPE-013`, `OPE-014`, `OPE-015` |
| **UC-012** | Crear requisición de compra | Solicitante | M03 Compras | P03 | `COMPR-002` |
| **UC-013** | Evaluar y seleccionar proveedor | Compras | M03 Compras | P03 | `COMPR-003`..`COMPR-006`, `COMPR-013` |
| **UC-014** | Solicitar documentos a proveedor | Compras / Sistema | M03 Compras | P03 | `COMPR-007`..`COMPR-010` |
| **UC-015** | Registrar hallazgo o incidente | QHSE / Colaborador | M05 QHSE | P06 | `QHSE-004`, `QHSE-011` |
| **UC-016** | Gestionar acción correctiva y eficacia | QHSE | M05 QHSE | P06 | `QHSE-003`, `QHSE-005`, `QHSE-015`, `QHSE-016` |
| **UC-017** | Controlar documentos y versiones | Resp. Documental | M08 Documental | P09 | `DOC-001`..`DOC-010` |
| **UC-018** | Consultar indicador y tablero | Gerencia / Dueño | M06 Indicadores | P05 | `BI-001`..`BI-011`, `GER-001` |
| **UC-019** | Generar reporte ejecutivo | Gerencia | M10 Gerencial | P10 | `BI-012`, `GER-007` |
| **UC-020** | Registrar gasto o cuenta por pagar | Administración | M07 Financiero | P07 | `ADM-001`..`ADM-007` |
| **UC-021** | Gestionar formación y vencimientos | Talento Humano | M04 Talento Humano | P04 | `TH-003`..`TH-008` |
| **UC-022** | Registrar y gestionar PQR | Comercial / Cliente | M09 PQR | P08 | `PQR-001`..`PQR-008` |
| **UC-023** | Consultar mediante chatbot público | Cliente / Visitante | T02 IA | P01 | `IA-001`, `IA-007`, `IA-008` |
| **UC-024** | Consultar mediante asistente interno | Colaborador | T02 IA | Transversal | `IA-002`..`IA-006`, `IA-012` |
| **UC-025** | Ejecutar acción autorizada con IA | Colaborador | T02 IA | Transversal | `IA-009`, `IA-010`, `IA-011` |
| **UC-026** | Aprobar solicitud según matriz | Aprobador / Gerencia | T03 BPM | P01/P03/P07/P09 | `GER-006`, `COMPR-011`, `ADM-006` |
| **UC-027** | Sincronizar datos externos | Integración (Sistema) | T01 Datos | Transversal | `DAT-010`, `DAT-011`, `DAT-012` |
| **UC-028** | Consultar auditoría y trazabilidad | Administrador / Auditor | T03 Auditoría | Transversal | `DAT-008`, `RNF-007`, `RNF-016` |

---

## 3. Especificación Detallada de Casos de Uso Críticos

### UC-004: Capturar Lead desde Canal Digital
- **Actor principal:** Sistema (Web / WhatsApp Business / Chatbot Público).
- **Precondición:** El canal está habilitado y conectado al endpoint de captura o AI Gateway.
- **Flujo Principal:**
  1. El visitante diligencia formulario web o interactúa con el chatbot público.
  2. El sistema captura datos mínimos de contacto, necesidad y origen/campaña.
  3. Se valida y registra consentimiento explícito conforme a Ley 1581 de 2012.
  4. El sistema verifica posibles duplicados en la base maestra de clientes/prospectos.
  5. Se crea el lead con ID único, se asigna responsable comercial según reglas y se dispara la instancia de `P01_Gestion_Comercial`.
  6. El sistema envía notificación en tiempo real al asesor comercial asignado.
- **Flujos Alternativos:**
  - *FA-1 (Sin consentimiento):* Se restringe almacenamiento de marketing y se solicita autorización explícita.
  - *FA-2 (Duplicado detectado):* Se vincula la nueva interacción al cliente/lead existente y se notifica al responsable actual.
  - *FA-3 (Solicitud compleja en chatbot):* Se ejecuta handoff a asesor humano transfiriendo el resumen de conversación.
- **Postcondición:** Lead registrado, trazable, con consentimiento y tarea activa en bandeja comercial.

---

### UC-008 & UC-009: Planificar Orden de Servicio y Asignar Recursos
- **Actor principal:** Coordinador de Operaciones.
- **Precondición:** Existe una oportunidad ganada con orden/contrato del cliente (`UC-007`).
- **Flujo Principal:**
  1. Operaciones recibe el requerimiento transferido desde Comercial y crea la `OrdenServicio`.
  2. El coordinador define alcance, fechas, ubicación y recursos requeridos.
  3. El sistema verifica disponibilidad de personal y valida en `M04 Talento Humano` que sus competencias y documentos estén vigentes.
  4. El sistema verifica disponibilidad de activos/herramientas y su estado de mantenimiento/calibración.
  5. Se confirman las asignaciones y se genera la lista de alistamiento y salida de materiales (`OP-F-15`).
  6. Se programa la reunión pre-job y se bloquea el despacho hasta completar inspecciones previas.
- **Flujos Alternativos:**
  - *FA-1 (Personal con certificación vencida):* El sistema bloquea la asignación o exige aprobación excepcional trazable y alerta a Talento Humano.
  - *FA-2 (Equipo en mantenimiento o conflicto de horario):* El sistema alerta el conflicto y sugiere activos alternativos disponibles.
- **Postcondición:** Orden planificada con recursos validados y lista para reunión pre-job y ejecución.

---

### UC-014: Solicitar Documentos a Proveedor
- **Actor principal:** Compras (o Sistema mediante temporizador de vencimiento).
- **Precondición:** El proveedor existe en el maestro y tiene contacto autorizado.
- **Flujo Principal:**
  1. Compras selecciona el proveedor (o el motor BPM detecta vencimiento próximo).
  2. El sistema consulta la matriz de documentos requeridos según categoría y criticidad del proveedor.
  3. Se comparan documentos existentes contra requisitos y fechas de vigencia.
  4. Se identifican faltantes y próximos vencimientos.
  5. El sistema genera la solicitud documental y envía notificación automática por el canal habilitado.
  6. El proveedor carga los documentos en el portal externo segregado.
  7. El responsable de Compras revisa legibilidad, vigencia y conformidad.
  8. El sistema registra el resultado, actualiza el estado de habilitación del proveedor y archiva evidencias.
- **Flujos Alternativos:**
  - *FA-1 (Documento ilegible o incorrecto):* Se rechaza con motivo específico y se solicita corrección automática.
  - *FA-2 (Documento vencido):* Se solicita versión actualizada y se mantiene bloqueo preventivo si es crítico.
  - *FA-3 (Falta de respuesta):* Temporizadores BPM envían recordatorios periódicos; al vencer SLA se escala al jefe de Compras.
- **Postcondición:** Solicitud, evidencias, estado del proveedor y trazabilidad documental actualizados.

---

### UC-015 & UC-016: Registrar Hallazgo/Incidente y Gestionar Acción Correctiva
- **Actor principal:** QHSE / SGI (reportado por cualquier colaborador o derivado de PQR/auditoría).
- **Precondición:** Usuario autenticado con permiso de reporte.
- **Flujo Principal:**
  1. Se registra el reporte de hallazgo o incidente (`QHSE-F-11 / F-13 / F-84`) con evidencias.
  2. El motor de reglas clasifica tipo y severidad; si es crítico, dispara alerta inmediata a Gerencia y QHSE para contención.
  3. Se asigna responsable de investigación y análisis de causa raíz.
  4. Se formulan acciones correctivas/preventivas con responsable y fecha límite.
  5. El responsable ejecuta la acción y adjunta evidencias de cierre.
  6. QHSE realiza la verificación de eficacia en la fecha programada.
  7. Si es eficaz, se cierra el hallazgo y se documenta la lección aprendida.
- **Flujos Alternativos:**
  - *FA-1 (Acción vencida):* Temporizador BPM genera alerta preventiva y luego escalamiento automático a dirección.
  - *FA-2 (Acción no eficaz):* Se reabre el plan de acción y se exige nuevo análisis de causa.
- **Postcondición:** Hallazgo cerrado con verificación de eficacia auditable y trazabilidad SGI.

---

### UC-024 & UC-025: Consultar y Ejecutar Acción Autorizada mediante Asistente IA
- **Actor principal:** Colaborador autenticado.
- **Precondición:** Sesión corporativa válida con roles/permisos (RBAC/ABAC) cargados.
- **Flujo Principal:**
  1. El usuario formula una consulta o solicitud de acción en lenguaje natural (portal web o Teams).
  2. El AI Gateway autentica la sesión, aplica cuotas/guardrails y pasa la solicitud al Orquestador.
  3. Si es consulta documental, el motor RAG filtra por ACL del usuario **antes** de recuperar fragmentos en `pgvector` y responde con citas exactas.
  4. Si es consulta transaccional, el Orquestador invoca la herramienta de dominio (API backend) con el token/contexto del usuario.
  5. Si es solicitud de acción (ej. crear borrador de requisición o hallazgo), el asistente prepara un resumen estructurado y solicita **confirmación explícita** del usuario.
  6. Tras la confirmación, el backend valida reglas, ejecuta la operación (o inicia el workflow BPM si requiere aprobación) y registra la auditoría completa (`ToolInvocation`).
- **Flujos Alternativos:**
  - *FA-1 (Usuario sin permiso sobre el dato o documento):* El sistema deniega el acceso sin revelar contenido protegido.
  - *FA-2 (Acción de alto impacto: pago, aprobación de compra, cierre QHSE crítico):* La IA solo crea el borrador y deriva al flujo de aprobación humana formal (`UC-026`).
  - *FA-3 (Baja confianza o ambigüedad):* El asistente solicita aclaración o sugiere escalar al responsable humano.
- **Postcondición:** Respuesta fundamentada o acción auditada con trazabilidad completa.
