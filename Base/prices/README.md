# Catálogo Maestro de Costos por Servicio y Motor de Rebajas Multi-Servicio · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Marco Metodológico**: **PDCO** (*Plan · Development · Control · Operations*) + **Gobierno FinOps** + **5 Puertas de Calidad (`QG-1..QG-5`)**  
**Fecha de Actualización**: `2026-11-30`  

---

## 1. Arquitectura de la Carpeta `prices/`

```mermaid
flowchart TD
    subgraph PRICES ["CARPETA: prices/ (Planes de Costos por Servicio y Rebajas Multi-Servicio)"]
        S1["01-s1-process-engineering-pricing.md<br/>Servicio 01: Ingenieria de Procesos (BPMN 2.0)<br/>Express $1.9M · Estandar $4.5M · Corporativo $8.9M"]
        S2["02-s2-data-science-pricing.md<br/>Servicio 02: Ciencia de Datos (ML & Simplex)<br/>Express $2.9M · Estandar $5.9M · Corporativo $12.5M"]
        S3["03-s3-analytics-and-bi-pricing.md<br/>Servicio 03: Analitica y BI Nacional<br/>Express $1.9M · Estandar $4.2M · Corporativo $8.5M"]
        S4["04-s4-data-curation-dama-pricing.md<br/>Servicio 04: Curaduria DAMA-DMBOK 2<br/>Express $2.2M · Estandar $4.8M · Corporativo $9.5M"]
        S5["05-s5-finops-and-efficiency-pricing.md<br/>Servicio 05: FinOps y Eficiencia Operativa<br/>Express $2.4M · Estandar $5.2M · Corporativo $9.9M"]

        BUNDLES["06-multi-service-bundles-and-discount-matrix.md<br/>MOTOR MAESTRO DE REBAJAS PROGRESIVAS<br/>2 Servicios: -12% · 3 Servicios: -20%<br/>4 Servicios: -28% · 5 Servicios: -35% + SaaS Gratis"]
    end

    S1 & S2 & S3 & S4 & S5 -->|"Al combinar 2 o mas servicios"| BUNDLES
```

---

## 2. Resumen Ejecutivo de Costos Individuales y Rebajas por Acumulación de Servicios

| Código | Servicio Profesional B2B | Documento de Costos | Plan Express *(1 Servicio)* | Plan Estándar *(1 Servicio)* | Plan Corporativo *(1 Servicio)* | **Con Rebaja 2 Serv. (`-12%`)** *(Estándar)* | **Con Rebaja 3 Serv. (`-20%`)** *(Estándar)* | **Con Rebaja 4 Serv. (`-28%`)** *(Estándar)* | **Con Rebaja 5 Serv. (`-35%`)** *(Estándar)* |
|:---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| **`S1`** | **01 · Ingeniería de Procesos (BPMN 2.0)** | [`01-s1-process-engineering-pricing.md`](01-s1-process-engineering-pricing.md) | `$1.900.000` | `$4.500.000` | `$8.900.000` | **`$3.960.000`** | **`$3.600.000`** | **`$3.240.000`** | **`$2.925.000`** |
| **`S2`** | **02 · Ciencia de Datos (ML & Simplex)** | [`02-s2-data-science-pricing.md`](02-s2-data-science-pricing.md) | `$2.900.000` | `$5.900.000` | `$12.500.000` | **`$5.192.000`** | **`$4.720.000`** | **`$4.248.000`** | **`$3.835.000`** |
| **`S3`** | **03 · Analítica y BI de Mercado Nacional** | [`03-s3-analytics-and-bi-pricing.md`](03-s3-analytics-and-bi-pricing.md) | `$1.900.000` | `$4.200.000` | `$8.500.000` | **`$3.696.000`** | **`$3.360.000`** | **`$3.024.000`** | **`$2.730.000`** |
| **`S4`** | **04 · Curaduría y Calidad DAMA-DMBOK 2** | [`04-s4-data-curation-dama-pricing.md`](04-s4-data-curation-dama-pricing.md) | `$2.200.000` | `$4.800.000` | `$9.500.000` | **`$4.224.000`** | **`$3.840.000`** | **`$3.456.000`** | **`$3.120.000`** |
| **`S5`** | **05 · FinOps y Eficiencia Operativa** | [`05-s5-finops-and-efficiency-pricing.md`](05-s5-finops-and-efficiency-pricing.md) | `$2.400.000` | `$5.200.000` | `$9.900.000` | **`$4.576.000`** | **`$4.160.000`** | **`$3.744.000`** | **`$3.380.000`** |
| **ALL** | **Suite Completa de los 5 Servicios (`S1–S5`)** | [`06-multi-service-bundles-and-discount-matrix.md`](06-multi-service-bundles-and-discount-matrix.md) | ~~`$11.300.000`~~<br/>**`$7.345.000`** | ~~`$24.600.000`~~<br/>**`$15.990.000`** | ~~`$49.300.000`~~<br/>**`$32.045.000`** | — | — | — | **Ahorra `$8.610.000` en Estándar y `$17.255.000` en Corp.** |

---

## 3. Índice de Documentos de la Carpeta `prices/`

1. [**01-s1-process-engineering-pricing.md**](01-s1-process-engineering-pricing.md) — Costos internos por rol (`PF`, `DA`, `DS`), Planes Express (`$1.9M`), Estándar (`$4.5M`) y Corporativo (`$8.9M`) de Ingeniería de Procesos BPMN 2.0, y tabla de rebajas al combinar `S1` con otros servicios.
2. [**02-s2-data-science-pricing.md**](02-s2-data-science-pricing.md) — Costos internos por rol (`CI`, `DO`, `DS`), Planes Express (`$2.9M`), Estándar (`$5.9M`) y Corporativo (`$12.5M`) de Ciencia de Datos (Torneo ML `scikit-learn` + Simplex `HiGHS`), y tabla de rebajas progresivas.
3. [**03-s3-analytics-and-bi-pricing.md**](03-s3-analytics-and-bi-pricing.md) — Costos internos por rol (`BI`, `DO`, `DS`), Planes Express (`$1.9M`), Estándar (`$4.2M`) y Corporativo (`$8.5M`) de Analítica y BI Nacional (`D1–D8` + cruce ERP/Excel), y tabla de rebajas progresivas.
4. [**04-s4-data-curation-dama-pricing.md**](04-s4-data-curation-dama-pricing.md) — Costos internos por rol (`DS`, `DO`, `DA`), Planes Express (`$2.2M`), Estándar (`$4.8M`) y Corporativo (`$9.5M`) de Curaduría y Calidad DAMA-DMBOK 2 (Rubin 1976 + DIVIPOLA + MICE + SHA-256), y tabla de rebajas progresivas.
5. [**05-s5-finops-and-efficiency-pricing.md**](05-s5-finops-and-efficiency-pricing.md) — Costos internos por rol (`PF`, `DS`, `DO`), Planes Express (`$2.4M`), Estándar (`$5.2M`) y Corporativo (`$9.9M` o éxito compartido) de FinOps y Eficiencia Operativa, y tabla de rebajas progresivas.
6. [**06-multi-service-bundles-and-discount-matrix.md**](06-multi-service-bundles-and-discount-matrix.md) — Motor maestro de rebajas (`-12%`, `-20%`, `-28%`, `-35%`), **6 Combos Pre-Configurados (`C1` a `C6`)**, descuentos en suscripciones SaaS (`AgroStatsApp` + `DataMaster-AI`), Retainers mensuales y reglas de pronto pago / escalado.
