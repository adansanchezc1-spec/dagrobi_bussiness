# Matriz de Integraciones y Estrategia de Sincronización — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 1.0 |
| **Fecha** | 2026-12-23 |

> [!WARNING]
> **Regla de ingeniería:** No se asume que ninguna integración esté habilitada de antemano. Cada conector requiere una **prueba técnica de conexión (Spike en Sprint 0)** antes de comprometer su alcance en desarrollo.

---

## 1. Matriz de Sistemas Externos

| Sistema | Capacidades / Datos a Integrar | Dirección Inicial | Mecanismo Propuesto | Validaciones Pendientes |
|---|---|---|---|---|
| **Odoo** | Contactos, CRM, ventas, alquileres, inventario, mantenimiento, pagos y facturas | Lectura primero → Bidireccional selectiva | API REST / XML-RPC / Webhooks según versión | `P-01`: Versión, hosting, módulos, límites y permisos |
| **Microsoft 365** | Outlook, Teams, SharePoint, OneDrive y calendario | Bidireccional controlada | Microsoft Graph API + OAuth2 + Subscriptions | `P-03`: Tenant, licencias, consentimiento admin y scopes |
| **Buk** | Ficha básica de colaboradores, cargo y estado | Lectura (sin nómina/salud en fase 1) | API REST oficial de Buk | `P-02`: Plan contratado, endpoints y permisos |
| **WhatsApp** | Chatbot externo, notificaciones y seguimiento | Bidireccional | WhatsApp Business Platform / BSP oficial | `P-04`: Cuenta Business, plantillas aprobadas, opt-in y webhooks |
| **Sitio Web** | Formularios de leads y widget de chatbot público | Entrada (Web → Plataforma) | Webhooks REST + JS Widget autenticado | Acceso al código/CMS y hosting |
| **Redes Sociales** | Captura de prospectos y campañas | Entrada controlada | APIs oficiales de plataforma | Autorizaciones y políticas de cada red |
| **Canva** | Material comercial / plan de publicaciones | Manual / futura | No asumir API en fase 1 | Licencias y disponibilidad API |

---

## 2. Patrones y Tipos de Integración

1. **Sincronización inicial:** Carga controlada vía tablas de staging, validación de calidad y aprobación del Data Owner.
2. **Sincronización incremental:** Consumo de cambios mediante webhooks o polling paginado con marca de agua (`updated_since`).
3. **Sincronización orientada a eventos:** Patrón **Transactional Outbox** → **RabbitMQ** → adaptadores idempotentes.
4. **Consulta bajo demanda:** Llamadas controladas vía API para datos que no conviene replicar (ej. detalle contable en Odoo).
5. **Carga analítica:** Agregación periódica para indicadores SGI y dashboards BI.
6. **Indexación documental:** Extracción de texto y actualización de embeddings en `pgvector` ante cambios en SharePoint/OneDrive.

---

## 3. Contrato Técnico Mínimo de Cada Conector

Todo adaptador dentro de `integrations/{odoo,microsoft,buk,whatsapp,web}` debe implementar:
- **Idempotencia:** Clave `idempotency_key` / `event_id` para evitar duplicados ante reintentos.
- **Trazabilidad:** Propagación de `correlation_id` desde el evento origen hasta el log del conector.
- **Resiliencia:** Reintentos con *exponential backoff*, circuit breaker y cola de mensajes fallidos (**Dead-Letter Queue — DLQ**).
- **Seguridad:** Credenciales en Secret Manager, rotación periódica y principio de mínimo privilegio (scopes mínimos).
- **Observabilidad:** Panel de salud del conector (estado, última sincronización exitosa, latencia, tasa de error y backlog).
- **Reconciliación:** Job periódico de verificación de conteos/hashes entre la plataforma y el sistema externo.
