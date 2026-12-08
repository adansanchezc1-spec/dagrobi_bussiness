# Guía Operativa: Cómo Aparecer en Google, Search Console, GA4 y KPIs SEO · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Fase PDCO**: `CONTROL → OPERATIONS`  
**Skill Activa (`/swe-datascientist`)**: `04-testing` & `05-maintenance`  

---

## 1. Checklist Técnico Paso a Paso para Aparecer en Google (Día 1 al Día 7)

### Paso 1: Despliegue de Dominio, HTTPS y Archivos Raíz
1. Asegura que el dominio `https://dagrobi.com` responda con certificado **SSL/TLS válido** y redirección `301` de `http://` y `www.dagrobi.com` hacia `https://dagrobi.com` (evita contenido duplicado).
2. Publica en la raíz pública del servidor:
   - `https://dagrobi.com/robots.txt` (usando [`strategy/robots.txt`](robots.txt))
   - `https://dagrobi.com/sitemap.xml` (usando [`strategy/sitemap.xml`](sitemap.xml))
   - `https://dagrobi.com/blogs/` (copiando toda la carpeta [`blogs/`](../blogs/))

### Paso 2: Alta y Verificación en Google Search Console (GSC)
1. Ingresa a `https://search.google.com/search-console` con la cuenta oficial `statsfirmco@gmail.com`.
2. Agrega una propiedad de tipo **Dominio** (`dagrobi.com`) y verifica mediante registro **TXT en DNS** (Cloudflare, Route53, GoDaddy o Namecheap).
3. En el menú **Sitemaps**, envía `https://dagrobi.com/sitemap.xml` y confirma estado `Correcto` (`11+` URLs descubiertas).
4. Usa la herramienta **Inspección de URLs** para solicitar indexación inmediata del Hub `/blogs/` y de los 10 artículos pilares (`01` a `10`).

### Paso 3: Validación de Rich Snippets y Velocidad
1. Pasa cada artículo por **Google Rich Results Test** (`https://search.google.com/test/rich-results`) para confirmar que los esquemas JSON-LD `Article`, `FAQPage` y `BreadcrumbList` aparezcan en verde sin advertencias críticas.
2. Verifica en **PageSpeed Insights** (`https://pagespeed.web.dev`) que tanto en móvil como en escritorio se alcancen puntuaciones `>= 95` en **Rendimiento, Accesibilidad, Mejores Prácticas y SEO**.

### Paso 4: Google Business Profile y Entidad de Marca
1. Crea el perfil verificado de **DagroBI · StatsFirm Colombia** en Google Business Profile (sin requerir oficina abierta al público — modo *Área de servicio: Colombia*) con el logo [`dagrobi-avatar-isotipo.png`](../social_networks/brand_assets/dagrobi-avatar-isotipo.png) y la portada [`dagrobi-banner-social.png`](../social_networks/brand_assets/dagrobi-banner-social.png).
2. Enlaza el sitio web `https://dagrobi.com`, el correo `statsfirmco@gmail.com` y las redes `@DagroBIColombia` y `@dagrobi.com`.

---

## 2. Instrumentación de Analítica (GA4) y Eventos de Conversión B2B

Configura estos 5 eventos clave en Google Analytics 4 para medir el retorno real de los 10 artículos del blog:

| Evento GA4 | Disparador Técnico | Valor Estratégico |
|---|---|---|
| `blog_scroll_75` | El lector alcanza el `75%` de profundidad del artículo | Mide calidad editorial y relevancia semántica |
| `blog_tool_interact` | El lector usa la calculadora/simulador JS embebido | Confirma *engagement* profundo (señal positiva de experiencia) |
| `blog_cta_register` | Clic en botón hacia `/register` desde el artículo | Mide generación directa de leads B2B verificados |
| `blog_cta_agent` | Clic hacia `/dashboard?tab=agent` (`DataMaster-AI`) | Mide interés calificado en el módulo de IA |
| `blog_cta_contact` | Clic en correo `statsfirmco@gmail.com` o WhatsApp | Mide oportunidades de consultoría (`S1–S5`) |

---

## 3. Tablero de Control Mensual de KPIs SEO (`CONTROL`)

| ID | Indicador SEO | Fuente | Meta Mes 1 | Meta Mes 3 | Meta Mes 6 |
|:---:|---|---|:---:|:---:|:---:|
| **SEO-01** | Páginas del Blog Indexadas | Google Search Console | `11 / 11` | `18+` | `30+` |
| **SEO-02** | Impresiones Orgánicas Mensuales | Google Search Console | `500+` | `5.000+` | `20.000+` |
| **SEO-03** | CTR Orgánico Promedio | Google Search Console | `> 2,5%` | `> 4,0%` | `> 5,2%` |
| **SEO-04** | Palabras Clave en Top 10 (Página 1) | Google Search Console | `3+` | `12+` | `35+` |
| **SEO-05** | Tiempo Promedio de Interacción | Google Analytics 4 | `> 2m 15s` | `> 3m 00s` | `> 3m 30s` |
| **SEO-06** | Registros `/register` desde Orgánico | PostgreSQL `identity` + UTM | `10 / mes` | `40 / mes` | `120+ / mes` |
