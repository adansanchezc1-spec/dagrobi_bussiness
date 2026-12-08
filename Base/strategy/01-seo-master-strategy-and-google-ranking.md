# Plan Maestro de Posicionamiento SEO y Visibilidad en Google · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Posicionamiento Central**: *"Inteligencia de Mercado Mayorista y Datos Estratégicos para la Agroindustria Nacional"*  
**Dominio Objetivo**: `https://dagrobi.com` (Plataforma técnica base: `AgroStatsApp v3.0.0`)  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL → OPERATIONS`  
**Skill Activa (`/swe-datascientist`)**: `01-requirements` & `02-architecture`  
**Fecha**: `2026-12-07`

---

## 1. Diagnóstico y Ventaja Competitiva SEO de DagroBI en Colombia

El ecosistema de búsqueda en Google para el sector agroindustrial en Colombia presenta una **oportunidad estructural masiva**: la mayoría de resultados actuales para consultas como *"precios mayoristas SIPSA"*, *"abastecimiento Corabastos Cavasa"*, *"registro empresas insumos ICA"* o *"índice de sequía SPI-3 agricultura Colombia"* son PDFs estáticos sin interactividad, boletines institucionales con pobre experiencia móvil o portales internacionales en inglés sin granularidad municipal **DIVIPOLA**.

**DagroBI** posee tres ventajas inigualables para dominar las primeras posiciones de Google bajo el marco **E-E-A-T** (*Experience, Expertise, Authoritativeness, Trustworthiness*):
1. **Activos de Datos Verificados (Data-Driven SEO)**: Lakehouse certificado `agro_lakehouse.gold_star` con **`2.842.625` registros oficiales**, **`1.104` municipios DIVIPOLA (MGN 2025)**, **`35+` centrales mayoristas**, **`1.073.495` flujos SIPSA**, **`1.335.489` registros de insumos** y **`2.542` empresas ICA**.
2. **Rigor Científico y Normativo (Trustworthiness)**: Política estricta de **Cero Datos Ficticios**, cumplimiento verificable de **DAMA-DMBOK 2**, **ISO/IEC 25012**, **ISO 9001**, **ISO/IEC 42001** y pruebas estadísticas explícitas (`Shapiro-Wilk`, `Kruskal-Wallis`, `Mann-Whitney`, `Rubin 1976`).
3. **Herramientas Interactivas Embebidas en el Blog (*Programmatic & Interactive SEO*)**: Cada artículo en [`blogs/`](../blogs/index.html) integra simuladores, calculadoras e indicadores en JavaScript puro que disparan el tiempo de permanencia (*Dwell Time*) y reducen la tasa de rebote.

---

## 2. Arquitectura de Pilares y Topic Clusters (Modelo Hub & Spoke)

```mermaid
flowchart TD
    HOME["HOME / PORTAL CORPORATIVO (dagrobi.com)<br/>Inteligencia de Mercado Mayorista y Datos Estratégicos"]
    HUB["BLOG HUB EDITORIAL (dagrobi.com/blogs/)<br/>Centro de Conocimiento B2B Agroindustrial"]

    HOME <--> HUB

    subgraph C1 ["CLUSTER 1: Mercados Mayoristas y Abastecimiento (D3 & D4)"]
        B1["Blog 01: Arbitraje de Precios Mayoristas (Kruskal-Wallis)"]
        B2["Blog 02: Redes de Abastecimiento Sankey (1,07M Flujos)"]
    end

    subgraph C2 ["CLUSTER 2: Ciencia de Datos, Machine Learning e IA (D8 & DataMaster-AI)"]
        B3["Blog 03: Torneo de 5 Modelos ML a 12 Meses"]
        B7["Blog 07: IA Determinista ReAct + SciPy + Simplex HiGHS"]
    end

    subgraph C3 ["CLUSTER 3: Territorio, Clima e Insumos ICA (D1, D2, D5, D6)"]
        B4["Blog 04: Riesgo Hidroclimático SPI-3 IDEAM"]
        B5["Blog 05: Insumos ICA (2.542 Empresas) y Paridad TOT"]
        B6["Blog 06: Geografía DIVIPOLA (1.104 Mun.) HHI y Gini"]
    end

    subgraph C4 ["CLUSTER 4: Gobierno de Datos, Procesos y FinOps (Servicios S1, S4, S5)"]
        B8["Blog 08: Curaduría DAMA-DMBOK 2 y Rubin 1976"]
        B9["Blog 09: Ingeniería de Procesos BPMN 2.0 e ISO 9001"]
        B10["Blog 10: FinOps y Eficiencia Operativa Agroindustrial"]
    end

    HUB --> C1 & C2 & C3 & C4
    C1 & C2 & C3 & C4 -->|"CTAs Contextuales UTM"| CONV["CONVERSIÓN B2B<br/>/register · /dashboard · /dashboard?tab=agent · WhatsApp"]
```

---

## 3. Los 4 Pilares de Ejecución SEO (Framework PDCO)

| Fase PDCO | Pilar SEO | Acciones Estratégicas Clave | Entregable Verificable |
|---|---|---|---|
| **PLAN** | **1. Investigación Semántica e Intención B2B** | Mapear 60+ palabras clave de cola media y larga (*Long-Tail B2B*) en Colombia orientadas a comercializadores mayoristas, directores de compras, empresas ICA y gremios (excluyendo búsquedas de fincas/ganadería). | [`03-keyword-clusters-and-content-calendar.md`](03-keyword-clusters-and-content-calendar.md) |
| **DEVELOPMENT** | **2. SEO Técnico y Datos Estructurados** | HTML5 semántico, CSS/JS inline de carga instantánea (`LCP < 1.8s`), `JSON-LD` (`Article`, `FAQPage`, `BreadcrumbList`, `Organization`, `Dataset`), `sitemap.xml`, `robots.txt` y enrutamiento limpio en Nginx. | [`02-technical-seo-architecture-and-core-web-vitals.md`](02-technical-seo-architecture-and-core-web-vitals.md), [`sitemap.xml`](sitemap.xml), [`robots.txt`](robots.txt) |
| **CONTROL** | **3. Autoridad E-E-A-T y Link Building Ético** | Publicar investigaciones originales citando fuentes oficiales (`UPRA`, `DANE SIPSA`, `ICA`, `IDEAM`), conseguir enlaces naturales de gremios, universidades, portales agro (Agronegocios, Contexto Ganadero/Agrícola, Portafolio) y LinkedIn/YouTube. | Auditoría mensual de autoridad de dominio (`DR/AS`) y citas académicas |
| **OPERATIONS** | **4. Medición en Google Search Console y Mejora Continua** | Monitorear impresiones, CTR, posición media y consultas reales en **Google Search Console** y **GA4**, actualizando los 10 artículos pilares cada trimestre con hallazgos recientes del Lakehouse. | [`04-google-search-console-analytics-and-kpis.md`](04-google-search-console-analytics-and-kpis.md) |

---

## 4. Estrategia de Construcción de Autoridad y Backlinks B2B (Off-Page SEO)

Para que Google reconozca a `dagrobi.com` como la **autoridad #1 en inteligencia agroempresarial de Colombia**, ejecutamos 5 tácticas de *Link Building* de sombrero blanco (*White-Hat*):

1. **Estudios de Datos Citables (*Linkable Data Assets*)**: Publicar trimestralmente el *"Índice Nacional de Arbitraje Mayorista y Sequía SPI-3"* en el blog, enviando nota técnica a periodistas económicos (La República / Agronegocios, Portafolio, Dinero/Semana, El Tiempo). Cada citación genera backlinks de autoridad `DR 70+`.
2. **Directorio y Ecosistema de las 2.542 Empresas ICA**: Compartir los análisis de Términos de Intercambio ($TOT$) del Blog 05 directamente con directores comerciales y asociaciones de insumos agrícolas (Cámara Procultivos ANDI), incentivando referencias desde sus blogs técnicos.
3. **Alianzas Académicas y Notebooks Abiertos**: Publicar versiones educativas de los cuadernos CRISP-DM en GitHub y Google Colab enlazando al Blog 03 (Torneo ML), Blog 07 (Simplex/SciPy) y Blog 08 (DAMA-DMBOK 2 / Rubin 1976) para ganar backlinks `.edu.co` (Universidad Nacional, Zamorano, Andes, Javeriana, UdeA).
4. **Distribución Omnicanal con Señales de Marca**: Cada lunes a las 6:00 AM (*El Boletín del Lunes* en WhatsApp, Facebook `@DagroBIColombia` e Instagram `@dagrobico`) dirigir tráfico real hacia los artículos de [`blogs/`](../blogs/index.html), generando búsquedas de marca (*Branded Searches* como `"DagroBI SIPSA"`, `"DagroBI SPI-3"`), señal crítica para el algoritmo de Google.
5. **Perfil Corporativo Verificado en Google Business Profile y Wikis Sectoriales**: Registrar **DagroBI · StatsFirm Colombia** en Google Business Profile (categoría *Consultora de ciencia de datos / Empresa de software B2B*), Crunchbase, LinkedIn Company Page y directorios de software B2B en LATAM.

---

## 5. Hoja de Ruta de Posicionamiento en Google (30 · 60 · 90 · 180 Días)

| Horizonte | Hitos de Ejecución SEO | Metas Cuantificables en Google |
|---|---|---|
| **Días 1–30 (Cimentación e Indexación)** | • Desplegar los 20 blogs HTML + `blogs/index.html` bajo `https://dagrobi.com/blogs/`.<br/>• Configurar `robots.txt` y enviar `sitemap.xml` en Google Search Console.<br/>• Solicitar indexación manual de las 23 URLs y validar Rich Snippets (`TechArticle` + `FAQPage`). | `100%` de URLs indexadas en Google · `0` errores de Core Web Vitals · Primeras impresiones en *long-tail*. |
| **Días 31–60 (Tracción Long-Tail y Señales Sociales)** | • Distribuir 2 artículos por semana vía Facebook, Instagram, LinkedIn y WhatsApp Business.<br/>• Optimizar `<title>` y `<meta description>` de los artículos con CTR `< 3%` según Search Console.<br/>• Publicar 4 artículos satélite adicionales enfocados en cultivos de mayor búsqueda (papa, café, aguacate, arroz). | `1.500+` impresiones orgánicas/mes · Top 20 en `15+` palabras clave *long-tail* B2B. |
| **Días 61–90 (Autoridad de Clúster y Backlinks)** | • Lanzar 1er Reporte Trimestral citable para prensa económica y gremios.<br/>• Conseguir los primeros `8–12` backlinks de calidad (medios agro, universidades `.edu.co`, directorios B2B).<br/>• Integrar páginas programáticas por departamento/central mayorista usando datos oficiales `DIVIPOLA`. | `5.000+` impresiones/mes · Top 10 (Página 1 de Google) en `10+` keywords B2B · `40+` registros `/register` orgánicos/mes. |
| **Días 91–180 (Dominio Categoría Colombia)** | • Escalar el hub editorial a `30` artículos técnicos + páginas de referencia por central mayorista.<br/>• Refrescar datos históricos en los 10 artículos pilares con nuevas corridas de `agro_lakehouse.gold_star`. | `20.000+` impresiones/mes · Top 3 en consultas clave de inteligencia agroindustrial y SIPSA · Flujo recurrente de leads B2B a costo marginal cero. |
