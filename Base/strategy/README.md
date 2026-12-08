# Estrategia SEO y Posicionamiento Orgánico en Google · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Posicionamiento**: *"Inteligencia de Mercado Mayorista y Datos Estratégicos para la Agroindustria Nacional"*  
**Marco Metodológico**: **PDCO** (`PLAN → DEVELOPMENT → CONTROL → OPERATIONS`) + **Google E-E-A-T** + **DAMA-DMBOK 2**  
**Fecha**: `2026-12-07`

---

## Índice de Documentos en `strategy/`

| # | Archivo | Fase PDCO | Propósito Principal |
|:---:|---|---|---|
| **01** | [**Plan Maestro SEO y Posicionamiento en Google (`01-seo-master-strategy-and-google-ranking.md`)**](01-seo-master-strategy-and-google-ranking.md) | `PLAN` | Arquitectura Hub & Spoke, 4 Topic Clusters, ventaja E-E-A-T sobre el Lakehouse (`2,84M` registros), Link Building ético B2B y hoja de ruta 30-60-90-180 días. |
| **02** | [**Arquitectura SEO Técnica y Core Web Vitals (`02-technical-seo-architecture-and-core-web-vitals.md`)**](02-technical-seo-architecture-and-core-web-vitals.md) | `DEVELOPMENT` | Configuración Nginx, metas Core Web Vitals (`LCP < 1.2s`, `CLS = 0`), grafo JSON-LD (`Article`, `FAQPage`, `BreadcrumbList`) y Quality Gate CI/CD. |
| **03** | [**Matriz de Keywords B2B y Enlazado Interno (`03-keyword-clusters-and-content-calendar.md`)**](03-keyword-clusters-and-content-calendar.md) | `PLAN → DEV` | Mapeo de los **20 artículos HTML publicados en [`blogs/`](../blogs/index.html)** con palabras clave Colombia y simuladores JS embebidos. |
| **04** | [**Guía de Google Search Console, GA4 y KPIs (`04-google-search-console-analytics-and-kpis.md`)**](04-google-search-console-analytics-and-kpis.md) | `CONTROL → OPS` | Paso a paso para verificar `dagrobi.com` en Google Search Console, validar Rich Snippets, medir eventos GA4 y tablero `SEO-01..SEO-06`. |
| **XML** | [**Sitemap XML Oficial (`sitemap.xml`)**](sitemap.xml) | `OPERATIONS` | Mapa del sitio listo para enviar en Google Search Console con la raíz, `/register`, `/blogs/` y los **20 artículos pilares** (23 URLs). |
| **TXT** | [**Directivas de Rastreo (`robots.txt`)**](robots.txt) | `OPERATIONS` | Reglas para permitir rastreo total de `/` y `/blogs/` protegiendo rutas privadas (`/api/`, `/dashboard`, `/login`). |
