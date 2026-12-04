# Plan Maestro de Mercadeo B2B Omnicanal · Los 12 Productos y 5 Servicios de DagroBI

**Empresa**: DagroBI (StatsFirm Colombia · NIT `901.452.880-1`)  
**Alcance del Plan**: Estrategia de Mercadeo para los **12 Productos Tecnológicos (`P1–P12`)** y los **5 Servicios de Consultoría (`S1–S5`)**  
**Posicionamiento Central**: *"La Plataforma de Inteligencia Agroindustrial, Machine Learning e IA más Completa de Colombia, desde `\$3.300 COP al día`"*  
**Versión**: `3.1.0`  
**Fecha**: `2026-11-25`  
**Fase PDCO**: `PLAN → OPERATIONS`  
**Skill Activa**: `01-requirements` & `05-maintenance`  

---

## 1. Arquitectura General del Plan Maestro de Mercadeo (Marketing Mix 7Ps B2B)

```mermaid
flowchart TD
    subgraph MIX_7P ["Arquitectura de las 7Ps del Mercadeo B2B de DagroBI"]
        P_PROD["1. PRODUCTO · 12 Productos Tecnologicos (P1-P12) + 5 Servicios (S1-S5) + 2,84M registros en Databricks"]
        P_PRICE["2. PRECIO (Disruptivo) · Gratis (0 COP Explorador) · 99k/mes (3.300/dia Esencial) · 199k/mes (Total + IA + ML)"]
        P_PLACE["3. PLAZA (Canales Digitales) · Autoservicio Web 24/7 (/register) · Checkout PSE/Tarjeta · Colab y Power BI"]
        P_PROMO["4. PROMOCION (Motores) · ABM a 2.542 Empresas ICA · Alertas Semanales de Arbitraje/Clima · Demos 15 Min"]
        P_PEOPLE["5. PERSONAS (6 Funciones) · DA (Cuentas), DS (Data Steward), CI (Data Science), DO, BI, PF · Autoridad Senior"]
        P_PROC["6. PROCESOS (Confianza) · Onboarding menor a 2 minutos · 5 Puertas de Calidad (QG-1..QG-5) · Entrega 1-2 semanas"]
        P_PHYS["7. EVIDENCIA FISICA · Sellado SHA-256 en Bronze · Traza ReAct visible en pantalla · Cumplimiento 12 Normas ISO"]
    end

    P_PROD --> P_PRICE --> P_PLACE --> P_PROMO --> P_PEOPLE --> P_PROC --> P_PHYS
```

---

## 2. Matriz Estratégica de Mercadeo por cada uno de los 12 Productos (`P1–P12`) y 5 Servicios (`S1–S5`)

Cada producto del portafolio cumple una función específica dentro del sistema de mercadeo: unos actúan como **Imanes de Tráfico (*Lead Magnets*)**, otros como **Motores de Conversión Instantánea (*Tripwires*)**, otros como **Generadores de Ingreso Recurrente (*Core SaaS*)** y otros como **Multiplicadores de Alto Ticket (*High-Ticket Upsells*)**:

```mermaid
flowchart LR
    subgraph MAGNETS ["1. IMANES DE TRAFICO Y AUTORIDAD (0 a 129k COP)"]
        M_P1["P1 · Portal y Plan Explorador (0 COP)"]
        M_P6["P6 · Notebooks CRISP-DM (79k / Muestra Gratis)"]
        M_P7["P7 · Kit Estrella Power BI (129k)"]
        M_P8["P8 · Kit Prompts Gobernados (89k)"]
        M_P9["P9 · Cartografia DIVIPOLA GeoJSON (69k)"]
    end

    subgraph CORE_SAAS ["2. CONVERSION RECURRENTE MASIVA (99k a 199k COP/mes)"]
        C_P2["P2 · Suite Ejecutiva D1-D8 (99k / 199k)"]
        C_P3["P3 · Explorador OLAP y CSV Seguro"]
        C_P4["P4 · Agente DataMaster-AI (149k o Incluido en 199k)"]
        C_P11["P11 · Directorio y Precios Insumos ICA (99k)"]
        C_P12["P12 · Alertas de Heladas/GDD y Telemetria"]
    end

    subgraph HIGH_TICKET ["3. EXPANSION CORPORATIVA Y CONSULTORIA (590k/mes a 12.5M COP)"]
        H_P5["P5 · Plan Gremio y Corporativo 15 Usuarios (590k/mes)"]
        H_P10["P10 · Migracion Forense SQLite a Postgres (1.29M)"]
        H_S1_S5["S1 a S5 · Paquetes Express (1.9M) y Estandar (4.5M+) + Retainers (1.29M a 4.5M/mes)"]
    end

    M_P1 & M_P6 & M_P7 & M_P8 & M_P9 -->|"Capturan correo corporativo, NIT y autoridad"| C_P2
    C_P2 --> C_P3 --> C_P4 --> C_P11 --> C_P12
    C_P4 & C_P12 -->|"Demuestran ROI inmediato"| H_P5 & H_P10 & H_S1_S5
```

### 2.1 Plan de Mercadeo Individual por Producto (`P1` a `P12`)

| Producto | Rol en Mercadeo | Canal Principal de Promoción | Campaña / Gancho Publicitario Específico (*Hook*) | Llamado a la Acción (CTA) |
|---|---|---|---|---|
| **P1 · Portal B2B & Plan Explorador (`\$0`)** | Captura de Leads B2B y *Lead Scoring* | SEO, LinkedIn, WhatsApp Business y QR en eventos agro | *"Crea gratis la cuenta de tu empresa en 60 segundos y consulta el mapa nacional de oferta agrícola y abastecimiento mayorista."* | `Crear cuenta gratis en /register` |
| **P2 · Suite Analítica `D1–D8` (`\$99k / \$199k`)** | Producto Estrella de Ingreso Recurrente | LinkedIn Ads, Grupos de Comercializadores, Email Marketing | *"¿Sabías que hoy el kilo de tu producto se paga hasta un 28% mejor en otra central mayorista? Descúbrelo por solo `\$3.300 pesos al día`."* | `Activar Plan Esencial ($99.000/mes)` |
| **P3 · Explorador `OLAP` & CSV Seguro** | Gancho para Analistas, Contadores y Auditores | Comunidades de Finanzas, Compras y Analítica en Colombia | *"No pierdas 15 horas limpiando archivos del DANE. Filtra 2,84 millones de registros y descarga el Excel limpio en 1 clic."* | `Probar Matriz OLAP en /dashboard` |
| **P4 · Agente `DataMaster-AI` (`\$149k` o en Plan `\$199k`)** | Diferenciador Tecnológico y Viralidad en Demos | Videos cortos (Reels/LinkedIn) de 45s mostrando el agente en vivo | *"Pregúntale en español a nuestra IA qué plaza te da mayor margen y deja que ejecute pruebas estadísticas y optimización Simplex en 5 segundos."* | `Activar DataMaster-AI en 1 clic` |
| **P5 · Lakehouse Corporativo (`\$590k/mes`)** | Cierre Institucional y Gremial | Venta directa ABM a Gremios, Cooperativas y Grandes Empresas | *"Un observatorio económico completo para 15 directivos de tu gremio por solo `\$39.300 pesos al mes por usuario`."* | `Agendar Demo Corporativa de 15 min` |
| **P6 · Suite 80+ Notebooks CRISP-DM (`\$79k / \$390k`)** | Marketing Educativo, Académico y Autoridad Científica | GitHub, LinkedIn Técnico, Universidades y Semilleros de Datos | *"Aprende y ejecuta Ciencia de Datos real del agro colombiano: 80 cuadernos Python con teoría matemática, curaduría DAMA-BOK y modelos ML."* | `Descargar Notebook Muestra Gratis / Comprar Kit` |
| **P7 · Kit Modelo Estrella Power BI (`\$129k`)** | Caballo de Troya en Empresas con Microsoft 365 | Grupos de usuarios de Power BI Colombia y Directores de TI | *"¿Tu empresa usa Power BI? Conecta hoy mismo nuestro Modelo Estrella certificado de 8 dimensiones y 10 tablas de hechos del agro."* | `Adquirir Kit Power BI ($129.000)` |
| **P8 · Kit Prompt Engineering Gobernado (`\$89k`)** | Posicionamiento ante Gerentes de Procesos y Calidad ISO | Artículos en LinkedIn sobre IA segura e ISO/IEC 42001 | *"Cómo usar IA para levantar procesos BPMN 2.0 y matrices RACI sin que el modelo invente datos ni alucine ahorros."* | `Descargar Kit de Prompts v1.0.0` |
| **P9 · Cartografía DIVIPOLA MGN 2025 & Haversine (`\$69k`)** | Atracción de Desarrolladores, Logísticos y GIS | Foros de Geomática, Logística de Carga y Ciencia de Datos | *"El GeoJSON oficial de los 1.104 municipios de Colombia listo para web + la matriz de distancias Haversine hacia las centrales de abasto."* | `Descargar Cartografía + Motor Haversine` |
| **P10 · Migración Forense `SQLite → Postgres` (`\$1.29M`)** | Puerta de Entrada a Consultoría de Datos (`S4`) | Directores de Operaciones y TI con sistemas legados | *"Migramos y auditamos tus bases de datos históricas a PostgreSQL con sellado forense SHA-256 sin perder ni alterar un solo registro."* | `Solicitar Diagnóstico de Migración` |
| **P11 · Inteligencia y Directorio Insumos ICA (`\$99k/mes`)** | Prospección Directa B2B a Fabricantes de Insumos | Email/LinkedIn directo a los gerentes de las **2.542 empresas ICA** | *"Tu empresa y tus registros ICA ya están en nuestro Lakehouse: mira cómo evolucionan los precios municipales de tu categoría frente a la competencia."* | `Ver mi Empresa en el Tablero D6` |
| **P12 · Telemetría Sub-Horaria (Heladas/GDD) & NLP** | Marketing de Urgencia Climática (Temporadas ENSO / Heladas) | Alertas por WhatsApp/Correo en épocas de sequía o heladas en sabana | *"Alerta temprana agroclimática: monitorea dónde el índice SPI-3 cayó por debajo de -1.5 y qué municipios tienen riesgo de helada ($T \le 0^\circ\text{C}$)."* | `Activar Alertas Climáticas en Plan Total` |

---

## 3. Los 4 Motores de Adquisición de Clientes (Bajo Costo y Alto Retorno)

Para mantener el Costo de Adquisición de Cliente (`CAC`) por debajo de **`\$150.000 COP`** (recuperable en el primer mes del Plan de `\$199.000`), DagroBI ejecuta 4 motores de mercadeo de alta precisión:

```mermaid
flowchart TD
    subgraph M1 ["MOTOR 1: Prospeccion ABM sobre Nuestra Propia Base ICA (Costo 0 COP)"]
        A1["Extraemos las 2.542 empresas de dim_ica_empresa y sus 10.108 productos de vw_directorio_b2b_insumos_ica"] --> A2["Enviamos reporte personalizado con el comportamiento de precios de su categoria en fact_precios_insumos"]
        A2 --> A3["Conversion a Plan Total (199k/mes) o Plan Corporativo 15 usuarios (590k/mes)"]
    end

    subgraph M2 ["MOTOR 2: Marketing de Alertas de Mercado Semanales (El Boletin del Lunes)"]
        B1["Cada lunes 6:00 AM el motor genera 3 graficos reales: 1. Brecha arbitraje (D4) · 2. Sequia SPI-3 (D5) · 3. Pronostico ML 12M (D8)"] --> B2["Se publica en LinkedIn, WhatsApp Business y lista de correos de cuentas Explorador"]
        B2 --> B3["CTA: Desbloquea tu cultivo y tu plaza por solo 3.300 pesos al dia"]
    end

    subgraph M3 ["MOTOR 3: Marketing Tecnico y Academico (Notebooks P6 + Power BI P7)"]
        C1["Publicamos gratis 1 Notebook CRISP-DM en Google Colab y 1 vista de muestra del Modelo Estrella Power BI"] --> C2["Atrae a analistas, ingenieros, profesores y directores BI que se convierten en embajadores internos"]
        C2 --> C3["Venta cruzada de Kits (69k-129k), Suscripcion (199k) y Consultoria S2/S3/S4"]
    end

    subgraph M4 ["MOTOR 4: Alianzas con Gremios, Cooperativas y Centrales de Abasto"]
        D1["Ofrecemos a Gremios y Cooperativas un webinar mensual gratuito de coyuntura agroclimatica y de precios"] --> D2["Entregamos codigo de descuento del 15% en el Plan Anual para todos sus afiliados"]
        D2 --> D3["Cierre masivo de afiliados + Plan Corporativo (590k/mes) o Retainer para el Gremio"]
    end
```

---

## 4. Embudo Integral de Marketing y Ventas (TOFU → MOFU → BOFU → Retención)

```mermaid
flowchart TD
    subgraph TOFU ["1. TOFU (Top of Funnel · Atraccion y Descubrimiento Masivo)"]
        T1["Posts semanales en LinkedIn con mapas D2 y Sankey D3 · Boletin del Lunes · Notebook Colab (P6) · Contacto directo a 2.542 empresas ICA (P11)"]
    end

    subgraph MOFU ["2. MOFU (Middle of Funnel · Activacion y Demostracion de Valor)"]
        M1["Registro gratuito en /register (Plan Explorador 0 COP) · Captura monthly_volume_tons · Micro-Productos (69k-129k) · Demo 15 min con DataMaster-AI"]
    end

    subgraph BOFU ["3. BOFU (Bottom of Funnel · Conversion por Caja Menor)"]
        B1["Conversion In-App a Plan Comercializador Esencial (99.000/mes) · Plan Estrella Agroindustria e IA Total (199.000/mes) · Paquete Express S1-S5 (1.9M-2.9M)"]
    end

    subgraph EXPAND ["4. RETENCION Y EXPANSION (Land and Expand / LTV Maximizer)"]
        E1["Salto de Paquete Express (1.9M) a Proyecto Estandar (4.2M-5.9M) · Transicion a Retainer Mensual (1.29M-4.5M/mes) · Programa de Referidos B2B"]
    end

    T1 -->|"CTR mayor a 4.5%"| M1
    M1 -->|"Conversion mayor a 18%"| B1
    B1 -->|"Retencion mayor a 90%"| E1
```

---

## 5. Estrategia de Mercadeo Específica para los 5 Servicios de Consultoría (`S1–S5`)

En lugar de vender "horas de consultoría abstractas", cada servicio se promociona con un **"Producto Gancho de Entrada"** y un **"Caso de Éxito Cuantificado"**:

| Servicio de Consultoría | Producto Tecnológico que le Sirve de Gancho | Campaña de Mercadeo del Servicio | Oferta de Entrada (Sin Fricción) |
|---|---|---|---|
| **S1 · Ingeniería de Procesos (BPMN 2.0)** | **P8 · Kit de Prompts Gobernados (`\$89k`)** + Diagramas BPMN v4 | *"¿Tus procesos de compra, acopio y despacho dependen de hojas de papel y WhatsApp? Estandarízalos bajo norma ISO 9001 y BPMN 2.0 en 2 semanas."* | **Sprint Express BPMN (2 procesos críticos)** por **`\$1.900.000 COP`**. |
| **S2 · Ciencia de Datos Agroempresarial** | **Tablero `D8` (Torneo ML)** + **P4 `DataMaster-AI` (Simplex)** + **P6 Notebooks** | *"Deja de comprar por intuición: entrenamos un torneo de 5 modelos de Machine Learning y un optimizador matemático Simplex sobre tus propios costos."* | **Sprint Predictivo/Simplex para 1 línea** por **`\$2.900.000 COP`**. |
| **S3 · Analítica de Datos y BI Nacional** | **P2 Suite `D1–D8`** + **P7 Kit Modelo Estrella Power BI (`\$129k`)** | *"Cruzamos el Excel o ERP de ventas de tu empresa contra los 2,84 millones de registros oficiales del mercado nacional para mostrarte dónde estás perdiendo cuota."* | **Sprint BI Comercial Personalizado** por **`\$1.900.000 COP`**. |
| **S4 · Curaduría y Calidad DAMA-DMBOK 2** | **P3 Explorador `OLAP`** + **P10 Migración Forense (`\$1.29M`)** | *"¿Tus reportes fallan por municipios mal escritos, productos duplicados y celdas vacías? Auditamos y limpiamos tu base bajo estándar internacional DAMA-DMBOK 2."* | **Auditoría Forense Rubin + Limpieza de 1 Base** por **`\$2.200.000 COP`**. |
| **S5 · FinOps y Eficiencia Operativa** | **Tablero `D6` (Términos de Intercambio TOT)** + **P11 Directorio ICA** | *"¿Estás pagando tus agroinsumos o tu materia prima por encima de la mediana regional? Calculamos tu línea base y encontramos tus fugas de margen."* | **Auditoría FinOps de Compras e Insumos** por **`\$2.400.000 COP`**. |

---

## 6. Calendario Editorial y de Campañas (Plan de 12 Semanas)

| Semana | Tema Central de la Campaña | Producto Protagonista | Activo de Contenido a Publicar (LinkedIn / WhatsApp / Email) | Meta Comercial Semanal |
|:---:|---|---|---|---|
| **Sem 1** | Lanzamiento Precios Disruptivos (`\$3.300/día`) | `P1` + `P2` (`\$99k/mes`) | Video de 60s mostrando el Sankey `D3` (1,07M filas) y el mapa de precios `D4`. | 20 registros Explorador + 5 planes Esencial |
| **Sem 2** | El Fin de las Compras a Ciegas (Arbitraje) | `P2` (`D4`) + `P3` (`OLAP`) | Reporte PDF gratuito: *"Top 10 rutas de arbitraje rentable entre centrales mayoristas este mes"*. | 25 registros + 6 planes Esencial/Total |
| **Sem 3** | Inteligencia Artificial sin Alucinaciones | `P4` (`DataMaster-AI` `\$149k`) | Demo grabada en vivo: `DataMaster-AI` respondiendo una prueba Mann-Whitney y un modelo Simplex. | 8 activaciones de `DataMaster-AI` / Plan Total |
| **Sem 4** | Campaña Directa a las 2.542 Empresas ICA | `P11` (Directorio ICA) + `S5` | Correo ABM personalizado por categoría (Fertilizantes, Herbicidas, Fungicidas) con curva `TOT`. | 10 nuevos clientes de insumos + 1 Quick-Win `S5` |
| **Sem 5** | Alerta Climática: Sequías SPI-3 y Heladas | `P2` (`D5`) + `P12` (Telemetría) | Mapa de municipios en riesgo hidroclimático ($\text{SPI-3} \le -1.5$) y guía de cobertura de acopio. | 10 planes Agroindustria & IA (`\$199k/mes`) |
| **Sem 6** | Torneo Machine Learning a 12 Meses | `P2` (`D8`) + `S2` | Comparativa real: Cómo el ensamble de 5 modelos `scikit-learn` supera al promedio móvil tradicional. | 8 planes Total + 1 Sprint `S2` (`\$2.9M`) |
| **Sem 7** | Especial Power BI & Microsoft Fabric | `P7` (Kit Power BI `\$129k`) + `S3` | Diagrama del Modelo Estrella (`8 Dim × 10 Hechos`) listo para descargar e importar en Power BI. | 15 descargas del Kit `P7` + 1 Sprint `S3` (`\$1.9M`) |
| **Sem 8** | Ciencia de Datos Abierta y Reproducible | `P6` (80+ Notebooks `\$79k`) | Publicación de 1 Notebook CRISP-DM completo en Google Colab para universidades y analistas. | 20 kits `P6` vendidos + 1 licencia universitaria |
| **Sem 9** | Cartografía y Logística Agroindustrial | `P9` (GeoJSON DIVIPOLA `\$69k`) | Mapa interactivo de distancias Haversine desde municipios despensa hasta Corabastos y Cavasa. | 15 kits `P9` + 6 planes Comercializador |
| **Sem 10** | Caos en Excel vs. Gobierno DAMA-DMBOK 2 | `P10` (`\$1.29M`) + `S4` | Caso técnico: Cómo la migración forense SHA-256 descubre duplicados y huérfanos en bases legadas. | 1 Migración Forense `P10` + 1 Sprint `S4` |
| **Sem 11** | Procesos BPMN 2.0 e IA Gobernada | `P8` (Prompts `\$89k`) + `S1` | Plantilla RACI + Ejemplo de flujo BPMN 2.0 de compras mayoristas generado sin errores. | 10 kits `P8` + 1 Sprint Express `S1` (`\$1.9M`) |
| **Sem 12** | Cumbre Gremial y Cierre Trimestral | `P5` (`\$590k/mes`) + Retainers | Webinar ejecutivo de cierre trimestral: *"Perspectiva Agroindustrial y Climática Próximo Semestre"*. | 3 Planes Corporativos `P5` + 2 Retainers (`\$1.29M+`) |

---

## 7. Presupuesto Mensual de Mercadeo Ultra-Eficiente y Retorno sobre la Inversión (ROAS)

Gracias a que DagroBI cuenta con **datos propios exclusivos para generar contenido diario** y una **base de 2.542 empresas ICA ya identificada**, el presupuesto de mercadeo requerido es mínimo y altamente rentable:

| Rubro de Mercadeo | Inversión Mensual Recomendada (COP) | Canal / Herramienta | Resultado Mensual Esperado |
|---|---:|---|---|
| **1. Pauta Hiper-Segmentada B2B (LinkedIn / Meta B2B)** | `\$350.000 COP / mes` | Segmentada a Gerentes de Compras, Directores Agroindustriales y Comercializadores en Colombia | `~ 60 registros verificados` en Plan Explorador (`/register`) |
| **2. Herramienta de Email Marketing & Automatización WhatsApp** | `\$120.000 COP / mes` | Envío del *"Boletín del Lunes"* y secuencias ABM a las 2.542 empresas del directorio ICA | `~ 15 demos agendadas` y `8 compras directas In-App` |
| **3. Webinars Mensuales y Contenido Técnico (Colab / Power BI)** | `\$80.000 COP / mes` | Hosting de recursos descargables (`P6`, `P7`, `P8`, `P9`) y sesiones en vivo | `~ 25 ventas de Micro-Productos (\$69k–\$129k)` + `2 Sprints Express` |
| **INVERSIÓN TOTAL DE MERCADEO / MES** | **`\$550.000 COP / mes`** | **Costo por Lead Verificado (CPL): `~ \$6.800 COP`** | **Retorno Mensual Generado: `\$6.500.000 a \$12.000.000+ COP` (ROAS $> 11\times$)** |
