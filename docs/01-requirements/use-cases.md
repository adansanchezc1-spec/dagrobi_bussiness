# Casos de Uso por Entidad — Hub Corporativo Unificado v3.0
**Fase PDCO**: `PLAN` | **Skill Activa**: `01-requirements` | **Fecha**: `2026-12-25`

---

## 1. Contabilidad, Costos de Mantenimiento y Facturación Wompi

### UC-ACC-01: Registrar y editar costos de mantenimiento de app desplegada
- **Actor**: `HR-FIN`, `PF`, `DO`, `DIR`
- **Precondición**: Usuario autenticado con permiso `accounting:access`.
- **Flujo Principal**:
  1. El usuario abre el submódulo **Costos de Mantenimiento (Apps Desplegadas)**.
  2. Selecciona una app existente o crea un registro nuevo indicando unidad (`[DAGROBI]` / `[STATSFIRMCO]`), cliente y período (`YYYY-MM`).
  3. Rellena o edita los rubros: Cloud, Dominio/DNS/SSL, APIs/LLM, Soporte/Horas, Licencias de terceros y Tarifa cobrada al cliente.
  4. El sistema calcula en tiempo real el costo total, margen neto (%) y sugiere el asiento contable PUC.
  5. El usuario guarda; el registro queda persistido y listo para reportes FinOps o facturación.
- **Flujo Alternativo (FA-1)**: Si un monto es negativo o inválido → el sistema bloquea el guardado y resalta el campo.
- **Requerimientos**: `RF-001`, `RNF-005`.

### UC-ACC-02: Generar factura corporativa automática con logo y QR Wompi
- **Actor**: `HR-FIN`, `DA`, `DIR`
- **Precondición**: Cliente y servicios (S1–S6, SaaS o mantenimiento) seleccionados.
- **Flujo Principal**:
  1. El usuario selecciona cliente, unidad y servicios (o importa el cobro de mantenimiento de una app).
  2. El motor de precios aplica descuentos por paquete y calcula impuestos DIAN en centavos enteros.
  3. El sistema genera la factura en formato corporativo limpio con `dagrobi-logo-official.png`, datos de `NIT 1019606600-1`, QR `wompi-qr-pago.png` y botón/enlace directo `https://checkout.wompi.co/l/VPOS_RzGW6s`.
  4. El usuario puede descargar PDF/imprimir o enviarla por correo corporativo al cliente.
- **Requerimientos**: `RF-002`, `R-004`.

### UC-ACC-03: Conciliar pago Wompi y contabilizar recaudo
- **Actor**: `HR-FIN` / Webhook Wompi
- **Flujo Principal**:
  1. El cliente paga mediante QR o enlace Wompi.
  2. El sistema recibe confirmación (webhook o registro manual verificado) y cambia la factura a `APPROVED`.
  3. Se genera automáticamente el comprobante contable PUC de ingreso/banco cuadrado.
- **Requerimientos**: `RF-003`, `RNF-005`.

---

## 2. CRM, Jira Multi-Proyecto y Linear

### UC-CRM-01: Gestionar CRM estrictamente aislado en GitHub
- **Actor**: `DA`, `DIR`, `HR-FIN`
- **Flujo Principal**:
  1. Al abrir **CRM en Vivo**, el BFF consulta GitHub filtrando únicamente issues con etiqueta `crm:*`.
  2. Los issues técnicos del repositorio nunca aparecen contaminando el pipeline comercial.
  3. Al crear un nuevo lead/cuenta/soporte, el sistema asigna etiquetas `crm:*` y solo sincroniza a Jira proyecto `CRM` si el usuario marca sincronización comercial/soporte.
- **Requerimientos**: `RF-004`.

### UC-JIRA-01: Administrar tareas de Jira por proyecto (`DAG` y `CRM`)
- **Actor**: Todos los roles autorizados (`DO`, `CI`, `BI`, `PF`, `DA`, `DIR`)
- **Flujo Principal**:
  1. El usuario selecciona filtro de proyecto (`DAG`, `CRM` o `Todos`), estado y etiqueta.
  2. Visualiza la lista completa con prioridad, responsable, descripción, comentarios y estado.
  3. Puede crear nuevas tareas en `DAG` (sin código `CRM`), comentar o cambiar de estado mediante transiciones reales de Jira Cloud.
- **Requerimientos**: `RF-005`, `R-005`.

### UC-LIN-01: Operar menú integrado de Linear
- **Actor**: `DO`, `CI`, `BI`, `PF`, `DIR`
- **Flujo Principal**:
  1. El usuario accede a la vista **Linear** desde la navegación principal.
  2. Filtra por equipo, ciclo, estado o prioridad.
  3. Crea un nuevo issue, agrega comentarios o cambia el estado directamente desde el portal vía BFF GraphQL.
- **Requerimientos**: `RF-006`.

---

## 3. Equipos, Visor Interactivo de Diagramas y Organigrama

### UC-AUTH-01: Seleccionar espacio de equipo y operar bajo rol RBAC
- **Actor**: Cualquier usuario autenticado
- **Flujo Principal**:
  1. Al iniciar sesión, el usuario entra en su espacio segmentado según su **Equipo** y **Rol** (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`).
  2. Los perfiles con múltiples responsabilidades (ej. `DIR`) pueden alternar entre espacios de equipo desde el selector superior para administrar cuentas y vistas focalizadas.
- **Requerimientos**: `RF-007`, `RNF-004`.

### UC-DIAG-01 & UC-DIAG-02: Explorar diagramas interactivos y organigrama empresarial
- **Actor**: Todos los roles
- **Flujo Principal**:
  1. El usuario abre **Diagramas y Procesos** o **Organigrama**.
  2. Usa controles de **zoom, arrastre (pan), minimapa, filtro por categoría y pantalla completa** para leer diagramas sin desbordamientos.
  3. Al hacer clic en un nodo del organigrama, un panel lateral (*glassmorphism*) muestra responsabilidades RACI, agentes y tareas asociadas.
- **Requerimientos**: `RF-008`, `RF-009`, `RNF-001`.

---

## 4. Correo Corporativo, Pancha AI Business, Legal e ISO

### UC-MAIL-01: Enviar y recibir correo desde el portal corporativo
- **Actor**: Roles con permiso `mail:access`
- **Flujo Principal**:
  1. El usuario consulta su bandeja de entrada corporativa en el portal.
  2. Redacta un correo (o adjunta una factura generada con QR Wompi) y lo envía mediante el proveedor configurado en `EmailProviderPort`.
- **Flujo Alternativo (FA-1)**: Si aún no se configuran credenciales SMTP/IMAP/Gmail → el módulo muestra estado "Pendiente de conexión" y permite guardar borradores locales seguros.
- **Requerimientos**: `RF-010`.

### UC-AI-01 & UC-AI-02: Consultar y autorizar acciones de Pancha AI Business
- **Actor**: Cualquier usuario autenticado
- **Flujo Principal**:
  1. El usuario hace clic en el avatar en video (`DagroBI_video.mp4`) de **Pancha AI Business**.
  2. Realiza una consulta (ej. *"Crea una tarea en Jira DAG para revisar costos de Cloud Run"* o *"Resume los pendientes de Linear"*).
  3. Para consultas de solo lectura, Pancha responde con evidencia del portal según los permisos del usuario.
  4. Si la solicitud implica una acción de escritura, Pancha **detiene la ejecución** y presenta una tarjeta de **Solicitud de Permiso** con acción, destino y parámetros exactos.
  5. Solo cuando el usuario presiona **Aprobar**, el BFF ejecuta la acción y registra el evento en el log de auditoría ISO 42001.
- **Flujo Alternativo (FA-1)**: Si el usuario presiona **Rechazar** → la acción se cancela sin mutar ningún sistema externo.
- **Requerimientos**: `RF-011`, `RF-012`, `RNF-006`.

### UC-LEG-01 & UC-ISO-01: Gestionar documentación legal y auditoría de 7 normas ISO
- **Actor**: `HR-FIN`, `DS`, `DIR`, `AUDITOR`
- **Flujo Principal**:
  1. El usuario consulta documentos legales completos (Ley 1581, T&C, Contrato Marco B2B, NDA, SLA, Política IA) y sus alertas de vigencia.
  2. En el tablero **Cumplimiento ISO**, revisa el porcentaje de cumplimiento y evidencias enlazadas por cada una de las 7 normas ISO.
- **Requerimientos**: `RF-013`, `RF-014`.


---

## 5. Refinamientos v3.1 — Dashboard de Entregables, Alertas IA Jira/GitHub y Acceso Legal

### UC-DASH-01: Monitorear avance de entregables en el Dashboard Ejecutivo/Operativo
- **Actor**: Todos los roles (vista filtrada por área/rol; `DIR` ve todo)
- **Flujo Principal**:
  1. El usuario ingresa al **Dashboard de Entregables**.
  2. Visualiza KPIs en tiempo real: % de entregables a tiempo, tareas activas en Jira `DAG` / Linear, hitos próximos a vencer, facturación Pago Único (`S1–S6`) vs. Recurrente Mensual y alertas de cumplimiento IA.
- **Requerimientos**: `RF-016`.

### UC-AI-03: Recibir y atender advertencias proactivas de Pancha AI (Jira y GitHub)
- **Actor**: Cualquier rol con tareas en Jira/GitHub; supervisión global por `DIR`
- **Flujo Principal**:
  1. El monitor de cumplimiento de Pancha AI evalúa reglas BPMN sobre Jira (`DAG`/`CRM`) y GitHub (PRs, issues, CI).
  2. Al detectar incumplimientos (ej. ticket vencido sin actualizar, PR sin revisión >48h, rama sin pruebas), genera una advertencia clasificada por severidad y la publica en **Correos y Advertencias IA** (y opcionalmente envía aviso por correo).
  3. El usuario ve la advertencia en su espacio y puede abrir el ticket/PR o pedirle a Pancha AI ayuda para resolverlo (con aprobación *Human-in-the-Loop*).
- **Requerimientos**: `RF-017`, `RNF-006`.

### UC-LEG-02: Acceder a la aplicación y archivos legales desde el menú dedicado
- **Actor**: `DIR`, `HR-FIN`, `DS`, `AUDITOR`
- **Flujo Principal**:
  1. El usuario selecciona el menú **Archivos y App Legal**.
  2. Consulta el índice de vigencias, abre documentos normativos (Ley 1581, T&C, Contratos B2B, NDA, SLA) o lanza el acceso directo al repositorio/Drive cifrado de archivos legales.
- **Requerimientos**: `RF-018`, `RF-013`.
