# Catálogo de Herramientas (Tools) de IA por Proceso (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Versión** | 2.0 (Mapeado a los 12 procesos y 5 subprocesos refactorizados) |
| **Fecha** | 2026-12-24 |
| **Regla Innegociable** | Lecturas aplican ACL; escrituras exigen confirmación explícita; **ninguna tool puede aprobar en `SP-01` ni ejecutar SQL libre**. |

---

## 1. Matriz de Herramientas Autorizadas por Proceso BPMN

| Proceso | Herramientas de Consulta (Solo Lectura) | Herramientas de Acción (Con Confirmación) | Restricción Crítica |
|---|---|---|---|
| **P01 Comercial** | Consultar cliente (`COM-F-02`), estado de oportunidad y propuestas (`COM-F-06/11`) | Precalificar lead en Chatbot, registrar consentimiento `CP-PO-01`, crear borrador de oportunidad, ejecutar handoff (`SP-02`) | No aprueba descuentos ni propuestas (`SP-01`) |
| **P01B Campañas** | Consultar métricas de entrega/conversión y estado opt-out en `COM-F-02` | Preparar borrador de segmentación de campaña | **Prohibido disparar envíos masivos** sin validación de filtro Ley 1581 / `CP-PO-01` y confirmación humana |
| **P02 Operaciones** | Consultar orden de servicio, disponibilidad de personal (`QHSE-F-70`), activos en Odoo y estado Pre/Post-Job | Preparar borrador de informe `OP-F-05` o novedad de taller (`OP-F-42`) | No libera despacho ni cierra orden sin checklist y conciliación `OP-F-15/16` |
| **P03 / P03B Compras** | Consultar proveedor (`CP-F-03`), estado de auditoría (`CP-F-08`), vencimientos y reportes de incumplimiento | Crear borrador de requisición (`CP-F-01`) o disparar recordatorio documental (`SP-02`) | No emite OC ni levanta bloqueos de proveedor ni aprueba por Director Ejecutivo (`SP-01`) |
| **P04 Talento Humano** | Consultar estado de cumplimiento `ADM-F-01` y alertas de vigencia (solo rol autorizado) | Preparar recordatorio de capacitación | **Exclusión absoluta** de datos médicos, salud ocupacional, biometría y nómina |
| **P05 Indicadores** | Consultar KPIs vigentes (`QHSE-F-71`), metas (`QHSE-F-21`) y desviaciones | Resumir tendencias y preparar borrador de análisis de desviación | No modifica fórmulas oficiales ni metas aprobadas |
| **P06 QHSE** | Consultar hallazgos (`QHSE-F-11`), tarjetas (`QHSE-F-84`), acciones vencidas y lecciones (`QHSE-F-15`) | Crear borrador de tarjeta `QHSE-F-84` o hallazgo | No verifica eficacia ni cierra hallazgos/incidentes |
| **P07 Finanzas** | Consultar estado de facturas (`ADM-F-32` en Odoo), CxP (`ADM-F-22`) y gastos (`ADM-F-21/30`) (solo rol autorizado) | — (solo consulta autorizada) | Prohibido contabilizar en Odoo, aprobar gastos o programar pagos |
| **P08 PQR** | Consultar estado de ticket (`COM-F-03/04`), SLA y resumen de encuestas (`COM-F-07/08`) | Radicar borrador de PQR y preparar borrador de respuesta | No cierra PQR ni envía respuesta formal sin aprobación comercial |
| **P09 / P10** | Buscar/resumir documentos vigentes (`QHSE-F-00`) vía RAG + consultar compromisos gerenciales (`QHSE-F-03`) | Generar borrador de informe ejecutivo `P10` | Solo versiones vigentes dentro del ACL del usuario |

---

## 2. Contrato de Seguridad por Tool
Cada herramienta implementa: (1) JSON Schema estricto, (2) validación de scopes RBAC/ABAC del usuario llamante, (3) `requiresConfirmation = true` para toda escritura, (4) invocación exclusiva a servicios de aplicación Spring Boot y (5) registro inmutable en `ai_tool_invocations` con `correlationId`.
