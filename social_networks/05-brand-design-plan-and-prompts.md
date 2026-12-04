# 🎨 Plan Maestro de Diseño Gráfico, Branding B2B e Ingeniería de Prompts · DagroBI (`AgroStatsApp v3.0.0`)

**Elaborado por el Agente en Antigravity**: `AgroDesign-AI` ([`agrostats-social-graphic-designer/SKILL.md`](../.agents/skills/agrostats-social-graphic-designer/SKILL.md))  
**Entidad**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Base Técnica Auditada**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`design_tokens.css`, `landing.css`, `agrostats-logo.svg`, Lakehouse `agro_lakehouse.gold_star`)  
**Estándares**: WCAG 2.2 AA · ISO 9241-210 · DAMA-DMBOK 2 · Política Cero Costos en Redes  
**Fecha**: `2026-12-01`

---

## 1. Plan Maestro de Diseño Gráfico y Branding para Redes Sociales

### 1.1 Concepto Creativo Central y Posicionamiento Visual
**Manifiesto Visual: *"Bio-Data Precision & Editorial Intelligence"***

DagroBI no compite visualmente en el territorio del agro tradicional, sino en la intersección entre el **periodismo económico-financiero de élite** (*Financial Times*, *The Economist*) y la **infraestructura tecnológica de datos e IA de categoría Silicon Valley** (*Databricks*, *Stripe*, *Palantir*), anclada en una identidad botánica oscura sobria y profundamente colombiana.

- **Ecuación Estética (Metáfora Dual Obligatoria)**:
  1. **Precisión Analítica (*Data Engineering*)**: Barras ascendentes modulares, flujos Sankey de abastecimiento, *sparklines* de precios mayoristas, topografía territorial DIVIPOLA (`1.104` municipios / `33` departamentos) y nodos neuronales limpios (`DataMaster-AI`).
  2. **Geometría Botánica (*Bio-Elegance*)**: Curvas orgánicas derivadas de la proporción áurea (brote/hoja estilizada), auroras esmeralda/jade de luz contenida y superficies editoriales en pergamino mineral (`#FAFAF7`).
- **Audiencia Visual (ICP B2B)**:
  - Directores de abastecimiento y compras en agroindustrias procesadoras.
  - Gerentes y comercializadores en `35+` centrales mayoristas (Corabastos, Cavasa, Medellín, Barranquilla, Bucaramanga).
  - Fabricantes y distribuidores de insumos agropecuarios (`2.542` empresas registradas ante el ICA).
  - Gremios, cooperativas y direcciones de estudios económicos.
- **Tono de Comunicación Visual**: Autoritativo, sereno, técnico, verificable y ejecutivo. Cero ruido visual, alta proporción de espacio negativo (mínimo **35%–45%** del lienzo) y rigor numérico absoluto (`font-variant-numeric: tabular-nums`).

---

### 1.2 Sistema de Color Oficial OKLCH / HEX y Reglas de Uso

Extraído directamente de [`app/landing/assets/css/design_tokens.css`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/landing/assets/css/design_tokens.css) y [`landing.css`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/landing/assets/css/landing.css):

| Rol Cromático | Nombre de Marca | HEX | Token OKLCH | Uso en Redes Sociales | Proporción en Pieza |
|---|---|---|---|---|---|
| **Fondo Hero / Oscuro** | Bosque Profundo | `#0A2317` | `oklch(0.17 0.032 158)` | Fondo principal de Avatar, Banners, Portadas de Carrusel y Reels | 55% – 70% (Modo Oscuro) |
| **Profundidad / Sombra** | Obsidiana Botánica | `#071A11` | `oklch(0.13 0.025 158)` | Viñetas de borde, tarjetas glass oscuras, degradados base | 10% – 15% |
| **Primario Institucional** | Esmeralda DagroBI | `#186436` | `oklch(0.48 0.125 154)` | Contenedor de marca, botones CTA, acentos estructurales, serie 1 | 15% – 20% |
| **Primario Profundo** | Esmeralda Sombra | `#114B27` | `oklch(0.38 0.105 154)` | Degradados corporativos y fondos de badges sobre claro | 5% – 10% |
| **Acento Datos / IA** | Menta Luminoso / Esmeralda Viva | `#5FC58A` / `#34D399` | `oklch(0.74 0.130 154)` | Barras ascendentes, sparklines, nodos `DataMaster-AI`, cifras KPI sobre oscuro | 8% – 12% |
| **Luz Fina / Destello** | Menta Cristalina | `#A7F3D0` / `#6EE7B7` | `oklch(0.90 0.080 156)` | Puntos terminales de curvas, reflejos de borde (`stroke` 1px) | 2% – 5% |
| **Acento Secundario** | Jade / Teal Profundo | `#0F766E` / `#115E59` | `oklch(0.50 0.090 185)` | Auroras ambientales, curvas hidroclimáticas `SPI-3` (D5), flujos Sankey | 5% – 10% |
| **Fondo Editorial Claro** | Pergamino Limpio | `#FAFAF7` | `oklch(0.985 0.005 95)` | Slides internos de carruseles (análisis, tablas, metodología) + micro-retícula de puntos `28px` | 65% – 75% (Modo Claro) |
| **Superficie / Tinta** | Blanco Puro / Tinta Bosque | `#FFFFFF` / `#0F2218` | — | Tarjetas elevadas sobre pergamino / Texto principal de máximo contraste (`> 14:1` WCAG AAA) | Texto y Cards |

#### 🚫 Prohibiciones Estéticas y Comerciales Innegociables (*Negative Constraints*)
1. **CERO Tonos Naranjas o Neones Estridentes**: Regla heredada de `landing.css` (L22: *"sin tonos naranjas"*). Toda energía lumínica proviene únicamente del espectro **Bosque → Esmeralda → Jade → Menta**.
2. **CERO Clichés Rurales ni Pecuarios**: Prohibido usar tractores, vacas/ganado, fincas, graneros rojos, sombreros caricaturescos o clip-arts de frutas/verduras. DagroBI NO es software de fincas ni gestión pecuaria.
3. **Política Estricta de Cero Costos en Redes**: NUNCA mostrar precios, tarifas, planes de suscripción ni símbolos monetarios comerciales en avatares, banners, carruseles ni Reels.
4. **CERO Cifras Inventadas**: Todo dato visualizado proviene de fuentes oficiales certificadas de `agro_lakehouse.gold_star` (`2.842.625` registros, `12` vistas certificadas, `33` departamentos, `1.104` municipios MGN 2025, `35+` centrales mayoristas, `1.073.495` registros SIPSA abastecimiento, `1.335.489` registros de insumos y `2.542` empresas ICA).

---

### 1.3 Sistema Tipográfico Oficial (Jerarquía en Redes)

| Nivel | Familia | Peso | Uso en Piezas Sociales | Regla Técnica |
|---|---|---|---|---|
| **Display / Titular Principal** | **`Fraunces`** (Serif editorial) | `700 Bold` / `600 SemiBold` | Titulares de portada de carrusel, subtítulos hero y frases de autoridad | Tracking `-0.02em`, interlineado `1.08–1.15`. |
| **Tech / Badges / Kicker** | **`Space Grotesk`** | `600 SemiBold` / `700 Bold` | Etiquetas de módulo (`SUITE D3 · SANKEY`, `DATAMASTER-AI`), subtítulos de banner | Mayúsculas con tracking `+0.08em` a `+0.12em` en badges tipo píldora. |
| **Cuerpo / Explicación UI** | **`IBM Plex Sans`** | `400 Regular` / `500 Medium` | Párrafos de slides, listas de hallazgos, subtítulos de Reels | Interlineado `1.45–1.55`, máximo 28–35 palabras por slide. |
| **Cifras / Códigos / KPI** | **`JetBrains Mono`** | `500 Medium` / `700 Bold` | Métricas (`2.842.625`, `1.104`, `SPI-3`), fuentes (`UPRA · DANE · ICA · IDEAM`) | Obligatorio `tabular-nums`. |

---

### 1.4 Arquitectura del Sistema de Identidad por Canal B2B

1. **Avatar / Foto de Perfil Circular (`1080 × 1080 px` — Facebook, Instagram y WhatsApp Business)**:
   - **Zona segura circular**: Diámetro interior de `720 px` centrado (margen `180 px` por lado), garantizando legibilidad incluso a `32 × 32 px`.
   - **Composición**: Isotipo puro centrado sobre fondo **Bosque Profundo `#0A2317`** con halo radial esmeralda sutil.
2. **Portada / Banner Corporativo (`1920 × 1080 px` 16:9 maestro $\to$ Facebook `1640 × 856`, LinkedIn `1584 × 396`, WhatsApp `1211 × 681`)**:
   - **Esquina inferior izquierda despejada (`0–320 × 0–220 px`)**: Protege la zona donde Facebook y LinkedIn superponen la foto de perfil.
   - **Distribución 55 / 45**: Izquierda editorial limpia (`DagroBI` + subtítulo); derecha visual Bio-Data (flujos Sankey luminosos, *sparklines* y red nodal territorial).
3. **Grid Editorial de Instagram (Ritmo de 3 Columnas)**:
   - Columna 1: Portadas oscuras `#0A2317` (Suite `D1–D8` y `DataMaster-AI`).
   - Columna 2: Piezas claras `#FAFAF7` (Metodología `DAMA-DMBOK 2`, `BPMN 2.0`, 5 Servicios).
   - Columna 3: Reels `9:16` con zona central `4:5` encuadrada.
4. **Carruseles (`1080 × 1350 px`) y Reels (`1080 × 1920 px`)**:
   - Slide 1 gancho oscuro `#0A2317` $\to$ Slides 2–5 análisis en Pergamino `#FAFAF7` con tarjeta blanca `#FFFFFF` $\to$ Slide final cierre oscuro con CTA consultivo sin precios.
5. **WhatsApp Business**:
   - Portafolio de capacidades con tarjetas `1080 × 1080 px` sobre `#0A2317`, iconografía lineal `1.9px` en `#5FC58A` y **campo de precio siempre oculto**.

---

## 2. Ingeniería de Prompts Maestros — Edición *Bone & Emerald Editorial* (Color Hueso Minimalista y Letra Verde)

> **Directriz Aprobada de Marca**: Todo el sistema de activos oficiales (`dagrobi-logo-official.png`, `dagrobi-avatar-isotipo.png`, `dagrobi-banner-social.png`, `dagrobi-banner-facebook-1640x856.png` y `dagrobi-logo-master.svg`) utiliza **fondo color hueso minimalista (`#F7F5EE`)**, **isotipo geométrico estilizado sin caja pesada** y **tipografía `"DagroBI"` en letra verde institucional (`#0F2218` / `#186436`) ubicada al lado del isotipo**.

### 🏆 PROMPT MAESTRO 1 — LOGOTIPO HORIZONTAL MINIMALISTA EN COLOR HUESO (`16:9` / Lockup)

#### A. Versión Principal — Logotipo Corporativo Horizontal (Isotipo a la Izquierda + Texto `"DagroBI"` al Lado en Letra Verde)
```text
Ultra-minimalist, refined luxury editorial horizontal corporate logo lockup for "DagroBI" on a clean warm bone / off-white parchment background (#F7F5EE), generous breathing space all around. Layout: Horizontal side-by-side lockup centered on the canvas. On the left side: a sleek, lightweight, stylized geometric emblem (no heavy box or dark square container around it) — a graceful minimalist botanical leaf silhouette drawn with fine clean negative-space lines seamlessly integrating three slim ascending analytical bar columns and a delicate ascending data curve ending in a small crisp emerald dot. Colors of the emblem: deep institutional forest green (#114B27), rich emerald (#186436), and subtle jade-mint accent (#34D399). Directly to the right of the emblem, perfectly aligned vertically: the brand wordmark "DagroBI" in refined, high-craft deep forest emerald green (#114B27) modern editorial typography ("Agro" in deep forest green #0F2218 and "Stats" in rich emerald #186436). Scandinavian-Swiss minimalism meets Financial Times and precision AgTech. Flat crisp vector precision, zero heavy shadows, zero glossy 3D effects, zero dark background boxes, strictly no orange or yellow tones, no rural clichés, no extra slogans.
```

#### B. Versión Avatar Social — Isotipo Puro Minimalista sobre Color Hueso (`1:1`, WhatsApp / Instagram / Facebook)
```text
Ultra-minimalist, sleek, stylized brand icon (symbol only, zero text) centered with generous margin inside a circular safe zone on a solid warm bone / off-white parchment background (#F7F5EE), 1:1 square format. Pure flat geometric Swiss-style vector design (no heavy dark box or bulky rounded-square container): a graceful, slender stylized botanical leaf contour constructed with clean geometric precision that seamlessly incorporates three minimal ascending data bars and a fine sweeping upward analytical curve culminating in a crisp emerald dot. Color palette strictly on warm bone background (#F7F5EE): deep forest green (#0F2218), institutional emerald (#186436), jade green (#0F766E), and fresh subtle mint (#34D399). Flat luxury minimalist aesthetic, crisp edges, ultra-legible at 32px circular social avatars. Strictly zero text, no dark background, no heavy glow, no 3D gloss, no orange or yellow tones.
```

---

### 🏆 PROMPT MAESTRO 2 — BANNER CORPORATIVO MINIMALISTA EN COLOR HUESO (`16:9` · Facebook, LinkedIn & WhatsApp Cover)

```text
Ultra-minimalist, sophisticated editorial widescreen 16:9 social media cover banner for "DagroBI" on a clean warm bone / off-white parchment background (#F7F5EE) with an ultra-subtle fine architectural dot-grid texture in faint sage gray. Left-center safe zone (leaving the bottom-left corner clean for social profile picture overlap): horizontal lockup featuring a slender minimalist emerald leaf-and-bars geometric icon next to the crisp dark forest green (#114B27) editorial serif title "DagroBI", a thin refined emerald accent line (#186436), and directly below it the clean sans-serif Spanish subtitle "Inteligencia de Mercado Mayorista y Datos Estratégicos para la Agroindustria Nacional" in muted deep forest slate (#354F41). Right side of the banner: an airy, refined, ultra-minimalist abstract data art composition on the warm bone background — delicate translucent emerald (#186436 at low opacity) and soft jade (#0F766E) flowing Sankey ribbons, razor-thin ascending market sparklines, and a clean minimalist constellation of fine emerald data nodes fading seamlessly into the bone background. High-craft Swiss editorial minimalism (Financial Times, Kinfolk, Stripe Light Mode). Generous whitespace, razor-sharp Spanish typography. Strictly no dark background, no prices or currency symbols, no orange or yellow hues, no tractors, no farms, no clutter.
```

---

### 🏆 PROMPT MAESTRO 3 — SISTEMA REUTILIZABLE DE CARRUSELES Y PLANTILLAS DE DATOS (`4:5`)

#### Plantilla 3A — Portada de Carrusel (Modo Oscuro `#0A2317`)
```text
Editorial B2B social media carousel cover slide, vertical 4:5 aspect ratio (1080x1350), ultra-minimalist enterprise data-intelligence design for DagroBI. Deep forest green background (#0A2317) with a subtle ambient emerald (#186436) and jade teal (#0F766E) aurora glow behind the lower right quadrant, framed by generous 80px safe margins. Top-left: a sleek minimal dark-glass pill badge with a thin #5FC58A border containing uppercase tech sans-serif text "[MODULE_BADGE: e.g. SUITE D3 · ABASTECIMIENTO MAYORISTA]". Upper-left to center: authoritative editorial serif headline in pure white (#FFFFFF) reading "[HEADLINE: e.g. Dinámica de Flujos en 35+ Centrales Mayoristas]". Center-right focal graphic: a crisp minimalist vector visualization representing [DATA_VISUAL: e.g. luminous emerald and jade Sankey supply ribbons with a bold monospaced KPI callout "1.073.495 registros" in #34D399]. Bottom footer bar separated by a hairline 1px translucent mint divider (#5FC58A at 25% opacity): clean white wordmark "DagroBI" on the left and subtle monospaced source tag "[OFFICIAL_SOURCE: e.g. DANE SIPSA · UPRA · LAKEHOUSE]" on the right. Swiss-grid precision, Financial Times meets Databricks aesthetic. Strictly no orange tones, no prices, no rural clichés, no stock photos of farms or vegetables.
```

#### Plantilla 3B — Slide Interno de Análisis y Datos (Modo Claro Editorial `#FAFAF7`)
```text
Editorial B2B infographic slide for an Instagram and LinkedIn data carousel, vertical 4:5 aspect ratio (1080x1350), clean minimalist design system matching DagroBI. Warm clean parchment background (#FAFAF7) textured with an ultra-subtle fine dot-matrix pattern in soft dark forest gray. Top header with small uppercase jade-teal category label "[SECTION_LABEL: e.g. ANÁLISIS PREDICTIVO · DATAMASTER-AI]" (#0F766E) and crisp dark forest ink editorial serif title "[SLIDE_TITLE: e.g. Optimización de Rutas y Arbitraje Territorial]" (#0F2218). Centerpiece: a sleek pure white (#FFFFFF) rounded card (22px corners) with a delicate #E2E8E4 1px border and soft elevation shadow, containing a razor-sharp, publication-grade chart depicting [CHART_TYPE: e.g. clean multi-series line forecast and bar comparison] using strictly institutional emerald (#186436), deep jade (#0F766E), and soft mint (#5FC58A) accents with clean monospaced numeric labels. Below the card, a concise dark-emerald accent bar (#186436) highlighting one key executive takeaway in clean sans-serif typography (#0F2218). Bottom subtle footer with "DagroBI" logo mark and slide indicator "02 / 05". Ultra-clean, generous whitespace, WCAG AA high contrast. Strictly no orange colors, no prices or tariffs, no clip-art, no cluttered 3D charts, no illegible garbled numbers.
```

---

## 3. Activos Generados en `social_networks/brand_assets/`

| Archivo | Formato / Relación | Uso Recomendado |
|---|---|---|
| [`dagrobi-logo-official.png`](brand_assets/dagrobi-logo-official.png) | PNG Alta Resolución (`1:1`) | Logo corporativo completo (isotipo + wordmark `"DagroBI"`) para presentaciones, portadas y piezas de marca. |
| [`dagrobi-avatar-isotipo.png`](brand_assets/dagrobi-avatar-isotipo.png) | PNG Alta Resolución (`1:1`) | Foto de perfil circular optimizada para **WhatsApp Business**, **Instagram (`@dagrobi.co`)** y **Facebook (`@DagroBIColombia`)**. |
| [`dagrobi-banner-social.png`](brand_assets/dagrobi-banner-social.png) | PNG Widescreen (`16:9`) | Banner corporativo oficial para portada de **Facebook**, **LinkedIn** y **WhatsApp Business** (sin precios ni tonos naranjas). |
| [`dagrobi-logo-master.svg`](brand_assets/dagrobi-logo-master.svg) | Vector SVG Escalable (`1:1`) | Master vectorial infinito en código puro OKLCH/HEX para web (`AgroStatsApp`), Figma, papelería e impresión. |
