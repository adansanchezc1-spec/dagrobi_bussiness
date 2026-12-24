# Planes de Costos · Servicio 02 (`S2`): Ciencia de Datos Agroempresarial (Machine Learning, SciPy & Simplex)

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 1019606600-1` · `statsfirmco@gmail.com`)  
**Código de Servicio**: `S2` (`02 · Ciencia de Datos Agroempresarial`)  
**Líder de Entrega (`RACI`)**: Ciencia de Datos y Econometría (`CI`)  
**Colaboradores**: Ingeniería DataOps (`DO`), Data Steward (`DS`), Especialista BI (`BI`), Patrocinador del Cliente (`CL`)  
**Motores Tecnológicos Base**: [`forecasting.py`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/src/dataops/analytics/forecasting.py) (Torneo 5 Regresores `scikit-learn`) · [`stats_engine.py`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/src/chatbot_agent/stats_engine.py) (Inferencia `SciPy` + Solver Simplex `HiGHS`)  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL`  

---

## 1. Estructura Interna de Costos del Servicio `S2` (Línea Base FinOps)

En una consultora tradicional, desarrollar un modelo predictivo o de investigación de operaciones cuesta entre `$20.000.000` y `$45.000.000 COP` porque programan los algoritmos desde cero. En **DagroBI**, los motores matemáticos (`StatsEnginePython`, torneo ML 5-Fold y solver Simplex `HiGHS`) y las series históricas de `agro_lakehouse.gold_star` (`2.842.625` registros) **ya están en producción**, lo que nos permite ofrecer precios altamente competitivos con márgenes brutos del **58%+**:

| Rol Interno Involucrado | Tarifa Interna de Costo Base / Hora | Tarifa Comercial Preferencial / Hora | Responsabilidad en el Servicio `S2` |
|---|---:|---:|---|
| **`CI` · Científico de Datos Senior & Econometrista** *(Líder)* | `$60.000 COP / h` | `$140.000 COP / h` | Formulación matemática, torneo ML, parametrización Simplex `HiGHS`, backtest y ficha metodológica CRISP-DM. |
| **`DO` · Ingeniero DataOps Lakehouse** | `$55.000 COP / h` | `$140.000 COP / h` | Ingesta de series históricas del cliente y cruce con `fact_mercadeo_precios`, `fact_clima_municipal` y `fact_precios_insumos`. |
| **`DS` · Data Steward (Validador Independiente)** | `$50.000 COP / h` | `$115.000 COP / h` | Validación de suficiencia estadística (`QG-2`) y revisión técnica independiente fuera de muestra (`QG-3`). |

---

## 2. Los 3 Planes de Costos del Servicio `S2` (Compra Individual)

```mermaid
flowchart LR
    S2A["PLAN S2-A: EXPRESS PREDICTIVO O SIMPLEX<br/>$1.609.500 COP + IVA<br/>2 semanas · 1 Línea de Negocio<br/>Torneo ML 12M o Modelo Simplex"]
    S2B["PLAN S2-B: ESTANDAR ML + SIMPLEX<br/>$3.274.500 COP + IVA<br/>3 a 4 semanas · Hasta 4 Líneas<br/>Pronóstico + Optimización Compras/Fletes"]
    S2C["PLAN S2-C: CORPORATIVO SUITE CIENTIFICA<br/>$6.937.500 COP + IVA<br/>6 a 8 semanas · Multi-Cultivo / Planta<br/>Modelos Conectados por API + DataMaster-AI"]

    S2A -->|"Combina ML + Simplex"| S2B -->|"Automatización API"| S2C
```

### 2.1 Tabla Comparativa de Planes y Costos (`Servicio 02`)

| Atributo / Entregable | **Plan `S2-A` · Express (1 Modelo)** | **Plan `S2-B` · Estándar (ML + Simplex)** *(Recomendado)* | **Plan `S2-C` · Corporativo Suite Científica** |
|---|:---:|:---:|:---:|
| **Precio de Lista Vigente (1 Servicio · `[STATSFIRMCO]` +11%)** | **`$1.609.500 COP + IVA`** | **`$3.274.500 COP + IVA`** | **`$6.937.500 COP + IVA`** |
| **Costo Interno de Producción DagroBI** | `$1.180.000 COP` *(21 h)* | `$2.420.000 COP` *(43 h)* | `$5.150.000 COP` *(92 h)* |
| **Margen Bruto (Sin Descuento)** | `26,7%` (`$429.500`) | `26,1%` (`$854.500`) | `25,8%` (`$1.787.500`) |
| **Tiempo de Entrega Estimado** | **2 semanas** | **3 a 4 semanas** | **6 a 8 semanas** |
| **Alcance de Líneas / Cultivos / Insumos** | **1 línea principal** *(1 cultivo o 1 categoría de compra)* | **Hasta 4 líneas de productos/insumos** | **Portafolio Multi-Línea / Multi-Planta (Hasta 12 series)** |
| **Inferencia Estadística Bifurcada (`SciPy`)** | ✅ Shapiro-Wilk, Levene, Mann-Whitney / Kruskal-Wallis | ✅ Completa + Correlaciones Spearman/Pearson con clima `SPI-3` | ✅ Suite econométrica completa + Elasticidades y causalidad |
| **Torneo de Machine Learning (`scikit-learn` 5 Modelos)** | ✅ 1 serie proyectada a 12 meses con IC 95% *(o Simplex)* | ✅ **4 series proyectadas a 12 meses** (`Ridge`, `Lasso`, `RF`, `GBR`, `ExtraTrees`) | ✅ **Hasta 12 series** con re-entrenamiento mensual automatizado |
| **Optimización Lineal Simplex (`HiGHS` / `linprog`)** | ✅ 1 modelo de transporte/mezcla *(si se elige opción Simplex)* | ✅ **Incluido**: Modelo Simplex de compras, rutas y fletes entre plazas | ✅ **Simplex Multi-Período y Multi-Restricción** integrado a compras |
| **Ficha Metodológica CRISP-DM y Backtest (`QG-3`)** | ✅ Reporte `RMSE / MAE / MAPE` fuera de muestra | ✅ Ficha CRISP-DM + Notebook reproducible auditado | ✅ Documentación completa ISO/IEC 42001 + API REST + Notebooks |
| **Suscripción `AgroStatsApp` + `DataMaster-AI` Bonificada** | 1 mes Plan Agroindustria & IA Total (`$199k`) | 3 meses Plan Agroindustria & IA Total (`$597k`) | 6 meses Plan Gremio & Corporativo 15 usuarios (`$3.540.000`) |

> **Nota Normativa de Honestidad Estadística (`catalog.md`)**: Si durante la Puerta de Calidad `QG-2` el `Data Steward` determina que una serie histórica del cliente no posee la longitud o completitud mínima para un modelo predictivo válido, DagroBI no inventa proyecciones: reconduce el alcance hacia optimización determinista Simplex o curaduría previa (`S4`).

---

## 3. Rebajas Automáticas al Adicionar `S2` junto con Otros Servicios (`S1`, `S3`, `S4`, `S5`)

Al combinar **`S2` (Ciencia de Datos)** con otros servicios (por ejemplo, con `S4` para limpiar primero la base histórica, o con `S3` para desplegar el modelo en un tablero BI), se aplican los siguientes descuentos progresivos sobre `S2`:

| Cantidad Total de Servicios Contratados | % de Rebaja Aplicado a `S2` | Precio Final **`Plan S2-A Express`** *(Base `$1.609.500`)* | Precio Final **`Plan S2-B Estándar`** *(Base `$3.274.500`)* | Precio Final **`Plan S2-C Corporativo`** *(Base `$6.937.500`)* | Ahorro Directo solo en el Servicio `S2` |
|---|:---:|---:|---:|---:|---:|
| **1 Servicio (`Solo S2`)** | `0%` | `$1.609.500 COP` | `$3.274.500 COP` | `$6.937.500 COP` | `$0 COP` |
| **2 Servicios (`S2 + 1 Servicio adicional`)** | **`-12%`** | **`$1.416.360 COP`** | **`$2.881.560 COP`** | **`$6.105.000 COP`** | Ahorra entre **`$193.140`** y **`$832.500 COP`** |
| **3 Servicios (`S2 + 2 Servicios adicionales`)** | **`-20%`** | **`$1.287.600 COP`** | **`$2.619.600 COP`** | **`$5.550.000 COP`** | Ahorra entre **`$321.900`** y **`$1.387.500 COP`** |
| **4 Servicios (`S2 + 3 Servicios adicionales`)** | **`-28%`** | **`$1.158.840 COP`** | **`$2.357.640 COP`** | **`$4.995.000 COP`** | Ahorra entre **`$450.660`** y **`$1.942.500 COP`** |
| **5–6 Servicios (`Suite Completa S1 a S6`)** | **`-35%`** | **`$1.046.175 COP`** | **`$2.128.425 COP`** | **`$4.509.375 COP`** | Ahorra entre **`$563.325`** y **`$2.428.125 COP`** |
