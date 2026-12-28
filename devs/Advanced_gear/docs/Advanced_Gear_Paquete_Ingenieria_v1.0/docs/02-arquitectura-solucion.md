# Documento 02. Arquitectura de solución
**Advanced Gear OFS S.A.S. · Versión 1.0 · Borrador de arquitectura**

## 1. Decisión arquitectónica
Construir una plataforma modular con PostgreSQL como núcleo relacional de datos propios, backend como autoridad de negocio, BPMN para procesos, eventos durables para integraciones y WebSocket/SSE para actualizaciones visibles en tiempo real. Integrar Odoo, Buk y Microsoft 365 sin sustituirlos de forma prematura.

## 2. Arquitectura lógica
1. **Canales:** aplicación web interna, portal externo, web pública, WhatsApp Business, Teams/Outlook y futuras redes sociales.
2. **Experiencia:** React + TypeScript; vistas por rol, formularios, bandejas de trabajo, tableros y chat.
3. **API y seguridad:** Spring Boot, REST/OpenAPI, OAuth2/OIDC, Spring Security, RBAC/ABAC, rate limiting.
4. **Dominio:** módulos funcionales separados por bounded context, reglas y servicios de aplicación.
5. **Orquestación:** motor BPMN con tareas humanas, timers, gateways, eventos, SLA y escalamiento.
6. **Integración:** adaptadores para Odoo, Microsoft Graph, Buk y WhatsApp; webhooks y consumidores asíncronos.
7. **Datos:** PostgreSQL; pgvector para conocimiento documental; almacenamiento de objetos para archivos; Redis para caché/presencia.
8. **Mensajería:** RabbitMQ y patrón transactional outbox/inbox para eventos confiables.
9. **Tiempo real:** WebSocket o SSE desde backend; opcional Supabase Realtime para notificaciones de cambios de UI tras evaluación.
10. **IA:** AI Gateway, orquestador, RAG, herramientas backend autorizadas, proveedor LLM intercambiable.
11. **Operación:** Docker, CI/CD, secretos, logs, métricas, trazas, backups y recuperación.

## 3. Stack recomendado
| Capa | Tecnología propuesta | Decisión |
|---|---|---|
| Frontend | React + TypeScript + Vite; Next.js para páginas públicas SEO si se requiere | Confirmar SEO/portal |
| UI | Tailwind CSS + shadcn/ui | Propuesta |
| Backend | Java 21 + Spring Boot | Propuesta base |
| Seguridad | Spring Security + OIDC/OAuth2 | Integrar proveedor de identidad corporativo |
| Base de datos | PostgreSQL administrado | Fuente de verdad para dominios propios |
| Vector search | pgvector | RAG documental |
| Caché | Redis | Solo efímero/caché |
| Eventos | RabbitMQ + outbox/inbox | Eventos durables |
| BPM | Camunda/Flowable u otro motor evaluado | No cerrar sin revisar ciclo de vida/licencia |
| Tiempo real | WebSocket/SSE | Canal principal de la app |
| Archivos | SharePoint/OneDrive o object storage según clasificación | Definir repositorio oficial |
| IA | API LLM intercambiable; OpenAI API como candidato | No acoplar dominio al proveedor |
| Observabilidad | OpenTelemetry + Grafana/stack compatible | Métricas, logs, trazas |
| DevOps | Docker + CI/CD + IaC | Ambientes separados |
| Pruebas | JUnit, Testcontainers, Playwright, Postman/Newman, k6 | Pirámide de pruebas |

## 4. PostgreSQL vs Supabase vs Firebase
### PostgreSQL (recomendado como núcleo)
- Adecuado para relaciones entre clientes, oportunidades, órdenes, proveedores, activos, documentos, aprobaciones e indicadores.
- Transacciones ACID, restricciones, integridad referencial, SQL y reporting.
- Control claro de ownership, auditoría, migraciones y gobierno.
- Debe desplegarse como servicio administrado con backups, alta disponibilidad y recuperación.

### Supabase (opción de plataforma gestionada)
Supabase se apoya en PostgreSQL y puede acelerar Auth, Storage y Realtime. Puede utilizarse si la evaluación de residencia/región, SLA, backups/PITR, RLS, costos, límites y operación satisface los requisitos. No se recomienda permitir que el frontend escriba directamente tablas de negocio saltándose Spring Boot. Supabase Realtime puede servir para refresco de interfaz, no como cola durable ni motor BPM.

### Firebase
No se recomienda como base central de este sistema. Firestore/documentos puede complicar integridad relacional, transacciones de procesos largos, consistencia entre dominios, trazabilidad y reporting corporativo. Puede ser útil en prototipos móviles o notificaciones específicas, pero no como registro maestro de ERP/SGI.

## 5. Tiempo real: modelo propuesto
- Escritura de negocio: API Spring Boot → transacción PostgreSQL.
- En la misma transacción se inserta evento en tabla outbox.
- Publicador procesa outbox y publica en RabbitMQ.
- Consumidores actualizan proyecciones, integraciones, alertas y notificaciones.
- WebSocket/SSE notifica a clientes autorizados.
- Redis puede apoyar presencia, caché y fan-out, pero no conserva el registro durable.
- Integraciones externas pueden ser near-real-time según webhooks, cuotas y disponibilidad del proveedor.

**Objetivo inicial propuesto:** p95 de actualización en la interfaz menor a 5 segundos para eventos internos críticos; medir y validar con carga real.

## 6. Datos y modelo canónico inicial
Entidades sugeridas:
- Organización, usuario, rol, permiso, equipo, proceso.
- Tercero, cliente, contacto, proveedor, contratista, consentimiento.
- Lead, oportunidad, actividad, propuesta, contrato, tiquete.
- OrdenServicio, asignación, trabajador, competencia, herramienta, activo, movimientoMaterial, mantenimiento.
- Requisición, cotización, comparativo, ordenCompra, recepción, evaluaciónProveedor.
- Colaborador, documentoColaborador, capacitación, certificación.
- Documento, versiónDocumento, clasificación, aprobaciónDocumento, retención.
- Indicador, fórmulaIndicador, medición, meta, alerta.
- Riesgo, aspectoAmbiental, requisitoLegal, auditoría, inspección, incidente, hallazgo, acciónCorrectiva.
- Gasto, cuentaPorPagar, facturaEmitida, soporteFinanciero.
- PQR, encuesta, conversación, mensaje, consentimientoCanal.
- InstanciaProceso, tarea, aprobación, eventoAuditoría, integraciónSync, outboxEvent.

Cada entidad debe incluir ID interno estable, ID externo cuando exista, source_system, timestamps, estado, tenant/ámbito cuando aplique, clasificación y metadatos de auditoría.

## 7. Integración y sincronización
- **Odoo:** comenzar en lectura para inventario de modelos/campos; luego sincronización selectiva y escrituras explícitamente aprobadas. Revisar versión, endpoints, webhooks, permisos y límites.
- **Microsoft 365:** Microsoft Graph para correo/calendario/Teams/SharePoint según scopes; OAuth y consentimiento administrador.
- **Buk:** validar API, permisos, datos disponibles y contrato; limitar datos sensibles.
- **WhatsApp:** usar canal oficial Business Platform/proveedor autorizado; verificar plantillas, webhooks, ventanas y consentimiento.
- **Excel/Word:** convertir formatos prioritarios en formularios estructurados después de mapear campos, versiones y aprobaciones.
- Todas las integraciones: idempotencia, correlación, reintentos con backoff, dead-letter queue, reconciliación y panel de salud.

## 8. IA empresarial
### Componentes
- AI Gateway: autenticación, rate limit, cuotas y selección de modelo.
- Orquestador: clasifica intención y decide si responde, consulta o propone acción.
- RAG: ingesta, OCR si procede, fragmentación, embeddings, metadatos y ACL.
- Tools: servicios de dominio con schemas tipados y permisos.
- Guardrails: validación de entrada/salida, protección de datos, prompt injection, confirmaciones.
- Telemetría: calidad, latencia, costo, groundedness, tool success y escalamiento.

### Asistente público
Responde sobre información pública, capta lead, califica intención, registra consentimiento y deriva a comercial. Nunca accede a información interna.

### Asistente interno
Autenticado; responde sobre documentos y datos que el usuario puede consultar. Puede proponer crear lead, tarea, requisición o hallazgo, pero toda escritura pasa por API, autorización, validación y auditoría. Aprobaciones, pagos y decisiones críticas requieren confirmación humana.

### RAG y datos vivos
- Documentos: embeddings + metadatos + ACL; devolver fragmentos con referencias.
- Datos transaccionales actuales: APIs de dominio con filtros de autorización; no SQL libre desde LLM.
- No indexar indiscriminadamente información sensible.
- Aplicar permisos antes de recuperar fragmentos y antes de devolver respuesta.

## 9. Seguridad y privacidad
- Clasificación: pública, uso interno, confidencial, alineada a ADM-PO-03.
- MFA para administradores y perfiles privilegiados.
- RBAC por rol y ABAC por proceso, área, cliente, asignación y clasificación.
- Cifrado TLS y cifrado en reposo; llaves y secretos en secret manager.
- Segregación dev/test/prod y datos enmascarados en pruebas.
- Auditoría inmutable/append-only para eventos críticos.
- Protección contra abuso de API, CSRF/XSS/SQLi/SSRF, control de archivos y antivirus.
- Retención y eliminación conforme a política, finalidad y obligaciones legales.
- Consentimiento trazable para campañas; bajas y listas de supresión.
- Revisiones de privacidad para datos de salud, biométricos, nómina y datos de clientes/pozos.

## 10. Despliegue y continuidad
Ambientes: desarrollo, QA/UAT y producción. Pipeline CI con análisis estático, dependencias, pruebas, migraciones y despliegue controlado. Backups automáticos, PITR si está disponible, pruebas periódicas de restauración y runbooks. RPO/RTO, región, SLA y alta disponibilidad deben ser aprobados.

## 11. Decisiones pendientes
- Nube y región de despliegue.
- Motor BPM y su licenciamiento/ciclo de vida.
- Proveedor de identidad.
- Repositorio documental oficial.
- Supabase gestionado vs PostgreSQL administrado propio.
- Límites de tiempo real, usuarios concurrentes y volúmenes.
- Retención, RPO/RTO, disponibilidad y presupuesto.
