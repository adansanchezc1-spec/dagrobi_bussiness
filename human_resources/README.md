# Sistema Integral de Gestión de Recursos Humanos y Talento (`HR Suite`) · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Marco Normativo y Legal**: **ISO 9001:2015** (Cláusulas 5.3, 7.1.2 y 7.2) · **ISO 30414:2018** (Capital Humano) · **ISO/IEC 27001:2022** (Controles 6.1–6.5 Seguridad en RR. HH.) · **DAMA-DMBOK 2** · **Código Sustantivo del Trabajo (Colombia)** · **Decreto 1072 de 2015 / Resolución 0312 de 2019 (`SG-SST`)**  
**Fecha de Actualización**: `2026-11-30`  

---

## 1. Arquitectura Documental de Recursos Humanos (`human_resources/`)

```mermaid
flowchart TD
    subgraph HR_SUITE ["CARPETA: human_resources/ (Sistema de Gestion de Talento Humano B2B)"]
        H1["01-organizational-chart-and-governance.md<br/>Organigrama Empresarial, 6 Funciones Combinables,<br/>Segregación de Funciones (SoD) y Evolución de Planta"]
        
        H2["02-job-manuals-and-role-profiles.md<br/>Manual Maestro de Funciones y Perfiles (MOF)<br/>8 Cargos Oficiales: DIR, DA, PF, DS, DO, CI, BI y HR-FIN"]
        
        H3["03-recruitment-selection-and-onboarding.md<br/>Reclutamiento, Pruebas Tecnicas DagroBI,<br/>Screening ISO 27001, Onboarding 30-60-90 y Offboarding"]
        
        H4["04-compensation-benefits-and-career-path.md<br/>Politica Salarial, Bandas L1-L4 Sincronizadas con prices/,<br/>Bonos First-Time-Right, Comisiones y Plan de Carrera"]
        
        H5["05-performance-evaluation-and-kpis.md<br/>Evaluacion de Desempeno 360° (70% KPIs QG + 30% Cultura)<br/>Rubrica 1.0-5.0 y DagroBI Academy (Q1-Q4)"]
        
        H6["06-workplace-policies-ethics-and-sgsst.md<br/>Reglamento de Trabajo Remoto (42h), Codigo de Etica<br/>(Cero Datos Ficticios), Convivencia y SG-SST (Decreto 1072)"]
    end

    H1 --> H2 --> H3 --> H4 --> H5 --> H6
```

---

## 2. Índice Maestro de Documentos de Recursos Humanos

| # | Documento Normativo | Fase PDCO | Alcance y Contenido Principal |
|:---:|---|---|---|
| **01** | [**Organigrama Empresarial, Gobernanza y Planeación de Planta (`01-organizational-chart-and-governance.md`)**](01-organizational-chart-and-governance.md) | `PLAN` | Organigrama jerárquico general, organigrama funcional de células B2B, interacción con los 3 roles del cliente (`Patrocinador`, `Dueño del Dato`, `Usuarios Validadores`), matriz de polivalencia, **combinaciones prohibidas por Segregación de Funciones (`SoD`)** y plan de planta en 3 etapas (4 $\to$ 9 $\to$ 18 personas). |
| **02** | [**Manual Maestro de Funciones y Perfiles de Cargo — MOF (`02-job-manuals-and-role-profiles.md`)**](02-job-manuals-and-role-profiles.md) | `PLAN → DEV` | Fichas descriptivas completas de los **8 cargos oficiales**: `DIR` (CEO), `DA` (*Account Owner*), `PF` (Procesos BPMN & FinOps), `DS` (*Chief Data Steward* con autoridad de veto en `QG-1/QG-2`), `DO` (Ingeniero DataOps/Lakehouse), `CI` (Científico de Datos/`SciPy`/Simplex), `BI` (Analítica/UX OKLCH) y `HR-FIN`. |
| **03** | [**Reclutamiento, Selección Técnica y Onboarding / Offboarding (`03-recruitment-selection-and-onboarding.md`)**](03-recruitment-selection-and-onboarding.md) | `DEVELOPMENT` | Embudo de selección en 6 etapas, **banco de 6 retos técnicos prácticos sobre `AgroStatsApp`**, controles pre-empleo **ISO/IEC 27001** (NDA, Ley 1581), plan de **Onboarding 30-60-90 días** con Docker/Databricks y protocolo de **Offboarding en `< 2 horas`**. |
| **04** | [**Política Salarial, Compensación, Bonos y Plan de Carrera (`04-compensation-benefits-and-career-path.md`)**](04-compensation-benefits-and-career-path.md) | `PLAN → OPS` | Bandas salariales por escalafón (`L1 Associate` a `L4 Principal`) **100% cuadradas con el costo hora FinOps de `prices/` (`$42k–$60k/h`)**, bono técnico *First-Time-Right* (`8%` en `QG-5`), comisiones comerciales `DA`, beneficios extralegales y requisitos objetivos de ascenso. |
| **05** | [**Evaluación de Desempeño 360°, OKRs y Capacitación (`05-performance-evaluation-and-kpis.md`)**](05-performance-evaluation-and-kpis.md) | `CONTROL` | Fórmula matemática de evaluación trimestral (`70%` KPIs objetivos de las Puertas `QG-1..QG-5` + `30%` Competencias y Ética Científica), matriz de indicadores por rol y currículo anual de formación interna (**`DagroBI Academy` Q1–Q4**). |
| **06** | [**Reglamento de Trabajo, Código de Ética y Sistema `SG-SST` (`06-workplace-policies-ethics-and-sgsst.md`)**](06-workplace-policies-ethics-and-sgsst.md) | `OPERATIONS` | **Código de Ética Científica** (Cero Datos Ficticios, prohibición de *p-hacking*, independencia de `DS`), jornada de **42 horas semanales** (Ley 2101), desconexión laboral (Ley 2191), Comité de Convivencia (Ley 1010) y **Matriz de Peligros `IPERC` del `SG-SST` (Decreto 1072 / Res. 0312)**. |
| **XML-1** | [**BPMN 2.0 Maestro para Camunda Modeler (`agrostats-human-resources-camunda-v4.bpmn`)**](agrostats-human-resources-camunda-v4.bpmn) | `TRANSVERSAL` | **Archivo oficial Camunda Modeler 5.x (`43,9 KB`, OMG BPMN 2.0.2 + `BPMNDI` + `bioc:fill/stroke`)** con **3 Pools y 10 Carriles (*Swimlanes*)** que organizan el desarrollo de funciones de los **8 cargos oficiales del MOF (`DIR`, `HR-FIN`, `DS`, `DA`, `PF`, `DO`, `CI`, `BI`)**, el colaborador en onboarding y la empresa cliente, incluyendo anotaciones de Segregación (`SoD`), Bandas Salariales `L1–L4` y Evaluación 360° / `SG-SST`. |
| **XML-2** | [**Arquitectura Gráfica Multi-Página Draw.io (`agrostats-hr-architecture.drawio.xml`)**](agrostats-hr-architecture.drawio.xml) | `TRANSVERSAL` | **Archivo XML gráfico (`mxfile` / `mxGraphModel`) con 5 pestañas visuales**: 1) Organigrama y Gobernanza `SoD`, 2) Tarjetas del Manual de Funciones `MOF` y `QG-1..5`, 3) Embudo de Selección y Onboarding 30-60-90, 4) Escalafón Salarial `L1–L4` y Bonos, 5) Evaluación 360°, Ética y `SG-SST`. |
| **XML-3** | [**Copia Homologada de Ciclo de Vida BPMN (`agrostats-hr-lifecycle-v3.bpmn`)**](agrostats-hr-lifecycle-v3.bpmn) | `TRANSVERSAL` | Copia sincronizada del modelo BPMN 2.0.2 con coordenadas gráficas (`<bpmndi:BPMNDiagram>`) lista para Camunda Modeler y `bpmn.io`. |
| **XML-4** | [**Infografía Vectorial Ejecutiva en XML SVG (`agrostats-hr-infographic.svg`)**](agrostats-hr-infographic.svg) | `TRANSVERSAL` | **Gráfico vectorial XML nativo (`1600×1160 px`)** visualizable directamente en navegador o VS Code con el organigrama, gráfico de barras salariales `L1–L4`, flujo de selección/offboarding, barra de evaluación `70%/30%`, ética/`SG-SST` y matriz RACI. |
