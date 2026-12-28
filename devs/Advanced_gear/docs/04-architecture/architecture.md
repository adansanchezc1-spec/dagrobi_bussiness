# Documento de Arquitectura de Software — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Alineada a la refactorización de 17 modelos BPMN 2.0 — Sección 4 y SGI 2026) |
| **Fecha** | 2026-12-24 |
| **Fase PDCO** | `PLAN → DEVELOPMENT` |
| **Skill Activa** | `02-architecture` (Arquitectura y Patrones de Software) |
| **Estilo Arquitectónico** | Monolito Modular + Arquitectura Hexagonal (Ports & Adapters) + Orquestación BPMN 2.0 + Eventos Outbox |

---

## 1. Visión Ejecutiva y Alineación con Procesos Refactorizados

La arquitectura se diseña directamente sobre el catálogo refactorizado de **17 procesos BPMN 2.0** (`docs/03-processes/`):
- **10 procesos Core Fase 1:** `P01` (Comercial + Chatbot + RRSS), `P01B` (Envíos Masivos Correo/WhatsApp Ley 1581 / `CP-PO-01`), `P02` (Operaciones, Materiales `OP-F-15/16` y Taller `OP-F-42`), `P03` (Compras, Director Ejecutivo y Bodega), `P03B` (Auditoría Documental y Reporte Automático de Incumplimientos de Proveedores `CP-F-08`), `P04` (Talento Humano con auditoría automática `ADM-F-03` y vigilancia continua), `P05` (Indicadores SGI `QHSE-F-21/71` con validación de fórmulas), `P06` (QHSE Hallazgos, Tarjetas `QHSE-F-84` y Lecciones `QHSE-F-15`), `P07` (Administrativo-Financiero con flujos separados para `ADM-F-21/22/30/32`) y `P08` (Bifurcación Encuestas BI `COM-F-07/08` vs. PQR `COM-F-03/04`).
- **2 procesos Habilitadores Fase 2:** `P09` (Gestión Documental bajo `QHSE-P-01` / `QHSE-F-00`) y `P10` (Gestión Gerencial `GER-F-01/02/04/05`, `QHSE-F-03`).
- **5 subprocesos transversales reutilizables:** `SP-01` (Matriz de Autoridad y bloqueo de auto-aprobación), `SP-02` (Notificaciones Multicanal con fallback), `SP-03` (Validación Documental y Vigencias), `SP-04` (Integración Idempotente Outbox → RabbitMQ → DLQ) y `SP-05` (Escalamiento SLA Preventivo/Vencido).

Se adopta un **monolito modular con arquitectura hexagonal**, evitando tanto el monolito acoplado como microservicios prematuros. Los adaptadores de integración y workers de eventos se despliegan desacoplados para escalar sin fragmentar el dominio.

---

## 2. Ecosistema de Herramientas del Cliente a Conectar

| Herramienta del Cliente | Procesos BPMN que la Consumen | Protocolo / Adaptador | Rol en la Arquitectura |
|---|---|---|---|
| **Odoo** | `P01`, `P02`, `P03`, `P07`, `SP-04` | REST / XML-RPC / Webhooks (idempotente) | Activos, inventario/movimientos (`OP-F-15/16`), órdenes de compra (`P03`), facturación (`ADM-F-32`) y contabilidad oficial (`P07`). |
| **Microsoft 365** *(Outlook, Teams, SharePoint, OneDrive)* | `P01B`, `P09`, `SP-02`, `SP-04`, `T02 IA` | Microsoft Graph API + OAuth2 | Correo masivo y transaccional (Outlook), alertas y asistente interno (Teams), repositorio binario documental (`QHSE-P-01` en SharePoint/OneDrive). |
| **WhatsApp Business Platform** | `P01`, `P01B`, `P08`, `SP-02`, `SP-04` | API Oficial WhatsApp Business / BSP | Chatbot comercial, campañas con opt-in/opt-out (`CP-PO-01`), notificaciones multicanal y seguimiento de PQR. |
| **Sitio Web y Redes Sociales** | `P01` | Webhooks / APIs oficiales RRSS / Widget | Captura automática de leads en `COM-F-02` con validación de consentimiento Ley 1581 y `CP-PO-01`. |
| **ERP / RRHH (Buk u Odoo RRHH — por validar `P-02`)** | `P04`, `SP-04` | Puerto `EmployeeDirectoryPort` (Adapter) | Sincronización de datos básicos autorizados de colaboradores. *Nota: Buk se mantiene desacoplado tras un puerto porque no aparece en las caracterizaciones SGI del cliente.* |
| **Canva** | Comercial / Marketing | Manual en Fase 1 (sin asumir API) | Generación de piezas gráficas para campañas de `P01B`. |

---

## 3. Arquitectura Lógica por Capas

| Capa | Responsabilidad | Tecnologías Propuestas |
|---|---|---|
| **Canales y Presentación** | Portal web interno, portal externo de proveedores (`P03B`), formularios `P01`–`P10`, bandejas `SP-01`, dashboards `P05`/`P10` | React + TypeScript + Vite (Tailwind CSS / shadcn/ui), Teams, WhatsApp, Web |
| **API y Seguridad** | Contratos REST/OpenAPI v1, OIDC/OAuth2, MFA, RBAC/ABAC (`ADM-PO-03`), rate limiting | Java 21 + Spring Boot + Spring Security |
| **Aplicación** | Casos de uso, orquestación de `callActivity`, comandos auditables y mappers | Servicios de aplicación por bounded context |
| **Dominio** | Entidades ricas, máquinas de estado, validador de fórmulas KPI (`P05`), puertos hexagonales | Java 21 puro (cero dependencia de frameworks externos) |
| **Orquestación BPMN** | Ejecución de los 12 procesos + 5 subprocesos (`SP-01`..`SP-05`), `callActivity`, `intermediateCatchEvent`, timers SLA y `messageFlow` | Camunda 8 o Flowable (decisión final en Sprint 0) |
| **Datos y Conocimiento** | Fuente central ACID, tabla `outbox_events`, catálogo maestro (`COM-F-02`, `CP-F-03`, `QHSE-F-00`) y vectores RAG | PostgreSQL 16+ (+ `pgvector`), Supabase (opcional), Redis (caché/presencia) |
| **Mensajería y Tiempo Real** | Publicación durable (`SP-04`), backoff exponencial, DLQ y notificaciones en vivo (`SP-02`) | Transactional Outbox + RabbitMQ + WebSocket / SSE |
| **Integraciones** | Adaptadores idempotentes hacia Odoo, Microsoft Graph, WhatsApp, RRSS y ERP/RRHH | `integrations/{odoo,microsoft,whatsapp,social,hr}` |
| **Inteligencia Artificial** | AI Gateway, Chatbot Comercial (`P01`), Asistente Interno con RAG + ACL y Tools de dominio | API LLM desacoplada + `pgvector` + Tools Backend |
| **Observabilidad y DevOps** | Trazabilidad por `correlationId`, métricas técnicas/BPM, backups cifrados y CI/CD | OpenTelemetry, Grafana, Docker, GitHub Actions, Flyway |

> Ver vistas estructurales e interacción en [component-diagram.md](diagrams/component-diagram.md), [class-diagram.md](diagrams/class-diagram.md), [sequence-diagram.md](diagrams/sequence-diagram.md) y [deployment-diagram.md](diagrams/deployment-diagram.md).

---

## 4. Decisiones Clave de Datos y Tiempo Real

### 4.1 PostgreSQL vs. Supabase vs. Firebase (`ADR-001`)
- **PostgreSQL** es la base relacional central obligatoria para integridad referencial entre los 12 procesos, transacciones ACID, auditoría inmutable y `pgvector` para RAG.
- **Supabase** es una opción gestionada válida sobre PostgreSQL (previa validación de región, SLA, PITR y costos), siempre bajo la regla de que **ningún cliente frontend escribe tablas de negocio saltándose Spring Boot**.
- **Firebase/Firestore** queda descartado como base maestra del ERP/SGI.

### 4.2 Ejecución de `SP-04` (Outbox) y `SP-02` (Tiempo Real)
1. Spring Boot confirma la transacción de negocio y escribe el evento en `outbox_events` con `idempotencyKey` y `correlationId`.
2. El publicador entrega el evento a **RabbitMQ** (`SP-04`), donde el worker invoca la API externa (Odoo / M365 / WhatsApp / RRHH).
3. Ante fallos transitorios, `SP-04` ejecuta reintentos con *exponential backoff*; si se agotan, deriva a **DLQ** e invoca `SP-02` para alertar a Soporte Técnico.
4. Para usuarios en línea, `SP-02` despacha en < 2–5 s vía **WebSocket/SSE** y aplica fallback a Outlook/Teams/WhatsApp respetando horarios y Ley 1581.

---

## 5. Estructura de Paquetes del Backend (Hexagonal)

```text
com.advancedgear
├── shared/                     # Auditoría append-only, outbox, value objects, Ley 1581
├── identity/                   # IAM, OIDC/MFA, RBAC/ABAC (ADM-PO-03)
├── commercial/                 # P01 (Leads, COM-F-02, Propuestas) + P01B (Campañas/Opt-out)
├── operations/                 # P02 (Órdenes, OP-F-05/15/16/42, Pre/Post-Job, Taller)
├── procurement/                # P03 (Requisiciones, OC, Bodega) + P03B (Auditoría CP-F-08, Incumplimientos)
├── people/                     # P04 (Auditoría automática ADM-F-03, Formación ADM-F-01, Vigencias)
├── analytics/                  # P05 (Motor de fórmulas validadas QHSE-F-71, Metas QHSE-F-21, BI)
├── qhse/                       # P06 (Hallazgos QHSE-F-11, Tarjetas F-84, Lecciones F-15)
├── finance/                    # P07 (ADM-F-21 Gastos, F-22 CxP, F-30 Campo, F-32 Facturación Odoo)
├── pqr/                        # P08 (Bifurcación Encuestas COM-F-07/08 vs PQR COM-F-03/04/10)
├── documents/                  # P09 (Fase 2: QHSE-P-01, Listado Maestro QHSE-F-00, SharePoint)
├── executive/                  # P10 (Fase 2: Revisión Gerencial GER-F-01/02/04/05, QHSE-F-03)
├── process/                    # Motor BPMN + Subprocesos SP-01..SP-05 + Bandeja unificada
├── ai/                         # AI Gateway, Chatbot P01, RAG pgvector, Tools por dominio
└── integrations/               # Adaptadores: {odoo, microsoft, whatsapp, social, hr}
```

### Identidad Visual Corporativa (Portal Web)
- **Tipografía:** `Calibri` (`'Segoe UI', system-ui, sans-serif` fallback).
- **Paleta:** Rojo `#FF0000` (acciones primarias/alertas), Negro `#000000` (texto/encabezados), Blanco `#FFFFFF` (fondos), Gris `#BFBFBF` (bordes), Rosado `#FFAFAF` (alertas preventivas).

---

## 6. ADRs Actualizados
- [ADR-001: Centralización de datos en PostgreSQL](ADR/ADR-001-centralizacion-postgresql.md)
- [ADR-002: Monolito modular hexagonal y desacoplamiento de conectores](ADR/ADR-002-monolito-modular-hexagonal.md)
- [ADR-003: Motor BPMN 2.0 (17 modelos) y subproceso SP-04 Outbox/RabbitMQ](ADR/ADR-003-motor-bpmn-y-eventos-outbox.md)
- [ADR-004: Arquitectura de IA segura (Chatbot P01 + RAG pgvector + Tools Backend)](ADR/ADR-004-arquitectura-ia-segura-rag-tools.md)
