# Portal Corporativo, Normativo y de Arquitectura Empresarial · DagroBI (StatsFirm Colombia)

**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com` · `no-reply@dagrobi.co`)  
**Plataforma Tecnológica Auditada**: `DagroBI · AgroStatsApp v3.2.0` (`dagrobi-app`, [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp))  
**Repositorio de Gobierno Empresarial**: [`c:\Users\ADAN\OneDrive\Documentos\Agrostatsbussiness`](file:///c:/Users/ADAN/OneDrive/Documentos/Agrostatsbussiness)  
**Marco Metodológico**: **PDCO** (*Plan · Development · Control · Operations*) + **CRISP-DM 1.0**  
**Estándares Verificados**: ISO 9001:2015 · ISO/IEC 25010:2023 (Locust 400 Usuarios) · ISO/IEC 25012 · ISO/IEC 27001:2022 · ISO/IEC/IEEE 29148 (IEEE 830) · ISO/IEC/IEEE 42010 · ISO 9241-210 (WCAG 2.2 AA · Bone & Emerald v2) · ISO/IEC 42001 · DAMA-DMBOK 2 · SWEBOK v4 · OMG BPMN 2.0.2 · Decreto 2650 (PUC Colombia / NIIF PyMEs) · Principios SOLID  

---

## 1. Mapa Ejecutivo de la Empresa y sus Productos

```mermaid
flowchart TD
    subgraph EMPRESA ["DAGROBI · StatsFirm Colombia (Consultora y Plataforma SaaS B2B · v3.2.0)"]
        subgraph PROD ["Plataforma Tecnologica Core (DagroBI · AgroStatsApp v3.2.0 · 400 Usuarios Concurrentes)"]
            P1["P1 · Portal Corporativo B2B v2 (Bone & Emerald, Bento 3+2, Modal CRM, WhatsApp, GA4) & Onboarding SMTP/JWT"]
            P2["P2 · Suite Analitica Ejecutiva D1-D8 (25 Preguntas A1-J1, 10 Pruebas y Cache L1+Redis 7 L2)"]
            P3["P3 · Explorador Multidimensional OLAP y Streaming CSV Anti-Injection (dagrobi_*.csv)"]
            P4["P4 · Agente Autonomo DataMaster-AI (ReAct + SciPy + scikit-learn + Simplex + Demo Gratuita)"]
            P5["P5 · Lakehouse Gold Databricks (agro_lakehouse.gold_star · 2.842.625 filas) + SharedCache Redis 7"]
            F1["ERP Back-Office · Clientes NIT DIAN, CRM Leads y Contabilidad Partida Doble PUC (PostgreSQL 16 / Cloud SQL)"]
        end

        subgraph SERV ["5 Servicios Profesionales B2B"]
            S1["S1 · Ingenieria de Procesos (BPMN 2.0)"]
            S2["S2 · Ciencia de Datos Agroempresarial"]
            S3["S3 · Analitica de Datos y BI Nacional"]
            S4["S4 · Curaduria y Calidad DAMA-DMBOK 2"]
            S5["S5 · FinOps y Eficiencia Operativa"]
        end
    end

    subgraph DOC_SUITE ["Sistema de Gestion Documental Empresarial (Marco PDCO e ISO)"]
        D0["00-corporate · Manual Corporativo, RACI, KPIs y Catalogo B2B"]
        D1["01-requirements (PLAN) · SRS IEEE 830 (RF-001..030), Casos de Uso y ERD (incl. schema finance)"]
        D2["02-architecture (PLAN a DEV) · Arquitectura C4 v3.2, Redis L2, SOLID y ADRs (ADR-001..008)"]
        D3["03-development (DEVELOPMENT) · OpenAPI 3.1 (36 Endpoints), SciPy, Torneo ML, Simplex y PUC"]
        D4["04-testing (CONTROL) · Matriz ISO (12 Normas), Plan Pruebas (TC-001..020) y Carga Locust 400u"]
        D5["05-maintenance (OPERATIONS) · Runbook Docker 5 Servicios / Cloud SQL GCP, Sizing 400u y DRP"]
        D6["06-process-diagrams · Atlas Maestro de 17 Diagramas de Procesos"]
    end

    P1 & P2 & P3 & P4 & P5 & F1 --> D0
    S1 & S2 & S3 & S4 & S5 --> D0
    D0 --> D1 --> D2 --> D3 --> D4 --> D5 --> D6
```

---

## 2. Índice Maestro de Documentación Empresarial (PDCO)

| Fase PDCO / Skill | Documento Normativo | Alcance y Contenido Principal |
|---|---|---|
| **Gobierno Corporativo** | [**Manual Corporativo, Estratégico y Modelo Operativo (`docs/00-corporate/corporate-manual.md`)**](docs/00-corporate/corporate-manual.md) | Misión, Visión, Política de Cero Datos Ficticios, Organigrama de 6 Funciones Combinables (`DA`, `PF`, `DS`, `DO`, `CI`, `BI`), Matriz RACI, Ciclo de 8 Etapas con 5 Quality Gates, 10 KPIs (latencia verificada 400u) y seguridad PBKDF2/GA4/PUC. |
| **Portafolio B2B** | [**Catálogo Maestro de Productos y Servicios (`docs/00-corporate/product-and-service-portfolio.md`)**](docs/00-corporate/product-and-service-portfolio.md) | Fichas técnicas de los **5 Productos Tecnológicos** (`P1–P5`) + **Módulo Back-Office ERP CRM/Finanzas PUC (`src/finance/`)**, inventario certificado de **2.842.625 registros** en `agro_lakehouse.gold_star`, demo gratuita de `DataMaster-AI` y los **5 Servicios B2B** (`S1–S5`). |
| **PLAN** (`01-requirements`) | [**Especificación de Requerimientos SRS IEEE 830 (`docs/01-requirements/requirements.md`)**](docs/01-requirements/requirements.md) | Segmentación del problema agroindustrial, Stakeholders, **30 Requerimientos Funcionales (`RF-001..030`)**, **18 No Funcionales (`RNF-001..018`, incl. carga 400u y Redis L2)**, **8 Restricciones (`R-001..008`)** y Glosario Técnico. |
| **PLAN** (`01-requirements`) | [**Casos de Uso por Entidad y Comportamiento UML (`docs/01-requirements/use-cases.md`)**](docs/01-requirements/use-cases.md) | **14 Casos de Uso (`UC-001..014`, incl. CRM Leads y Contabilidad PUC)** con flujos principales y alternativos, Diagrama General de Casos de Uso, Diagrama de Actividad End-to-End y Máquina de Estados UML. |
| **PLAN** (`01-requirements`) | [**Mapa de Entidades y Modelo Estrella (`docs/01-requirements/entity-map.md`)**](docs/01-requirements/entity-map.md) | 4 dominios de datos: ERD transaccional (`identity`, `analytics`), **ERD completo del esquema `finance` (`0006`: 10 tablas PUC, 2 triggers diferidos Partida Doble y 4 vistas SQL)** y esquema estrella en Databricks (`agro_lakehouse.gold_star`, 12 tablas/vistas). |
| **PLAN → DEV** (`02-architecture`) | [**Arquitectura de Software y Datos C4 & SOLID (`docs/02-architecture/architecture.md`)**](docs/02-architecture/architecture.md) | Arquitectura Limpia `v3.2.0` (purga de código legacy), C4 actualizado (5 contenedores + Cloud SQL mTLS + Redis 7 L2), Diagrama de Clases (`SharedCache`, `AccountingFacade`, `TaxStrategy`), Validación SOLID y Radar de Antipatrones. |
| **PLAN → DEV** (`02-architecture`) | [**Catálogo de Patrones GoF/GRASP y ADRs (`docs/02-architecture/patterns.md`)**](docs/02-architecture/patterns.md) | Patrones GoF (Strategy, Adapter, Facade, Proxy/Circuit Breaker, Repository, Factory Method, Template Method, Command), GRASP y **8 Architecture Decision Records (`ADR-001` a `ADR-008`)**. |
| **DEVELOPMENT** (`03-development`) | [**Referencia de API REST y Motores Científicos (`docs/03-development/api-and-engines-reference.md`)**](docs/03-development/api-and-engines-reference.md) | Especificación de los **36 endpoints OpenAPI 3.1** (`/api/v1/*`, incl. `/public/config`, `/leads/request` y 15 endpoints `/finance/*`), Motor Estadístico Bifurcado (`SciPy`), Torneo ML (`forecasting.py`), Simplex `HiGHS`, Motor Tributario DIAN/PUC y `SharedCache`. |
| **CONTROL** (`04-testing`) | [**Matriz de Cumplimiento ISO y Estándares (`docs/04-testing/iso-and-standards-compliance.md`)**](docs/04-testing/iso-and-standards-compliance.md) | Auditoría cláusula por cláusula contra **12 Normas ISO/estándares** actualizada a `v3.2.0` con resultados reales de pruebas de carga **Locust 400 usuarios**, RBAC Finanzas PUC, GA4 sin PII y declaración de transparencia. |
| **CONTROL** (`04-testing`) | [**Plan Maestro de Pruebas y Quality Gates (`docs/04-testing/test-plan-and-quality-gates.md`)**](docs/04-testing/test-plan-and-quality-gates.md) | Pirámide de 5 niveles, **20 Casos de Prueba (`TC-001..020`)**, resultados comparativos antes/después de **Locust 2.47.0 a 400 usuarios concurrentes**, pipeline CI/CD reproducible y criterios `QG-1..QG-5`. |
| **OPERATIONS** (`05-maintenance`) | [**Manual de Operaciones, SLA y DRP (`docs/05-maintenance/operations-runbook-and-sla.md`)**](docs/05-maintenance/operations-runbook-and-sla.md) | Despliegue Docker Compose (5 servicios: `postgres`, `redis`, `mailpit`, `api` 4w, `web` Nginx keepalive 128), **guía Google Cloud SQL PostgreSQL 16 (mTLS + PITR)**, **sizing Cloud medido para 400 usuarios (`~1.46 GiB`)**, DRP y Roadmap `v3.3.0`. |
| **PROCESOS** (`Transversal`) | [**Atlas Maestro de 17 Diagramas de Procesos (`docs/06-process-diagrams/master-process-atlas.md`)**](docs/06-process-diagrams/master-process-atlas.md) | **17 diagramas de procesos detallados** cubriendo el mapa ISO 9001, cadena de valor B2B, los 5 Productos Tecnológicos, el flujo DevSecOps/Redis/Cloud SQL, el **proceso ERP CRM & Contabilidad PUC** y los 5 Servicios de Consultoría. |
| **VISOR INTERACTIVO HTML** (`58 Diagramas`) | [**Visor Maestro Interactivo de Diagramas Mermaid (`visor-diagramas-mermaid.html`)**](visor-diagramas-mermaid.html) | **Aplicación web autónoma (HTML5 + Mermaid.js)** sincronizada con los **58 diagramas validados** del repositorio (`v3.2.0`, incl. ERD `schema finance` y Proceso ERP PUC), buscador en tiempo real, zoom (`+`, `-`, `100%`) y descarga directa en **`.svg`**. |
| **COMERCIAL & PRICING** (`Estrategia B2B`) | [**Valoración de Mercado, Piso FinOps y Precios de Penetración (`docs/07-commercial-strategy/market-valuation-and-pricing-plans.md`)**](docs/07-commercial-strategy/market-valuation-and-pricing-plans.md) | Benchmark Colombia/LATAM, piso FinOps recalibrado con huella medida `v3.2.0` (`~$13.5k–$16k/cliente` con Redis L2 y 400u), **4 Planes SaaS (`\$0`, `\$99k`, `\$199k`, `\$590k/mes`)**, Add-on `DataMaster-AI` (`\$149k`), consultoría desde `\$1.9M` y Unit Economics. |
| **VENTAS & GTM** (`Playbook B2B`) | [**Estrategia Go-To-Market, Embudo y Playbook de Ventas Disruptivas (`docs/07-commercial-strategy/go-to-market-and-sales-playbook.md`)**](docs/07-commercial-strategy/go-to-market-and-sales-playbook.md) | Escalera de Valor de Caja Menor (`\$3.300 COP/día`), ICP por segmento (Mayoristas, Agroindustrias, 2.542 Empresas ICA, Gremios), *Lead Scoring* automático con `/register` y modal CRM, guion de Demo 15 min y plan 30-60-90. |
| **PORTAFOLIO EXTENDIDO** (`Productos P6 a P12`) | [**Esquemas Arquitectónicos y Comerciales de los Productos Restantes (`docs/07-commercial-strategy/remaining-products-schemas-and-catalog.md`)**](docs/07-commercial-strategy/remaining-products-schemas-and-catalog.md) | Esquemas técnicos y precios disruptivos de **P6** (80+ Notebooks CRISP-DM + Master `A1–J1`), **P7** (Kit Modelo Estrella Power BI), **P8** (Kit Prompts Gobernados), **P9** (Cartografía DIVIPOLA GeoJSON & Haversine), **P10** (Migración Forense SQLite→Postgres), **P11** (Directorio B2B Insumos ICA) y **P12** (Telemetría Sub-Horaria Heladas/GDD & NLP). |
| **MERCADEO OMNICANAL** (`Plan Maestro 7Ps`) | [**Plan Maestro de Mercadeo B2B para los 12 Productos y 5 Servicios (`docs/07-commercial-strategy/comprehensive-marketing-plan.md`)**](docs/07-commercial-strategy/comprehensive-marketing-plan.md) | Arquitectura 7Ps, matriz de campañas y ganchos para `P1–P12` y `S1–S5`, 4 motores de adquisición (ABM ICA, Boletín del Lunes, Colab/Power BI, Gremios), embudo TOFU-MOFU-BOFU, calendario de 12 semanas y presupuesto con ROAS $>11\times$. |
| **REDES SOCIALES & AGENTE IA** (`social_networks/`) | [**Agente de Mercadeo `AgroGrowth-AI`, Plan de Redes Sociales y Maquetas de Facebook, Instagram y WhatsApp (`social_networks/README.md`)**](social_networks/README.md) | Agente de mercadeo en Markdown (`00-marketing-agent.md`), Plan Maestro de Redes (`01-social-media-master-plan.md`), y diseño completo de **Facebook (`@DagroBIColombia`)**, **Instagram (`@dagrobi.co`)** y **WhatsApp Business** sin exposición de costos en redes. |
| **TARIFARIO & REBAJAS MULTI-SERVICIO** (`prices/`) | [**Planes de Costos por cada Servicio (`S1–S5`) y Motor de Rebajas Progresivas por Volumen (`prices/README.md`)**](prices/README.md) | Desglose de costos internos, márgenes y 3 planes (`Express`, `Estándar`, `Corporativo`) para **`S1–S5`**, más matriz de rebajas automáticas (**`-12%`, `-20%`, `-28%`, `-35%`**) al adicionar múltiples servicios. |
| **RECURSOS HUMANOS & TALENTO** (`human_resources/`) | [**Sistema Integral de Gestión Humana: Organigrama, Manual de Funciones (MOF), Selección, Salarios, Evaluación 360° y SG-SST (`human_resources/README.md`)**](human_resources/README.md) | Organigrama jerárquico y de células B2B, segregación de funciones (`SoD`), **Manual Maestro de Funciones de los 8 cargos (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`)**, retos técnicos, onboarding 30-60-90, bandas salariales `L1–L4`, evaluación 360° y `SG-SST` (Decreto 1072). |
| **BLOG EDITORIAL SEO** (`blogs/`) | [**Hub Editorial (`blogs/index.html`) y 20 Páginas HTML5/CSS/JS Autocontenidas (`blogs/README.md`)**](blogs/README.md) | **20 artículos técnicos autocontenidos** con estética *Bone & Emerald Editorial* (`#F7F5EE`), simuladores interactivos JS por artículo, Schema.org JSON-LD (`TechArticle` + `FAQPage` + `BreadcrumbList`) y portal índice filtrable. |
| **ESTRATEGIA SEO GOOGLE** (`strategy/`) | [**Estrategia Maestra SEO, Arquitectura Técnica, Keywords B2B, Search Console, `sitemap.xml` y `robots.txt` (`strategy/README.md`)**](strategy/README.md) | Plan completo para posicionar a **DagroBI** en Google Colombia: Topic Clusters, Core Web Vitals (`LCP < 1.2s`), configuración Nginx, 60+ keywords B2B, backlinks éticos, Google Search Console, GA4 y archivos técnicos de rastreo. |

---

## 3. Resumen de Trazabilidad de Productos Analizados en `DagroBI · AgroStatsApp v3.2.0`

| Código | Producto / Módulo / Servicio | Módulos Fuente en `AgroStatsApp v3.2.0` | Base de Datos / Lakehouse / Caché | Estándar Principal Verificado |
|:---:|---|---|---|---|
| **P1** | **Portal Corporativo B2B v2, Onboarding & CRM Leads** | `app/landing/*`, `analytics.js`, `auth_router.py`, `leads_router.py`, `security/passwords.py` | `PostgreSQL identity` + `finance.service_requests` + GA4 (sin PII) | ISO/IEC 27001 (PBKDF2 600k + caché HMAC, JWT, CSP estricta) + ISO 9241-210 (*Bone & Emerald v2*) |
| **P2** | **Suite Analítica Ejecutiva `D1–D8`** | `app/dash/*`, `dashboard_router.py`, `analytics_repository.py`, `forecasting.py`, `cache.py` | `agro_lakehouse.gold_star` + `SharedCache` (`L1 + Redis 7 L2 zlib`) | ISO/IEC 25010 (Locust 400u: `13–280 ms`) + WCAG 2.2 AA + CRISP-DM (`A1–J1`) |
| **P3** | **Explorador Multidimensional `OLAP` & Exportación CSV** | `dashboard_router.py` (`/olap`, `/olap/export.csv`), `app/dash/index.html` | 12 tablas/vistas en `agro_lakehouse.gold_star` (`2.842.625` filas) | OWASP ASVS (Anti-CSV Injection, `dagrobi_*.csv`) + DAMA-DMBOK 2 |
| **P4** | **Agente Cognitivo Autónomo `DataMaster-AI`** | `src/chatbot_agent/agent.py`, `stats_engine.py`, `agent_router.py` (`/demo-activate`, `/chat`) | `agro_lakehouse.gold_star` + `SharedCache` (`180s`) + `_ACTIVE_LICENSES` | ISO/IEC 42001 & 23894 (ReAct determinista, SciPy/ML/HiGHS, `410 Gone` sin pasarela) |
| **P5** | **Lakehouse Gold Databricks & Caché Multinivel** | `src/dataops/storage/{databricks_client,analytics_repository,database}.py`, `src/api/cache.py` | Databricks Unity Catalog `agro_lakehouse.gold_star` + Redis 7 (`512 MB`) | ISO/IEC 25012 + DAMA-DMBOK 2 + Arquitectura Limpia `v3.2.0` (`ADR-006/007`) |
| **ERP** | **Back-Office Clientes, Finanzas & Contabilidad PUC** | `src/finance/{models,tax_engine,ledger_rules,seed_puc,accounting_service}.py`, `finance_router.py`, `migrations/0006` | `PostgreSQL 16` / **Google Cloud SQL** (`schema finance`: 10 tablas, 2 triggers, 4 vistas) | Decreto 2650 (PUC Colombia / NIIF PyMEs), DIAN DV NIT, `NUMERIC(18,2)`, RBAC Admin |
| **S1–S5** | **5 Servicios Profesionales de Consultoría B2B** | `docs/05-services/catalog.md`, `operating-model.md`, `03-bpmn/*.bpmn` | Entregables gobernados por encargo con 5 Quality Gates (`QG-1..QG-5`) | ISO 9001:2015 + OMG BPMN 2.0.2 + FinOps Framework |
