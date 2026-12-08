# Sistema de Evaluación de Desempeño 360°, OKRs y Plan de Capacitación (`DagroBI Academy`) · DagroBI

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 901.452.880-1` · `statsfirmco@gmail.com`)  
**Plataforma Tecnológica Base**: [`C:\Users\ADAN\OneDrive\Documentos\AgroStatsApp`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp) (`AgroStatsApp v3.0.0`)  
**Estándares de Referencia**: ISO 9001:2015 (Cláusulas 7.2 Competencia y 9.1 Seguimiento y Medición) · ISO 30414:2018  
**Fase PDCO**: `CONTROL → OPERATIONS`  
**Fecha**: `2026-11-30`  

---

## 1. Modelo de Evaluación de Desempeño Basado en Evidencia (Sin Subjetividad)

En coherencia con la cultura científica de **DagroBI**, la evaluación de desempeño de cada colaborador no depende de percepciones subjetivas: se calcula trimestralmente mediante una **fórmula ponderada auditable** conectada directamente a las **5 Puertas de Calidad (`QG-1` a `QG-5`)** y a los **10 KPIs de Gobierno Empresarial (`KPI-01` a `KPI-10`)**:

$$\text{Puntaje Total de Desempeño } (1,0 \text{ a } 5,0) = 0,70 \times \text{Puntaje KPIs Técnicos y Puertas QG} + 0,30 \times \text{Puntaje Evaluación 360° y Ética Científica}$$

```mermaid
flowchart TD
    subgraph EVAL ["MODELO DE EVALUACION DE DESEMPENO DAGROBI (Escala 1.0 a 5.0)"]
        subgraph W70 ["70% · EVIDENCIA OBJETIVA DE INGENIERIA Y CALIDAD (QG-1 a QG-5)"]
            M1["35% · Calidad a la Primera (KPI-05 First-Time-Right y KPI-06 Cero Defectos)"]
            M2["20% · Cumplimiento de Alcance y Esfuerzo (KPI-04 Desviacion de Horas y SLA)"]
            M3["15% · Impacto Especifico del Rol (Conversion DA, Backtest CI, Latencia DO, Adopcion BI)"]
        end

        subgraph W30 ["30% · COMPETENCIAS, COLABORACION RACI Y ETICA CIENTIFICA (360°)"]
            C1["15% · Rigor en Revisión de Pares (QG-3) y Adhesión a Cero Datos Ficticios"]
            C2["10% · Colaboración Inter-Funcional en la Matriz RACI y Documentación Markdown"]
            C3["5% · Aprendizaje Continuo e Innovación (DagroBI Academy)"]
        end
    end

    W70 & W30 --> SCORE["Calificación Trimestral Auditada (1.0 a 5.0)<br/>Determina Bonos, Plan de Mejora o Ascenso de Escalafón (L1->L4)"]
```

---

## 2. Matriz de Indicadores de Evaluación por cada una de las 6 Funciones (`DA`, `PF`, `DS`, `DO`, `CI`, `BI`)

| Función Evaluada | KPI Primario (`35%`) | KPI Secundario (`20%`) | KPI Específico del Rol (`15%`) | Fuente Oficial de Verificación (Evidencia) |
|:---:|---|---|---|---|
| **`DA`** *(Account Owner)* | **`KPI-01` · Tasa de Conversión B2B** (Meta $\ge 25\%$) | **`KPI-03` · Margen Operativo por Encargo** (Meta $\ge 50\%$) | **`KPI-02` · Tasa de Renovación y Continuidad** (Meta $\ge 85\%$) | Contratos firmados, facturación DIAN y actas `QG-5`. |
| **`PF`** *(Procesos / FinOps)* | **`KPI-05` · Aceptación a la Primera en `QG-5`** (Meta $\ge 90\%$) | **`KPI-04` · Desviación de Horas Reales vs. Estimadas** ($< 10\%$) | **`KPI-10` · Línea Base y Ahorro FinOps Verificado** (`100%` conciliado) | Actas `QG-5`, modelos BPMN 2.0 validados en `QG-3` y auditoría financiera. |
| **`DS`** *(Data Steward)* | **`KPI-06` · Defectos de Datos Post-Publicación** (**Meta estricta $= 0$**) | **Tiempo de respuesta en auditorías `QG-1` y `QG-2`** ($< 24\text{ h}$) | **Cobertura de Contratos Semánticos y Catálogo DAMA-BOK** (`100%`) | Tabla `dq_governance_audit_log` en Databricks y actas `QG-1/QG-2`. |
| **`DO`** *(DataOps / Lakehouse)* | **`KPI-07` · Disponibilidad y Frescura DataOps** (Meta $\ge 99,5\%$) | **`KPI-08` · Latencia API P95** ($< 150\text{ ms}$ local / $< 2,5\text{ s}$ Databricks) | **Cobertura de Tests Unitarios (`pytest` $> 80\%$) y Seguridad OWASP** | Tabla `analytics.source_runs`, logs FastAPI/Nginx y reportes CI/CD. |
| **`CI`** *(Data Science / IA)* | **Cero Alucinaciones Numéricas y Rigor Dual (`SciPy`)** (`100%`) | **Desempeño Fuera de Muestra en Backtest (`forecasting.py`)** | **Aprobación de Modelos Predictivos y Simplex en `QG-3` y `QG-5`** | Fichas CRISP-DM, suites de pruebas de `stats_engine.py` y `agent.py`. |
| **`BI`** *(Analítica / UX IHC)* | **Aprobación UAT de Usuarios Validadores en `QG-4`** ($\ge 92\%$) | **Cumplimiento de Accesibilidad WCAG 2.2 AA / OKLCH** (`100%`) | **`KPI-09` · Adopción Activa de Suite `D1–D8` y `OLAP`** ($\ge 3$ ses./sem) | Actas `QG-4`, auditoría de contraste OKLCH y telemetría de sesiones. |

---

## 3. Escala Normativa de Calificación y Consecuencias de Gestión

| Rango de Puntaje | Nivel de Desempeño | Acción de Gestión Humana y Compensación |
|:---:|---|---|
| **`4,60 – 5,00`** | **Sobresaliente (*Role Model*)** | Habilita el `100%` de los bonos de calidad, prioridad para ascenso acelerado en el escalafón (`L1 → L4`) y patrocinio completo de certificación internacional. |
| **`4,00 – 4,59`** | **Cumplimiento Sólido (*Estándar DagroBI*)** | Desempeño esperado de alto rigor. Habilita bonos por encargo aprobado en `QG-5` y progresión normal en el plan de carrera. |
| **`3,20 – 3,99`** | **En Desarrollo / Requiere Refuerzo** | Se diseña un **Plan de Mejora Individual (`PIP`) de 30 días** acompañado por un mentor `L3/L4`, reforzando las brechas detectadas en `QG-2` o `QG-3`. |
| **`< 3,20`** *(o violación ética)* | **Insuficiente / No Conforme** | Revisión formal del rol o terminación del vínculo conforme al debido proceso del Código Sustantivo del Trabajo. *(Cualquier violación intencional de la Política de Cero Datos Ficticios califica automáticamente en este nivel).* |

---

## 4. Programa Anual de Formación y Entrenamiento (`DagroBI Academy`)

Para asegurar la competencia continua exigida por la cláusula 7.2 de **ISO 9001:2015**, todos los integrantes de DagroBI cursan anualmente los siguientes módulos internos:

| Trimestre | Módulo Formativo Obligatorio | Dirigido a | Contenido Práctico Basado en `AgroStatsApp v3.0.0` |
|:---:|---|---|---|
| **Q1** | **1. Gobierno DAMA-DMBOK 2, Rubin (1976) y Cero Datos Ficticios** | Todo el equipo (`DA..BI`) | Clasificación de datos faltantes (`MCAR/MAR/MNAR`), imputación con preservación de varianza ($|\Delta\sigma/\sigma| < 0.10$), sellado `SHA-256` y normalización DIVIPOLA. |
| **Q2** | **2. Estadística Robusta Bifurcada (`SciPy`), Torneo ML y Simplex (`HiGHS`)** | `CI`, `DO`, `DS`, `BI`, `PF` | Pruebas de Shapiro-Wilk, Levene, Mann-Whitney, Kruskal-Wallis, validación cruzada en `forecasting.py` y formulación lineal en `StatsEnginePython`. |
| **Q3** | **3. Ingeniería de Software SOLID, Seguridad ISO 27001 y Diseño OKLCH** | `DO`, `CI`, `BI`, `DS` | Arquitectura hexagonal en FastAPI, mitigación de *CSV Formula Injection*, PBKDF2/JWT y diseño accesible WCAG 2.2 AA con paleta Okabe-Ito. |
| **Q4** | **4. Modelado OMG BPMN 2.0.2, FinOps y Venta Consultiva Multi-Servicio** | `DA`, `PF`, `BI`, `DIR` | Patrones BPMN v4 con `BPMN-DI`, auditoría de sobrecostos en insumos ICA/SIPSA y aplicación consultiva del motor de rebajas de [`prices/`](file:///c:/Users/ADAN/OneDrive/Documentos/Agrostatsbussiness/prices). |
