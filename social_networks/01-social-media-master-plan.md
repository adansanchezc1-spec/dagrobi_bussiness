# Plan Maestro de Redes Sociales B2B Omnicanal · DagroBI (`Facebook`, `Instagram` & `WhatsApp Business`)

**Elaborado por**: Agente de Mercadeo `AgroGrowth-AI` ([`00-marketing-agent.md`](00-marketing-agent.md))  
**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Proyecto Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL → OPERATIONS`  
**Skill Activa**: `01-requirements` & `02-architecture` & `05-maintenance`  
**Fecha**: `2026-11-30`  

---

## 1. Arquitectura del Ecosistema de Redes Sociales B2B

Siguiendo la metodología del agente **`AgroGrowth-AI`**, las tres redes solicitadas (**Facebook**, **Instagram** y **WhatsApp Business**) operan como un **embudo sincronizado de captura corporativa, demostración científica y atención consultiva B2B** conectado directamente a las rutas de `AgroStatsApp v3.0.0` (`/register`, `/login`, `/dashboard` y `/dashboard?tab=agent`), sin exponer precios ni costos en los canales públicos.

```mermaid
flowchart TD
    subgraph FUENTE ["1. MOTOR GENERADOR DE CONTENIDO (AgroStatsApp v3.0.0 + Databricks)"]
        D_LAKE["Lakehouse agro_lakehouse.gold_star (2.842.625 filas · 1.104 Municipios · 35+ Plazas)"]
        D_SUITE["Suite Analitica D1-D8 + OLAP CSV Seguro"]
        D_AI["Agente Cognitivo DataMaster-AI (ReAct + SciPy + scikit-learn + Simplex)"]
        D_SERV["5 Servicios B2B (S1 BPMN · S2 Data Science · S3 BI · S4 DAMA-BOK · S5 FinOps)"]
    end

    subgraph REDES ["2. ECOSISTEMA DE REDES SOCIALES (TOFU & MOFU)"]
        FB["FACEBOOK OFICIAL (@DagroBIColombia)<br/>Rol: Comunidad Mayorista y Gremial, Facebook Lives,<br/>Grupo Sectorial y Portafolio de Soluciones"]
        IG["INSTAGRAM OFICIAL (@dagrobi.co)<br/>Rol: Vitrina Visual OKLCH, Reels de 45s en vivo<br/>con DataMaster-AI y Carruseles D1-D8"]
        WA["WHATSAPP BUSINESS (+57 · Mesa Comercial)<br/>Rol: Atención Consultiva B2B, Portafolio de 10 Soluciones,<br/>Bot por Operación/Volumen y Boletín del Lunes 6AM"]
    end

    subgraph CONVERSION ["3. CONVERSION EN DAGROBIAPP (BOFU & RELACIONAMIENTO B2B)"]
        REG["/register · Registro Empresarial Verificado (SMTP + JWT)<br/>Captura: NIT, operation_type y monthly_volume_tons"]
        SUITE_ACT["/dashboard & /dashboard?tab=agent<br/>Exploración Analítica D1-D8, OLAP y Agente DataMaster-AI"]
        CONSULT["Diagnóstico y Acompañamiento Corporativo S1-S5<br/>vía WhatsApp Business y statsfirmco@gmail.com"]
    end

    D_LAKE & D_SUITE & D_AI & D_SERV -->|"Generan graficos y hallazgos reales"| FB & IG & WA
    FB & IG -->|"Click-to-WhatsApp / DM Keyword"| WA
    FB & IG -->|"Link UTM directo"| REG
    WA -->|"Onboarding guiado y Demo 15 min"| REG & SUITE_ACT & CONSULT
```

### 1.1 Rol Estratégico Diferenciado por Red Social

| Red Social | Rol en el Embudo PDCO | Audiencia Principal en Colombia | Formatos Estrella | KPI Primario |
|---|---|---|---|---|
| **Facebook** (`@DagroBIColombia`) | **Comunidad, Alcance Regional y Educación B2B** (`TOFU → MOFU`) | Comercializadores de centrales mayoristas (Corabastos, Cavasa, Medellín, Barranquilla, Bucaramanga), cooperativas, asociaciones municipales y gerentes regionales. | • Mapas comparativos y dispersión interplaza (`D4`)<br/>• Transmisiones **Facebook Live** quincenales<br/>• Grupo privado de Inteligencia Mayorista<br/>• Portafolio de Soluciones y Servicios B2B | Clics a `/register` y conversaciones iniciadas en WhatsApp (`CTR > 3.8%`) |
| **Instagram** (`@dagrobi.co`) | **Autoridad Visual, Demostración Tecnológica de IA y Alcance Ejecutivo** (`TOFU → MOFU`) | Gerentes de agroindustria, directores de abastecimiento, ejecutivos de las 2.542 empresas ICA, analistas BI e ingenieros agrónomos/industriales. | • **Reels de 45s** grabando la pantalla de `DataMaster-AI` y el Sankey `D3`<br/>• **Carruseles de 7 slides** (estilo editorial OKLCH)<br/>• **Stories diarias** con encuestas y stickers de enlace | Guardados, compartidos y DMs con palabra clave (`"DATOS"`, `"IA"`, `"ARBITRAJE"`, `"ICA"`) |
| **WhatsApp Business** (`DagroBI B2B`) | **Atención Consultiva, Alertas Accionables y Agendamiento Corporativo** (`MOFU → BOFU → EXPAND`) | Empresas interesadas en registrarse, usuarios de la suite analítica y suscriptores del *"Boletín del Lunes 6:00 AM"*. | • Portafolio nativo de 10 soluciones y servicios<br/>• Menú automatizado de calificación por `monthly_volume_tons`<br/>• Canal de difusión *"Boletín del Lunes"*<br/>• Agendamiento de Demo de 15 minutos | Tasa de activación empresarial en `/register` y Demos ejecutivas realizadas |

---

## 2. Los 5 Pilares de Contenido (Basados en `AgroStatsApp v3.0.0`)

Todo el contenido publicado en Facebook, Instagram y WhatsApp se distribuye en **5 Pilares Temáticos** directamente conectados con los módulos del código fuente de `AgroStatsApp`:

```mermaid
flowchart LR
    P1["PILAR 1 (30%)<br/>Arbitraje y Abastecimiento<br/>Tableros D3 y D4<br/>(1,07M filas SIPSA)"]
    P2["PILAR 2 (25%)<br/>IA Sin Alucinaciones<br/>Agente DataMaster-AI<br/>(ReAct + SciPy + Simplex)"]
    P3["PILAR 3 (20%)<br/>Insumos ICA y Clima<br/>Tableros D5 y D6<br/>(1,33M filas + SPI-3)"]
    P4["PILAR 4 (15%)<br/>Pronosticos ML y Oferta<br/>Tableros D1, D2 y D8<br/>(5 Modelos scikit-learn)"]
    P5["PILAR 5 (10%)<br/>Ingenieria y Consultoria<br/>Servicios S1 a S5 + OLAP<br/>(BPMN 2.0, DAMA-BOK, FinOps)"]

    P1 --> P2 --> P3 --> P4 --> P5
```

| Pilar | Peso (%) | Módulos de `AgroStatsApp` que Exhibe | Ejemplo de Pieza Real | Llamado a la Acción (CTA) |
|---|:---:|---|---|---|
| **1. Arbitraje y Abastecimiento Mayorista** | **30%** | Tablero `D3` (Sankey O-D `1.073.495` filas) y Tablero `D4` (Comportamiento en 35+ plazas + prueba Kruskal-Wallis) | *"Top 5 productos con mayor diferencial estadístico entre Corabastos, Cavasa y Medellín esta semana (con p-valor verificado)."* | *"Registra tu empresa en `/register` y explora la suite analítica."* |
| **2. IA Determinista y Optimización Simplex** | **25%** | Agente `DataMaster-AI` (`src/chatbot_agent/agent.py`, `stats_engine.py`) | Reel de 45s: *"Le pedimos en español a `DataMaster-AI` que optimice con programación lineal Simplex la distribución entre 4 centrales mayoristas."* | *"Comenta **IA** para conocer el módulo `DataMaster-AI` en `/dashboard?tab=agent`."* |
| **3. Insumos ICA, Paridad TOT y Riesgo Climático** | **20%** | Tablero `D5` (Sequía `SPI-3` IDEAM) y Tablero `D6` (`1.335.489` registros de insumos + `2.542` empresas ICA) | Carrusel: *"¿Cómo evolucionan los términos de intercambio ($TOT$) de los insumos frente a los cultivos regionales? + Mapa `SPI-3 <= -1.5`."* | *"Si tu empresa está entre las 2.542 del ICA, escríbenos por WhatsApp y revisa tu categoría."* |
| **4. Pronósticos Machine Learning y Geografía Productiva** | **15%** | Tablero `D1` (EVA), `D2` (Mapa DIVIPOLA `1.104` municipios, $HHI$, Gini) y `D8` (`forecasting.py` 5 regresores) | *"¿Cómo compiten Random Forest, Gradient Boosting y Ridge para proyectar series mayoristas a 12 meses con banda de confianza del 95%?"* | *"Explora el Torneo de Machine Learning `D8` en nuestra suite analítica `/dashboard`."* |
| **5. Consultoría Corporativa, Procesos y Calidad de Datos** | **10%** | Explorador `OLAP` (`/olap/export.csv`) y Servicios `S1–S5` (`BPMN 2.0`, `DAMA-DMBOK 2`, `FinOps`) | *"Cómo transformar hojas de cálculo dispersas en un Modelo Estrella gobernado bajo estándar DAMA-DMBOK 2 e ISO 9001."* | *"Solicita información comercial sobre nuestras 5 líneas de servicio en WhatsApp o `statsfirmco@gmail.com`."* |

---

## 3. Manual de Identidad Visual para Redes Sociales (Extraído de `design_tokens.css`)

Para que Facebook, Instagram y WhatsApp proyecten exactamente la misma estética **sobria, científica y agroindustrial de `AgroStatsApp v3.0.0`**, todas las piezas gráficas utilizan los tokens de [`app/landing/assets/css/design_tokens.css`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/landing/assets/css/design_tokens.css) y el isotipo oficial [`agrostats-logo.svg`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/landing/assets/img/agrostats-logo.svg):

### 3.1 Paleta de Colores Oficial OKLCH / HEX para Piezas Sociales

| Nombre del Token | Código HEX / OKLCH | Uso en Facebook, Instagram y WhatsApp |
|---|---|---|
| **Bosque Profundo (`--bg-hero`)** | `#0A2317` / `oklch(0.17 0.032 158)` | Fondo de portadas de Reels, portadas de Facebook, Highlights de Instagram y piezas de `DataMaster-AI`. |
| **Pergamino Limpio (`--paper`)** | `#FAFAF7` / `oklch(0.985 0.005 95)` | Fondo principal de carruseles educativos e infografías de datos (con retícula de puntos `rgba(15,34,24,0.065)` cada 28px). |
| **Verde Esmeralda (`--green`)** | `#186436` / `oklch(0.48 0.125 154)` | Botones CTA visuales, encabezados de tablas, barras principales de gráficos y sellos de verificación ISO. |
| **Verde Menta Luminoso (`--lime` / `--neon`)** | `#5FC58A` / `#10B981` | Líneas de tendencia (*sparklines*), indicadores clave y puntos de datos activos. |
| **Tinta Oscura (`--ink`)** | `#0F2218` | Tipografía principal sobre fondos claros (`#FAFAF7`), garantizando contraste WCAG 2.2 AAA (`> 14:1`). |
| **Series Daltonismo-Seguras (Okabe-Ito)** | `#186436` · `#1D5FA8` · `#B45309` · `#0F766E` · `#6D3FA0` | Colores obligatorios al exportar capturas de Plotly.js (`D1–D8`) para publicarlas en el feed. |

### 3.2 Sistema Tipográfico en Piezas Gráficas
- **Titulares de Portada (Carruseles y Banners)**: **`Fraunces`** (`Bold 700` / `SemiBold Italic 600`) — transmite rigor editorial y autoridad científica.
- **Etiquetas Superiores (*Eyebrows*) y Categorías**: **`Space Grotesk`** (`Medium/Bold`, mayúsculas con *letter-spacing* `0.08em`, antecedido por el punto verde `#10B981`).
- **Párrafos Explicativos y Subtítulos**: **`IBM Plex Sans`** (`Regular 400` / `SemiBold 600`).
- **Datos Estadísticos, Códigos DIVIPOLA y Fórmulas**: **`JetBrains Mono`** (`Medium 500` / `Bold 700`).

---

## 4. Cadencia Semanal y Matriz de Publicación Omnicanal

El calendario semanal está sincronizado con las rutinas de toma de decisiones de las centrales mayoristas y comités agroindustriales en Colombia:

| Día | Hora (COT) | Red Social | Formato | Pilar y Tema | Objetivo de Conversión |
|---|:---:|---|---|---|---|
| **Lunes** | `06:00 AM` | **WhatsApp Business** + **Facebook** + **Instagram Stories** | **El Boletín del Lunes** (3 gráficos reales: `D4` Arbitraje + `D5` Clima `SPI-3` + `D8` Pronóstico ML) | **Pilar 1, 3 y 4**: Apertura de semana mayorista | Llevar tráfico temprano a `/dashboard` y generar nuevos registros corporativos en `/register`. |
| **Martes** | `11:30 AM` | **Instagram** + **Facebook Reels** | **Reel Vertical 45s** (Grabación de pantalla de `AgroStatsApp`) | **Pilar 2 (`DataMaster-AI`)**: Pregunta en vivo al chatbot (ej. Kruskal-Wallis o Simplex) | Comentarios con la palabra **`IA`** $\to$ DM automático con link a `/dashboard?tab=agent`. |
| **Miércoles** | `07:30 AM` | **Instagram** + **Facebook Feed** | **Carrusel Editorial de 7 Slides** (`1080×1350 px` en fondo `#FAFAF7`) | **Pilar 3 (`D6` Insumos ICA & `D5` Clima)**: Análisis de términos de intercambio ($TOT$) y directorio de 2.542 empresas ICA | Captar gerentes de empresas de insumos ICA y agroindustrias hacia WhatsApp. |
| **Jueves** | `12:00 PM` | **Instagram** + **Facebook Reels** | **Reel / Video Corto 60s** | **Pilar 1 (`D3` Sankey & `D2` Mapa DIVIPOLA)**: Rutas de abastecimiento y concentración municipal ($HHI$) | Registro empresarial en `/register`. |
| **Viernes** | `04:00 PM` | **Facebook Page / Live** + **WhatsApp** | **Post de Caso Técnico / Facebook Live Quincenal (20 min)** | **Pilar 5 (Servicios `S1–S5` + `OLAP`)**: Estandarización BPMN 2.0, curaduría DAMA-BOK y eficiencia operativa | Agendar sesiones diagnósticas de 15 minutos por WhatsApp o `statsfirmco@gmail.com`. |
| **Sábado** | `08:00 AM` | **WhatsApp Status** + **Facebook Grupo** | **Resumen de Plazas Mayoristas de Fin de Semana** | **Pilar 1 (`D4`)**: Comportamiento semanal en Corabastos, Cavasa y Medellín | Consultas en vivo en `/dashboard` e interacción en el grupo sectorial. |

---

## 5. Plan de Contenidos Detallado · Primeras 4 Semanas (Mes 1 de Lanzamiento)

### Semana 1: *"Inteligencia de Mercado Mayorista y Datos Estratégicos para la Agroindustria"*
1. **Lunes (WhatsApp + FB + IG Stories)**: *Boletín del Lunes #01* — Mapa `D2` de oferta nacional + Top 3 diferenciales estadísticos interplaza en `D4` (Fuente: DANE SIPSA / UPRA EVA). CTA: `Crear cuenta en /register`.
2. **Martes (IG Reel + FB Reel)**: *"¿Cómo conectar abastecimiento, precios mayoristas, insumos y clima en una sola plataforma?"* Recorrido en 45 segundos por `app/landing/index.html` y `app/dash/index.html` (`D1` a `D8`).
3. **Miércoles (IG Carrusel 7 Slides + FB Post)**: *"Radiografía del Abastecimiento Mayorista en Colombia: Lo que revelan 1.073.495 registros en nuestro diagrama Sankey (Tablero D3)"*.
4. **Jueves (IG Reel + FB Video)**: Demostración del **Explorador Multidimensional `OLAP`**: Cómo filtrar por departamento, municipio DIVIPOLA y cultivo, y descargar el CSV curado en segundos.
5. **Viernes (FB Post + WhatsApp Broadcast)**: Presentación del **Ecosistema DagroBI**: Suite Analítica `D1–D8`, Explorador `OLAP`, Agente `DataMaster-AI` y las 5 líneas de consultoría `S1–S5`.

### Semana 2: *"El Fin de las Decisiones a Ciegas: Arbitraje Interplaza y Kruskal-Wallis"*
1. **Lunes (WhatsApp + FB + IG Stories)**: *Boletín del Lunes #02* — Diferenciales de comportamiento mayorista verificados estadísticamente en `D4`.
2. **Martes (IG Reel + FB Reel)**: *"Por qué comparar simultáneamente 35+ centrales mayoristas transforma la toma de decisiones comerciales"*. Demostración práctica sobre Corabastos, Cavasa y Mayorista de Antioquia.
3. **Miércoles (IG Carrusel 7 Slides + FB Post)**: *"¿Cómo saber si la diferencia entre plazas mayoristas es estadísticamente significativa o simple ruido? Así funciona la prueba de Kruskal-Wallis en el Tablero D4"*.
4. **Jueves (IG Stories Interactivas + WhatsApp)**: Encuesta B2B: *"¿En qué central mayorista operas principalmente? 1) Corabastos 2) Cavasa 3) Medellín 4) Otra"* $\to$ Envío automático de resumen técnico por DM.
5. **Viernes (FB Live 20 min + IG Live)**: *"Demo en Vivo: Cómo analizar corredores de abastecimiento y arbitraje mayorista en menos de 3 minutos con AgroStatsApp v3.0"*.

### Semana 3: *"DataMaster-AI: Inteligencia Artificial que Calcula, No Inventa"*
1. **Lunes (WhatsApp + FB + IG Stories)**: *Boletín del Lunes #03* — Proyección del Torneo ML (`D8`) a 12 meses + estado hidroclimático `SPI-3` (`D5`).
2. **Martes (IG Reel Estrella + FB Reel)**: *"La diferencia entre un chatbot genérico y un Agente Cognitivo conectado a Databricks"*. Muestra la traza **ReAct** en pantalla ejecutando SQL sobre `agro_lakehouse.gold_star`, prueba de Mann-Whitney en `SciPy` y solver **Simplex (`HiGHS`)**.
3. **Miércoles (IG Carrusel 7 Slides + FB Post)**: *"5 Algoritmos de Machine Learning Compitiendo en Backtesting: Cómo funciona el Tablero D8 (`scikit-learn` Ridge, Lasso, Random Forest, Gradient Boosting y Extra Trees)"*.
4. **Jueves (IG Reel + WhatsApp Portafolio)**: Presentación del módulo autónomo **`DataMaster-AI`** y cómo habilitarlo desde `/dashboard?tab=agent`.
5. **Viernes (FB Post Corporativo + WhatsApp)**: Caso práctico del **Servicio `S2` (Ciencia de Datos Agroempresarial)**: Modelado predictivo y optimización con programación lineal Simplex.

### Semana 4: *"Especial 2.542 Empresas ICA, Clima SPI-3 y Servicios Corporativos S1–S5"*
1. **Lunes (WhatsApp + FB + IG Stories)**: *Boletín del Lunes #04* — Mapa municipal de sequía `SPI-3 <= -1.5` (`D5`) cruzado con zonas de producción agrícola (`D2`).
2. **Martes (IG Reel + FB Reel)**: *"Si trabajas en una de las 2.542 empresas de insumos registradas ante el ICA, tus registros ya están integrados en nuestro Lakehouse"*. Recorrido por `D6` (`1.335.489` registros de insumos y relación $TOT$).
3. **Miércoles (IG Carrusel 7 Slides + FB Post)**: *"Información que acompaña la operación: Conoce nuestras 5 líneas de servicio B2B (`S1` Ingeniería de Procesos BPMN 2.0, `S2` Ciencia de Datos, `S3` Analítica y BI, `S4` Curaduría DAMA-BOK y `S5` Eficiencia Operativa)"*.
4. **Jueves (IG Reel + FB Post)**: Demostración de **Curaduría DAMA-DMBOK 2 (`S4`)**: Cómo auditamos datos faltantes con la taxonomía de Rubin (1976), códigos DIVIPOLA y sellado SHA-256 sin inventar un solo dato.
5. **Viernes (FB Live + Cierre Mensual en WhatsApp)**: Sesión ejecutiva para Gremios, Cooperativas y Agroindustrias: *"Perspectiva Agroclimática y de Abastecimiento Mayorista en Colombia"*.

---

## 6. Arquitectura de Atribución UTM y Enlaces de Conversión

Todas las publicaciones y botones de Facebook, Instagram y WhatsApp utilizan enlaces trazables hacia `AgroStatsApp` para medir con exactitud qué red y qué formato genera cada registro empresarial en `/register`:

| Canal y Ubicación | URL con Parámetros UTM Estandarizados | Destino en `AgroStatsApp` |
|---|---|---|
| **Facebook · Botón Principal de Página** | `https://dagrobi.co/register?utm_source=facebook&utm_medium=page_cta&utm_campaign=onboarding_b2b` | Registro empresarial `/register` |
| **Facebook · Publicaciones del Feed / Grupo** | `https://dagrobi.co/register?utm_source=facebook&utm_medium=organic_post&utm_campaign=pilar_arbitraje_d4` | Registro empresarial `/register` |
| **Instagram · Link Principal en Biografía** | `https://dagrobi.co/register?utm_source=instagram&utm_medium=bio_link&utm_campaign=ig_profile_b2b` | Landing / Multi-link B2B |
| **Instagram · Automatización DM ("IA")** | `https://dagrobi.co/dashboard?tab=agent&utm_source=instagram&utm_medium=dm_automation&utm_campaign=datamaster_ai` | Módulo `DataMaster-AI` |
| **WhatsApp Business · Perfil y Portafolio** | `https://dagrobi.co/register?utm_source=whatsapp&utm_medium=catalog&utm_campaign=atencion_consultiva` | Registro empresarial `/register` |

---

## 7. Estrategia de Difusión y Segmentación B2B (Meta Business Suite & Click-to-WhatsApp)

Estructuramos **2 Líneas de Alcance Permanente (*Always-On*)** enfocadas exclusivamente en valor técnico y captación de empresas calificadas:

### Línea 1: Conversión a Registro Empresarial `/register`
- **Objetivo**: Registros corporativos verificados en el sitio web (`/register`).
- **Segmentación Geográfica**: Colombia (énfasis en Bogotá/Cundinamarca, Antioquia, Valle del Cauca, Atlántico, Santander, Boyacá, Nariño, Tolima, Huila, Meta y Eje Cafetero).
- **Segmentación B2B por Intereses y Cargos**: Agroindustria, Agronegocios, Comercio mayorista, Logística de alimentos, Insumos agrícolas, Gerente de compras, Director comercial, Ingeniería agronómica, Ciencia de datos, Business Intelligence.
- **Pieza Principal (Reel 45s)**: Demostración en vivo del Tablero `D4` (35+ plazas mayoristas) + Tablero `D3` (Sankey).
- **Copy de la Pieza**:
  > *"¿Tomas decisiones de abastecimiento o comercialización sin comparar las 35+ centrales mayoristas de Colombia? 📊 Explora 2,84 millones de registros oficiales (SIPSA, EVA, ICA, IDEAM) con trazabilidad completa en DagroBI. Registra tu empresa en nuestro portal web."*

### Línea 2: Click-to-WhatsApp Business para Demostración de `DataMaster-AI` y Empresas ICA
- **Objetivo**: Conversaciones B2B calificadas en **WhatsApp Business**.
- **Pieza Principal (Video de `DataMaster-AI` + Tablero `D6/D8`)**:
  > *"Pregúntale en español a nuestro Agente Cognitivo `DataMaster-AI` qué plaza presenta mejor comportamiento estadístico y deja que ejecute pruebas en SciPy y optimización Simplex en segundos. 🤖🌾 Toca 'Enviar mensaje de WhatsApp' para solicitar una demostración sobre tu cultivo o categoría ICA."*
- **Mensaje Pre-llenado al abrir WhatsApp**:
  > `"Hola equipo DagroBI, quiero conocer la plataforma DagroBI, el Agente DataMaster-AI y ver información de mi sector."`

---

## 8. Tablero de Control y KPIs de Redes Sociales (Fase `CONTROL`)

| Métrica / Indicador | Meta Mensual (Fase Inicial) | Meta Mensual (Fase Consolidación) | Fórmula / Fuente de Verificación |
|---|:---:|:---:|---|
| **Alcance B2B Calificado (FB + IG)** | `18.000` cuentas | `55.000` cuentas | Meta Business Suite (Colombia · Segmento Agro/B2B) |
| **CTR Promedio en Enlaces y Reels** | `> 3,8%` | `> 4,8%` | $\text{Clics en enlace} / \text{Impresiones} \times 100$ |
| **Conversaciones Iniciadas en WhatsApp** | `90` chats B2B/mes | `240` chats B2B/mes | WhatsApp Business Estadísticas + Etiquetas CRM |
| **Empresas Registradas y Verificadas en `/register`** | `60` empresas/mes | `160` empresas/mes | Tabla `identity.companies` en PostgreSQL (`AgroStatsApp`) |
| **Sesiones Demostrativas (Demos de 15 min) Agendadas** | `25` sesiones/mes | `75` sesiones/mes | Agenda Comercial / Solicitudes en `statsfirmco@gmail.com` |
| **Activaciones en la Suite Analítica y `DataMaster-AI`** | `> 30%` de las demos | `> 40%` de las demos | Telemetría de `/dashboard` y `/dashboard?tab=agent` |
