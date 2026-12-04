# Planes de Costos · Servicio 02 (`S2`): Ciencia de Datos Agroempresarial (Machine Learning, SciPy & Simplex)

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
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
    S2A["PLAN S2-A: EXPRESS PREDICTIVO O SIMPLEX<br/>$2.900.000 COP + IVA<br/>2 semanas · 1 Línea de Negocio<br/>Torneo ML 12M o Modelo Simplex"]
    S2B["PLAN S2-B: ESTANDAR ML + SIMPLEX<br/>$5.900.000 COP + IVA<br/>3 a 4 semanas · Hasta 4 Líneas<br/>Pronóstico + Optimización Compras/Fletes"]
    S2C["PLAN S2-C: CORPORATIVO SUITE CIENTIFICA<br/>$12.500.000 COP + IVA<br/>6 a 8 semanas · Multi-Cultivo / Planta<br/>Modelos Conectados por API + DataMaster-AI"]

    S2A -->|"Combina ML + Simplex"| S2B -->|"Automatización API"| S2C
```

### 2.1 Tabla Comparativa de Planes y Costos (`Servicio 02`)

| Atributo / Entregable | **Plan `S2-A` · Express (1 Modelo)** | **Plan `S2-B` · Estándar (ML + Simplex)** *(Recomendado)* | **Plan `S2-C` · Corporativo Suite Científica** |
|---|:---:|:---:|:---:|
| **Precio de Lista (1 Servicio)** | **`$2.900.000 COP + IVA`** | **`$5.900.000 COP + IVA`** | **`$12.500.000 COP + IVA`** |
| **Costo Interno de Producción DagroBI** | `$1.180.000 COP` *(21 h)* | `$2.420.000 COP` *(43 h)* | `$5.150.000 COP` *(92 h)* |
| **Margen Bruto para DagroBI (Sin Descuento)** | `59,3%` (`$1.720.000`) | `59,0%` (`$3.480.000`) | `58,8%` (`$7.350.000`) |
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

| Cantidad Total de Servicios Contratados | % de Rebaja Aplicado a `S2` | Precio Final **`Plan S2-A Express`** *(Antes `$2.900.000`)* | Precio Final **`Plan S2-B Estándar`** *(Antes `$5.900.000`)* | Precio Final **`Plan S2-C Corporativo`** *(Antes `$12.500.000`)* | Ahorro Directo solo en el Servicio `S2` |
|---|:---:|---:|---:|---:|---:|
| **1 Servicio (`Solo S2`)** | `0%` | `$2.900.000 COP` | `$5.900.000 COP` | `$12.500.000 COP` | `$0 COP` |
| **2 Servicios (`S2 + 1 Servicio adicional`)** | **`-12%`** | **`$2.552.000 COP`** | **`$5.192.000 COP`** | **`$11.000.000 COP`** | Ahorra entre **`$348.000`** y **`$1.500.000 COP`** |
| **3 Servicios (`S2 + 2 Servicios adicionales`)** | **`-20%`** | **`$2.320.000 COP`** | **`$4.720.000 COP`** | **`$10.000.000 COP`** | Ahorra entre **`$580.000`** y **`$2.500.000 COP`** |
| **4 Servicios (`S2 + 3 Servicios adicionales`)** | **`-28%`** | **`$2.088.000 COP`** | **`$4.248.000 COP`** | **`$9.000.000 COP`** | Ahorra entre **`$812.000`** y **`$3.500.000 COP`** |
| **5 Servicios (`Suite Completa S1 a S5`)** | **`-35%`** | **`$1.885.000 COP`** | **`$3.835.000 COP`** | **`$8.125.000 COP`** | Ahorra entre **`$1.015.000`** y **`$4.375.000 COP`** |
