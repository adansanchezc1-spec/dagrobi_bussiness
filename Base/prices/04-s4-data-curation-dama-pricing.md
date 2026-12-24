# Planes de Costos · Servicio 04 (`S4`): Curaduría y Calidad de Datos para el Agro (DAMA-DMBOK 2 & ISO/IEC 25012)

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 1019606600-1` · `statsfirmco@gmail.com`)  
**Código de Servicio**: `S4` (`04 · Curaduría y Calidad de Datos para el Agro`)  
**Líder de Entrega (`RACI`)**: Product Owner de Datos / Data Steward (`DS`)  
**Colaboradores**: Ingeniería DataOps (`DO`), Dueño del Dato del Cliente (`CL`)  
**Estándares y Algoritmos Aplicados**: DAMA-DMBOK 2 · ISO/IEC 25012 · Taxonomía de Datos Faltantes de Rubin (1976: `MCAR / MAR / MNAR`) · Imputación `MICE` · Normalización Territorial `DIVIPOLA MGN 2025` (`1.104` municipios) · Sellado Forense `SHA-256`  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL`  

---

## 1. Estructura Interna de Costos del Servicio `S4` (Línea Base FinOps)

DagroBI cuenta con el pipeline automatizado `src/dataops/` que ya procesó y certificó `2.842.625` registros oficiales en las capas `Bronze → Silver → Gold`. Reutilizar nuestros motores de auditoría de nulos, reconciliación DIVIPOLA y sellado `SHA-256` reduce el esfuerzo manual en más de un **65%**:

| Rol Interno Involucrado | Tarifa Interna de Costo Base / Hora | Tarifa Comercial Preferencial / Hora | Responsabilidad en el Servicio `S4` |
|---|---:|---:|---|
| **`DS` · Product Owner de Datos / Data Steward** *(Líder Independiente)* | `$50.000 COP / h` | `$115.000 COP / h` | Perfilamiento ISO/IEC 25012, clasificación Rubin 1976, reglas de negocio y acta de aptitud (`QG-2`). |
| **`DO` · Ingeniero DataOps Lakehouse** | `$55.000 COP / h` | `$140.000 COP / h` | Ejecución de pipelines de limpieza, deduplicación, mapeo DIVIPOLA, migración SQL y manifiestos `SHA-256`. |
| **`DA` · Responsable de Cuenta** | `$50.000 COP / h` | `$115.000 COP / h` | Acuerdo de confidencialidad/permisos (`QG-1`) y entrega formal del dataset curado al Dueño del Dato (`QG-5`). |

---

## 2. Los 3 Planes de Costos del Servicio `S4` (Compra Individual)

```mermaid
flowchart LR
    S4A["PLAN S4-A: EXPRESS AUDITORIA & LIMPIEZA<br/>$1.221.000 COP + IVA<br/>1 a 2 semanas · 1 Base Crítica<br/>Rubin 1976 + DIVIPOLA + SHA-256"]
    S4B["PLAN S4-B: ESTANDAR ARMONIZACION MEDALLION<br/>$2.664.000 COP + IVA<br/>3 a 4 semanas · Hasta 4 Tablas<br/>Deduplicación + MICE + Modelo Estrella"]
    S4C["PLAN S4-C: CORPORATIVO GOBIERNO DAMA-BOK<br/>$5.272.500 COP + IVA<br/>5 a 8 semanas · Ecosistema Completo<br/>Migración Forense SQL + Catálogo + Reglas"]

    S4A -->|"Armoniza múltiples fuentes"| S4B -->|"Gobierno permanente"| S4C
```

### 2.1 Tabla Comparativa de Planes y Costos (`Servicio 04`)

| Atributo / Entregable | **Plan `S4-A` · Express (1 Base Crítica)** | **Plan `S4-B` · Estándar (Armonización Medallion)** *(Recomendado)* | **Plan `S4-C` · Corporativo (Gobierno DAMA-DMBOK 2)** |
|---|:---:|:---:|:---:|
| **Precio de Lista Vigente (1 Servicio · `[STATSFIRMCO]` +11%)** | **`$1.221.000 COP + IVA`** | **`$2.664.000 COP + IVA`** | **`$5.272.500 COP + IVA`** |
| **Costo Interno de Producción DagroBI** | `$940.000 COP` *(18 h)* | `$2.040.000 COP` *(39 h)* | `$4.050.000 COP` *(78 h)* |
| **Margen Bruto (Sin Descuento)** | `23,0%` (`$281.000`) | `23,4%` (`$624.000`) | `23,2%` (`$1.222.500`) |
| **Tiempo de Entrega Estimado** | **1 a 2 semanas** | **3 a 4 semanas** | **5 a 8 semanas** |
| **Volumen y Fuentes Cubiertas** | **1 tabla o archivo maestro** *(hasta 250.000 filas)* | **Hasta 4 tablas/fuentes** *(hasta 1.500.000 filas en total)* | **Hasta 12 tablas / Bases legadas** *(Excel, SQLite, CSV, ERP)* |
| **Auditoría de Datos Faltantes (Taxonomía Rubin 1976)** | ✅ Diagnóstico `MCAR`, `MAR` y `MNAR` con pruebas de Little | ✅ Diagnóstico + Imputación controlada (`MICE` / Mediana por estrato) | ✅ Pipeline automatizado con banderas de linaje (`is_imputed`) |
| **Normalización Geográfica (`DIVIPOLA MGN 2025`) y de Productos** | ✅ Homologación a los 1.104 códigos municipales DANE | ✅ Homologación DIVIPOLA + Catálogo de cultivos SIPSA/EVA e insumos ICA | ✅ Maestro corporativo de entidades (Clientes, Proveedores, Municipios, SKUs) |
| **Deduplicación, Detección de Outliers ($IQR$ / Hampel) y Sellado** | ✅ Limpieza y manifiesto criptográfico `SHA-256` | ✅ Estructuración en capas `Bronze → Silver → Gold` | ✅ Migración forense a PostgreSQL / Databricks + `dq_governance_audit_log` |
| **Entregable Normativo DAMA-DMBOK 2 (`QG-2` & `QG-5`)** | Reporte de calidad + Dataset curado en CSV/Parquet | Catálogo de datos + Reglas de validación + Esquema Estrella | Manual de Gobierno de Datos + Contratos semánticos + Monitoreo continuo |
| **Suscripción `AgroStatsApp` Bonificada** | 1 mes Plan Comercializador Esencial (`$99k`) | 2 meses Plan Agroindustria & IA Total (`$398k`) | 4 meses Plan Gremio & Corporativo 15 usuarios (`$2.360.000`) |

---

## 3. Rebajas Automáticas al Adicionar `S4` junto con Otros Servicios (`S1`, `S2`, `S3`, `S5`)

**`S4` (Curaduría y Calidad de Datos)** es el cimiento natural para que **`S2` (Ciencia de Datos)**, **`S3` (BI)** o **`S5` (FinOps)** funcionen con máxima precisión. Por ello, al combinar `S4` con cualquier otro servicio, el cliente obtiene estas rebajas automáticas:

| Cantidad Total de Servicios Contratados | % de Rebaja Aplicado a `S4` | Precio Final **`Plan S4-A Express`** *(Base `$1.221.000`)* | Precio Final **`Plan S4-B Estándar`** *(Base `$2.664.000`)* | Precio Final **`Plan S4-C Corporativo`** *(Base `$5.272.500`)* | Ahorro Directo solo en el Servicio `S4` |
|---|:---:|---:|---:|---:|---:|
| **1 Servicio (`Solo S4`)** | `0%` | `$1.221.000 COP` | `$2.664.000 COP` | `$5.272.500 COP` | `$0 COP` |
| **2 Servicios (`S4 + 1 Servicio adicional`)** | **`-12%`** | **`$1.074.480 COP`** | **`$2.344.320 COP`** | **`$4.639.800 COP`** | Ahorra entre **`$146.520`** y **`$632.700 COP`** |
| **3 Servicios (`S4 + 2 Servicios adicionales`)** | **`-20%`** | **`$976.800 COP`** | **`$2.131.200 COP`** | **`$4.218.000 COP`** | Ahorra entre **`$244.200`** y **`$1.054.500 COP`** |
| **4 Servicios (`S4 + 3 Servicios adicionales`)** | **`-28%`** | **`$879.120 COP`** | **`$1.918.080 COP`** | **`$3.796.200 COP`** | Ahorra entre **`$341.880`** y **`$1.476.300 COP`** |
| **5–6 Servicios (`Suite Completa S1 a S6`)** | **`-35%`** | **`$793.650 COP`** | **`$1.731.600 COP`** | **`$3.427.125 COP`** | Ahorra entre **`$427.350`** y **`$1.845.375 COP`** |
