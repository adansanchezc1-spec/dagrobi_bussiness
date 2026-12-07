# Arquitectura SEO Técnica, Datos Estructurados (JSON-LD) y Core Web Vitals · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Infraestructura Objetivo**: `Nginx + FastAPI + HTML5 Estático Autocontenido` (`AgroStatsApp v3.0.0`)  
**Fase PDCO**: `DEVELOPMENT → CONTROL`  
**Skill Activa (`/swe-datascientist`)**: `02-architecture` & `03-development` & `04-testing`  
**Estándares**: ISO/IEC 25010 (Rendimiento) · W3C WCAG 2.2 AA · Schema.org · Google Search Essentials  

---

## 1. Arquitectura de Entrega Web de Alto Rendimiento (Core Web Vitals)

Cada página en [`blogs/`](../blogs/) fue diseñada bajo una arquitectura **Zero-Build / Single-File Self-Contained HTML5** (CSS crítico + JS ligero embebidos, sin *frameworks* pesados de 500 KB ni bloqueos de renderizado) para maximizar la puntuación en **Google PageSpeed Insights / Lighthouse**:

```mermaid
flowchart LR
    BOT["Googlebot / Usuario B2B"] -->|"HTTPS TLS 1.3 + HTTP/2"| NGX["Nginx Reverse Proxy<br/>(Gzip/Brotli · Cache-Control 7d · CSP)"]
    NGX -->|"/blogs/*.html"| STATIC["10 Artículos HTML5 Autocontenidos<br/>CSS OKLCH Inline + JS Nativo + SVG Inline"]
    NGX -->|"/sitemap.xml & /robots.txt"| CRAWL["Directivas de Rastreo<br/>Indexación Prioritaria"]
    NGX -->|"/register & /dashboard"| APP["FastAPI + Suite Plotly D1-D8<br/>(noindex en rutas privadas autenticadas)"]
```

### 1.1 Metas de Core Web Vitals (Umbrales de Calidad `QG-SEO`)

| Métrica Core Web Vital | Umbral Verde de Google | Objetivo Estricto DagroBI | Cómo lo Garantiza Nuestra Arquitectura |
|---|:---:|:---:|---|
| **LCP (*Largest Contentful Paint*)** | `< 2,5 s` | **`< 1,2 s`** | CSS embebido sin hojas bloqueantes externas, isotipo SVG inline (`0` requests extra) y `preconnect` con `display=swap` en Google Fonts. |
| **INP (*Interaction to Next Paint*)** | `< 200 ms` | **`< 60 ms`** | JavaScript vanilla mínimo (`< 4 KB`) sin librerías pesadas para calculadoras, TOC y acordeones FAQ. |
| **CLS (*Cumulative Layout Shift*)** | `< 0,10` | **`0,00`** | Dimensiones explícitas en SVG y contenedores, sin banners publicitarios intrusivos ni cargas tardías que empujen el texto. |
| **Accesibilidad (WCAG 2.2 AA)** | `>= 90` | **`>= 98 / 100`** | Paleta OKLCH (`#0F2218` sobre `#F7F5EE` con contraste `> 14:1`), `skip-link`, encabezados `H1 → H2 → H3` jerárquicos y atributos ARIA. |

---

## 2. Configuración Recomendada de Nginx para `/blogs/`, `sitemap.xml` y `robots.txt`

Bloque listo para integrar en `infra/docker/nginx.conf` de `AgroStatsApp`:

```nginx
# 1. Directivas SEO en raíz del dominio
location = /robots.txt {
    alias /usr/share/nginx/html/strategy/robots.txt;
    default_type text/plain;
    add_header Cache-Control "public, max-age=86400";
}

location = /sitemap.xml {
    alias /usr/share/nginx/html/strategy/sitemap.xml;
    default_type application/xml;
    add_header Cache-Control "public, max-age=3600";
}

# 2. Hub Editorial y 10 Artículos del Blog (Caché agresiva + Compresión)
location /blogs/ {
    alias /usr/share/nginx/html/blogs/;
    index index.html;
    try_files $uri $uri/ =404;
    gzip on;
    gzip_types text/html text/css application/javascript image/svg+xml;
    add_header Cache-Control "public, max-age=604800, stale-while-revalidate=86400";
    add_header X-Content-Type-Options "nosniff";
}

# 3. Proteger rutas privadas de la App contra indexación accidental
location ~ ^/(api|dashboard|login) {
    add_header X-Robots-Tag "noindex, nofollow" always;
    proxy_pass http://api_backend:8000;
}
```

---

## 3. Especificación de Datos Estructurados (`Schema.org` JSON-LD)

Todos los 10 artículos de [`blogs/`](../blogs/) incorporan un grafo JSON-LD unificado (`@graph`) con **4 entidades validadas** para activar resultados enriquecidos (*Rich Results*) en Google:

1. **`Organization`**: Declara a `DagroBI (StatsFirm Colombia)` con logotipo oficial, correo de contacto y perfiles sociales (`sameAs`).
2. **`BreadcrumbList`**: Muestra en el SERP de Google la ruta limpia `Inicio > Blog > [Categoría] > [Artículo]`.
3. **`Article` / `TechArticle`**: Declara titular, autoría institucional (`DagroBI · Equipo de Ciencia de Datos e Ingeniería`), fecha de publicación, palabras clave y `about` técnico.
4. **`FAQPage`**: Permite que Google despliegue preguntas y respuestas expandibles directamente en los resultados de búsqueda, duplicando el espacio visual frente a la competencia.

---

## 4. Pipeline CI/CD de Verificación SEO (Calidad `CONTROL`)

Siguiendo las reglas de ingeniería de `/swe-datascientist`, ninguna publicación del blog pasa a producción sin aprobar este *Quality Gate* automatizado:

```yaml
stages:
  - html-validate       # Verifica HTML5 válido, único <h1> por página y jerarquía <h2>/<h3>
  - schema-validate     # Valida sintaxis JSON-LD (@context, Article, FAQPage, BreadcrumbList)
  - link-checker        # Verifica 0 enlaces rotos internos entre blogs/ y /register
  - policy-guard        # Verifica 0 precios/costos expuestos y cita obligatoria de fuente oficial
  - lighthouse-ci       # Exige Performance >= 95, Accessibility >= 95, Best Practices >= 95, SEO = 100
```
