# Diseño, Portafolio y Flujos Conversacionales de WhatsApp Business · DagroBI B2B

**Canal**: WhatsApp Business App / WhatsApp Business Cloud API  
**Nombre de Perfil Verificado**: `DagroBI · Inteligencia Agroindustrial & IA`  
**Entidad Legal**: `StatsFirm Colombia · NIT 901.452.880-1` (`statsfirmco@gmail.com`)  
**Proyecto Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Fase PDCO**: `DEVELOPMENT → OPERATIONS`  

---

## 1. Maqueta Visual del Perfil de Empresa en WhatsApp Business

Así ven los comercializadores mayoristas, gerentes de agroindustria, empresas de insumos ICA y gremios el perfil corporativo de **DagroBI** en WhatsApp Business (sin exposición de precios ni costos públicos):

```text
+-----------------------------------------------------------------------+
|  ←  Información de la empresa                                    ⋮    |
+-----------------------------------------------------------------------+
|                          +-----------------+                          |
|                          |     [LOGO]      |                          |
|                          |   DagroBI     |                          |
|                          | #186436/#071A11 |                          |
|                          +-----------------+                          |
|            DagroBI · Inteligencia Agroindustrial & IA [✓]           |
|                  Empresa de software y ciencia de datos               |
|                                                                       |
|       [ 📞 Llamar ]        [ 🏪 Portafolio ]      [ ↗ Compartir ]     |
+-----------------------------------------------------------------------+
|  🟢 "Inteligencia de mercado mayorista, precios SIPSA, oferta EVA,    |
|      1,33M insumos ICA, clima SPI-3 y Agente DataMaster-AI (Simplex)  |
|      con 2,84M registros oficiales y trazabilidad DAMA-DMBOK 2."      |
|                                                                       |
|  🕒 Abierto ahora · Plataforma SaaS 24/7 | Mesa B2B: Lun-Sáb 6AM-6PM  |
|  📍 Colombia (Cobertura en los 33 departamentos y 1.104 municipios)   |
|  ✉️ statsfirmco@gmail.com                                             |
|  🌐 https://dagrobi.co/register                                     |
|  🌐 https://dagrobi.co/dashboard?tab=agent                          |
+-----------------------------------------------------------------------+
|  PORTAFOLIO DE SOLUCIONES Y SERVICIOS B2B            Ver todo (10) >  |
|  +-----------------+  +-----------------+  +-----------------+        |
|  | [PORTAL B2B]    |  | [SUITE D1-D8]   |  | [DATAMASTER-AI] |        |
|  | Registro y      |  | Abastecimiento, |  | Agente Cognitivo|        |
|  | Acceso Corpora- |  | Arbitraje, Clima|  | ReAct + SciPy   |        |
|  | tivo Verificado |  | Insumos y ML    |  | + Simplex HiGHS |        |
|  +-----------------+  +-----------------+  +-----------------+        |
+-----------------------------------------------------------------------+
```

---

## 2. Configuración Exacta de los Campos de Perfil de WhatsApp Business

| Campo de WhatsApp Business | Contenido Oficial Listo para Configurar |
|---|---|
| **Nombre de la Empresa** | `DagroBI · Inteligencia Agroindustrial & IA` |
| **Imagen de Perfil (`1080×1080 px`)** | Logo oficial [`agrostats-logo.svg`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/landing/assets/img/agrostats-logo.svg) sobre fondo Bosque Profundo `#0A2317` con margen de seguridad circular del 15%. |
| **Categoría Principal** | `Empresa de software` / `Servicios profesionales y consultoría` |
| **Descripción (`Máx. 256 caracteres`)** | `📊 2,84M registros oficiales del agro colombiano (SIPSA, EVA, ICA, IDEAM) en 1.104 municipios y 35+ plazas. 🤖 Agente IA DataMaster-AI (SciPy + ML + Simplex). 🛠️ Servicios B2B 01 a 05 (BPMN, Ciencia de Datos, BI, Curaduría DAMA-BOK). NIT 901.452.880-1.` |
| **Estado / Info (`About` — 132 car.)** | `🟢 Registra tu empresa en dagrobi.co/register o solicita una demostración de la Suite D1-D8 y DataMaster-AI.` |
| **Correo Electrónico** | `statsfirmco@gmail.com` |
| **Sitio Web 1 (Principal)** | `https://dagrobi.co/register?utm_source=whatsapp&utm_medium=profile` |
| **Sitio Web 2 (Agente IA)** | `https://dagrobi.co/dashboard?tab=agent&utm_source=whatsapp&utm_medium=profile` |

---

## 3. Portafolio Nativo de WhatsApp Business (10 Soluciones y Servicios B2B, Sin Precios Públicos)

El catálogo de WhatsApp Business se configura ocultando el campo opcional de precio para funcionar como un **Portafolio Consultivo B2B**, donde el prospecto selecciona la solución o línea de servicio de su interés y solicita atención o acceso directo:

| Código SKU | Nombre de la Solución / Servicio en Portafolio | Categoría | Descripción Técnica en WhatsApp Business | Enlace de Acción |
|:---:|---|---|---|---|
| **`AG-P01`** | **Portal Corporativo B2B y Onboarding Verificado (`/register`)** | `Plataforma Web` | Registro empresarial verificado para comercializadores mayoristas, agroindustrias y gremios. Configura el perfil de tu organización, tipo de operación y volumen mensual para acceder al ecosistema DagroBI. | `https://dagrobi.co/register` |
| **`AG-P02`** | **Suite Analítica Ejecutiva `D1–D8` (`/dashboard`)** | `Suite Analítica` | 8 tableros interactivos sobre `agro_lakehouse.gold_star` (2,84M de registros): Oferta EVA (`D1`), Geografía DIVIPOLA $HHI$/Gini (`D2`), Sankey de Abastecimiento (`D3`), Arbitraje en 35+ plazas con Kruskal-Wallis (`D4`), Clima `SPI-3` (`D5`), Insumos ICA (`D6`), Agroindustria (`D7`) y Torneo ML a 12 meses (`D8`). | `https://dagrobi.co/dashboard` |
| **`AG-P03`** | **Explorador Multidimensional `OLAP` y Exportación CSV** | `Analítica de Datos` | Motor de consulta tabular dinámica sobre las 12 tablas y vistas certificadas del Lakehouse nacional. Permite filtrar por departamento, municipio DIVIPOLA, cultivo y período, con exportación CSV protegida bajo OWASP ASVS. | `https://dagrobi.co/dashboard` |
| **`AG-P04`** | **Módulo Autónomo: Agente Chatbot `DataMaster-AI`** | `Inteligencia Artificial` | Agente cognitivo autónomo en español con arquitectura ReAct determinista. Consulta el Lakehouse en vivo, ejecuta inferencia estadística en `SciPy` (Mann-Whitney, Kruskal-Wallis, Spearman), pronósticos ML y optimización lineal **Simplex (`HiGHS`)**. | `https://dagrobi.co/dashboard?tab=agent` |
| **`AG-P05`** | **Observatorio de Insumos ICA y Términos de Intercambio (`D6`)** | `Inteligencia Sectorial` | Inteligencia especializada para las **2.542 empresas registradas ante el ICA**: seguimiento a **10.108 productos** y **1.335.489 registros municipales de insumos** cruzados con el comportamiento de los cultivos regionales ($TOT$). | `https://dagrobi.co/dashboard` |
| **`AG-S01`** | **Servicio `01`: Ingeniería de Procesos Agroempresariales** | `Consultoría B2B` | Diagnóstico operativo, levantamiento, estandarización de flujos bajo estándar OMG BPMN 2.0.2 e ISO 9001, definición de matrices RACI y automatización para comercializadoras y plantas procesadoras. | `mailto:statsfirmco@gmail.com` |
| **`AG-S02`** | **Servicio `02`: Ciencia de Datos Agroempresarial** | `Consultoría B2B` | Desarrollo de modelos predictivos (Torneo de 5 algoritmos de Machine Learning) y modelos prescriptivos de optimización lineal Simplex (`HiGHS`) aplicados a abastecimiento, transporte y mezclas cuando la evidencia lo permite. | `mailto:statsfirmco@gmail.com` |
| **`AG-S03`** | **Servicio `03`: Analítica de Datos y BI de Mercado Nacional** | `Consultoría B2B` | Diseño de tableros ejecutivos de precios, insumos, volúmenes comercializados y arbitraje interplaza integrando las fuentes internas autorizadas de tu empresa contra el mercado nacional con procedencia y período visibles. | `mailto:statsfirmco@gmail.com` |
| **`AG-S04`** | **Servicio `04`: Curaduría y Calidad de Datos para el Agro** | `Consultoría B2B` | Limpieza, deduplicación, normalización geográfica DIVIPOLA, auditoría forense de datos faltantes (taxonomía Rubin 1976), imputación controlada y gobierno de datasets bajo prácticas DAMA-DMBOK 2 con sellado SHA-256. | `mailto:statsfirmco@gmail.com` |
| **`AG-S05`** | **Servicio `05`: Eficiencia Operativa y Gestión de Indicadores** | `Consultoría B2B` | Medición y optimización de costos, gastos, compras, fletes e inventarios mediante indicadores automatizados y comparativas frente a las líneas base del sector con datos autorizados por el cliente. | `mailto:statsfirmco@gmail.com` |

---

## 4. Arquitectura del Flujo Conversacional y Bot de Clasificación (Espejo de `/register`)

El flujo conversacional de WhatsApp Business replica la clasificación técnica del formulario [`app/landing/register.html`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/landing/register.html) (`operation_type` y `monthly_volume_tons`):

```mermaid
flowchart TD
    In(["Empresa escribe por WhatsApp<br/>(Desde Instagram, Facebook o Web)"]) --> Welcome["MENSAJE DE BIENVENIDA AUTOMATICO<br/>Presenta DagroBI y Menu de 6 Opciones"]

    Welcome --> Menu{"¿Que opcion elige la empresa?"}

    Menu -->|"Opcion 1: Registrar Empresa en el Portal"| Opt1["Envia link directo a /register + guia de 3 pasos<br/>(Registro -> Confirmar correo -> Abrir /dashboard)"]
    Menu -->|"Opcion 2: Conocer Suite Analitica D1-D8"| Opt2["Pregunta cultivo/plaza y volumen mensual (Ton/mes)<br/>Envia muestra tecnica real D3/D4 + acceso al portal"]
    Menu -->|"Opcion 3: Conocer Agente DataMaster-AI"| Opt3["Envia video de 30s de ReAct/Simplex + link a<br/>/dashboard?tab=agent"]
    Menu -->|"Opcion 4: Soy de una de las 2.542 Empresas ICA"| Opt4["Pide nombre de empresa o categoria ICA<br/>Busca en vw_directorio_b2b_insumos_ica y envia captura D6"]
    Menu -->|"Opcion 5: Servicios de Consultoria 01 a 05"| Opt5["Identifica necesidad (BPMN, ML/Simplex, BI, DAMA-BOK, Eficiencia)<br/>Agenda Sesion Diagnostica de 15 min con Especialista"]
    Menu -->|"Opcion 6: Suscribirse al Boletin del Lunes"| Opt6["Etiqueta contacto como 'Boletin-Lunes'<br/>Envia el ultimo reporte de Arbitraje D4 + Clima SPI-3"]

    Opt1 & Opt2 & Opt3 & Opt4 & Opt5 & Opt6 --> Score{"Clasificacion por Operacion y Volumen (monthly_volume_tons)"}
    Score -->|"Comercializador Mayorista"| C1["Acompañamiento en Tableros D3 (Sankey) y D4 (Arbitraje)"]
    Score -->|"Agroindustria / Planta Procesadora"| C2["Demo de 15 Minutos: DataMaster-AI + Pronosticos D8 + Clima D5"]
    Score -->|"Gremio / Empresa ICA (2.542)"| C3["Atencion Directa Account Owner (DA): Observatorio D6 y Servicios 01-05"]
```

---

## 5. Mensajes Automatizados y las 15 Respuestas Rápidas (`/atajos`, Sin Mencionar Costos)

### 5.1 Mensaje de Bienvenida Automático (Se envía al primer contacto)
```text
¡Hola! 👋 Bienvenido a *DagroBI Colombia (StatsFirm · NIT 901.452.880-1)*.

Somos la plataforma B2B de inteligencia de mercado mayorista, insumos ICA, riesgo climático e Inteligencia Artificial (*DataMaster-AI*) respaldada por *2.842.625 registros oficiales* (UPRA, DANE SIPSA, ICA e IDEAM).

Responde con el *número* de la opción en la que deseas que te acompañemos hoy:

1️⃣ *Registrar mi empresa en el Portal Oficial* (`/register`)
2️⃣ *Explorar la Suite Analítica D1–D8 y el Explorador OLAP*
3️⃣ *Conocer el Agente Chatbot DataMaster-AI* (Estadística SciPy + Optimización Simplex)
4️⃣ *Soy una de las 2.542 Empresas de Insumos ICA* (Consultar mi categoría en el Tablero D6)
5️⃣ *Solicitar información sobre las 5 Líneas de Servicio B2B* (Procesos BPMN, Ciencia de Datos, BI, Curaduría DAMA-BOK y Eficiencia Operativa)
6️⃣ *Recibir "El Boletín del Lunes"* (Indicadores de arbitraje mayorista + Alerta climática SPI-3)

_Si deseas consultar un cultivo, plaza mayorista o categoría de insumo específica, escríbelo directamente aquí 👇_
```

### 5.2 Mensaje de Ausencia Automático (Domingos o fuera de horario 6:00 PM – 6:00 AM)
```text
¡Hola! 🌙 Gracias por escribir a *DagroBI Colombia*.

Nuestra mesa corporativa atiende de *Lunes a Sábado de 6:00 AM a 6:00 PM*, pero nuestro portal web, la suite analítica y el Agente *DataMaster-AI* están disponibles *24/7*:

🚀 *Registra tu empresa en nuestro portal oficial*:
👉 https://dagrobi.co/register

🤖 *O conoce el Agente Chatbot DataMaster-AI en*:
👉 https://dagrobi.co/dashboard?tab=agent

Déjanos escrito el *nombre de tu empresa*, el *cultivo o insumo* que manejas y tu *tipo de operación*, y a primera hora te compartiremos un análisis técnico desde nuestro Lakehouse.
```

### 5.3 Tabla de las 15 Respuestas Rápidas (`/atajos` en WhatsApp Business)

| Atajo (`/`) | Título Interno | Texto Exacto que Envía el Asesor o Bot en 1 Clic |
|---|---|---|
| **`/registro`** | Onboarding en `/register` | *"¡Perfecto! Puedes registrar tu empresa en nuestro portal oficial aquí:\n👉 https://dagrobi.co/register?utm_source=whatsapp&utm_medium=quick_reply\n\n*Pasos de activación:*\n1. Ingresa Razón Social, NIT/ID, tipo de operación, volumen mensual estimado y correo corporativo.\n2. Confirma el enlace de verificación enviado a tu correo.\n3. Inicia sesión en `/login` y accede a `/dashboard`."* |
| **`/suite`** | Resumen de la Suite `D1–D8` | *"📊 Nuestra *Suite Analítica Ejecutiva (D1–D8)* integra *2.842.625 registros oficiales* en 8 módulos especializados:\n\n• *D1 & D2*: Oferta Agrícola EVA y Geografía Productiva en los 1.104 municipios ($HHI$ y Gini).\n• *D3*: Redes Sankey de Abastecimiento Mayorista (*1.073.495* registros).\n• *D4*: Precios Mayoristas, Volatilidad y Arbitraje en *35+ centrales* (con pruebas Kruskal-Wallis).\n• *D5*: Riesgo Hidroclimático Municipal e índice de sequía *SPI-3*.\n• *D6*: Insumos Agropecuarios (*1.335.489* registros), 2.542 empresas ICA y Términos de Intercambio ($TOT$).\n• *D7*: Agroindustria, Empleo y Valor Agregado.\n• *D8*: Torneo de 5 modelos de Machine Learning con proyecciones a 12 meses.\n\n¿Cuál de los módulos te interesa explorar para tu operación?"* |
| **`/olap`** | Explorador Multidimensional `OLAP` | *"🧮 En el *Explorador Multidimensional OLAP* de DagroBI puedes cruzar dinámicamente las 12 tablas y vistas certificadas de nuestro Lakehouse (`agro_lakehouse.gold_star`), filtrar por departamento, municipio DIVIPOLA, cultivo y período, y exportar el dataset limpio en formato *CSV* con total seguridad y trazabilidad."* |
| **`/ia`** | Agente `DataMaster-AI` (ReAct + Simplex) | *"🤖 *DataMaster-AI* es nuestro agente cognitivo autónomo conectado en vivo a los *2.842.625 registros* de Databricks SQL.\n\nAl consultarle en español:\n✅ Ejecuta consultas SQL auditadas con traza ReAct visible.\n✅ Corre pruebas estadísticas reales en *SciPy* (Kruskal-Wallis, Mann-Whitney, Spearman, Shapiro-Wilk).\n✅ Resuelve problemas de asignación, mezcla y transporte con programación lineal *Simplex (HiGHS)*.\n\n👉 Conócelo y habilítalo en la suite analítica aquí: https://dagrobi.co/dashboard?tab=agent"* |
| **`/ica`** | Atención a las 2.542 Empresas ICA | *"🧪 En nuestro Lakehouse tenemos estructuradas las *2.542 empresas registradas ante el ICA*, sus *10.108 productos* (`vw_directorio_b2b_insumos_ica`) y *1.335.489 registros municipales de insumos* en el *Tablero D6*.\n\nCompárteme el *nombre o NIT de tu empresa* y tu categoría principal (*Fertilizantes, Herbicidas, Fungicidas, Insecticidas*), y te enviaremos una vista técnica de cómo evoluciona tu categoría y la paridad *TOT* por municipio."* |
| **`/arbitraje`** | Explicación del Tablero `D4` y `D3` | *"🚛 En los tableros *D3 (Abastecimiento Sankey · 1,07M registros)* y *D4 (Precios y Arbitraje en 35+ centrales mayoristas)* puedes comparar simultáneamente Corabastos, Cavasa, Mayorista de Antioquia, Granabastos, Centroabastos, Surabastos y 30 plazas más.\n\nAdemás, el motor ejecuta automáticamente la prueba no paramétrica de *Kruskal-Wallis* para validar si la brecha entre plazas es estadísticamente significativa. ¿Qué producto comercializa o compra tu empresa?"* |
| **`/clima`** | Explicación del Tablero `D5` (`SPI-3`) | *"🌦️ En el *Tablero D5 (Riesgo Hidroclimático Municipal)* monitoreamos el *Índice Estandarizado de Precipitación (SPI-3)* cruzado con el mapa productivo *DIVIPOLA (D2)*.\n\nCuando un municipio productor registra *SPI-3 <= -1.5 (déficit hídrico severo)* o exceso de precipitación, tu equipo de abastecimiento puede anticipar variaciones en los corredores del *Sankey D3*."* |
| **`/ml`** | Explicación del Tablero `D8` (Torneo ML) | *"📈 En el *Tablero D8 (Torneo de Machine Learning a 12 Meses)* ponemos a competir automáticamente *5 algoritmos de scikit-learn* (*Ridge, Lasso, Random Forest, Gradient Boosting y Extra Trees*) mediante validación cruzada temporal y seleccionamos al modelo ganador para proyectar la serie con su *banda de confianza al 95%*."* |
| **`/servicios`** | Resumen de las 5 Líneas de Servicio `01–05` | *"🛠️ Acompañamos a empresas agroindustriales, comercializadores mayoristas y gremios en *5 líneas de servicio profesionales*:\n\n1️⃣ *01 · Ingeniería de Procesos Agroempresariales*: Estandarización de flujos en BPMN 2.0, matrices RACI y automatización.\n2️⃣ *02 · Ciencia de Datos Agroempresarial*: Modelos predictivos y optimización lineal Simplex sujetos a evidencia.\n3️⃣ *03 · Analítica de Datos y BI de Mercado Nacional*: Tableros ejecutivos cruzando datos propios del cliente con fuentes nacionales.\n4️⃣ *04 · Curaduría y Calidad de Datos para el Agro*: Limpieza, validación DIVIPOLA y gobierno bajo DAMA-DMBOK 2.\n5️⃣ *05 · Eficiencia Operativa*: Medición y optimización de compras, fletes e inventarios con indicadores del cliente.\n\n¿Sobre cuál de las 5 líneas deseas agendar una sesión diagnóstica con nuestro equipo?"* |
| **`/gobierno`** | Modelo Operativo y 6 Funciones | *"👥 Cada proyecto de consultoría en DagroBI es ejecutado bajo nuestro modelo operativo gobernado por *5 Puertas de Calidad (QG-1 a QG-5)* y *6 funciones especializadas*: Responsable de Cuenta (`DA`), Especialista de Procesos (`PF`), Data Steward (`DS`), Ingeniero DataOps (`DO`), Científico de Datos (`CI`) y Especialista BI (`BI`)."* |
| **`/demo`** | Agendamiento de Demo de 15 Minutos | *"📅 ¡Con gusto! Nuestra *Sesión Demostrativa dura 15 minutos* y la realizamos en vivo sobre *tu propio cultivo, plaza mayorista o categoría de insumos*:\n• Minutos 0–5: Recorrido por tu producto en los tableros `D3` (Sankey), `D4` (Arbitraje), `D5` (Clima) y `D8` (Pronóstico ML).\n• Minutos 5–10: Consulta estadística y modelo Simplex en vivo con `DataMaster-AI`.\n• Minutos 10–15: Definición de alcance para tu organización.\n\n¿Te queda mejor hoy a las *11:00 AM*, a las *3:00 PM* o mañana a las *9:00 AM*?"* |
| **`/fuentes`** | Fuentes Oficiales y Cobertura | *"🗂️ Nuestro Lakehouse (`agro_lakehouse.gold_star`) integra *2.842.625 registros certificados* provenientes de fuentes oficiales de Colombia (*UPRA EVA, DANE SIPSA, ICA e IDEAM*), normalizados geográficamente para los *33 departamentos y 1.104 municipios (DIVIPOLA MGN 2025)*."* |
| **`/veracidad`** | Política de Cero Datos Ficticios e ISO | *"🛡️ *Garantía Normativa DagroBI*: Operamos bajo una estricta *Política de Cero Datos Ficticios* alineada con *ISO/IEC 25012, ISO 9001, ISO/IEC 42001 y DAMA-DMBOK 2*.\n\nCada visualización de la suite `D1–D8` conserva fuente oficial, período observado, unidad, cobertura y estado de revisión. Si una fuente presenta rezago o falla externa, el pipeline conserva la última carga sellada con *SHA-256* y nunca genera datos ficticios."* |
| **`/alcance`** | Clarificación de Frontera del Producto | *"📌 *Nota de alcance*: DagroBI se dirige a comercializadores mayoristas, agroindustrias y gremios agroempresariales para inteligencia de mercado, precios, abastecimiento, insumos ICA, clima y ciencia de datos. Excluye operación interna de fincas, control de cuadrillas, sensores de campo e inventarios pecuarios."* |
| **`/contacto`** | Canales Corporativos Oficiales | *"✉️ Puedes comunicarte con nuestra dirección comercial y técnica en cualquier momento a través de:\n• *Correo oficial*: `statsfirmco@gmail.com`\n• *Portal de Registro B2B*: https://dagrobi.co/register\n• *Suite Analítica*: https://dagrobi.co/dashboard\n• *Razón Social*: StatsFirm Colombia · NIT `901.452.880-1`"* |

---

## 6. Canal de Difusión y Plantilla de *"El Boletín del Lunes (6:00 AM)"*

Cada lunes a las `06:00 AM COT`, antes de que inicien los comités de abastecimiento agroindustrial y la operación mayorista, DagroBI envía por **Lista de Difusión / Canal Oficial de WhatsApp** esta cápsula técnica con 3 hallazgos reales extraídos del Lakehouse (sin menciones de precios ni costos de planes):

```text
📊🌾 *EL BOLETÍN DEL LUNES · DAGROBI 3.0*
_Inteligencia Mayorista, Clima e IA · Semana del [Fecha] | Fuentes: DANE SIPSA, UPRA, IDEAM, ICA_

Buenos días. Estos son los *3 indicadores clave* de nuestro Lakehouse (*2,84M registros*) para abrir tu semana de decisiones comerciales y de abastecimiento:

1️⃣ *COMPORTAMIENTO Y ARBITRAJE INTERPLAZA (Tablero D4 · Kruskal-Wallis p < 0.01)*:
• *[Producto A]*: Diferencial estadísticamente significativo del *+[X]%* entre *[Plaza Destino]* y *[Plaza Origen]*.
• *[Producto B]*: Menor dispersión intercuartílica ($IQR$) observada esta semana en *[Plaza]*.

2️⃣ *ALERTA HIDROCLIMÁTICA MUNICIPAL (Tablero D5 · SPI-3)*:
• Monitoreo prioritario en municipios productores de *[Departamento/Subregión]* con índice *SPI-3 <= -1.5* (déficit hídrico acumulado). Recomendamos verificar los corredores de origen en el *Sankey D3*.

3️⃣ *TÉRMINOS DE INTERCAMBIO E INSUMOS ICA (Tablero D6 + Pronóstico ML D8)*:
• El Torneo de 5 modelos de Machine Learning (*D8*) actualiza la banda de proyección al 95% para *[Cultivo]* durante el próximo trimestre.

---
💡 *Explora el detalle de tu cultivo, tu municipio DIVIPOLA y consulta en vivo al Agente DataMaster-AI:*
🔹 Registro Empresarial: https://dagrobi.co/register
🔹 Suite Analítica D1–D8: https://dagrobi.co/dashboard
🔹 Agente Cognitivo DataMaster-AI: https://dagrobi.co/dashboard?tab=agent

_Responde a este mensaje con el nombre de tu empresa, cultivo o categoría ICA si deseas agendar una demostración técnica de 15 minutos._
```

---

## 7. Sistema de Etiquetas CRM en WhatsApp Business (`7 Etiquetas de Embudo`)

Para gestionar el relacionamiento comercial B2B con trazabilidad:

| Color de Etiqueta | Nombre de la Etiqueta en WhatsApp Business | Criterio de Asignación y Acción Siguiente |
|---|---|---|
| 🔵 **Azul** | **`1-Onboarding-Portal (/register)`** | Empresa que solicitó el enlace a `/register`. Acción: Acompañar la verificación de correo y enviar hallazgo inicial de su cultivo en `D3/D4`. |
| 🟢 **Verde** | **`2-Comercializador-Mayorista`** | Operador de central de abastos. Acción: Demostrar tableros `D3` (Sankey) y `D4` (Arbitraje en 35+ plazas). |
| 🟣 **Morado** | **`3-Agroindustria-y-Procesadora`** | Planta agroindustrial o comprador corporativo. Acción: Agendar Demo de 15 min de `DataMaster-AI` (Simplex) + `D8` (Torneo ML) + `D5` (Clima `SPI-3`). |
| 🟡 **Amarillo / Oro** | **`4-Empresa-Insumos-ICA (2.542)`** | Fabricante o distribuidor registrado ante el ICA. Acción: Presentar `Tablero D6` (`1,33M` registros de insumos y paridad $TOT$). |
| 🔴 **Rojo** | **`5-Gremio-o-Consultoria (01-05)`** | Gremio, cooperativa o empresa interesada en las 5 líneas de servicio (`01` BPMN, `02` Ciencia de Datos, `03` BI, `04` DAMA-BOK, `05` Eficiencia). Atención por `Account Owner (DA)`. |
| 🟢 **Verde Oscuro** | **`6-Cuenta-Corporativa-Activa`** | Organización activa en la suite analítica y/o `DataMaster-AI`. Recibe soporte técnico prioritario. |
| ⚪ **Gris** | **`7-Suscriptor-Boletin-Lunes`** | Recibe todos los lunes a las 6:00 AM el reporte técnico de Arbitraje `D4` + Clima `SPI-3` + Pronóstico `D8`. |
