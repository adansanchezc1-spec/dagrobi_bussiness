# Documento 06. Calidad, pruebas, seguridad y operación
**Versión 1.0 · Plan de aseguramiento**

## 1. Referentes
Aplicar según alcance y versiones vigentes que se confirmen: ISO/IEC/IEEE 29148 (requerimientos), ISO/IEC 25010 (calidad), BPMN 2.0, UML 2.x, OWASP ASVS/Top 10/API Security, DAMA-DMBOK como referencia de gobierno, y estándares SGI que Advanced Gear determine aplicables (por ejemplo ISO 9001, ISO 14001, ISO 45001, RUC y NORSOK S-006 cuando correspondan). No se presume certificación ni aplicabilidad automática.

## 2. Atributos de calidad
- Adecuación funcional y trazabilidad.
- Rendimiento y capacidad.
- Disponibilidad y recuperabilidad.
- Seguridad y privacidad.
- Compatibilidad e interoperabilidad.
- Usabilidad y accesibilidad.
- Mantenibilidad y capacidad de prueba.
- Observabilidad y auditabilidad.

## 3. Estrategia de pruebas
| Nivel | Objetivo | Herramientas candidatas |
|---|---|---|
| Unitarias | Reglas de dominio y validaciones | JUnit |
| Integración | DB, colas, adaptadores y transacciones | Testcontainers |
| Contratos | Compatibilidad entre APIs | OpenAPI/contract tests |
| E2E | Flujos de usuario completos | Playwright |
| API | Autenticación, permisos y reglas | Postman/Newman |
| Rendimiento | p95, concurrencia, colas y carga | k6 |
| Seguridad | SAST, dependencias, DAST y pentest | OWASP tooling |
| BPMN | Caminos felices, errores, timers y compensaciones | Tests de proceso del motor elegido |
| IA | Groundedness, ACL, prompt injection y tool calls | Dataset de evaluación propio |

## 4. Puertas de calidad
- PR revisado y pipeline verde.
- Migración de base probada en ambiente temporal.
- No secretos en código ni logs.
- Pruebas de permisos por rol y clasificación.
- Contratos de integración validados.
- UAT aprobada por el dueño del proceso.
- Backup y restauración verificados.
- Observabilidad y runbook listos antes de producción.

## 5. Seguridad
Controles: MFA, mínimo privilegio, segregación de funciones, RBAC/ABAC, cifrado, secret manager, rotación de credenciales, protección de APIs, antivirus/validación de archivos, logs centralizados, alertas, gestión de vulnerabilidades, pruebas de penetración, respuesta a incidentes y revisión periódica de accesos.

## 6. Continuidad
Definir RPO/RTO por servicio y criticidad. Probar restauración, pérdida de región, caída de cola, indisponibilidad de Odoo/Buk/M365, expiración de token, mensajes duplicados y recuperación de workflows. Definir procedimiento manual temporal por proceso crítico.

## 7. Operación
Dashboards técnicos: disponibilidad, errores 5xx, latencia p95/p99, uso CPU/memoria, conexiones DB, backlog RabbitMQ, retraso outbox, fallos de conectores, WebSocket desconectados, costo IA y tasa de errores IA. Definir on-call, severidad, escalamiento y comunicación.

## 8. UAT
Cada proceso tendrá casos positivos, negativos, permisos, excepciones, vencimientos, reintentos, duplicados, auditoría y recuperación. Los usuarios clave firman aceptación de reglas y resultados antes del despliegue.
