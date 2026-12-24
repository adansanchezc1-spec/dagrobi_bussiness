# Planes de Costos · Servicio 05 (`S5`): FinOps y Eficiencia Operativa

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 1019606600-1` · `statsfirmco@gmail.com`)  
**Código de Servicio**: `S5` (`05 · FinOps y Eficiencia Operativa`)  
**Líder de Entrega (`RACI`)**: Consultoría de Procesos y FinOps (`PF`)  
**Colaboradores**: Data Steward (`DS`), Ingeniería DataOps (`DO`), Dirección Financiera y de Operaciones del Cliente (`CL`)  
**Activos de Referencia en Lakehouse**: `fact_precios_insumos` (`1.334.701` registros) · `dim_ica_producto_insumo` (`10.108` productos de `2.542` empresas ICA) · `fact_mercadeo_precios` (`274.683` series en `35+` centrales mayoristas) · Tablero `D6` (Términos de Intercambio $TOT$)  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL → OPERATIONS`  

---

## 1. Estructura Interna de Costos del Servicio `S5` (Línea Base FinOps)

El servicio **`S5` (FinOps y Eficiencia Operativa)** es el de retorno financiero más directo para cualquier comercializadora o agroindustria: cruza las facturas históricas de compra de materia prima, agroinsumos, fletes e inventarios autorizados por el cliente contra las medianas municipales y mayoristas de `agro_lakehouse.gold_star`, cuantificando fugas de margen con total rigor contable:

| Rol Interno Involucrado | Tarifa Interna de Costo Base / Hora | Tarifa Comercial Preferencial / Hora | Responsabilidad en el Servicio `S5` |
|---|---:|---:|---|
| **`PF` · Especialista en FinOps y Eficiencia Operativa** *(Líder)* | `$42.000 COP / h` | `$95.000 COP / h` | Cálculo de línea base financiera, análisis de costo unitario ($/ton), rotación y plan de eficiencia. |
| **`DS` · Data Steward (Validador de Línea Base)** | `$50.000 COP / h` | `$115.000 COP / h` | Verificación de que toda cifra de sobrecosto o ahorro potencial esté respaldada por facturas/datos reales autorizados (`QG-2` & `QG-3`). |
| **`DO` · Ingeniero DataOps Lakehouse** | `$55.000 COP / h` | `$140.000 COP / h` | Cruce automatizado contra `fact_precios_insumos` (`1,33M` filas) y `fact_mercadeo_precios` (`35+` plazas). |

---

## 2. Los 3 Planes de Costos del Servicio `S5` (Compra Individual)

```mermaid
flowchart LR
    S5A["PLAN S5-A: EXPRESS AUDITORIA DE COMPRAS<br/>$1.332.000 COP + IVA<br/>2 semanas · Compras e Insumos<br/>Línea Base vs. Mediana Regional"]
    S5B["PLAN S5-B: ESTANDAR TABLERO FINOPS TOT<br/>$2.886.000 COP + IVA<br/>3 a 4 semanas · Compras + Fletes + Stock<br/>Indicadores $/Ton y Plan de Ahorro"]
    S5C["PLAN S5-C: CORPORATIVO TRANSFORMACION FINOPS<br/>$5.494.500 COP + IVA (o $2,75M + 15% Éxito)<br/>6 a 8 semanas · Gobierno Financiero<br/>Monitoreo Continuo y Comité de Compras"]

    S5A -->|"Suma logística e inventarios"| S5B -->|"Gobierno continuo"| S5C
```

### 2.1 Tabla Comparativa de Planes y Costos (`Servicio 05`)

| Atributo / Entregable | **Plan `S5-A` · Express (Auditoría de Compras e Insumos)** | **Plan `S5-B` · Estándar (Tablero FinOps & Inventarios)** *(Recomendado)* | **Plan `S5-C` · Corporativo (Transformación FinOps)** |
|---|:---:|:---:|:---:|
| **Precio de Lista Vigente (1 Servicio · `[STATSFIRMCO]` +11%)** | **`$1.332.000 COP + IVA`** | **`$2.886.000 COP + IVA`** | **`$5.494.500 COP + IVA`** |
| **Opción Alternativa por Éxito Compartido** | — | — | **`$2.750.000 COP` fijos + `15%`** sobre ahorro contable verificado en el 1er semestre |
| **Costo Interno de Producción DagroBI** | `$1.020.000 COP` *(20 h)* | `$2.210.000 COP` *(43 h)* | `$4.220.000 COP` *(82 h)* |
| **Margen Bruto (Sin Descuento)** | `23,4%` (`$312.000`) | `23,4%` (`$676.000`) | `23,2%` (`$1.274.500`) |
| **Tiempo de Entrega Estimado** | **2 semanas** | **3 a 4 semanas** | **6 a 8 semanas** |
| **Línea Base Auditada de Compras vs. Mercado Oficial** | ✅ Cruce de hasta 12 meses de compras de 1 categoría contra SIPSA/ICA | ✅ Cruce de hasta 24 meses de compras de materia prima + agroinsumos | ✅ Auditoría histórica integral multi-planta y multi-proveedor |
| **Análisis de Términos de Intercambio ($TOT$) y Brechas** | ✅ Detección de compras pagadas por encima del percentil 75 ($P_{75}$) regional | ✅ Matriz completa de sobrecostos por proveedor, municipio y época del año | ✅ Simulador financiero de impacto por sustitución de plaza o proveedor |
| **Eficiencia Logística, Fletes y Rotación de Inventarios** | — | ✅ Indicadores de costo por tonelada transportada, merma y días de inventario | ✅ Modelo integral de punto de reorden, lote económico y eficiencia energética/nube |
| **Tablero de Indicadores FinOps y Plan de Acción** | Informe ejecutivo de hallazgos y oportunidades verificadas | ✅ Tablero interactivo FinOps + Plan de captura de eficiencia a 90 días | ✅ Suite FinOps automatizada + Acompañamiento en renegociación con proveedores |
| **Suscripción `AgroStatsApp` Bonificada** | 1 mes Plan Comercializador Esencial (`$99k`) | 2 meses Plan Agroindustria & IA Total (`$398k`) | 4 meses Plan Gremio & Corporativo 15 usuarios (`$2.360.000`) |

> **Garantía Normativa FinOps (`operating-model.md`)**: Ninguna cifra de ahorro se publica como resultado sin antes haber sido verificada contra la línea base de datos autorizados por el área financiera del cliente (`QG-2` y `QG-5`).

---

## 3. Rebajas Automáticas al Adicionar `S5` junto con Otros Servicios (`S1`, `S2`, `S3`, `S4`)

Al combinar **`S5` (FinOps y Eficiencia Operativa)** con otros servicios (por ejemplo, con `S1` para rediseñar el proceso de compras en BPMN 2.0 o con `S2` para optimizar las compras futuras con Simplex), el precio de `S5` disminuye progresivamente:

| Cantidad Total de Servicios Contratados | % de Rebaja Aplicado a `S5` | Precio Final **`Plan S5-A Express`** *(Base `$1.332.000`)* | Precio Final **`Plan S5-B Estándar`** *(Base `$2.886.000`)* | Precio Final **`Plan S5-C Corporativo`** *(Base `$5.494.500`)* | Ahorro Directo solo en el Servicio `S5` |
|---|:---:|---:|---:|---:|---:|
| **1 Servicio (`Solo S5`)** | `0%` | `$1.332.000 COP` | `$2.886.000 COP` | `$5.494.500 COP` | `$0 COP` |
| **2 Servicios (`S5 + 1 Servicio adicional`)** | **`-12%`** | **`$1.172.160 COP`** | **`$2.539.680 COP`** | **`$4.835.160 COP`** | Ahorra entre **`$159.840`** y **`$659.340 COP`** |
| **3 Servicios (`S5 + 2 Servicios adicionales`)** | **`-20%`** | **`$1.065.600 COP`** | **`$2.308.800 COP`** | **`$4.395.600 COP`** | Ahorra entre **`$266.400`** y **`$1.098.900 COP`** |
| **4 Servicios (`S5 + 3 Servicios adicionales`)** | **`-28%`** | **`$959.040 COP`** | **`$2.077.920 COP`** | **`$3.956.040 COP`** | Ahorra entre **`$372.960`** y **`$1.538.460 COP`** |
| **5–6 Servicios (`Suite Completa S1 a S6`)** | **`-35%`** | **`$865.800 COP`** | **`$1.875.900 COP`** | **`$3.571.425 COP`** | Ahorra entre **`$466.200`** y **`$1.923.075 COP`** |
