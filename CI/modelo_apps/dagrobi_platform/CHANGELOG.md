# Changelog

## 4.3.0 · Plataforma Blanca Adaptable DagroBI (Fases 1–6 Completadas) · 2026-12-13

- **Depuración y Desacoplamiento Modular**:
  - Eliminados los módulos específicos heredados del dominio agro (`app/landing`, `app/dash`, `app/blogs`, `app/seo`, `src/dataops`, `src/chatbot_agent`, `src/finance`) y reubicados los primitivos reutilizables en `src/api/db/`, `src/bi_empresarial/domain/accounting_rules.py` y `src/bi_empresarial/adapters/llm_provider.py`, junto con el nuevo portal neutro `app/portal/`.
- **Fase 3 — Motor Determinístico de KPIs, Insights Estadísticos y `bi-dash` (`ADR-013`)**:
  - Catálogo versionado `src/bi_empresarial/catalog/kpis_v1.yaml` (31 KPIs) + funciones puras en `kpi_engine/finanzas.py` (17 KPIs) y `kpi_engine/contabilidad.py` (6 KPIs, con IVA/Retenciones marcados como `ESTIMACIÓN`) y tests dorados.
  - `StatisticalInsightsEngine` (`src/bi_empresarial/insights/engine.py`) con contrastes `SciPy` bajo verificación de supuestos (`Shapiro-Wilk` + `Levene`), anomalías (`IQR/MAD/IsolationForest`) y proyecciones `Ridge` evaluadas frente a persistencia ingenua.
  - Contrato declarativo `DashboardSpec`, parches validados `SpecPatch`, `TenantManifest` YAML adaptable, endpoints `/api/v1/bi/kpis`, `/api/v1/bi/dashboard/spec`, `/api/v1/bi/dashboard/patch` y cliente Streamlit genérico (`src/bi_dash/`).
- **Fase 4 — Talento Humano, Privacidad por Diseño y Modelo Opcional (`ADR-013`)**:
  - Implementados 8 KPIs en `kpi_engine/talento_humano.py` (`headcount`, `rotacion_personal`, `ausentismo`, `costo_nomina` marcado como `ESTIMACIÓN`, `antiguedad_promedio`, `tiempo_contratacion`, `productividad_empleado`, `distribucion_salarial`) con supresión `n >= 5` y enmascaramiento por rol.
  - Endpoints protegidos `/api/v1/bi/hr/*` (`bi_hr_router.py`) con auditoría `BiAuditLog` obligatoria y bloqueo `403` sin rol `rrhh`/`owner`.
  - Modelo opcional `insights/turnover_model.py` apagado por defecto, activable únicamente con `base_legal_rrhh` + `autorizacion_cliente_rrhh=true`, validación temporal y calibración agregada por grupo sin atributos sensibles.
- **Fase 5 — Reportes Ejecutivos PDF/HTML y Agente de Personalización NL (`ADR-013`)**:
  - `ExecutiveReportRenderer` (`src/bi_empresarial/reporting/renderer.py`) con gráficos Matplotlib/Seaborn, escape XSS y exportación multipágina vía `/api/v1/bi/reports/export?format=html|pdf`.
  - `DashboardCustomizationAgent` (`src/bi_empresarial/agents/customization.py`) con conversión determinista + respaldo LLM opcional a `SpecPatch` validado con Pydantic v2 (sin código ejecutable), defensa anti-inyección, aprobación humana obligatoria (`/api/v1/bi/dashboard/nl-patch`, `/api/v1/bi/dashboard/patch`) e integración en `bi-studio`.
- **Fase 6 — Contenedores, CLI Multi-Tenant, Pruebas OWASP/E2E y Documentación**:
  - Añadido `infra/docker/bi-dash.Dockerfile`, salud y límites en `docker-compose.yml` / `docker-compose.prod.yml`, proxy `/bi/dash/` protegido con `auth_request` en Nginx y `cloudbuild.yaml`.
  - CLI `scripts/new_tenant.py` para aprovisionar un tenant completo desde manifiesto YAML en un comando, script `locustfile.py`, suite OWASP/aislamiento/E2E y documentación integral (`C4`, `BPMN`, guía de catálogo y `runbook.md`).

## 4.3.0-dev · BI Empresarial Fases 1–2 (Multi-Tenancy RLS, Ingesta Segura, Mapeo y Estudio Gradio v1) · 2026-12-13

- **Fase 1 — Seguridad y Multi-Tenancy (`ADR-008`, `ADR-009`, `ADR-010`)**:
  - Desacoplamiento `identity.users` + `identity.memberships` con roles (`owner`, `analyst`, `viewer`) y `is_platform_admin` (migración `0008` con *backfill* idempotente).
  - Claims JWT `tid`, `uid`, `roles`, `aud` compatibles hacia atrás, resolución RBAC sin correos administrativos hardcoded (`PLATFORM_ADMIN_EMAILS`), esquema `bi` con `FORCE ROW LEVEL SECURITY` y rol `bi_app` (`NOBYPASSRLS`) en migración `0009`, `TenantScopedCache` y gateway de sesión BI por cookie opaca + introspección (`POST /api/v1/bi/session`, `GET /api/v1/bi/session/introspect`).
- **Fase 2 — Dominio, Ingesta Segura, Calidad DAMA, Mapeo y `bi-studio` (`ADR-011`, `ADR-012`)**:
  - Contratos hexagonales Pydantic v2 en `src/bi_empresarial/domain/` (`ClientSpec`, esquemas canónicos de `finanzas`, `contabilidad` y `talento_humano`, `MappingProposal`/`MappingSpec`, `DataQualityReport` con nota de gestión no asesora e invariantes puros de partida doble, ecuación patrimonial y `k-anonymity` `n >= 5`).
  - Conectores seguros `CsvXlsxConnector` (sin macros, bloqueo de zip-bombs, neutralización de fórmulas y plantillas descargables) y `ReadOnlySqlConnector` (`READ ONLY`, `statement_timeout`, DSN cifrado con `FernetCipherAdapter`).
  - Perfilado, validación DAMA-BOK con bloqueo ante errores críticos o descuadres contables, agente de mapeo híbrido (`ColumnMappingAgent`) con sanitización *anti-prompt-injection* y confirmación humana obligatoria, seudonimización HMAC-SHA256 de PII y persistencia bajo RLS (migración `0010`).
  - Endpoints `/api/v1/bi/*` (`bi_ingestion_router.py`) y servicio Estudio Gradio v1 (`src/bi_studio/`, `infra/docker/bi-studio.Dockerfile`, ruta `/bi/studio/` en Nginx).

## 4.2.0 · Rediseño Editorial Magazine de Blogs (`#blog-editorial` y `/blogs/` · 20 Guías + Simuladores JS) · 2026-12-11

- **Sección Editorial en Landing (`app/landing/index.html` + `landing.css`)**: Transformada `#blog-editorial` a formato de revista ejecutiva *Botanical Obsidian & Bio-Emerald* con métricas del centro de conocimiento (`20 Guías`, `20 Simuladores JS`), riel táctil de clústeres temáticos con *deep-linking* (`?cluster=...`), tarjeta insignia dividida para `#01 Arbitraje SIPSA (D4)` y retícula fotográfica WebP/JPG con insignias de simulador interactivo.
- **Hub Editorial y 20 Monografías SEO (`app/blogs/`)**: Unificados los 21 documentos HTML bajo el sistema compartido `app/blogs/assets/blogs_v42.css` y `app/blogs/assets/blogs_v42.js` (principio DRY), incorporando header *glassmorphism* con isotipo oficial y menú hamburguesa móvil (`#blog-menu-toggle`), buscador instantáneo insensible a tildes con atajo `/` y botón de limpieza, filtros con conteo en vivo, portadas fotográficas temáticas en los 20 artículos, botón de salto directo `⚡ Ir al simulador` e índice móvil colapsable (`.mobile-toc-drawer`) para lectura inmediata sin desbordamiento horizontal en pantallas de `320px`.

## 4.1.1 · Diseño Responsive Integral para Celular (Portal, Auth, Suite D1–D8, OLAP y DataMaster-AI) · 2026-12-11

- **Portal y Vistas de Acceso (`app/landing/`)**: Implementado menú hamburguesa accesible con *drawer* *glassmorphism* (`#mobile-menu-toggle` + `#primary-nav`), CTAs táctiles a ancho completo (`>= 46px`), prevención de auto-zoom en iOS (`font-size: 16px` en inputs/selects), modal comercial tipo *bottom-sheet* (`90dvh`), soporte a `env(safe-area-inset-bottom)` y márgenes móviles adaptativos en el gráfico interactivo de «¡Prueba nuestro sistema!».
- **App Dashboard, OLAP y DataMaster-AI (`app/dash/`)**: Convertida la navegación de 10 tableros en barra horizontal deslizable tipo app nativa (`scroll-snap-type: x proximity` con autocentrado), añadido acordeón móvil de filtros (`#mobile-filters-toggle`) con contador de filtros activos, grilla 2×2 compacta para KPIs, riel deslizable de *prompts* sugeridos en `DataMaster-AI`, desactivación de `scrollZoom` táctil accidental en el mapa `D2` y reducción de márgenes izquierdos en barras horizontales (`D4`, `D6`, `D7`) para pantallas `320px–680px`.

## 4.1.0 · Portada Cinematográfica B2B, Vista Previa «¡Prueba nuestro sistema!», Guía App/IA y Dashboard Split-Canvas Cero-Colisiones · 2026-12-10

- **Portada Cinematográfica y Activos Fotográficos (`app/landing/`)**: Procesadas e integradas 8 fotografías agroindustriales optimizadas en `.webp` (63–115 KB) y `.jpg` progresivo (`app/landing/assets/img/showcase/`). Implementado carrusel deslizable de 6 escenas en el fondo del Hero con cápsula narrativa sincronizada, header fijo inicialmente transparente (`.site-header--hero`) con transición *glassmorphism*, colorimetría OKLCH v3 (*Botanical Obsidian & Bio-Emerald*) y contraste reactivo al cursor (`#hero-mouse-aura` + `.spotlight-card` mejorado).
- **Demostración en Vivo y Guía de Onboarding (`#prueba-sistema` & `#guia-plataforma`)**: Añadida consola interactiva **«¡Prueba nuestro sistema!»** que renderiza en vivo gráficos reales del Dashboard (`D4` Arbitraje entre plazas y `D8` Pronóstico ML IC 95%) por cultivo con carga diferida de Plotly.js, acompañada de una guía visual paso a paso que orienta al cliente sobre qué es **La App Dashboard (`D1–D8 + OLAP`)** y qué es **`DataMaster-AI`**.
- **Reingeniería *Split-Canvas* del Dashboard (`app/dash/` · `ADR-007`)**: Evaluada y descartada la migración a Streamlit para preservar seguridad JWT/`CSP`, eficiencia FinOps y `DataMaster-AI`. Desacoplados los subplots compuestos (`D4`, `D5`, `D6`) en tarjetas independientes, extraídos títulos y unidades al DOM HTML fuera del SVG, eliminadas las 33 etiquetas estáticas superpuestas en el mapa `D2`, añadida altura elástica + control Top 12/20 al Sankey `D3`, incorporado `ResizeObserver` global e integrado el banner de **Pregunta Estratégica de Negocio (`A1–J1`)** y guía de lectura en todos los tableros `D1–D8`.
- **Calidad y Contratos (`tests/unit/test_ux_landing_and_dashboard_contracts.py`)**: Añadida suite unitaria validando optimización CWV de imágenes, estructura SEO/accesibilidad de la landing, catálogo de preguntas `D1–D8` y ausencia de colisiones SVG.

## 3.1.0 · UX QuantIX v2 (Colorimetría, Testimonios, CTA Modal, WhatsApp, GA4) + Módulo Finanzas/Contabilidad Cloud SQL · 2026-12-01

- Refinada la colorimetría *Bone & Emerald Editorial v2* (`design_tokens.css`, `landing.css`) con alternancia tonal Hueso (`#F7F5EE`), Mineral Salvia (`#EEF4F0`) y Bosque Profundo (`#0A2317`), métricas certificadas en el Hero, banda de fuentes oficiales y retícula Bento 6-col (3+2) para los 5 servicios sin tarjetas huérfanas.
- Añadida la sección de **Testimonios y Validación Sectorial** (`#testimonios`), un **Modal Inteligente de Solicitud Comercial** conectado en vivo a `POST /api/v1/leads/request`, el **botón flotante de WhatsApp Business** (en landing y dashboard) y **Google Analytics 4** sin envío de PII (`analytics.js` + CSP actualizada en `infra/docker/nginx.conf`).
- Creado el esquema PostgreSQL **`finance`** (migración Alembic `0006_clients_finance_accounting.py`) con 10 tablas para clientes B2B (con cálculo DIAN de dígito de verificación NIT), solicitudes comerciales, contratos, catálogo **PUC Colombia**, facturación electrónica (IVA/Retefuente/ReteICA en `NUMERIC(18,2)`), recaudos, gastos FinOps, Libro Diario con trigger diferido de **Partida Doble** y 4 vistas analíticas (`vw_trial_balance`, `vw_income_statement`, `vw_cash_flow_monthly`, `vw_accounts_receivable_aging`).
- Implementados `AccountingFacade`, estrategias tributarias (`src/finance/`), endpoints protegidos `/api/v1/finance/*` y el kit de despliegue en **Google Cloud SQL PostgreSQL 16** (`infra/docker-compose.gcp.yml`, `infra/gcp/setup_cloud_sql.ps1`, `infra/gcp/migrate_local_to_gcp.ps1`, `docs/07-operations/gcp-cloud-sql-setup.md`).

## 3.0.1 · Identidad corporativa QuantIX (Bone & Emerald Editorial) · 2026-12-01

- Incorporados los activos oficiales de marca **QuantIX** desde `Agrostatsbussiness/social_networks/brand_assets` en `app/landing/assets/img/` (`quantix-logo-master.svg`, `quantix-logo-official.png`, `quantix-avatar-isotipo.png`, `quantix-banner-social.png`, `quantix-banner-facebook-1640x856.png`) junto con el isotipo vectorial optimizado `quantix-isotipo.svg` (y respaldo compatible en `agrostats-logo.svg`).
- Actualizada la identidad visual del portal corporativo (`app/landing/*.html`) y de la suite analítica (`app/dash/index.html`) al wordmark editorial *Fraunces* cursiva **Quant***IX*, token color hueso (`--bone: #F7F5EE`), enlaces sociales oficiales (`@QuantIXColombia`, `@quantix.co`), metadatos Open Graph (`quantix-banner-social.png`) y paleta libre de tonos naranjas/amarillos.
- Depurada la duplicación CSS del pie de página en `app/dash/assets/dashboard/dashboard_ihc.css`.
- Actualizados el título OpenAPI (`QuantIX API`), correos de verificación (`auth_router.py`), exportaciones CSV (`quantix_*.csv`), perfil administrador (`agent_router.py`) e interfaz del agente `DataMaster-AI` (`src/chatbot_agent/app.py`, `cli.py`), manteniendo compatibilidad con contratos internos y pruebas unitarias.

## 3.0.0 · IHC de matriz analítica · 2026-11-13

- Incorporadas al OLAP la selección de fuente, el filtro de período y la búsqueda server-side; los filtros activos quedan resumidos en chips.
- Añadidos tamaño de página configurable, ordenamiento accesible por columnas para la página visible y exportación CSV que respeta fuente/período/búsqueda.
- Añadidos estados vacíos, lectura de conteos, foco de teclado y diseño responsive en la matriz, compartiendo el sistema visual de Landing.
- Se tomó `App_agro` como referencia de interacción; no se importó su `data_store` ni afirmaciones/capacidades del producto anterior.

## 3.0.0 · Modelo operativo y trazabilidad · 2026-11-12

- Añadido el modelo operativo de seis funciones combinables, la asignación de liderazgo y aceptación para los cinco servicios, el ciclo comercial y RACI.
- Generado BPMN 2.0 con DI para colaboración de extremo a extremo, cinco subprocesos de servicio, operación DataOps e onboarding digital. El índice técnico declara v4 como referencia normativa.
- Añadido paquete versionado de prompts para levantamiento, diseño, RACI, BPMN, auditoría y sincronización documental; exige referencias verificables y bloquea capacidades inventadas.
- Separadas la descarga de fuentes (worker canónico `src.dataops`) y la imputación explícita. La salida imputada es derivada, lleva hashes/conteos/marcas y queda `requires_review`; no se publica como observación oficial.
- La evidencia local no permite afirmar que la antigua herramienta descargara e imputara los ficheros: no se encontró manifiesto atribuible a esa ejecución. La suite local pasa 41 pruebas; ingestión real, Docker y aceptación del BPMN en modelador siguen pendientes.
- Reorganizada la primera vista de BPMN para mostrar un resumen legible de Cliente ↔ AgroStats; el selector de servicio conduce a cinco diagramas de entrega detallados. Los pools expandidos contienen carriles y secuencias visibles.
- Añadida una paleta suave para diferenciar eventos, decisiones, mensajes, servicios y tareas, con rutas de mensaje separadas por el espacio entre pools.

## 3.0.0 · Reingeniería modular B2B · 2026-11-10

- Añadidas las rutas canónicas `app/landing` y la nueva suite privada `app/dash/index_v3.html`; Nginx no sirve las copias antiguas.
- Landing actualizada al catálogo empresarial de cinco servicios, onboarding limpio, slot de precios y tokens visuales OKLCH compartidos.
- Registro pendiente con verificación por correo de un solo uso; login emite JWT solo tras verificar.
- Añadida API FastAPI con contratos de procedencia, endpoints autenticados D1–D8/OLAP y healthchecks de PostgreSQL.
- Añadido ingestor configurable SIPSA Socrata, importación de archivos oficiales explícita, reintentos, snapshots Bronze con SHA-256 y curation Silver. No se fabrican filas ni se presenta un Parquet anterior como extracción nueva.
- Añadidos modelos PostgreSQL separados en esquemas `identity`/`analytics` y migraciones Alembic.
- Añadidos Docker multi-stage, gateway Nginx, Compose con worker, PostgreSQL persistente y volumen Bronze.
- Añadidos contratos D1–D8, registro de fuentes, ADRs, C4, catálogo de servicios y BPMN con BPMN DI.
- Estado de control y operación marcado como pendiente de ejecución: no se afirma cobertura aprobada, carga nacional inicial ni despliegue healthy.
- El SOAP vigente de SIPSA-P y conectores tabulares UPRA/IDEAM/CSAA requieren integración/verificación adicional antes de considerar completa la cobertura nacional.

---

## Reingeniería incremental · 2026-11-10

- Añadido el catálogo inicial de cinco servicios agroempresariales B2B y límites explícitos del alcance.
- Documentados contratos de datos y estados de publicación para D1–D8 y OLAP, vinculados a la evidencia que existe en el snapshot.
- Añadidos procesos BPMN para onboarding y flujo DataOps.
- Añadida una landing comercial con navegación y slot modular para planes/precios.
- El servidor local sirve la landing en `/`, la suite en `/dashboard` y conserva la vista previa de evidencia en `/evidence`.
- Añadida una API FastAPI versionada con healthcheck, matriz de disponibilidad, contratos por tablero y adaptador a la evidencia SQLite.
- Corregida la extracción Socrata para fallar explícitamente ante respuestas inválidas, circuit breaker abierto o páginas fallidas, en vez de entregar silenciosamente un extracto parcial como completo.
- Añadidas utilidades DataOps para validar columnas/nulos, deduplicar por clave lógica y normalizar plazas/unidades sin convertir magnitudes de forma implícita.
- Añadidos registro/login corporativo, almacenamiento SQLite aislado, hashing PBKDF2, JWT con vencimiento configurable y formulario que conserva el token de sesión antes de redirigir.
- Añadida una suite por pestañas D1–D8 + OLAP: usa Plotly para orígenes observados, abastecimiento mensual, snapshot de precios e índice de insumos; mantiene los tableros sin datos en estado vacío y limita explícitamente la tabla OLAP a la muestra disponible.
- Añadidos contratos FastAPI por tablero (`/api/v1/dashboards/{dashboard_id}`), con payloads tipados solo para las vistas con una base local parcial y `data: null` para las que carecen de fuente.
- Se conserva la implementación analítica SQLite y sus brechas conocidas durante la transición.

La API y las vistas señaladas arriba son una primera entrega de desarrollo. No se declaran completos la verificación de correo/dominio, el renderizado de todos los tableros, la cobertura de pruebas ni el despliegue Docker.
