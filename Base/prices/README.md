# Catálogo Maestro de Costos por Servicio y Motor de Rebajas Multi-Servicio · DagroBI & StatsFirmCo

**Empresa y Subempresa**: DagroBI & StatsFirmCo (`NIT 1019606600-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.2.0`)  
**Marco Metodológico**: **PDCO** (*Plan · Development · Control · Operations*) + **Gobierno FinOps** + **5 Puertas de Calidad (`QG-1..QG-5`)**  
**Fecha de Actualización**: `2026-12-24` *(Aumento del +11% en tarifas `[STATSFIRMCO]` S1, S2, S4, S5 y S6; tarifas `[DAGROBI]` sin cambios)*

---

## 1. Arquitectura de la Carpeta `prices/`

```mermaid
flowchart TD
    subgraph PRICES ["CARPETA: prices/ (Planes de Costos por Servicio — Tarifas Vigentes)"]
        S1["[STATSFIRMCO] S1: Ingenieria de Procesos (BPMN 2.0)<br/>Express $1.054.500 · Estandar $2.497.500 · Corporativo $4.939.500"]
        S2["[STATSFIRMCO] S2: Ciencia de Datos (ML & Simplex)<br/>Express $1.609.500 · Estandar $3.274.500 · Corporativo $6.937.500"]
        S3["[DAGROBI] S3: Analitica y BI Nacional<br/>Express $950K · Estandar $2.10M · Corporativo $4.25M"]
        S4["[STATSFIRMCO] S4: Curaduria DAMA-DMBOK 2<br/>Express $1.221.000 · Estandar $2.664.000 · Corporativo $5.272.500"]
        S5["[STATSFIRMCO] S5: FinOps y Eficiencia Operativa<br/>Express $1.332.000 · Estandar $2.886.000 · Corporativo $5.494.500"]
        S6["[STATSFIRMCO] S6: Ingenieria de Software<br/>Express $2.22M · Estandar $4.44M · Corporativo $11.10M"]

        BUNDLES["06-multi-service-bundles-and-discount-matrix.md<br/>MOTOR MAESTRO DE REBAJAS PROGRESIVAS<br/>2 Servicios: -12% · 3 Servicios: -20%<br/>4 Servicios: -28% · 5 o 6 Servicios: -35% (tope)"]
    end

    S1 & S2 & S3 & S4 & S5 & S6 -->|"Al combinar 2 o mas servicios"| BUNDLES
```

---

## 2. Resumen Ejecutivo de Costos Vigentes (Alineado al Facturador)

| Código | Unidad | Servicio Profesional B2B | Plan Express *(1 Serv.)* | Plan Estándar *(1 Serv.)* | Plan Corporativo *(1 Serv.)* | **2 Serv. (`-12%`)** *(Estándar)* | **3 Serv. (`-20%`)** *(Estándar)* | **4 Serv. (`-28%`)** *(Estándar)* | **5–6 Serv. (`-35%`)** *(Estándar)* |
|:---:|:---:|---|---:|---:|---:|---:|---:|---:|---:|
| **`S1`** | `[STATSFIRMCO]` | **01 · Ingeniería de Procesos (BPMN 2.0)** | `$1.054.500` | `$2.497.500` | `$4.939.500` | **`$2.197.800`** | **`$1.998.000`** | **`$1.798.200`** | **`$1.623.375`** |
| **`S2`** | `[STATSFIRMCO]` | **02 · Ciencia de Datos (ML & Simplex)** | `$1.609.500` | `$3.274.500` | `$6.937.500` | **`$2.881.560`** | **`$2.619.600`** | **`$2.357.640`** | **`$2.128.425`** |
| **`S3`** | `[DAGROBI]` | **03 · Analítica y BI de Mercado Nacional** | `$950.000` | `$2.100.000` | `$4.250.000` | **`$1.848.000`** | **`$1.680.000`** | **`$1.512.000`** | **`$1.365.000`** |
| **`S4`** | `[STATSFIRMCO]` | **04 · Curaduría y Calidad DAMA-DMBOK 2** | `$1.221.000` | `$2.664.000` | `$5.272.500` | **`$2.344.320`** | **`$2.131.200`** | **`$1.918.080`** | **`$1.731.600`** |
| **`S5`** | `[STATSFIRMCO]` | **05 · FinOps y Eficiencia Operativa** | `$1.332.000` | `$2.886.000` | `$5.494.500` | **`$2.539.680`** | **`$2.308.800`** | **`$2.077.920`** | **`$1.875.900`** |
| **`S6`** | `[STATSFIRMCO]` | **06 · Ingeniería de Software** | `$2.220.000` | `$4.440.000` | `$11.100.000` | **`$3.907.200`** | **`$3.552.000`** | **`$3.196.800`** | **`$2.886.000`** |
| **`SAAS`** | `[DAGROBI]` | **Suite Analítica DagroBI SaaS (Mensual)** | `$600.000` | — | `$1.400.000` | — | — | — | — |
| **`AI`** | `[DAGROBI]` | **Licenciamiento Agente DataMaster-AI (Mensual)** | `$475.000` | — | — | — | — | — | — |
| **ALL 5** | Ambos | **Suite `S1–S5` (`-35%`)** | **`$4.008.550`** | **`$8.724.300`** | **`$17.481.100`** | — | — | — | Tope `-35%` |
| **ALL 6** | Ambos | **Suite Completa `S1–S6` (`-35%`)** | **`$5.451.550`** | **`$11.610.300`** | **`$24.696.100`** | — | — | — | Tope `-35%` |

---

## 3. Índice de Documentos de la Carpeta `prices/`

1. [**01-s1-process-engineering-pricing.md**](01-s1-process-engineering-pricing.md) — Costos internos por rol (`PF`, `DA`, `DS`), Planes Express (`$1.054.500`), Estándar (`$2.497.500`) y Corporativo (`$4.939.500`) de Ingeniería de Procesos BPMN 2.0 (`[STATSFIRMCO]` +11%), y tabla de rebajas al combinar `S1` con otros servicios.
2. [**02-s2-data-science-pricing.md**](02-s2-data-science-pricing.md) — Costos internos por rol (`CI`, `DO`, `DS`), Planes Express (`$1.609.500`), Estándar (`$3.274.500`) y Corporativo (`$6.937.500`) de Ciencia de Datos (`[STATSFIRMCO]` +11% · Torneo ML `scikit-learn` + Simplex `HiGHS`), y tabla de rebajas progresivas.
3. [**03-s3-analytics-and-bi-pricing.md**](03-s3-analytics-and-bi-pricing.md) — Costos internos por rol (`BI`, `DO`, `DS`), Planes Express (`$950.000`), Estándar (`$2.100.000`) y Corporativo (`$4.250.000`) de Analítica y BI Nacional (`[DAGROBI]` sin cambios · `D1–D8` + cruce ERP/Excel), y tabla de rebajas progresivas.
4. [**04-s4-data-curation-dama-pricing.md**](04-s4-data-curation-dama-pricing.md) — Costos internos por rol (`DS`, `DO`, `DA`), Planes Express (`$1.221.000`), Estándar (`$2.664.000`) y Corporativo (`$5.272.500`) de Curaduría y Calidad DAMA-DMBOK 2 (`[STATSFIRMCO]` +11% · Rubin 1976 + DIVIPOLA + MICE + SHA-256), y tabla de rebajas progresivas.
5. [**05-s5-finops-and-efficiency-pricing.md**](05-s5-finops-and-efficiency-pricing.md) — Costos internos por rol (`PF`, `DS`, `DO`), Planes Express (`$1.332.000`), Estándar (`$2.886.000`) y Corporativo (`$5.494.500` o éxito compartido) de FinOps y Eficiencia Operativa (`[STATSFIRMCO]` +11%), y tabla de rebajas progresivas.
6. [**06-multi-service-bundles-and-discount-matrix.md**](06-multi-service-bundles-and-discount-matrix.md) — Motor maestro de rebajas (`-12%`, `-20%`, `-28%`, `-35%`) para `S1–S6`, **6 Combos Pre-Configurados (`C1` a `C6`)**, descuentos en suscripciones SaaS (`AgroStatsApp` + `DataMaster-AI`), Retainers mensuales y reglas de pronto pago / escalado.
