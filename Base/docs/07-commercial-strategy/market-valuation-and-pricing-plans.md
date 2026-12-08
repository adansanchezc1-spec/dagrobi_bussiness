# Estudio de Valoración de Mercado, Piso de Costos FinOps y Precios de Penetración Ultra-Competitivos · DagroBI

**Empresa**: DagroBI Colombia · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Plataforma Valorada**: `DagroBI · AgroStatsApp v3.2.0` + Lakehouse `agro_lakehouse.gold_star` (`2.842.625` registros) + Caché `Redis 7 L2` (400 usuarios concurrentes) + Agente `DataMaster-AI`  
**Estrategia de Pricing**: **Penetración Agresiva de Mercado (*Category Killer / Low-Price Market Leadership*)**  
**Versión**: `3.2.0`  
**Fecha**: `2026-12-02`  
**Fase PDCO**: `PLAN → OPERATIONS` (Estrategia Comercial y FinOps)  
**Skill Activa**: `01-requirements` & `05-maintenance`  

---

## 1. Benchmark de Mercado vs. Precios Disruptivos de Penetración de DagroBI

Para lograr que **DagroBI sea la opción preferida e indiscutible del mercado colombiano**, aplicamos una estrategia de **Liderazgo en Costos y Penetración Masiva B2B**: como nuestra plataforma (`AgroStatsApp v3.0`), nuestro Lakehouse (`2,84M` de registros) y nuestros motores matemáticos (`SciPy`, `scikit-learn`, `HiGHS`) **ya están construidos y automatizados**, podemos cobrar entre **un 65% y un 85% menos que cualquier competidor nacional o internacional**, manteniendo márgenes brutos del **80%+ en SaaS** y del **50%+ en Consultoría Productizada**.

### 1.1 Comparativa Directa: Mercado Tradicional vs. Precio Disruptivo DagroBI

| Plataforma / Servicio en el Mercado | Precio Actual del Competidor en Colombia | **Nuevo Precio Disruptivo DagroBI** | Ahorro para el Cliente / Por qué nos prefieren |
|---|---:|---:|---|
| **Legiscomex** (Módulos básicos / Estudios) | `\$550.000 – \$3.500.000+ COP/año` | **`\$990.000 COP / año`** (`\$82.500/mes` en pago anual o `\$99.000/mes`) | Por casi el costo del módulo arancelario más básico de Legiscomex, entregamos **7 tableros nacionales (`D1–D7`), 1.104 municipios y 35+ plazas mayoristas**. |
| **Veritrade** (*Latam Esencial / Full*) | `\$3.100.000 – \$11.200.000 COP/año` (`~ \$350k – \$930k/mes`) | **`\$1.990.000 COP / año`** (`\$165.800/mes` en pago anual o `\$199.000/mes` en Plan Agroindustria & IA) | **75% más económico que Veritrade Full**, e incluye **Pronósticos ML (`D8`) + Agente IA `DataMaster-AI` + Solver Simplex**. |
| **Tridge** (*Global Agri Intelligence + IA*) | `\$13.500.000+ COP/año` (`\$3.000 USD/año` = `\$1.125.000/mes`) | **`\$199.000 – \$590.000 COP / mes`** | **82% más barato que Tridge**, facturado en pesos colombianos (COP) y con granularidad municipal DIVIPOLA e insumos ICA que Tridge no posee. |
| **Agentes B2B de IA Analítica en LATAM** | `\$490.000 – \$2.200.000 COP/mes` | **`\$149.000 COP / mes`** *(Add-on suelto)* o **Incluido en el Plan de `\$199.000/mes`** | Redujimos el precio del Agente `DataMaster-AI` un **70%** (de `\$490k` a `\$149k`), volviéndolo accesible con caja menor para cualquier comercializador. |
| **Consultoría de Datos / BI / Procesos en Colombia** | `\$15.000.000 – \$60.000.000 COP` por proyecto | **`\$1.900.000 – \$6.900.000 COP`** *(Consultoría Productizada)* | Como ya tenemos el Lakehouse y los algoritmos listos, entregamos en 2–4 semanas lo que una consultora tradicional tarda 3 meses, a **una cuarta parte del precio**. |

```mermaid
flowchart TD
    subgraph POSICIONAMIENTO ["Matriz de Posicionamiento Competitivo: Profundidad Analitica vs. Precio Mensual"]
        subgraph Q2 ["Cuadrante Superior-Izquierdo: Costoso y Limitado (> 350k COP/mes · Baja Profundidad Agro)"]
            C_VERI["Veritrade Latam (350k a 930k COP/mes · Solo Comercio Exterior)"]
        end

        subgraph Q1 ["Cuadrante Superior-Derecho: Costoso pero Completo (> 1M COP/mes · Alta Profundidad)"]
            C_TRIDGE["Tridge Global (3.000 USD/ano = 1.125.000 COP/mes · Sin granularidad municipal DIVIPOLA)"]
            C_CONS["Consultoria Tradicional (15M a 60M COP por proyecto · Entrega en 3 meses)"]
        end

        subgraph Q3 ["Cuadrante Inferior-Izquierdo: Basico / Manual (< 200k COP/mes · Baja Profundidad)"]
            C_EXCEL["Excel Manual y Boletines PDF Sueltos (Sin Lakehouse ni ML)"]
            C_LEGIS["Legiscomex Basico (45k a 290k COP/mes · Arancelario Basico)"]
        end

        subgraph Q4 ["Cuadrante Inferior-Derecho: DOMINIO DAGROBI (Maxima Profundidad a < 200k COP/mes)"]
            AG_ES["DagroBI Comercializador Esencial (99.000 COP/mes = 3.300/dia · D1-D7 + 1.104 Municipios + 35 Plazas)"]
            AG_TOT["DagroBI Agroindustria e IA Total (199.000 COP/mes · 2,84M filas + Torneo ML D8 + Agente ReAct + Simplex)"]
        end
    end

    C_EXCEL & C_LEGIS -->|"Salto a Inteligencia Real por Caja Menor"| AG_ES
    C_VERI & C_TRIDGE & C_CONS -->|"Ahorro del 75% al 85% con Mayor Granularidad Colombia"| AG_TOT
    AG_ES -->|"Por +100k suma Torneo ML D8 y DataMaster-AI"| AG_TOT
```

---

## 2. Cálculo FinOps del Piso de Costos: ¿Por qué Podemos Vender Tan Barato Sin Perder Dinero?

Para bajar el precio al mínimo posible con responsabilidad financiera, calculamos el **Costo Marginal Unitario por Cliente Activo** con la huella real medida en pruebas de carga Locust (`400` usuarios concurrentes) de **`DagroBI · AgroStatsApp v3.2.0`** (`~1.46 GiB` estable):

| Componente de Costo Operativo | Costo Mensual Base (Infraestructura Verificada hasta 400 Usuarios Concurrentes) | Costo Marginal por cada Cliente Nuevo / Mes | Explicación Técnica FinOps (`v3.2.0`) |
|---|---:|---:|---|
| **Servidor Cloud / VPS Docker (`Nginx + FastAPI 4w + Redis 7 + Postgres 16`)** | `\$65.000 – \$220.000 COP/mes` *(ej. Hetzner `CPX31` 4 vCPU / 8 GB ~\$16 USD o GCP + Cloud SQL)* | `~ \$2.500 COP/mes` | `SciPy`, `scikit-learn` (Torneo ML de 5 regresores) y el solver Simplex `HiGHS` corren en CPU local sin costos por token; `SharedCache` (`L1+Redis 7`) y la purga de `worker` redujeron la huella estable a `~1.46 GiB`. |
| **Databricks SQL Warehouse (`34dd3bbc3113d516` · `2X-Small` / `X-Small` Serverless)** | `\$200.000 – \$400.000 COP/mes` | `~ \$6.500 COP/mes` | El caché compartido `Redis 7 L2` con compresión `zlib` y coalescencia *single-flight* absorbe **>95% de las consultas repetidas**, minimizando el tiempo activo del SQL Warehouse. |
| **Correo Transaccional SMTP & Dominio SSL** | `\$40.000 COP/mes` | `~ \$500 COP/mes` | Solo consume 1 correo en el registro (`/auth/register`) desde `no-reply@dagrobi.co` y alertas puntuales. |
| **Pasarela de Pagos (PSE / Tarjeta ~2.9% + \$900)** | Variable por transacción | `~ \$4.000 – \$6.500 COP/mes` | Solo se descuenta cuando ingresa el pago efectivamente (controlado en `schema finance` PUC). |
| **PISO DE COSTO MARGINAL TOTAL POR CLIENTE SAAS** | **`~ \$350.000 – \$520.000 COP/mes` fijos** | **`~ \$13.500 a \$16.000 COP/mes`** | **Con solo 3 clientes del Plan de `\$199.000/mes` se paga el 100% de la nube fija de toda la empresa, con holgura verificada para 400 usuarios simultáneos.** |

> **Regla FinOps de Piso Mínimo**: Nuestro costo marginal por cliente es de apenas **`\$20.000 COP/mes`**. Por lo tanto, vender planes a **`\$99.000 COP/mes`** nos deja un **margen bruto del `80%`**, y vender el plan completo con IA a **`\$199.000 COP/mes`** nos deja un **margen bruto del `90%`**, siendo al mismo tiempo **un precio imbatible para cualquier competidor**.

---

## 3. Nueva Tabla Oficial de Planes SaaS de Penetración Masiva (`AgroStatsApp v3.0`)

Diseñada bajo la regla de **"Aprobación por Caja Menor"**: cualquier comerciante, gerente de planta o comprador puede pagar entre `\$99.000` y `\$199.000 COP/mes` con tarjeta o PSE en 2 minutos sin pasar por comités de compras de 3 meses.

```mermaid
flowchart LR
    subgraph PLANES_PENETRACION ["Planes SaaS Ultra-Competitivos de DagroBI"]
        T0["PLAN 0: EXPLORADOR B2B · 0 COP Gratis Siempre · Registro verificado · Vista nacional D1 y D3 · 1 usuario"]
        
        T1["PLAN 1: COMERCIALIZADOR ESENCIAL · 99.000 COP/mes + IVA (990.000/ano = 3.300/dia) · Tableros D1 a D7 completos · Arbitraje 35+ plazas · 10 CSV/mes"]
        
        T2["PLAN 2: AGROINDUSTRIA E IA TOTAL (PREFERIDO) · 199.000 COP/mes + IVA (1.990.000/ano) · D1 a D8 (Torneo ML 12M) · INCLUYE DataMaster-AI · OLAP ilimitado · 3 usuarios"]
        
        T3["PLAN 3: GREMIO Y CORPORATIVO · 590.000 COP/mes + IVA (5.900.000/ano) · Hasta 15 usuarios · DataMaster-AI + Simplex Ilimitado · Directorio 2.542 Empresas ICA · 2h Consultoria/mes"]
    end

    ADDON["ADD-ON SUELTO: AGENTE DATAMASTER-AI · 149.000 COP/mes + IVA (Incluido gratis en Plan 2 y Plan 3)"]

    T0 -->|"3.300 COP/dia"| T1 -->|"Por +100k suma IA + ML D8"| T2 -->|"Escala Multi-Usuario"| T3
    T0 & T1 -.->|"Activar solo IA"| ADDON
```

### 3.1 Matriz Comparativa de Planes SaaS (Precios Mínimos de Penetración)

| Característica / Capacidad | **Explorador B2B** (Gratis) | **Comercializador Esencial** | **Agroindustria & IA Total** *(Más Vendido)* | **Gremio & Corporativo** |
|---|:---:|:---:|:---:|:---:|
| **Precio Mensual (COP + IVA)** | **`\$0 COP`** | **`\$99.000 / mes`** | **`\$199.000 / mes`** | **`\$590.000 / mes`** |
| **Precio Anual (Paga 10 meses, lleva 12)** | `\$0 COP` | **`\$990.000 / año`** *(~\$82.5k/mes)* | **`\$1.990.000 / año`** *(~\$165.8k/mes)* | **`\$5.900.000 / año`** *(~\$491.6k/mes)* |
| **Equivalente Diario** | `\$0 / día` | **`\$3.300 COP / día`** | **`\$6.600 COP / día`** | **`\$19.600 COP / día`** |
| **Usuarios Incluidos** | 1 usuario | 1 usuario | **Hasta 3 usuarios** | **Hasta 15 usuarios** |
| **D1 & D2 · Oferta EVA + Mapa DIVIPOLA ($HHI$, Gini)** | Solo Vista Nacional | ✅ Completo (1.104 Municipios) | ✅ Completo (1.104 Municipios) | ✅ Completo + Reporte Gremial |
| **D3 · Abastecimiento Mayorista Sankey (1,07M filas)** | Top 5 Nacional | ✅ Top 15 Corredores + Filtros | ✅ Top 15 Corredores + Filtros | ✅ Completo + Microdatos O-D |
| **D4 · Precios y Arbitraje en 35+ Plazas (Kruskal-Wallis)** | — | ✅ Completo | ✅ Completo | ✅ Completo |
| **D5 · Riesgo Climático IDEAM y Sequía SPI-3** | — | ✅ Completo | ✅ Completo | ✅ Completo |
| **D6 & D7 · Insumos (1,33M filas), TOT y Valor Agregado** | — | ✅ Completo | ✅ Completo | ✅ Completo + Directorio 2.542 Empresas ICA |
| **D8 · Torneo ML Pronósticos 12M (`scikit-learn`)** | — | — | ✅ **Incluido (5 Modelos + Cono 95%)** | ✅ **Incluido + Backtest Personalizado** |
| **Explorador Multidimensional `OLAP` (Descarga CSV)** | Vista 25 filas | Hasta 10 descargas CSV/mes | **Exportación CSV Ilimitada** | **Exportación CSV + Vistas SQL** |
| **Agente Autónomo `DataMaster-AI` (ReAct + Simplex)** | Add-on `\$149.000` | Add-on `\$149.000` | ✅ **Licencia Incluida** | ✅ **Licencia Multi-Usuario Ilimitada** |
| **Consultoría Experta Incluida** | — | — | 1 sesión de onboarding asistido | **2 horas/mes (Data Steward / Data Scientist)** |

---

## 4. Tarifario Ultra-Competitivo de Consultoría Productizada B2B (`S1` a `S5`)

Como ya poseemos la infraestructura `AgroStatsApp v3.0`, las plantillas BPMN 2.0 v4, el pipeline de curaduría DAMA-DMBOK 2 y los algoritmos en Python, transformamos la consultoría tradicional lenta y costosa en **"Consultoría Productizada de Bajo Costo y Entrega Rápida"**:

### 4.1 Tarifas por Hora Reducidas al Mínimo Competitivo

| Código | Función / Rol en DagroBI | Tarifa de Mercado en Colombia | **Nueva Tarifa Preferencial DagroBI (COP + IVA)** | Descuento frente al Mercado |
|:---:|---|---:|---:|:---:|
| **BI / PF** | Especialista BI / Consultor de Procesos BPMN y FinOps | `\$200.000 – \$260.000 / h` | **`\$95.000 COP / hora`** | **-60%** |
| **DA / DS** | Responsable de Cuenta / Data Steward (Auditor DAMA-BOK) | `\$250.000 – \$300.000 / h` | **`\$115.000 COP / hora`** | **-60%** |
| **DO / CI** | Ingeniero DataOps Lakehouse / Científico de Datos Senior | `\$300.000 – \$450.000 / h` | **`\$140.000 COP / hora`** | **-65%** |
| **BLENDED** | **Tarifa Plana por Bolsa de Horas (> 20 horas)** | `\$280.000 / h` | **`\$110.000 COP / hora`** | **-61%** |

---

### 4.2 Paquetes de Consultoría Llave en Mano a Precio de Penetración (`S1–S5`)

Reducimos las barreras de entrada con **Paquetes Express desde `\$1.900.000 COP`**, permitiendo que cualquier Pyme o mediana empresa agroindustrial nos contrate de inmediato:

| Línea de Servicio B2B | **Paquete Express / Quick-Win** *(1 a 2 semanas · Compra Rápida)* | **Paquete Estándar Productizado** *(3 a 4 semanas)* | **Paquete Corporativo Integral** *(5 a 8 semanas)* | Qué incluye gracias a nuestra plataforma pre-construida |
|---|---:|---:|---:|---|
| **S1 · Ingeniería de Procesos Agroempresariales** | **`\$1.900.000 COP`**<br/>*(Diagnóstico + 2 procesos clave en BPMN 2.0)* | **`\$4.500.000 COP`**<br/>*(6 procesos BPMN AS-IS/TO-BE + Manuales + RACI)* | **`\$8.900.000 COP`**<br/>*(Mapa completo ISO 9001 + Automatización + KPIs)* | Reutiliza nuestros patrones BPMN 2.0 v4 con DI y matrices RACI agroindustriales. |
| **S2 · Ciencia de Datos Agroempresarial** | **`\$2.900.000 COP`**<br/>*(Pronóstico ML 12M o Modelo Simplex para 1 línea)* | **`\$5.900.000 COP`**<br/>*(Torneo ML + Optimización Simplex de compras/fletes)* | **`\$12.500.000 COP`**<br/>*(Suite predictiva multi-cultivo + API conectada)* | Usa directamente `forecasting.py` (5 regresores) y `StatsEnginePython` (`HiGHS`). |
| **S3 · Analítica de Datos y BI de Mercado Nacional** | **`\$1.900.000 COP`**<br/>*(Personalización de Suite `D1–D8` para el cliente)* | **`\$4.200.000 COP`**<br/>*(Cruce de Excel/ERP de ventas del cliente vs. SIPSA/EVA)* | **`\$8.500.000 COP`**<br/>*(Portal BI privado + Contratos semánticos + Capacitación)* | Se monta sobre la arquitectura Plotly.js OKLCH ya probada en `app/dash/`. |
| **S4 · Curaduría y Calidad de Datos DAMA-BOK** | **`\$2.200.000 COP`**<br/>*(Auditoría Rubin 1976 + Limpieza de 1 base crítica)* | **`\$4.800.000 COP`**<br/>*(Deduplicación, DIVIPOLA e imputación MICE de 4 tablas)* | **`\$9.500.000 COP`**<br/>*(Gobierno DAMA-DMBOK 2 completo + Catálogo + Mart Gold)* | Ejecuta nuestros scripts automatizados de validación SHA-256, DIVIPOLA y MICE. |
| **S5 · FinOps y Eficiencia Operativa** | **`\$2.400.000 COP`**<br/>*(Auditoría de sobrecostos en compras e insumos vs. mercado)* | **`\$5.200.000 COP`**<br/>*(Tablero FinOps TOT + Plan de ahorro en compras e inventario)* | **`\$9.900.000 COP`**<br/>*(o `\$4.900.000` fijos + 15% sobre ahorro verificado)* | Cruza las facturas del cliente contra los `1,33M` de registros de insumos y precios mayoristas. |

---

### 4.3 Retainers Mensuales Ultra-Accesibles (*Tu Equipo de Datos por Menos de un Salario Mínimo*)

En Colombia, contratar un solo analista junior en nómina cuesta más de `\$2.800.000 COP/mes` (con carga prestacional), y un científico de datos senior supera los `\$14.000.000 COP/mes`. DagroBI ofrece tres planes de acompañamiento mensual imbatibles:

1. **Retainer Semilla (`\$1.290.000 COP / mes + IVA`)**:
   - Incluye suscripción **Agroindustria & IA Total** (3 usuarios) + **10 horas/mes** de especialista (BI / DataOps / Procesos) para actualizar datos propios del cliente y mantener sus reportes al día.
2. **Retainer Crecimiento (`\$2.490.000 COP / mes + IVA`)**:
   - Incluye suscripción **Gremio & Corporativo** (15 usuarios) + **22 horas/mes** combinables de nuestras 6 funciones (`Data Steward + DataOps + Científico de Datos + BI + FinOps`).
3. **Retainer Dirección Externa de Datos (`\$4.500.000 COP / mes + IVA`)**:
   - Incluye suscripción **Corporativa** + **45 horas/mes** de equipo senior dedicado, comité quincenal de compras/arbitraje y evolución continua de modelos predictivos y de optimización.

---

## 5. Nuevas Proyecciones Financieras por Volumen (Estrategia de Penetración Masiva)

Al bajar el precio a niveles de adopción sin fricción (`\$99k` y `\$199k/mes` en SaaS; `\$1.9M` a `\$5.9M` en paquetes de consultoría), la velocidad de cierre se multiplica por $3\times$ a $4\times$:

| Escenario de Volumen (Año 1) | Clientes Plan Esencial (`\$99k/mes`) | Clientes Plan Agroindustria+IA (`\$199k/mes`) | Clientes Plan Corporativo (`\$590k/mes`) | Paquetes de Consultoría / Año (`\$4.8M prom.`) | Retainers Activos (`\$2.49M/mes prom.`) | **Ingresos Totales Anuales (COP + IVA)** | **Utilidad Operativa Estimada (~72% Margen Combinado)** |
|---|:---:|:---:|:---:|:---:|:---:|---:|---:|
| **1. Arranque Rápido (Primeros 6–12 meses)** | 45 empresas | 35 empresas | 4 gremios/corp | 12 paquetes | 3 retainers | **`\$312.600.000 COP / año`** *(~\$26,0M/mes)* | **`~ \$225.000.000 COP / año`** |
| **2. Tracción Nacional (Adopción Preferida)** | 120 empresas | 90 empresas | 10 gremios/corp | 25 paquetes | 8 retainers | **`\$787.320.000 COP / año`** *(~\$65,6M/mes)* | **`~ \$566.000.000 COP / año`** |
| **3. Estándar del Sector (Escala Masiva)** | 300 empresas | 220 empresas | 25 gremios/corp | 45 paquetes | 18 retainers | **`\$1.812.600.000 COP / año`** *(~\$151,0M/mes)* | **`~ \$1.305.000.000 COP / año`** |
