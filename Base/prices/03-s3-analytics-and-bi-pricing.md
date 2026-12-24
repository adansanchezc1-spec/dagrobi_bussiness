# Planes de Costos · Servicio 03 (`S3`): Analítica de Datos y BI de Mercado Nacional

**Empresa**: DagroBI · StatsFirm Colombia (`NIT 1019606600-1` · `statsfirmco@gmail.com`)  
**Código de Servicio**: `S3` (`03 · Analítica de Datos y BI de Mercado Nacional`)  
**Líder de Entrega (`RACI`)**: Analítica BI y Experiencia de Usuario (`BI`)  
**Colaboradores**: Ingeniería DataOps (`DO`), Data Steward (`DS`), Usuarios Validadores de Negocio (`CL`)  
**Activos Tecnológicos Base**: Suite `D1–D8` ([`app/dash/index.html`](file:///C:/Users/ADAN/OneDrive/Documentos/AgroStatsApp/app/dash/index.html)) · Explorador Multidimensional `OLAP` · Sistema Visual Perceptual OKLCH (WCAG 2.2 AA / Okabe-Ito) · Lakehouse `agro_lakehouse.gold_star` (`2.842.625` registros)  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL`  

---

## 1. Estructura Interna de Costos del Servicio `S3` (Línea Base FinOps)

Mientras una agencia de BI tarda 3 meses construyendo conectores, mapas DIVIPOLA y modelos de datos desde cero, DagroBI reutiliza sus **12 tablas y vistas certificadas en `agro_lakehouse.gold_star`**, la cartografía oficial de los **1.104 municipios (`divipola_departments_mgn-2025.geojson`)** y los componentes visuales Plotly.js OKLCH ya probados:

| Rol Interno Involucrado | Tarifa Interna de Costo Base / Hora | Tarifa Comercial Preferencial / Hora | Responsabilidad en el Servicio `S3` |
|---|---:|---:|---|
| **`BI` · Especialista BI y Visualización IHC** *(Líder)* | `$42.000 COP / h` | `$95.000 COP / h` | Diseño de contratos visuales, tableros ejecutivos Plotly/Power BI, filtros OLAP y pruebas UAT (`QG-4`). |
| **`DO` · Ingeniero DataOps Lakehouse** | `$55.000 COP / h` | `$140.000 COP / h` | Cruce de fuentes autorizadas del cliente (ERP/Excel) contra `fact_abastecimiento`, `fact_mercadeo_precios` y `fact_precios_insumos`. |
| **`DS` · Data Steward (Gobierno Semántico)** | `$50.000 COP / h` | `$115.000 COP / h` | Definición del contrato semántico de métricas, validación de cobertura y auditoría de procedencia (`QG-2`). |

---

## 2. Los 3 Planes de Costos del Servicio `S3` (Compra Individual)

```mermaid
flowchart LR
    S3A["PLAN S3-A: EXPRESS BI COMERCIAL<br/>$950.000 COP + IVA<br/>1 a 2 semanas · Vistas Focalizadas<br/>Suite D1-D8 configurada al portafolio"]
    S3B["PLAN S3-B: ESTANDAR CRUCE ERP vs MERCADO<br/>$2.100.000 COP + IVA<br/>3 a 4 semanas · Datos Propios + Lakehouse<br/>Cuota de Mercado y Arbitraje Interplaza"]
    S3C["PLAN S3-C: CORPORATIVO OBSERVATORIO BI<br/>$4.250.000 COP + IVA<br/>5 a 7 semanas · Portal Multi-Área<br/>Contratos Semánticos + Power BI / Plotly"]

    S3A -->|"Integra ventas/compras propias"| S3B -->|"Observatorio multi-área"| S3C
```

### 2.1 Tabla Comparativa de Planes y Costos (`Servicio 03`)

| Atributo / Entregable | **Plan `S3-A` · Express BI Comercial** | **Plan `S3-B` · Estándar (Cruce ERP/Excel vs. Mercado)** *(Recomendado)* | **Plan `S3-C` · Corporativo Observatorio BI** |
|---|:---:|:---:|:---:|
| **Precio de Lista Vigente (1 Servicio · `[DAGROBI]` sin aumento)** | **`$950.000 COP + IVA`** | **`$2.100.000 COP + IVA`** | **`$4.250.000 COP + IVA`** |
| **Costo Interno de Producción DagroBI** | `$790.000 COP` *(17 h)* | `$1.780.000 COP` *(38 h)* | `$3.620.000 COP` *(76 h)* |
| **Margen Bruto para DagroBI (Sin Descuento)** | `16,8%` (`$160.000`) | `15,2%` (`$320.000`) | `14,8%` (`$630.000`) |
| **Tiempo de Entrega Estimado** | **1 a 2 semanas** | **3 a 4 semanas** | **5 a 7 semanas** |
| **Configuración Focalizada de Vistas `D1–D8`** | ✅ Filtrada para hasta 5 productos y 10 plazas clave del cliente | ✅ Completa en los 1.104 municipios y 35+ centrales mayoristas | ✅ Multi-unidad de negocio con jerarquías regionales personalizadas |
| **Cruce de Datos Internos del Cliente (Ventas/Compras) vs. Lakehouse** | — *(Usa fuentes oficiales puras)* | ✅ **Cruza hasta 2 tablas del cliente (Excel/CSV/ERP)** contra SIPSA, EVA e ICA | ✅ **Integración automatizada de hasta 6 tablas del ERP/CRM** del cliente |
| **Análisis de Arbitraje Interplaza y Concentración ($HHI$ / Gini)** | ✅ Vistas listas de sus productos | ✅ Comparativa del precio pagado/cobrado por el cliente vs. mediana de cada plaza | ✅ Monitor de arbitraje comercial por corredor Origen-Destino y alerta de brechas |
| **Contrato Semántico de Datos y Diccionario de KPIs** | Ficha de fuentes y períodos | ✅ Contrato semántico auditado por `Data Steward` (`QG-2`) | ✅ Catálogo corporativo completo + Kit Modelo Estrella para Power BI / Fabric |
| **Capacitación y Pruebas con Usuarios (`QG-4`)** | 1 sesión de entrega (1 h) | 2 sesiones de validación UAT y adopción | 4 talleres por rol (Gerencia, Compras, Comercial, Analítica) + Manual UX |
| **Suscripción `AgroStatsApp` Bonificada** | 1 mes Plan Comercializador Esencial (`$99k`) | 2 meses Plan Agroindustria & IA Total (`$398k`) | 4 meses Plan Gremio & Corporativo 15 usuarios (`$2.360.000`) |

---

## 3. Rebajas Automáticas al Adicionar `S3` junto con Otros Servicios (`S1`, `S2`, `S4`, `S5`)

Cuando la empresa adiciona **`S3` (Analítica de Datos y BI)** a cualquier otro servicio (por ejemplo, con `S4` Curaduría de Datos o `S5` FinOps), se aplica automáticamente la escala de descuentos multi-servicio:

| Cantidad Total de Servicios Contratados | % de Rebaja Aplicado a `S3` | Precio Final **`Plan S3-A Express`** *(Base `$950.000`)* | Precio Final **`Plan S3-B Estándar`** *(Base `$2.100.000`)* | Precio Final **`Plan S3-C Corporativo`** *(Base `$4.250.000`)* | Ahorro Directo solo en el Servicio `S3` |
|---|:---:|---:|---:|---:|---:|
| **1 Servicio (`Solo S3`)** | `0%` | `$950.000 COP` | `$2.100.000 COP` | `$4.250.000 COP` | `$0 COP` |
| **2 Servicios (`S3 + 1 Servicio adicional`)** | **`-12%`** | **`$836.000 COP`** | **`$1.848.000 COP`** | **`$3.740.000 COP`** | Ahorra entre **`$114.000`** y **`$510.000 COP`** |
| **3 Servicios (`S3 + 2 Servicios adicionales`)** | **`-20%`** | **`$760.000 COP`** | **`$1.680.000 COP`** | **`$3.400.000 COP`** | Ahorra entre **`$190.000`** y **`$850.000 COP`** |
| **4 Servicios (`S3 + 3 Servicios adicionales`)** | **`-28%`** | **`$684.000 COP`** | **`$1.512.000 COP`** | **`$3.060.000 COP`** | Ahorra entre **`$266.000`** y **`$1.190.000 COP`** |
| **5–6 Servicios (`Suite Completa S1 a S6`)** | **`-35%`** | **`$617.500 COP`** | **`$1.365.000 COP`** | **`$2.762.500 COP`** | Ahorra entre **`$332.500`** y **`$1.487.500 COP`** |
