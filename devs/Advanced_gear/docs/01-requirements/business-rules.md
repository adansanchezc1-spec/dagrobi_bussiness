# Reglas de Negocio, Políticas y Automatizaciones — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |
| **Fase PDCO** | `PLAN` · **Skill Activa:** `01-requirements` |

---

## 1. Reglas de Negocio Corporativas (`RN-01` a `RN-12`)

| ID | Regla de Negocio | Política / Marco |
|---|---|---|
| **RN-01** | Toda información se clasifica en **Pública**, **Uso Interno**, **Confidencial** o **Sensible / Especial Protección**. | `ADM-PO-03` (normalizar equivalencias con seguridad) |
| **RN-02** | Los envíos comerciales o masivos solo pueden dirigirse a contactos con consentimiento verificable, finalidad registrada y opción de baja/supresión. | Ley 1581 de 2012 · `CP-PO-01` |
| **RN-03** | Datos de salud ocupacional, biométricos, nómina y expedientes médicos tienen acceso estrictamente segregado y **no son consultables por el chatbot general**. | Ley 1581 de 2012 · Privacidad |
| **RN-04** | Credenciales, tokens, llaves API y secretos nunca se almacenan en código, prompts, documentos ni logs. | OWASP / Seguridad |
| **RN-05** | Cada entidad tiene una única fuente oficial (*System of Record*); ningún sistema puede sobreescribir datos ajenos sin regla explícita de resolución de conflictos. | Gobierno de Datos |
| **RN-06** | Propuestas, órdenes de compra, gastos y pagos respetan estrictamente la segregación de funciones y la matriz de autoridad aprobada (`P-08`). | Control Interno |
| **RN-07** | El asistente IA **no tiene privilegios propios**; hereda el contexto/permisos del usuario y **nunca aprueba** pagos, compras, contrataciones ni cierres QHSE críticos sin validación humana. | Human-in-the-Loop |
| **RN-08** | Una orden de servicio operativa **no puede despacharse** sin verificar competencias vigentes del personal, disponibilidad/calibración de equipos y reunión pre-job. | Operaciones / QHSE |
| **RN-09** | Una orden de servicio **no puede cerrarse** (ni pasar a facturación) sin completar evidencias, retorno de materiales y checklist post-job. | Operaciones / Finanzas |
| **RN-10** | Todo hallazgo o acción correctiva QHSE requiere evidencia de ejecución y verificación formal de eficacia antes del cierre. | SGI / ISO 9001 |
| **RN-11** | Todo indicador debe tener fórmula, unidad, periodicidad, fuente oficial, responsable, meta y regla para datos faltantes (`QHSE-F-71`). | SGI / BI |
| **RN-12** | Toda integración externa debe ser idempotente (sin duplicar transacciones ante reintentos), auditable y contar con política de reintentos y cola de errores (DLQ). | Ingeniería / Integración |

---

## 2. Clasificación de Información

| Nivel | Ejemplos | Tratamiento y Control |
|---|---|---|
| **Pública** | Portafolio de servicios, contenido web aprobado, información comercial pública | Puede publicarse y consultarse desde el chatbot público. |
| **Uso Interno** | Organigrama, procedimientos, formatos, inventarios e indicadores internos | Acceso exclusivo a colaboradores autenticados según rol. |
| **Confidencial** | Precios, contratos, propuestas, finanzas, datos de clientes y operaciones de pozos | Acceso restringido (RBAC/ABAC), cifrado y auditoría de consulta/descarga. |
| **Sensible / Especial Protección** | Salud ocupacional, biometría, datos médicos, expedientes disciplinarios y nómina | Control reforzado, autorización expresa, auditoría estricta y **exclusión de RAG/chatbot general**. |

---

## 3. Catálogo de Automatizaciones Empresariales

> [!IMPORTANT]
> **Contrato obligatorio de cada automatización:** Antes de pasar a desarrollo, cada regla debe definir sus 10 atributos: (1) Evento de inicio, (2) Condiciones, (3) Datos requeridos, (4) Responsable, (5) Acción, (6) Resultado esperado, (7) Manejo de errores, (8) Política de reintentos, (9) Evidencia de ejecución y (10) Regla de escalamiento.

| ID | Área | Automatización | Disparador (Trigger) | Acción Principal |
|---|---|---|---|---|
| **AUT-01** | Comercial | Captura de leads | Nuevo formulario web o conversación | Validar consentimiento, evitar duplicado y crear lead |
| **AUT-02** | Comercial | Asignación de responsable | Lead creado | Asignar asesor por reglas y notificar en tiempo real |
| **AUT-03** | Comercial | Seguimiento comercial | Oportunidad sin actividad (timer SLA) | Alertar al asesor y escalar a dirección comercial |
| **AUT-04** | Comercial | Notificación de propuesta | Propuesta enviada o aprobada | Notificar cliente/comercial y registrar trazabilidad |
| **AUT-05** | Compras | Solicitud documental | Proveedor registrado o documento por vencer | Enviar solicitud automática y abrir tarea de seguimiento |
| **AUT-06** | Compras | Evaluación de proveedor | Recepción de compra o ciclo anual | Disparar formato `CP-F-06 / CP-F-11` al responsable |
| **AUT-07** | Operaciones | Asignación de recursos | Orden de servicio aprobada | Validar disponibilidad/competencias y crear tarea de despacho |
| **AUT-08** | Operaciones | Alertas de ejecución | Actividad pendiente o pre-job incompleto | Bloquear despacho y notificar a coordinación |
| **AUT-09** | Operaciones | Cierre documental | Finalización del servicio en campo | Exigir checklist post-job y notificar a Comercial/Finanzas |
| **AUT-10** | Talento Humano | Alertas documentales | Certificación o documento próximo a vencer | Notificar colaborador y Talento Humano |
| **AUT-11** | Talento Humano | Seguimiento de formación | Capacitación programada pendiente | Enviar recordatorios y registrar incumplimiento |
| **AUT-12** | QHSE | Alertas de acciones | Acción correctiva próxima a vencer | Notificar responsable de ejecución |
| **AUT-13** | QHSE | Escalamiento crítico | Hallazgo crítico o acción vencida | Escalar inmediatamente a QHSE y Gerencia |
| **AUT-14** | Administración | Alertas de pagos | Fecha de vencimiento de CxP próxima | Notificar a Finanzas y aprobadores |
| **AUT-15** | Documental | Control de versiones | Publicación de nueva versión | Retirar versión obsoleta, notificar y reindexar RAG |
| **AUT-16** | Documental | Recordatorios de vigencia | Documento próximo a revisión periódica | Crear tarea al propietario documental |
| **AUT-17** | Indicadores | Recolección y cálculo | Cierre de periodo o evento operativo | Ejecutar cálculo, actualizar dashboard y verificar meta |
| **AUT-18** | Gerencia | Alertas ejecutivas | Indicador fuera de umbral o compromiso vencido | Notificar a Gerencia y solicitar plan de acción |
| **AUT-19** | IA | Captura conversacional | Solicitud en chat público o interno | Clasificar intención y crear borrador validado |
| **AUT-20** | IA | Escalamiento humano | Baja confianza, solicitud compleja o acción crítica | Ejecutar handoff preservando contexto autorizado |
