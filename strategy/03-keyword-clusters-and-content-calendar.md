# Matriz de Palabras Clave B2B (Colombia), Topic Clusters y Mapa de Enlazado Interno · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia  
**Alcance Geográfico**: Colombia (`es-CO`, 33 departamentos, 1.104 municipios DIVIPOLA, 35+ centrales mayoristas)  
**Fase PDCO**: `PLAN → DEVELOPMENT`  
**Skill Activa (`/swe-datascientist`)**: `01-requirements`  

---

## 1. Mapeo Exacto de los 20 Artículos SEO (`blogs/`) vs. Palabras Clave Objetivo (Lote 1: Artículos 01 al 10)

| # | Archivo HTML en `blogs/` | Clúster | Keyword Principal (*Focus Keyword*) | Keywords Secundarias / Long-Tail (Colombia) | Intención de Búsqueda | Herramienta Interactiva Embebida (JS) |
|:---:|---|---|---|---|---|---|
| **01** | [`01-arbitraje-precios-mayoristas-colombia-sipsa.html`](../blogs/01-arbitraje-precios-mayoristas-colombia-sipsa.html) | Mercados Mayoristas | `arbitraje precios mayoristas colombia` | `comparar precios sipsa`, `precios corabastos vs cavasa`, `kruskal wallis precios agricolas`, `centrales mayoristas colombia` | Informacional $\to$ Comercial | **Simulador de Brecha de Arbitraje Interplaza** (compara plaza origen, plaza destino, flete y diferencial neto por tonelada) |
| **02** | [`02-redes-abastecimiento-mayorista-sankey-corabastos-cavasa.html`](../blogs/02-redes-abastecimiento-mayorista-sankey-corabastos-cavasa.html) | Mercados Mayoristas | `abastecimiento mayorista colombia sipsa` | `diagrama sankey abastecimiento agricola`, `origen destino corabastos`, `flujos agroalimentarios colombia`, `logistica mayorista alimentos` | Informacional $\to$ Comercial | **Explorador Interactivo de Corredores Origen-Destino** (filtra por región despensa y central destino) |
| **03** | [`03-pronosticos-machine-learning-precios-agricolas-torneo-modelos.html`](../blogs/03-pronosticos-machine-learning-precios-agricolas-torneo-modelos.html) | Ciencia de Datos & IA | `pronostico precios agricolas machine learning` | `modelos predictivos agroindustria`, `scikit-learn series de tiempo agricolas`, `backtesting precios mayoristas`, `proyeccion precios alimentos colombia` | Informacional Técnica | **Comparador Interactivo de Torneo ML** (alterna entre 5 regresores y visualiza RMSE, MAE y MAPE) |
| **04** | [`04-riesgo-climatico-spi3-ideam-abastecimiento-agroindustrial.html`](../blogs/04-riesgo-climatico-spi3-ideam-abastecimiento-agroindustrial.html) | Territorio & Clima | `indice spi-3 ideam agricultura colombia` | `riesgo climatico agroindustria`, `sequia abastecimiento agricola`, `monitoreo hidroclimatico municipal`, `fenomeno el nino precios alimentos` | Informacional $\to$ Preventiva | **Clasificador Interactivo del Índice SPI-3** (slider en vivo de `-3.0` a `+3.0` con diagnóstico operativo) |
| **05** | [`05-insumos-agropecuarios-ica-terminos-de-intercambio-tot.html`](../blogs/05-insumos-agropecuarios-ica-terminos-de-intercambio-tot.html) | Territorio & Insumos | `precios insumos agropecuarios ica colombia` | `directorio empresas insumos ica`, `terminos de intercambio agricolas tot`, `precios fertilizantes por municipio`, `sipsa insumos` | Comercial B2B (2.542 Empresas ICA) | **Calculadora de Términos de Intercambio (TOT)** (evalúa paridad cultivo vs. fertilizante/insumo) |
| **06** | [`06-concentracion-territorial-divipola-hhi-gini-upra-eva.html`](../blogs/06-concentracion-territorial-divipola-hhi-gini-upra-eva.html) | Territorio & Oferta | `evaluaciones agropecuarias municipales upra eva` | `indice hhi concentracion agricola`, `codigos divipola 1104 municipios`, `mapa produccion agricola colombia`, `riesgo abastecimiento territorial` | Informacional Técnica | **Calculadora de Índice HHI de Concentración de Proveedores/Municipios** |
| **07** | [`07-agente-ia-datamaster-react-scipy-simplex-sin-alucinaciones.html`](../blogs/07-agente-ia-datamaster-react-scipy-simplex-sin-alucinaciones.html) | Ciencia de Datos & IA | `inteligencia artificial agroindustria colombia` | `optimizacion lineal simplex agroindustria`, `chatbot ia datos sin alucinaciones`, `arquitectura react databricks`, `ciencia de datos compras agricolas` | Comercial / Diferenciador | **Simulador Interactivo de Traza ReAct + Simplex HiGHS** (muestra pasos SQL $\to$ SciPy $\to$ Óptimo) |
| **08** | [`08-curaduria-datos-dama-dmbok-rubin-1976-sector-agro.html`](../blogs/08-curaduria-datos-dama-dmbok-rubin-1976-sector-agro.html) | Gobierno & Consultoría | `calidad de datos agroindustria dama dmbok` | `datos faltantes rubin 1976 mcar mar mnar`, `normalizacion divipola datos`, `limpieza bases de datos agricolas`, `sellado sha-256 dataops` | Informacional $\to$ Consultoría `S4` | **Diagnóstico Interactivo de Mecanismo de Faltantes (Rubin 1976)** y checklist de varianza |
| **09** | [`09-ingenieria-procesos-bpmn-2-agroindustria-iso-9001.html`](../blogs/09-ingenieria-procesos-bpmn-2-agroindustria-iso-9001.html) | Gobierno & Consultoría | `ingenieria de procesos bpmn agroindustria` | `estandarizacion compras acopio iso 9001`, `matriz raci comercializadora agricola`, `automatizacion flujos agroempresariales` | Comercial $\to$ Consultoría `S1` | **Evaluador Interactivo de Madurez de Procesos BPMN 2.0** (diagnóstico instantáneo en 5 criterios) |
| **10** | [`10-eficiencia-operativa-finops-agroindustria-datos-oficiales.html`](../blogs/10-eficiencia-operativa-finops-agroindustria-datos-oficiales.html) | Gobierno & Consultoría | `eficiencia operativa finops agroindustria` | `auditoria compras materia prima agricola`, `reducir sobrecostos insumos agricolas`, `indicadores bi compras mayoristas`, `linea base financiera agro` | Comercial $\to$ Consultoría `S5` | **Simulador de Brecha vs. Mediana Regional FinOps** (calcula desviación porcentual respecto a $P_{50}$/$P_{75}$) |

---

## 2. Arquitectura de Enlazado Interno (*Internal Linking Flow*)

Para distribuir autoridad de página (*PageRank / Link Juice*) y guiar al lector de Google desde artículos informacionales hasta la conversión B2B:
- Todos los artículos enlazan hacia el Hub [`blogs/index.html`](../blogs/index.html) mediante *Breadcrumbs* y navegación superior.
- Cada artículo enlaza contextualmente a **3 artículos relacionados** dentro de la misma cadena de valor (por ejemplo: `Blog 01 Arbitraje` $\leftrightarrow$ `Blog 02 Sankey` $\leftrightarrow$ `Blog 04 Clima SPI-3` $\leftrightarrow$ `Blog 07 DataMaster-AI`).
- Ningún artículo se convierte en página huérfana (*0 orphan pages*).

---

## 3. Expansión Editorial Publicada (Lote 2: Artículos 11 al 20 — Captación Comercial Long-Tail)

| # | Archivo HTML en `blogs/` | Clúster | Keyword Objetivo (*Focus Keyword*) | Herramienta Interactiva Embebida (JS) |
|:---:|---|---|---|---|
| **11** | [`11-precios-mayoristas-papa-colombia-corabastos-tunja-pasto.html`](../blogs/11-precios-mayoristas-papa-colombia-corabastos-tunja-pasto.html) | Cultivos Estratégicos | `precio mayorista papa colombia historico sipsa` | Simulador de Sensibilidad de Acopio de Papa por Corredor |
| **12** | [`12-estacionalidad-precio-aguacate-hass-papelillo-sipsa.html`](../blogs/12-estacionalidad-precio-aguacate-hass-papelillo-sipsa.html) | Cultivos Estratégicos | `estacionalidad precio aguacate colombia sipsa` | Selector de Estrategia Analítica para Cadena de Aguacate |
| **13** | [`13-explorador-olap-exportacion-csv-segura-owasp-agroindustria.html`](../blogs/13-explorador-olap-exportacion-csv-segura-owasp-agroindustria.html) | Gobierno & Consultoría | `exportacion olap agroindustria csv seguro` | Inspector Interactivo de Sanitización OWASP CSV Injection |
| **14** | [`14-estadistica-dual-t-student-vs-mann-whitney-precios-agricolas.html`](../blogs/14-estadistica-dual-t-student-vs-mann-whitney-precios-agricolas.html) | Ciencia de Datos & IA | `mann whitney vs t student precios agricolas` | Árbol Interactivo del Motor Estadístico Bifurcado |
| **15** | [`15-integracion-erp-power-bi-modelo-estrella-agroindustria.html`](../blogs/15-integracion-erp-power-bi-modelo-estrella-agroindustria.html) | Gobierno & Consultoría | `bi mercado agroindustrial erp power bi colombia` | Planificador de Integración ERP / Excel vs. Lakehouse |
| **16** | [`16-evolucion-precios-fertilizantes-npk-urea-municipios-colombia.html`](../blogs/16-evolucion-precios-fertilizantes-npk-urea-municipios-colombia.html) | Territorio & Insumos | `evolucion precios fertilizantes colombia municipios` | Evaluador de Dispersión Municipal de Fertilizantes |
| **17** | [`17-impacto-fenomeno-el-nino-la-nina-abastecimiento-bogota-cali.html`](../blogs/17-impacto-fenomeno-el-nino-la-nina-abastecimiento-bogota-cali.html) | Territorio & Clima | `impacto fenomeno el nino abastecimiento alimentos` | Simulador de Protocolo Preventivo según Fase ENSO |
| **18** | [`18-arquitectura-medallion-databricks-lakehouse-agroindustria.html`](../blogs/18-arquitectura-medallion-databricks-lakehouse-agroindustria.html) | Gobierno & Consultoría | `arquitectura medallion lakehouse agroindustria` | Explorador Interactivo de las Capas Medallion de DagroBI |
| **19** | [`19-politica-cero-datos-ficticios-iso-25012-analitica-b2b.html`](../blogs/19-politica-cero-datos-ficticios-iso-25012-analitica-b2b.html) | Gobierno & Consultoría | `gobierno de datos iso 25012 agroindustria` | Simulador de Estados de Transparencia IHC (ISO 9241-210) |
| **20** | [`20-suficiencia-muestral-pronostico-demanda-abastecimiento-agro.html`](../blogs/20-suficiencia-muestral-pronostico-demanda-abastecimiento-agro.html) | Ciencia de Datos & IA | `suficiencia muestral pronostico demanda agricola` | Validador Interactivo de Suficiencia Muestral (Puerta QG-1) |
