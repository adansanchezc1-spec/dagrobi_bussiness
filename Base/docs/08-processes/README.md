# Arquitectura de Procesos BPMN 2.0 — DagroBI & StatsFirmCo

**Entidades:** DagroBI (Plataforma & Analítica Agro) y StatsFirmCo (Consultoría, Procesos, Ciencia de Datos e Ingeniería de Software)  
**NIT Oficial:** `1019606600-1`  
**Estándares:** OMG BPMN 2.0.2 · ISO 9001:2015 · PDCO · SWEBOK v4 · DAMA-DMBOK 2  
**Fecha:** `2026-12-19`

---

## 1. Mapa General de Procesos por Tipo (ISO 9001)

```mermaid
flowchart TB
    subgraph EST["PROCESOS ESTRATÉGICOS (Dirección y Gobierno)"]
        E1["P-EST-01: Planeación Estratégica y Presupuesto (DagroBI & StatsFirmCo)"]
        E2["P-EST-02: Gobierno de Riesgos, Legal y Cumplimiento (NIT 1019606600-1)"]
    end

    subgraph MIS["PROCESOS MISIONALES (Cadena de Valor B2B)"]
        M1["P-MIS-01: Captación, Calificación y Propuesta (GitHub CRM)"]
        M2["P-MIS-02: Entrega Consultoría S1–S5 (PDCO + Quality Gates)"]
        M3["P-MIS-03: Entrega Ingeniería de Software S6 (SWEBOK + CI/CD)"]
        M4["P-MIS-04: Facturación, Cobro y Contabilidad PUC ([DAGROBI] / [STATSFIRMCO])"]
        M1 --> M2
        M1 --> M3
        M2 --> M4
        M3 --> M4
    end

    subgraph APO["PROCESOS DE APOYO (Operación y Soporte)"]
        A1["P-APO-01: Contratación, Onboarding y Accesos (POL-03)"]
        A2["P-APO-02: Compras, Gastos y Tesorería (POL-04 / SoD)"]
        A3["P-APO-03: Soporte Postventa, Incidentes y Despliegues (Jira CRM)"]
        A4["P-APO-04: Protección de Datos y PQRs ARCO (Ley 1581)"]
    end

    EST --> MIS
    APO --> MIS
```

---

## 2. Índice por Tipo de Proceso y Archivo BPMN XML

| Tipo | Documento | Procesos incluidos |
| :--- | :--- | :--- |
| **Estratégicos** | [01-procesos-estrategicos.md](01-procesos-estrategicos.md) | `P-EST-01` Planeación y Presupuesto · `P-EST-02` Riesgos y Cumplimiento Legal |
| **Misionales** | [02-procesos-misionales.md](02-procesos-misionales.md) | `P-MIS-01` CRM/Ventas · `P-MIS-02` Entrega S1–S5 · `P-MIS-03` Entrega S6 Software · `P-MIS-04` Facturación y Cobro |
| **De Apoyo** | [03-procesos-de-apoyo.md](03-procesos-de-apoyo.md) | `P-APO-01` Onboarding/Accesos · `P-APO-02` Gastos/Tesorería · `P-APO-03` Soporte/Jira · `P-APO-04` Ley 1581 |
| **BPMN 2.0 XML** | [bpmn/dagrobi-statsfirmco-core-lifecycle.bpmn](bpmn/dagrobi-statsfirmco-core-lifecycle.bpmn) | Modelo ejecutable/editable en Camunda Modeler y bpmn.io (CRM → Jira → Contabilidad) |

---

## 3. Índice de Procesos BPMN por Rol (8 Cargos Oficiales)

| Código | Cargo | Procesos principales | Ficha BPMN del Rol |
| :---: | :--- | :--- | :--- |
| **`DIR`** | Director General (CEO) | `P-EST-01`, `P-EST-02`, aprobaciones de cierre y gasto >\$1M | [roles/DIR-director-general.md](roles/DIR-director-general.md) |
| **`DA`** | Director Comercial (*Account Owner*) | `P-MIS-01`, seguimiento CRM, handoff a Jira y cobro | [roles/DA-director-comercial.md](roles/DA-director-comercial.md) |
| **`PF`** | Consultor Senior Procesos BPMN y FinOps | `P-MIS-02` (S1/S5), auditoría de procesos y SLAs | [roles/PF-procesos-y-finops.md](roles/PF-procesos-y-finops.md) |
| **`DS`** | Product Owner de Datos / Chief Data Steward | `P-MIS-02` (S4), `P-APO-04`, calidad ISO 25012 y cero datos ficticios | [roles/DS-product-owner-datos.md](roles/DS-product-owner-datos.md) |
| **`DO`** | Ingeniero Líder DataOps y Plataforma | `P-MIS-03` (S6), `P-APO-01`, `P-APO-03`, Cloud Run, CI/CD, seguridad | [roles/DO-dataops-y-plataforma.md](roles/DO-dataops-y-plataforma.md) |
| **`CI`** | Científico de Datos Senior e Ing. Software | `P-MIS-02` (S2), `P-MIS-03` (S6), modelos ML, Simplex, agentes IA | [roles/CI-cientifico-datos-y-software.md](roles/CI-cientifico-datos-y-software.md) |
| **`BI`** | Especialista Senior Analítica BI y UX | `P-MIS-02` (S3), diseño editorial DagroBI/StatsFirmCo y tableros | [roles/BI-analitica-bi-ux.md](roles/BI-analitica-bi-ux.md) |
| **`HR-FIN`** | Coordinador Talento, Finanzas y Legal | `P-MIS-04`, `P-APO-01`, `P-APO-02`, `P-APO-04`, PUC y archivo legal | [roles/HR-FIN-talento-finanzas-legal.md](roles/HR-FIN-talento-finanzas-legal.md) |
