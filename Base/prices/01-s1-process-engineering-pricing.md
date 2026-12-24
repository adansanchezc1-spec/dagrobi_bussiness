# Planes de Costos · Servicio 01 (`S1`): Ingeniería de Procesos Agroempresariales (BPMN 2.0 & ISO 9001)

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 1019606600-1` · `statsfirmco@gmail.com`)  
**Código de Servicio**: `S1` (`01 · Ingeniería de Procesos Agroempresariales`)  
**Líder de Entrega (`RACI`)**: Consultoría de Procesos y FinOps (`PF`)  
**Colaboradores**: Dirección Comercial / Account Owner (`DA`), Data Steward (`DS`), Dueño del Proceso del Cliente (`CL`)  
**Estándares Aplicados**: OMG BPMN 2.0.2 (con BPMN-DI ejecutable) · ISO 9001:2015 · Matrices RACI · Puertas de Calidad `QG-1` a `QG-5`  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL`  

---

## 1. Estructura Interna de Costos del Servicio `S1` (Línea Base FinOps)

Gracias a que DagroBI ya cuenta con patrones arquitectónicos BPMN 2.0 v4 validados ([`agrostats-operating-model-v4.bpmn`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/docs/03-bpmn/agrostats-operating-model-v4.bpmn)) y plantillas normativas ISO 9001, reducimos un **60% las horas de levantamiento desde cero**, trasladando esa eficiencia al precio del cliente y conservando un margen bruto superior al **55%**:

| Rol Interno Involucrado | Tarifa Interna de Costo Base / Hora | Tarifa Comercial Preferencial / Hora | Responsabilidad en el Servicio `S1` |
|---|---:|---:|---|
| **`PF` · Especialista en Procesos BPMN y FinOps** *(Líder)* | `$42.000 COP / h` | `$95.000 COP / h` | Levantamiento AS-IS, rediseño TO-BE en BPMN 2.0.2, procedimientos y KPIs operativos. |
| **`DA` · Responsable de Cuenta (Account Owner)** | `$50.000 COP / h` | `$115.000 COP / h` | Calificación del alcance (`QG-1`), gestión de cambios y acta de aceptación (`QG-5`). |
| **`DS` · Data Steward (Auditor Independiente)** | `$50.000 COP / h` | `$115.000 COP / h` | Revisión de contratos de información entre tareas BPMN y control independiente (`QG-3`). |

---

## 2. Los 3 Planes de Costos del Servicio `S1` (Compra Individual)

```mermaid
flowchart LR
    S1A["PLAN S1-A: EXPRESS / QUICK-WIN<br/>$1.054.500 COP + IVA<br/>1 a 2 semanas · 2 Procesos Críticos<br/>BPMN 2.0 + RACI + Diagnóstico"]
    S1B["PLAN S1-B: ESTANDAR PRODUCTIZADO<br/>$2.497.500 COP + IVA<br/>3 a 4 semanas · 6 Procesos Core<br/>AS-IS / TO-BE + Manuales ISO 9001"]
    S1C["PLAN S1-C: CORPORATIVO INTEGRAL<br/>$4.939.500 COP + IVA<br/>5 a 8 semanas · Hasta 15 Procesos<br/>Arquitectura Completa + Automatización"]

    S1A -->|"Escala por áreas"| S1B -->|"Gobierno total"| S1C
```

### 2.1 Tabla Comparativa de Planes y Costos (`Servicio 01`)

| Atributo / Entregable | **Plan `S1-A` · Express (Quick-Win)** | **Plan `S1-B` · Estándar Productizado** *(Recomendado)* | **Plan `S1-C` · Corporativo Integral** |
|---|:---:|:---:|:---:|
| **Precio de Lista Vigente (1 Servicio · `[STATSFIRMCO]` +11%)** | **`$1.054.500 COP + IVA`** | **`$2.497.500 COP + IVA`** | **`$4.939.500 COP + IVA`** |
| **Costo Interno de Producción DagroBI** | `$820.000 COP` *(18 h)* | `$1.950.000 COP` *(42 h)* | `$3.850.000 COP` *(84 h)* |
| **Margen Bruto (Sin Descuento)** | `22,2%` (`$234.500`) | `21,9%` (`$547.500`) | `22,1%` (`$1.089.500`) |
| **Tiempo de Entrega Estimado** | **1 a 2 semanas** | **3 a 4 semanas** | **5 a 8 semanas** |
| **Procesos Modelados en OMG BPMN 2.0.2** | **2 procesos críticos** *(ej. Compras y Despacho)* | **6 procesos core** *(Compras, Acopio, Calidad, Inventario, Ventas, Despacho)* | **Hasta 15 procesos** *(Mapa empresarial completo de 3 niveles)* |
| **Modelado Situación Actual (`AS-IS`) y Futura (`TO-BE`)** | ✅ Diagramas `.bpmn` + `.svg` | ✅ Diagramas `.bpmn` + `.svg` + Simulación de cuellos de botella | ✅ Arquitectura completa con subprocesos y eventos de error/compensación |
| **Matriz de Responsabilidades (`RACI`)** | ✅ Por proceso (2 matrices) | ✅ Integrada por área y cargo (6 matrices) | ✅ Matriz maestra corporativa + segregación de funciones (SoD) |
| **Manual de Procedimientos y Riesgos (ISO 9001:2015)** | Ficha ejecutiva de 2 procesos | ✅ Manual normativo completo + Matriz de riesgos operativos | ✅ Sistema de gestión documental ISO 9001 + Preparación de auditoría |
| **Especificación de Automatización y KPIs** | 3 KPIs de proceso | 8 KPIs con fórmula, dueño y frecuencia | Tablero de KPIs de ciclo + Especificación técnica para ERP/RPA |
| **Suscripción `AgroStatsApp` Bonificada** | 1 mes Plan Comercializador Esencial (`$99k`) | 2 meses Plan Agroindustria & IA Total (`$398k`) | 4 meses Plan Agroindustria & IA Total (`$796k`) |

---

## 3. Rebajas Automáticas al Adicionar `S1` junto con Otros Servicios (`S2` a `S5`)

Cuando una empresa contrata **`S1` (Ingeniería de Procesos)** y decide adicionar uno o más servicios adicionales del catálogo (`S2` Ciencia de Datos, `S3` Analítica BI, `S4` Curaduría DAMA-BOK o `S5` FinOps), el precio de `S1` recibe una **rebaja progresiva inmediata** porque el levantamiento de contexto organizacional (`QG-1`) se realiza una sola vez:

| Cantidad Total de Servicios Contratados | % de Rebaja Aplicado a `S1` | Precio Final **`Plan S1-A Express`** *(Base `$1.054.500`)* | Precio Final **`Plan S1-B Estándar`** *(Base `$2.497.500`)* | Precio Final **`Plan S1-C Corporativo`** *(Base `$4.939.500`)* | Ahorro Directo solo en el Servicio `S1` |
|---|:---:|---:|---:|---:|---:|
| **1 Servicio (`Solo S1`)** | `0%` | `$1.054.500 COP` | `$2.497.500 COP` | `$4.939.500 COP` | `$0 COP` |
| **2 Servicios (`S1 + 1 Servicio adicional`)** | **`-12%`** | **`$927.960 COP`** | **`$2.197.800 COP`** | **`$4.346.760 COP`** | Ahorra entre **`$126.540`** y **`$592.740 COP`** |
| **3 Servicios (`S1 + 2 Servicios adicionales`)** | **`-20%`** | **`$843.600 COP`** | **`$1.998.000 COP`** | **`$3.951.600 COP`** | Ahorra entre **`$210.900`** y **`$987.900 COP`** |
| **4 Servicios (`S1 + 3 Servicios adicionales`)** | **`-28%`** | **`$759.240 COP`** | **`$1.798.200 COP`** | **`$3.556.440 COP`** | Ahorra entre **`$295.260`** y **`$1.383.060 COP`** |
| **5–6 Servicios (`Suite Completa S1 a S6`)** | **`-35%`** | **`$685.425 COP`** | **`$1.623.375 COP`** | **`$3.210.675 COP`** | Ahorra entre **`$369.075`** y **`$1.728.825 COP`** |

---

## 4. Módulos Adicionales a la Medida (*Add-ons* para `S1`)

Si una empresa en el Plan `S1-A` o `S1-B` desea adicionar elementos puntuales sin saltar al siguiente nivel:
- **Proceso adicional modelado en BPMN 2.0 (`AS-IS` + `TO-BE` + `RACI`)**: `$690.000 COP + IVA` *(o `$490.000 COP` si tiene combo de 2+ servicios)*.
- **Taller presencial o virtual de adopción con dueños de proceso (4 horas)**: `$380.000 COP + IVA`.
