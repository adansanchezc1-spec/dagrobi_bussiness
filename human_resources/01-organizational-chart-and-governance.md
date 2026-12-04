# Organigrama Empresarial, Arquitectura Funcional, Segregación de Funciones (SoD) y Planeación de Planta · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Estándares de Referencia**: ISO 9001:2015 (Cláusula 5.3 Roles, Responsabilidades y Autoridades) · ISO 30414:2018 (Capital Humano) · DAMA-DMBOK 2 (Gobierno de Datos) · SWEBOK v4  
**Fase PDCO**: `PLAN → OPERATIONS`  
**Fecha**: `2026-11-30`  

---

## 1. Filosofía Organizacional de DagroBI

DagroBI es una compañía B2B de tecnología y consultoría especializada en inteligencia de mercado agroempresarial, ingeniería de datos (Lakehouse) y ciencia de datos. Su estructura organizacional se fundamenta en tres principios rectores establecidos en [`operating-model.md`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/05-services/operating-model.md):

1. **Diseño Basado en 6 Funciones Especializadas Combinables (`DA`, `PF`, `DS`, `DO`, `CI`, `BI`)**: La organización no crea burocracia innecesaria; define funciones claras orientadas al flujo de valor de los productos (`P1–P12`) y servicios (`S1–S5`).
2. **Independencia Absoluta de Control de Calidad (*Segregation of Duties — SoD*)**: Una persona puede cubrir más de una función ejecutora en etapas tempranas o proyectos acotados, pero **quien prepara un entregable nunca aprueba su propio control de calidad (`QG-2` y `QG-3`)**, y el **Product Owner de Datos / Data Steward (`DS`)** conserva independencia funcional directa frente a la Dirección General.
3. **Co-Gobernanza con la Empresa Cliente (`CL`)**: En todo encargo de consultoría participan formalmente tres figuras de la organización cliente (**Patrocinador Ejecutivo**, **Dueño del Proceso/Dato** y **Usuarios Validadores**), quienes mantienen la autoridad soberana sobre la autorización de sus datos y la aceptación final (`QG-5`).

---

## 2. Organigrama Jerárquico y Corporativo General

```mermaid
flowchart TD
    BOARD["Asamblea de Socios / Junta Directiva<br/>StatsFirm Colombia (NIT 901.452.880-1)"]
    CEO["Dirección General / CEO & Managing Partner (DIR)<br/>Estrategia, Gobierno ISO 9001/42001 y Representación Legal"]

    BOARD --> CEO

    subgraph STAFF ["UNIDADES DE CONTROL INDEPENDIENTE Y SOPORTE CORPORATIVO"]
        DS["Product Owner de Datos / Chief Data Steward (DS)<br/>Auditoría Independiente DAMA-DMBOK 2 · Autoridad QG-1 y QG-2"]
        HRFIN["Coordinación de Talento Humano, Finanzas, Legal y SG-SST (HR-FIN)<br/>Gestión Humana, Nómina, Facturación, Contratos, ISO 27001 y SST"]
    end

    subgraph COMERCIAL ["DIRECCIÓN COMERCIAL Y CONSULTORÍA DE NEGOCIO"]
        DA["Dirección Comercial y Responsables de Cuenta (DA)<br/>Prospección B2B, Alcance, Propuestas, Gestión de Cambios y QG-5"]
        PF["Unidad de Ingeniería de Procesos y FinOps (PF)<br/>Líder de Servicios S1 (BPMN 2.0) y S5 (FinOps Operativo)"]
    end

    subgraph INGENIERIA ["DIRECCIÓN DE INGENIERÍA, PLATAFORMA Y CIENCIA DE DATOS"]
        DO["Unidad de Ingeniería DataOps, Lakehouse y Plataforma (DO)<br/>AgroStatsApp (FastAPI/Docker), Databricks gold_star y SHA-256"]
        CI["Unidad de Ciencia de Datos, IA y Econometría (CI)<br/>Líder de Servicio S2 · DataMaster-AI, SciPy, Torneo ML y Simplex HiGHS"]
        BI["Unidad de Analítica BI y Experiencia de Usuario IHC (BI)<br/>Líder de Servicio S3 · Suite D1-D8, OLAP y Diseño OKLCH / WCAG 2.2 AA"]
    end

    CEO -->|"Línea de Reporte Independiente"| DS
    CEO --> HRFIN
    CEO --> DA & PF
    CEO --> DO & CI & BI

    DS -.->|"Audita Calidad y Permisos (QG-1 / QG-2)"| DO & CI & BI & PF
```

---

## 3. Organigrama Operativo de Entrega por Servicio (`Células B2B`)

Cada vez que se activa un encargo de cualquiera de los **5 Servicios B2B (`S1–S5`)** o una evolución de **`AgroStatsApp v3.0.0`**, las funciones se articulan en una célula multidisciplinaria con responsabilidades exactas:

```mermaid
flowchart LR
    subgraph CELULA ["Célula de Ejecución DagroBI"]
        L_DA["DA · Account Owner<br/>(Relación, Contrato y QG-5)"]
        L_DS["DS · Data Steward<br/>(Guardia QG-1 y QG-2)"]
        L_EXEC["Líder Técnico de Entrega<br/>• S1/S5 -> PF (Procesos/FinOps)<br/>• S2 -> CI (Data Science)<br/>• S3 -> BI (Analítica/UX)<br/>• S4 -> DS + DO (Curaduría)"]
        L_PEER["Par Revisor Independiente<br/>(Auditoría Técnica QG-3)"]
    end

    subgraph CONTRAPARTE ["Contraparte en la Empresa Cliente (CL)"]
        C_SP["1. Patrocinador Ejecutivo<br/>(Presupuesto y Aceptación)"]
        C_DO["2. Dueño del Proceso / Dato<br/>(Autoriza Datos y Reglas)"]
        C_UV["3. Usuarios Validadores<br/>(Pruebas UAT en QG-4)"]
    end

    L_DA <-->|"Acuerdos y Cierre"| C_SP
    L_DS <-->|"Permisos y Reglas DAMA"| C_DO
    L_EXEC <-->|"Co-Diseño y Pruebas UAT"| C_UV
    L_PEER -.->|"Valida sin Conflicto"| L_EXEC
```

---

## 4. Matriz de Polivalencia y Reglas de Combinación de Funciones (Segregación de Funciones `SoD`)

Para operar con alta eficiencia financiera (FinOps) sin vulnerar jamás la calidad normativa (**ISO 9001** y **DAMA-DMBOK 2**), DagroBI regula qué funciones pueden ser desempeñadas por un mismo profesional y cuáles están estrictamente prohibidas:

### 4.1 Combinaciones Permitidas en Equipos Ágiles
| Combinación de Roles en 1 Persona | Perfil Profesional Típico | Cuándo se Utiliza | Quién Asume su Control de Calidad (`QG-2` / `QG-3`) |
|---|---|---|---|
| **`PF + BI`** | Ingeniero Industrial / Especialista en Procesos y BI | Encargos de Ingeniería de Procesos (`S1`), FinOps (`S5`) y Tableros Comerciales (`S3`). | `DS` audita los datos (`QG-2`) y `CI` o `DO` actúa como par revisor (`QG-3`). |
| **`CI + BI`** | Científico de Datos Full-Stack con dominio en visualización Plotly/IHC | Encargos de Ciencia de Datos (`S2`) que incluyen entrega de dashboard predictivo (`D8`). | `DS` audita la suficiencia muestral (`QG-1/QG-2`) y `DO` revisa el código Python (`QG-3`). |
| **`DO + CI`** | Ingeniero de Machine Learning / Data Engineer Senior | Mantenimiento del pipeline `src/dataops/`, motor `forecasting.py` y `DataMaster-AI`. | `DS` aprueba el paso de Silver a Gold (`QG-2`) y un segundo ingeniero valida el PR (`QG-3`). |
| **`DA + PF`** | Consultor Gerencial Senior / Socio Director | Prospección comercial B2B (`DA`) y liderazgo de levantamiento de procesos/FinOps (`PF`). | `DS` valida la línea base financiera contra facturas reales antes de presentar ahorros. |

### 4.2 Combinaciones Estrictamente Prohibidas (Conflictos de Interés e Incompatibilidad SoD)
> [!CAUTION]
> **Regla de Oro de Auditoría Interna**: Ningún colaborador de DagroBI, sin importar su rango o antigüedad, puede ejecutar y simultáneamente aprobar la puerta de calidad de su propio trabajo.

| Combinación Prohibida en un Mismo Encargo | Riesgo que Evita | Regla de Mitigación Obligatoria |
|---|---|---|
| **Ejecutor (`DO` / `CI` / `BI` / `PF`) = Aprobador `DS` (`QG-2`) del mismo entregable** | Aprobar datos incompletos, imputaciones que alteren la varianza ($|\Delta\sigma/\sigma| \ge 0.10$) o códigos DIVIPOLA no homologados por presión de entrega. | El rol de `Data Steward (DS)` en `QG-1` y `QG-2` debe ser ejercido siempre por una persona distinta a quien escribió el pipeline o modelo. |
| **Autor de Código/Modelo = Par Revisor (`QG-3`)** | Pasar a producción bugs en SQL/Python, sobreajuste (*overfitting*) en `forecasting.py` o errores de sintaxis en diagramas BPMN 2.0. | Todo *Pull Request* o entregable técnico requiere firma digital de un par revisor no autor en `QG-3`. |
| **Comercial (`DA`) = Validador de Suficiencia de Datos (`QG-1`)** | Prometer al cliente un modelo predictivo o un ahorro FinOps cuando los datos del cliente son insuficientes o no están autorizados. | Solo el `Data Steward (DS)` puede dar luz verde en `QG-1` tras inspeccionar la cobertura y autorización legal del dato. |

---

## 5. Planeación Estratégica de Planta (*Headcount Evolution Plan*)

El crecimiento de la nómina y red de consultores de DagroBI está indexado directamente a los 3 escenarios financieros del estudio de mercado ([`market-valuation-and-pricing-plans.md`](file:///c:/Users/ADAN/OneDrive/Documentos/Agrostatsbussiness/docs/07-commercial-strategy/market-valuation-and-pricing-plans.md)):

| Etapa de Crecimiento | Volumen de Operación Soportado | Planta Total (*Headcount*) | Distribución de Cargos y Funciones | Estructura de Costo Fijo vs. Variable |
|---|---|:---:|---|---|
| **Etapa 1 · Núcleo Fundador / Arranque Rápido** *(Meses 1–12 · ~80 clientes SaaS + 12 paquetes/año)* | Facturación `~$26,0M COP/mes` | **4 personas core** *(Polivalencia gobernada)* | • **1 Director General & Account Owner (`DIR + DA`)**<br/>• **1 Líder DataOps & Data Steward (`DO + DS` cruzado)**<br/>• **1 Científico de Datos Senior (`CI + DS` cruzado)**<br/>• **1 Especialista Procesos, FinOps & BI (`PF + BI`)**<br/>*(+ Contabilidad/Legal tercerizada)* | Nómina base altamente eficiente + bonos por encargo entregado en `QG-5`. |
| **Etapa 2 · Tracción Nacional** *(Año 2 · ~220 clientes SaaS + 25 paquetes/año + 8 retainers)* | Facturación `~$65,6M COP/mes` | **9 personas** *(Separación de unidades)* | • `1` CEO / Managing Partner (`DIR`)<br/>• `2` Ejecutivos de Cuenta B2B (`DA`)<br/>• `1` Chief Data Steward dedicado 100% (`DS`)<br/>• `2` Ingenieros DataOps / Backend Python (`DO`)<br/>• `1` Científico de Datos Senior (`CI`)<br/>• `1` Especialista Procesos BPMN & FinOps (`PF`)<br/>• `1` Especialista BI & UX OKLCH (`BI`) | Separación total entre ingeniería y auditoría `DS`; soporte para 8 retainers simultáneos. |
| **Etapa 3 · Estándar del Sector** *(Año 3 · ~545 clientes SaaS + 45 paquetes/año + 18 retainers)* | Facturación `~$151,0M COP/mes` | **18 personas** *(Escala nacional)* | • `1` CEO (`DIR`) + `1` Coordinador HR/Finanzas/SST (`HR-FIN`)<br/>• `3` Account Owners / Key Account Managers (`DA`)<br/>• `2` Data Stewards DAMA-DMBOK (`DS`)<br/>• `3` Ingenieros DataOps / Cloud (`DO`)<br/>• `3` Científicos de Datos & OR (`CI`)<br/>• `3` Consultores BPMN & FinOps (`PF`)<br/>• `2` Especialistas BI & Visualización (`BI`) | Células dedicadas por segmento (Mayoristas, Agroindustria, Empresas ICA y Gremios). |
