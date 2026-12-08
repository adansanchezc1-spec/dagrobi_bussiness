# Estrategia Go-To-Market (GTM), Embudo de Alto Volumen y Playbook de Ventas Disruptivas · DagroBI

**Empresa**: DagroBI (StatsFirm Colombia · NIT `901.452.880-1`)  
**Estrategia Comercial**: **Dominio de Mercado por Precio Imbatible (*No-Brainer Offer / High-Velocity B2B Sales*)**  
**Versión**: `3.1.0`  
**Fecha**: `2026-11-25`  
**Fase PDCO**: `PLAN → OPERATIONS`  
**Skill Activa**: `01-requirements` & `05-maintenance`  

---

## 1. Escalera de Valor Ultra-Accesible (*The Low-Friction Value Ladder*)

Con nuestros nuevos precios de penetración, eliminamos el obstáculo #1 de las ventas B2B en el agro colombiano (*"tengo que pedir autorización a junta directiva para gastar millones"*). Ahora **cualquier dueño de bodega, gerente comercial o jefe de compras puede aprobar el ingreso a DagroBI el mismo día**:

```mermaid
flowchart TD
    Step1["ESCALON 1 · Entrada Viral Gratuita (0 COP) · Plan Explorador B2B (/register) · Captura Razon Social, Correo, Volumen Ton/mes y Operacion · Explora D1 y D3 gratis"]
    
    Step2["ESCALON 2 · Compra Impulsiva por Caja Menor (99.000 a 199.000 COP/mes) · Plan Comercializador Esencial: 99.000/mes (3.300/dia) · Plan Agroindustria e IA Total: 199.000/mes"]
    
    Step3["ESCALON 3 · Paquete Quick-Win Express (1.900.000 a 2.900.000 COP) · Entrega en 1 a 2 semanas · Cruce de compras/ventas vs. Lakehouse o 2 procesos BPMN 2.0"]
    
    Step4["ESCALON 4 · Proyecto Productizado S1-S5 (4.200.000 a 9.900.000 COP) · 70% mas barato que consultora tradicional · Gobernado por 5 Puertas de Calidad (QG-1 a QG-5)"]
    
    Step5["ESCALON 5 · Retainer Mensual y Plan Corporativo (590k a 4.5M COP/mes) · Plan Gremio 15 usuarios (590k/mes) · Retainer Semilla (1.29M/mes) o Crecimiento (2.49M/mes)"]

    Step1 -->|"Menos de 3.300 pesos/dia"| Step2
    Step2 -->|"ROI probado en la 1ra semana"| Step3
    Step3 -->|"Confianza total en QG-1/QG-2"| Step4
    Step4 -->|"Retencion multi-ano"| Step5
```

---

## 2. Argumentos Irresistibles de Venta por Segmento (*The "No-Brainer" Pitch*)

| Segmento de Cliente | Oferta Gancho de Penetración | El Argumento Matemático Irresistible (*Por qué es imposible decir que no*) |
|---|---|---|
| **1. Comercializadores en Centrales Mayoristas** *(Corabastos, Cavasa, Medellín, Barranquilla, Bucaramanga, Cali)* | **Plan Comercializador Esencial: `\$99.000 COP/mes`** *(o `\$199.000/mes` con IA y Pronósticos ML)* | *"Son **`\$3.300 pesos al día`**. En un solo bulto de 50 kg donde usted detecte en el tablero `D4` que otra plaza está pagando `\$70 pesos/kg` más, ya recuperó todo el mes de suscripción. Si mueve un camión de 10 toneladas, el retorno es de **15 a 1 en un solo viaje**."* |
| **2. Agroindustrias y Plantas Procesadoras** *(Papa, café, palma, arroz, maíz, cacao, lácteos, frutas)* | **Plan Agroindustria & IA Total: `\$199.000 COP/mes`** + **Quick-Win FinOps: `\$2.400.000 COP`** | *"Por **`\$199.000 pesos al mes`** (menos del 7% de un salario mínimo) su equipo de compras tiene acceso a un **Torneo de 5 modelos de Machine Learning (`D8`)**, alertas de sequía **SPI-3 (`D5`)** y un **Agente de IA con optimización Simplex (`DataMaster-AI`)** conectado a 2,84 millones de registros oficiales."* |
| **3. Las 2.542 Empresas de Insumos del Directorio ICA** *(Fertilizantes, agroquímicos, bioinsumos)* | **Plan Agroindustria & IA Total: `\$199.000 COP/mes`** (o **Corporativo `\$590.000/mes`** para 15 vendedores) | *"Su empresa y sus productos ya aparecen en nuestro Lakehouse (`dim_ica_empresa` y `1,33 millones` de precios municipales en `D6`). Por **`\$39.000 pesos al mes por vendedor`** (en el plan de 15 usuarios de `\$590k`), toda su fuerza comercial sabrá exactamente en qué municipios hay mejor paridad de precios para vender hoy."* |
| **4. Gremios, Cooperativas y Asociaciones Municipales** | **Plan Gremio & Corporativo: `\$590.000 COP/mes`** + **Retainer Semilla: `\$1.290.000 COP/mes`** | *"Por **`\$590.000 al mes`** le damos acceso a 15 directivos e investigadores a todo el observatorio nacional (`D1–D8` + `OLAP` + `DataMaster-AI`). Y si quieren un equipo técnico de soporte cada mes, nuestro Retainer de `\$1.290.000` cuesta **menos de la mitad de lo que les costaría contratar un solo practicante o analista junior**."* |

---

## 3. Embudo de Conversión de Alta Velocidad con *Lead Scoring* Automático

Gracias a que `/register` captura `monthly_volume_tons` y `operation_type`, automatizamos la oferta según el tamaño del prospecto:

```mermaid
flowchart TD
    Lead(["Nuevo Registro Verificado en /register"]) --> Inspect["Lee monthly_volume_tons y operation_type"]
    
    Inspect --> Route{"Clasificacion Automatica de Ruta Comercial"}
    
    Route -->|"Ruta 1: menor a 100 Ton/mes (Comerciantes, Productores, Analistas)"| R1["CIERRE AUTOMATICO SELF-SERVICE · Oferta en pantalla: Plan Esencial por 99.000/mes o Plan Total + IA por 199.000/mes · Pago inmediato PSE / Tarjeta"]
    
    Route -->|"Ruta 2: 100 a 1.000 Ton/mes (Agroindustrias y Mayoristas Medianos)"| R2["VENTA RAPIDA EN 1 LLAMADA (Demo 15 min) · Activa Plan Total + IA (199.000/mes o 1.990.000/ano) · Ofrece Paquete Quick-Win Express (1.9M a 2.9M COP)"]
    
    Route -->|"Ruta 3: mayor a 1.000 Ton/mes o Gremio / Empresa ICA (2.542)"| R3["VENTA CORPORATIVA DE ALTO IMPACTO · Activa Plan Corporativo 15 usuarios (590.000/mes) · Cierra Proyecto Productizado S1-S5 (4.2M a 9.9M) o Retainer (1.29M a 4.5M/mes)"]
```

---

## 4. Guion de Cierre Ultra-Rápido (Demo de 15 Minutos)

1. **Minutos 0–3 (Dolor y Anclaje)**:
   - *"Normalmente, tener una base de datos de 2,84 millones de registros del agro colombiano, un motor de Machine Learning que compite entre 5 algoritmos y un agente de Inteligencia Artificial cuesta en plataformas internacionales como Tridge más de `\$13 millones de pesos al año` (`\$3.000 USD`), o más de `\$25 millones` con una consultora."*
2. **Minutos 3–10 (Demostración en Vivo sobre el Cultivo/Plaza del Cliente)**:
   - Muestra en [`/dashboard`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/dash/index.html) su cultivo en **`D3` (Sankey de Abastecimiento)**, **`D4` (Arbitraje entre plazas)**, **`D5` (Sequía SPI-3)** y **`D8` (Pronóstico ML a 12 meses)**.
   - Abre la pestaña **`IA · Agente Chatbot`** (`DataMaster-AI`) y haz en vivo una pregunta de contraste estadístico u optimización Simplex.
3. **Minutos 10–15 (El Cierre Irresistible de Bajo Precio)**:
   - *"Como nosotros ya construimos toda esta infraestructura para Colombia, no le vamos a cobrar `\$13 millones al año` ni `\$2 millones al mes`. Nuestro plan completo **Agroindustria & IA Total**, que incluye los 8 tableros, el explorador OLAP ilimitado y el Agente de Inteligencia Artificial para 3 personas de su equipo, cuesta apenas **`\$199.000 pesos al mes`** (o `\$99.000 al mes` si solo requiere los tableros de mercado sin IA). Y si quiere que nuestro equipo le cruce sus facturas de compras con nuestro Lakehouse en 2 semanas, el paquete Express vale solo **`\$1.900.000 pesos`**. ¿Activamos primero la suscripción de `\$199.000` por PSE/tarjeta o incluimos de una vez el paquete Express?"*

---

## 5. Respuesta Definitiva a Objeciones con Precios de Penetración

| Objeción | Respuesta de Cierre Inmediato |
|---|---|
| ***"¿Por qué es tan barato (`\$99.000` o `\$199.000/mes`) si tiene 2,84 millones de datos, Machine Learning e Inteligencia Artificial?"*** | *"Porque nuestra misión es democratizar la inteligencia agroindustrial en Colombia por volumen. Las consultoras tradicionales le cobran `\$30 millones` porque hacen todo a mano desde cero para un solo cliente. Nosotros ya invertimos más de `\$200 millones` en construir el Lakehouse nacional en Databricks y el motor matemático en Python: como el sistema ya está automatizado, preferimos tener 300 empresas pagando `\$199.000 pesos` que 5 empresas pagando `\$10 millones`."* |
| ***"Déjeme pensarlo o consultarlo con el contador."*** | *"Por supuesto, pero fíjese que **`\$99.000 pesos al mes` son `\$3.300 pesos al día`**: es un monto de caja menor que se paga solo con detectar una diferencia de `\$50 pesos por kilo` en una sola compra de esta semana. Además, no tiene cláusula de permanencia forzosa: pruébelo este mes por `\$99.000` o `\$199.000` con su equipo y que los números hablen por sí solos."* |
| ***"Queremos un desarrollo a la medida para nuestra empresa."*** | *"Precisamente ahí es donde más ahorra con nosotros: en vez de pagarle `\$25 millones` a una agencia para que empiece desde cero, nuestro **Paquete Express de `\$1.900.000`** (o el **Estándar de `\$4.500.000`**) toma nuestra plataforma ya certificada bajo normas ISO y la adapta a los datos privados de su operación en solo 2 a 3 semanas."* |

---

## 6. Plan de Acción Comercial 30-60-90 Días (Foco en Volumen y Preferencia de Mercado)

| Horizonte | Meta de Clientes Nuevos | Acciones Clave de Ejecución | Facturación Mensual Recurrente + Proyectos al Cierre del Mes |
|---|:---:|---|---:|
| **Mes 1 (Días 1–30)** | **25 suscripciones SaaS** (`15 Esencial + 10 Total IA`) + **3 Paquetes Express** (`\$1.9M–\$2.4M`) | • Oferta de lanzamiento a las `2.542` empresas del directorio ICA (`dim_ica_empresa`) y mayoristas de Corabastos/Cavasa/Medellín.<br/>• Mensaje central: *"Toda la inteligencia agroindustrial de Colombia + Agente IA desde `\$3.300 pesos/día`"*. | **`~ \$10.200.000 COP / mes`** *(Paga 18 veces el costo de servidor y nube)* |
| **Mes 2 (Días 31–60)** | **55 suscripciones SaaS acumuladas** + **2 Planes Corporativos (`\$590k`)** + **4 Paquetes Estándar (`\$4.5M`)** | • Campaña de referidos entre comercializadores (*"Invita a otro mayorista y recibe 1 mes de DataMaster-AI gratis"*).<br/>• Conversión de los 3 clientes Express del Mes 1 a Paquetes Estándar o Retainer Semilla (`\$1.29M/mes`). | **`~ \$28.500.000 COP / mes`** |
| **Mes 3 (Días 61–90)** | **95 suscripciones SaaS acumuladas** + **5 Planes Corporativos** + **4 Retainers Activos** + **3 Proyectos** | • Alianzas con gremios y cooperativas regionales ofreciendo el Plan Corporativo de 15 usuarios por solo `\$590.000/mes` (`\$39.300` por usuario). | **`~ \$42.000.000+ COP / mes`** |
