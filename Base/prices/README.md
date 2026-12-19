# Catálogo Maestro de Costos por Servicio y Motor de Rebajas Multi-Servicio · DagroBI & StatsFirmCo

**Empresa y Subempresa**: DagroBI & StatsFirmCo (`NIT 1019606600-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.2.0`)  
**Marco Metodológico**: **PDCO** (*Plan · Development · Control · Operations*) + **Gobierno FinOps** + **5 Puertas de Calidad (`QG-1..QG-5`)**  
**Fecha de Actualización**: `2026-12-19` *(Tarifas S1–S5 alineadas al -50% + nuevo servicio S6 Ingeniería de Software)*

---

## 1. Arquitectura de la Carpeta `prices/`

```mermaid
flowchart TD
    subgraph PRICES ["CARPETA: prices/ (Planes de Costos por Servicio — Tarifas Vigentes)"]
        S1["[STATSFIRMCO] S1: Ingenieria de Procesos (BPMN 2.0)<br/>Express $950K · Estandar $2.25M · Corporativo $4.45M"]
        S2["[STATSFIRMCO] S2: Ciencia de Datos (ML & Simplex)<br/>Express $1.45M · Estandar $2.95M · Corporativo $6.25M"]
        S3["[DAGROBI] S3: Analitica y BI Nacional<br/>Express $950K · Estandar $2.10M · Corporativo $4.25M"]
        S4["[STATSFIRMCO] S4: Curaduria DAMA-DMBOK 2<br/>Express $1.10M · Estandar $2.40M · Corporativo $4.75M"]
        S5["[STATSFIRMCO] S5: FinOps y Eficiencia Operativa<br/>Express $1.20M · Estandar $2.60M · Corporativo $4.95M"]
        S6["[STATSFIRMCO] S6: Ingenieria de Software<br/>Express $2.00M · Estandar $4.00M · Corporativo $10.00M"]

        BUNDLES["06-multi-service-bundles-and-discount-matrix.md<br/>MOTOR MAESTRO DE REBAJAS PROGRESIVAS<br/>2 Servicios: -12% · 3 Servicios: -20%<br/>4 Servicios: -28% · 5 o 6 Servicios: -35% (tope)"]
    end

    S1 & S2 & S3 & S4 & S5 & S6 -->|"Al combinar 2 o mas servicios"| BUNDLES
```

---

## 2. Resumen Ejecutivo de Costos Vigentes (Alineado al Facturador)

| Código | Unidad | Servicio Profesional B2B | Plan Express *(1 Serv.)* | Plan Estándar *(1 Serv.)* | Plan Corporativo *(1 Serv.)* | **2 Serv. (`-12%`)** *(Estándar)* | **3 Serv. (`-20%`)** *(Estándar)* | **4 Serv. (`-28%`)** *(Estándar)* | **5–6 Serv. (`-35%`)** *(Estándar)* |
|:---:|:---:|---|---:|---:|---:|---:|---:|---:|---:|
| **`S1`** | `[STATSFIRMCO]` | **01 · Ingeniería de Procesos (BPMN 2.0)** | `$950.000` | `$2.250.000` | `$4.450.000` | **`$1.980.000`** | **`$1.800.000`** | **`$1.620.000`** | **`$1.462.500`** |
| **`S2`** | `[STATSFIRMCO]` | **02 · Ciencia de Datos (ML & Simplex)** | `$1.450.000` | `$2.950.000` | `$6.250.000` | **`$2.596.000`** | **`$2.360.000`** | **`$2.124.000`** | **`$1.917.500`** |
| **`S3`** | `[DAGROBI]` | **03 · Analítica y BI de Mercado Nacional** | `$950.000` | `$2.100.000` | `$4.250.000` | **`$1.848.000`** | **`$1.680.000`** | **`$1.512.000`** | **`$1.365.000`** |
| **`S4`** | `[STATSFIRMCO]` | **04 · Curaduría y Calidad DAMA-DMBOK 2** | `$1.100.000` | `$2.400.000` | `$4.750.000` | **`$2.112.000`** | **`$1.920.000`** | **`$1.728.000`** | **`$1.560.000`** |
| **`S5`** | `[STATSFIRMCO]` | **05 · FinOps y Eficiencia Operativa** | `$1.200.000` | `$2.600.000` | `$4.950.000` | **`$2.288.000`** | **`$2.080.000`** | **`$1.872.000`** | **`$1.690.000`** |
| **`S6`** | `[STATSFIRMCO]` | **06 · Ingeniería de Software** | `$2.000.000` | `$4.000.000` | `$10.000.000` | **`$3.520.000`** | **`$3.200.000`** | **`$2.880.000`** | **`$2.600.000`** |
| **`SAAS`** | `[DAGROBI]` | **Suite Analítica DagroBI SaaS (Mensual)** | `$600.000` | — | `$1.400.000` | — | — | — | — |
| **`AI`** | `[DAGROBI]` | **Licenciamiento Agente DataMaster-AI (Mensual)** | `$475.000` | — | — | — | — | — | — |
| **ALL 5** | Ambos | **Suite `S1–S5` (`-35%`)** | **`$3.672.500`** | **`$7.995.000`** | **`$16.022.500`** | — | — | — | Tope `-35%` |
| **ALL 6** | Ambos | **Suite Completa `S1–S6` (`-35%`)** | **`$4.972.500`** | **`$10.595.000`** | **`$22.522.500`** | — | — | — | Tope `-35%` |

---

## 3. Índice de Documentos de la Carpeta `prices/`

1. [**01-s1-process-engineering-pricing.md**](01-s1-process-engineering-pricing.md) — Costos internos por rol (`PF`, `DA`, `DS`), Planes Express (`$1.9M`), Estándar (`$4.5M`) y Corporativo (`$8.9M`) de Ingeniería de Procesos BPMN 2.0, y tabla de rebajas al combinar `S1` con otros servicios.
2. [**02-s2-data-science-pricing.md**](02-s2-data-science-pricing.md) — Costos internos por rol (`CI`, `DO`, `DS`), Planes Express (`$2.9M`), Estándar (`$5.9M`) y Corporativo (`$12.5M`) de Ciencia de Datos (Torneo ML `scikit-learn` + Simplex `HiGHS`), y tabla de rebajas progresivas.
3. [**03-s3-analytics-and-bi-pricing.md**](03-s3-analytics-and-bi-pricing.md) — Costos internos por rol (`BI`, `DO`, `DS`), Planes Express (`$1.9M`), Estándar (`$4.2M`) y Corporativo (`$8.5M`) de Analítica y BI Nacional (`D1–D8` + cruce ERP/Excel), y tabla de rebajas progresivas.
4. [**04-s4-data-curation-dama-pricing.md**](04-s4-data-curation-dama-pricing.md) — Costos internos por rol (`DS`, `DO`, `DA`), Planes Express (`$2.2M`), Estándar (`$4.8M`) y Corporativo (`$9.5M`) de Curaduría y Calidad DAMA-DMBOK 2 (Rubin 1976 + DIVIPOLA + MICE + SHA-256), y tabla de rebajas progresivas.
5. [**05-s5-finops-and-efficiency-pricing.md**](05-s5-finops-and-efficiency-pricing.md) — Costos internos por rol (`PF`, `DS`, `DO`), Planes Express (`$2.4M`), Estándar (`$5.2M`) y Corporativo (`$9.9M` o éxito compartido) de FinOps y Eficiencia Operativa, y tabla de rebajas progresivas.
6. [**06-multi-service-bundles-and-discount-matrix.md**](06-multi-service-bundles-and-discount-matrix.md) — Motor maestro de rebajas (`-12%`, `-20%`, `-28%`, `-35%`), **6 Combos Pre-Configurados (`C1` a `C6`)**, descuentos en suscripciones SaaS (`AgroStatsApp` + `DataMaster-AI`), Retainers mensuales y reglas de pronto pago / escalado.
