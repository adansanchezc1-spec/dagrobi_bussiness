# Ciclo Documental IHC: Personas, JTBD, Modelo Mental y Modelo Conceptual — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Marco IHC / DCU** | ISO 9241-210 · Don Norman (Modelo Mental/Conceptual, Affordances, Signifiers, Feedback) · Jakob Nielsen (10 Heurísticas) · Leyes de Hick, Fitts y Miller |
| **Trazabilidad** | `docs/01-requirements/requirements.md` · `use-cases.md` · `business-rules.md` |

---

## 1. Análisis de Usuarios: Arquetipos (Personas) y Jobs To Be Done (JTBD)

> [!NOTE]
> Los siguientes 5 arquetipos se derivan de los 15 roles documentados en `requirements.md` §4 y se marcan con `[SUPUESTO]` en sus hábitos de dispositivo/entorno hasta validarse en las entrevistas de Sprint 0 (`SUP-UX-01`–`SUP-UX-05`).

### Persona 1: Supervisor / Ingeniero de Campo (Operaciones — `M02`)
- **Contexto:** `[SUPUESTO]` Trabaja en locaciones de pozo (Llanos, Magdalena Medio, Putumayo) con celular Android de gama media o tableta, luz solar fuerte y conectividad 3G/4G intermitente.
- **Dolor actual:** Llena informes `OP-F-05` en papel o Excel al final del turno, envía fotos por WhatsApp y sufre retrasos cuando un equipo no tiene calibración o falta una firma Pre-Job.
- **JTBD:** *"Cuando estoy en pozo listo para iniciar o cerrar una operación, quiero completar el checklist Pre-Job/Post-Job y subir evidencias desde mi celular sin perder datos si cae la señal, para despachar a tiempo y cumplir con QHSE sin reprocesos nocturnos."*

### Persona 2: Coordinador de Operaciones / Gestión Comercial (`M01` + `M02`)
- **Contexto:** Oficina en Bogotá (pantalla 1366–1920 px), atiende múltiples clientes simultáneamente, alterna hoy entre Odoo, correo Outlook, WhatsApp y carpetas de SharePoint.
- **Dolor actual:** Doble digitación de clientes y oportunidades, propuestas con versiones perdidas (`COM-F-06/11`), y llamadas constantes para saber si Operaciones ya recibió el tiquete o si el personal tiene certificados vigentes.
- **JTBD:** *"Cuando un prospecto pide cotización o aprueba un contrato, quiero ver todo el historial en un solo expediente y convertir la oportunidad en orden operativa con un clic, para responder más rápido que la competencia sin perder trazabilidad."*

### Persona 3: Líder QHSE / Compras / Gestión Documental (`M03`, `M05`, `M08`)
- **Contexto:** Oficina y visitas a campo/auditorías ISO (`9001/14001/45001`). Responsable de que ningún proveedor, colaborador o procedimiento esté vencido.
- **Dolor actual:** Perseguir documentos vencidos de proveedores por correo/WhatsApp, consolidar matrices `QHSE-F-21/F-71` a mano en Excel cada mes y verificar si las acciones correctivas realmente se cerraron con eficacia.
- **JTBD:** *"Cuando se acerca una auditoría o vence un documento crítico, quiero que el sistema alerte y solicite automáticamente las renovaciones antes del vencimiento, para dedicarme a mejorar la seguridad y calidad en lugar de perseguir archivos."*

### Persona 4: Gerencia General / Director de Proceso (`M10`, `M06`, `T03`)
- **Contexto:** Escritorio y móvil en desplazamientos; tiempo muy limitado. Debe aprobar propuestas de alto monto, órdenes de compra, gastos y monitorear desvíos críticos.
- **Dolor actual:** Solicitudes de aprobación dispersas en WhatsApp, correos y PDFs sin contexto comparativo ni estado real de los KPIs hasta cierre de mes.
- **JTBD:** *"Cuando tengo 10 minutos entre reuniones, quiero abrir una sola bandeja con mis aprobaciones pendientes (con el contexto financiero y documental listo) y ver qué indicadores están fuera de meta, para decidir rápido y con respaldo auditable."*

### Persona 5: Actor Externo — Cliente / Proveedor (`Portal Público` + `Portal Proveedores`)
- **Contexto:** Visitante web/WhatsApp buscando servicios de *Well Testing* o *Completamiento*, o proveedor enviando RUT/seguridad social/certificados.
- **Dolor actual:** Formularios genéricos sin respuesta rápida, incertidumbre sobre si sus documentos fueron recibidos o por qué fueron rechazados.
- **JTBD (Cliente):** *"Cuando necesito cotizar un servicio técnico de pozo o radicar una PQR, quiero resolver dudas al instante y recibir un radicado claro con fecha de respuesta."*
- **JTBD (Proveedor):** *"Cuando Advanced Gear me pide actualizar documentos, quiero cargarlos desde un enlace seguro sin crear contraseñas complejas y ver al instante si fueron aprobados o qué debo corregir."*

---

## 2. Modelo Mental Actual vs. Modelo Conceptual Propuesto (IHC)

El mayor riesgo de usabilidad en proyectos ERP/SGI es **exponer la estructura de la base de datos o del organigrama en la interfaz** en lugar de alinear el sistema con cómo trabajan las personas.

### 2.1 Comparativa: Modelo Mental (Hoy) vs. Modelo Conceptual (Plataforma)

| Dimensión | Modelo Mental Actual del Usuario (Fragmentado) | Brecha / Fricción Cognitiva | Modelo Conceptual de la Plataforma (Nuevo) |
|---|---|---|---|
| **¿Qué tengo que hacer hoy?** | *"Reviso WhatsApp, Outlook, Excel y pregunto a mi jefe qué está urgente."* | Alta carga de memoria prospectiva; dependencias invisibles; vencimientos sorpresa. | **Metáfora de "Centro de Mando y Bandeja Única"**: Todo pendiente accionable (aprobación BPMN, Pre-Job, documento por vencer, acción QHSE) converge en **Mi Bandeja** con SLA visible. |
| **¿Dónde está la información de un servicio?** | *"La cotización está en SharePoint, el cliente en Odoo, los gastos en Excel y las fotos en el chat de Operaciones."* | Pérdida de contexto; múltiples versiones del mismo archivo. | **Metáfora de "Expediente Vivo del Servicio"**: Una sola ficha maestra enlaza Cliente → Oportunidad → Propuesta → Orden Operativa → Compras → Gastos → Documentos → PQR. |
| **¿Por qué no puedo avanzar un paso?** | *"Alguien me dice tarde por teléfono que faltaba un certificado o una aprobación."* | Frustración, bloqueos tardíos y retrabajo en campo. | **Metáfora de "Compuertas de Seguridad Visibles" (Forcing Functions)**: Antes de despachar (`Pre-Job`) o cerrar (`Post-Job`), una lista de verificación clara muestra en verde/rojo qué cumple y qué bloquea, con acción directa para resolverlo. |
| **¿Qué sistema manda sobre este dato?** | *"¿Lo cambio en Odoo, en Buk o aquí? ¿Se va a borrar?"* | Desconfianza y doble digitación defensiva. | **Transparencia de Fuente Oficial (*System of Record*)**: Badge discreto en campos sincronizados (`Origen: Odoo · hace 3 min` / `Solo lectura desde Buk`), explicando por qué un dato se edita aquí o en su fuente. |
| **¿Cómo me ayuda la IA sin cometer errores?** | *"¿Y si la IA inventa un procedimiento o aprueba algo que no debía?"* | Temor a alucinaciones o filtración de datos sensibles. | **Metáfora de "Copiloto Auditado con Doble Llave"**: Toda respuesta documental muestra **citas verificables** (código + versión); toda acción de escritura muestra una **tarjeta de borrador editable que exige confirmación humana explícita** (*Human-in-the-Loop*). |

### 2.2 Diagrama del Modelo Conceptual (Objetos, Relaciones y Superficies)

```mermaid
graph TB
    subgraph Superficies["3 Superficies Segregadas (Sin Mezclar Contextos)"]
        S1["Superficie 1: Portal Interno\n(Colaboradores · OIDC + MFA + RBAC)"]
        S2["Superficie 2: Portal & Chatbot Público\n(Clientes/Visitantes · Datos Públicos + Ley 1581)"]
        S3["Superficie 3: Portal Proveedores\n(Enlace Seguro · Carga Documental + Estado)"]
    end

    subgraph Objetos["Objetos Conceptuales Centrales"]
        O_TASK["Tarea / Aprobación BPMN\n(Con SLA y acción directa)"]
        O_EXP["Expediente de Servicio\n(Oportunidad → Orden → Cierre)"]
        O_ENT["Maestro Unificado\n(Cliente · Proveedor · Activo · Persona)"]
        O_DOC["Documento Controlado\n(Metadatos + Versión + ACL)"]
        O_KPI["Indicador / Hallazgo SGI\n(Meta · Tendencia · Acción)"]
        O_AI["Copiloto IA\n(RAG con Citas + Borradores Confirmados)"]
    end

    S1 --> O_TASK
    S1 --> O_EXP
    S1 --> O_ENT
    S1 --> O_DOC
    S1 --> O_KPI
    S1 --> O_AI
    S2 -.->|"Crea Lead / PQR"| O_EXP
    S3 -.->|"Carga Evidencia"| O_DOC
```

---

## 3. Principios de IHC Aplicados a Decisiones Concretas de Interfaz

| Principio IHC / Heurística | Aplicación Concreta en Advanced Gear |
|---|---|
| **Visibilidad del estado del sistema** (Nielsen #1) | Indicador de conexión en tiempo real (`En vivo` / `Sin conexión — guardando borrador local` para campo); estado de sincronización con Odoo/Buk; barra de progreso en flujos BPMN y skeletons cuando la carga > 1 s. |
| **Coincidencia entre el sistema y el mundo real** (Nielsen #2) | Uso de códigos oficiales que ya reconocen los usuarios (`OP-F-05`, `COM-F-06`, `QHSE-F-71`), fechas `23 dic 2026`, moneda `COP $14.500.000` y terminología natural de Oil & Gas. |
| **Control y libertad del usuario** (Nielsen #3) | Deshacer (*Undo*) en acciones reversibles (filtros, archivo de borradores); navegación con migas de pan (*breadcrumbs*); confirmación modal **solo** para acciones destructivas o aprobaciones vinculantes nombrando exactamente el objeto afectado. |
| **Prevención de errores** (Nielsen #5) | Detección de NIT duplicado en vivo antes de guardar (`HU-009`); bloqueo visual preventivo de personal con certificado vencido al armar cuadrillas (`RN-08`); botón "Cerrar Orden" deshabilitado con tooltip/checklist explicando exactamente qué ítem Post-Job falta (`RN-09`). |
| **Reconocimiento antes que recuerdo** (Nielsen #6) | En aprobaciones (`UC-026`), mostrar el comparativo `CP-F-07`, presupuesto y estado documental del proveedor **en la misma pantalla de decisión**, evitando que Gerencia abra 4 pestañas para aprobar una OC. |
| **Ley de Hick** (Tiempo de decisión) | Reducir el menú principal de 13 ítems planos a **máximo 6 destinos visibles según el rol**, con divulgación progresiva de submódulos y buscador global `Ctrl + K`. |
| **Ley de Fitts** (Ergonomía y campo) | Objetivos táctiles de `≥ 44×44 px` (`48×48 px` en flujos de campo), acción primaria fija en barra inferior móvil (zona del pulgar) y acciones destructivas físicamente separadas. |
| **Feedback e Interacción en Tiempo Real** | Notificaciones push vía WebSocket/SSE (< 5 s) diferenciadas por severidad: **Toast** para confirmaciones efímeras, **Badge + Bandeja** para tareas asignadas y **Banner persistente** para incidentes QHSE críticos o caídas de integración. |
| **Privacidad y Consentimiento Ético** (Ley 1581) | Casilla de consentimiento explícita (nunca premarcada), finalidad clara y opción de supresión en captación de leads. En vistas de Talento Humano y RAG, ocultamiento silencioso de campos `SENSIBLE` sin filtrar su existencia. |

---

## 4. Casos Límite Críticos de IHC (Edge Cases)

1. **Pérdida de conectividad en pozo (Campo):** El supervisor diligencia `OP-F-05` o toma fotos Pre-Job y pierde señal 4G. La UI muestra banner ámbar `"Sin conexión · Guardado localmente (3 cambios pendientes)"`, permite continuar trabajando en `IndexedDB` y sincroniza automáticamente al recuperar señal con resolución clara si hubo conflicto.
2. **Intento de auto-aprobación (Segregación de funciones `RN-06`):** Si un director crea una requisición y tiene perfil de aprobador, la UI deshabilita el botón "Aprobar" en su propia solicitud y muestra explícitamente: *"Por control interno (RN-06), esta solicitud fue asignada automáticamente a [Siguiente Aprobador]"*.
3. **Consulta IA sin permisos ACL (`HU-039`):** Si un colaborador pregunta por salarios o contratos confidenciales, el asistente responde de forma neutra y útil sin confirmar ni revelar datos existentes: *"No tienes permisos para consultar información clasificada como Confidencial o Sensible. Puedes solicitar acceso a tu líder de área o consultar tus propios documentos en Mi Perfil."*
4. **Error de integración externa (Odoo/SharePoint caído):** La plataforma no falla ni muestra códigos HTTP `502`. Muestra: *"El registro se guardó en Advanced Gear. La sincronización con Odoo está en cola automática (reintento en curso)."*
5. **Estado vacío inicial (Día 1 de operación):** Ninguna tabla muestra simplemente `"No hay datos"`. Cada estado vacío explica qué vivirá allí, muestra una ilustración geométrica minimalista y ofrece el CTA primario correspondiente (ej. *"Crea tu primera oportunidad comercial"* o *"Importar clientes desde Odoo"*).
