# Documento 05. Asistente de IA y automatización conversacional
**Versión 1.0 · Diseño funcional y técnico**

## 1. Objetivo
Incorporar IA como interfaz transversal para consultar información autorizada, apoyar tareas y captar oportunidades, manteniendo los procesos, permisos y aprobaciones bajo control de Advanced Gear.

## 2. Canales
- Web pública: preguntas frecuentes y captura de leads.
- WhatsApp Business: atención, seguimiento y derivación, sujeto a habilitación oficial.
- Teams/Outlook: asistente interno, búsqueda y preparación de tareas.
- Odoo: acceso contextual o panel lateral, sujeto a integración.
- Redes sociales: captura de leads mediante APIs/plataformas autorizadas.

## 3. Perfiles de asistente
### Público
Puede responder únicamente con conocimiento aprobado como público, recopilar datos mínimos de contacto, explicar servicios publicados, clasificar intención y transferir a Comercial. Debe informar cuando conversa con IA y ofrecer canal humano.

### Interno
Autenticación corporativa. Responde según permisos del usuario sobre documentos, indicadores y registros. Puede preparar borradores y proponer acciones. No debe ampliar privilegios por ser IA.

## 4. Arquitectura
Canal → AI Gateway → autenticación/consentimiento → orquestador → (RAG documental y/o tools de dominio) → validación de permisos → respuesta/cita → auditoría y métricas.

## 5. RAG documental
1. Inventariar repositorios y permisos.
2. Extraer texto y metadatos; OCR solo si se aprueba.
3. Dividir en fragmentos con referencia al documento, versión y ubicación.
4. Generar embeddings y almacenar en pgvector.
5. Aplicar ACL en la recuperación, no solo después de generar respuesta.
6. Devolver citas y fecha/versión de fuente.
7. Reindexar al cambiar versión o permisos y retirar contenido vencido.

Los datos transaccionales cambiantes no se deben resolver solo con embeddings: consultar APIs de dominio.

## 6. Herramientas (tools) por dominio
- Comercial: buscar cliente autorizado, crear borrador de lead, resumir oportunidad, registrar actividad.
- Compras: consultar estado de requisición, preparar solicitud documental, crear borrador de requisición.
- Operaciones: consultar orden asignada, checklist, estado de activo y mantenimiento.
- RRHH: consultar formación/vencimientos solo con permiso especial.
- QHSE: consultar procedimiento, crear borrador de reporte/hallazgo, consultar acciones.
- Gerencial: resumir KPIs y compromisos según rol.
Cada tool tiene schema, validación, scopes, límites, auditoría y pruebas.

## 7. Acciones y aprobaciones
Lecturas de bajo riesgo pueden ejecutarse directamente si el usuario tiene permiso. Escrituras deben mostrar resumen y pedir confirmación. Acciones de alto impacto (pagos, aprobación de compra, cambios contractuales, datos sensibles, cierre QHSE crítico) deben conservar aprobación humana formal en el workflow, no delegarse al LLM.

## 8. Seguridad IA
- Separar índices y canales público/interno/confidencial.
- Defender contra prompt injection en documentos y mensajes.
- No exponer secretos ni prompts internos.
- No permitir SQL libre ni acceso directo a credenciales.
- Filtrar resultados por usuario, área, cliente, proceso y clasificación.
- Minimizar PII enviada al proveedor LLM; revisar región, retención y contrato.
- Limitar herramientas, tokens, tasa y presupuesto.
- Registrar modelo, versión, fuentes, tool calls, confirmación y resultado.

## 9. Endpoints propuestos
- `POST /api/v1/ai/conversations`
- `POST /api/v1/ai/conversations/{id}/messages`
- `GET /api/v1/ai/conversations/{id}`
- `POST /api/v1/ai/conversations/{id}/handoff`
- `POST /api/v1/ai/feedback`

Son contratos propuestos, no APIs existentes.

## 10. Métricas y pruebas
Exactitud factual, groundedness, tasa de respuestas con citas, fuga de datos, éxito de tools, confirmaciones correctas, escalamiento a humano, latencia, costo por conversación, satisfacción y tasa de resolución. Probar prompt injection, acceso cruzado entre roles, datos obsoletos, instrucciones ambiguas y fallos de integración.

## 11. Entrega por etapas
1. Chat público FAQ y captura lead.
2. RAG interno solo lectura.
3. Tools de consulta transaccional.
4. Borradores de acciones con confirmación.
5. Escrituras controladas en procesos no críticos.
6. Ampliación de canales tras aprobación y evaluación.
