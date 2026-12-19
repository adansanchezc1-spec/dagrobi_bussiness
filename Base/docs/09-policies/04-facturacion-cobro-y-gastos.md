# POL-04 — Política de Facturación, Cobro, Tarifas y Gastos

**Entidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Responsable:** `HR-FIN` (Contabilidad y Tesorería) y `DA` (Comercial)  
**Marco contable:** Decreto 2650 (PUC Colombia) · NIIF PyMEs · Estatuto Tributario  

---

## 1. Propósito y Alcance
Establecer las reglas de cotización, facturación, recaudo y registro de egresos para todos los servicios de **DagroBI** (`[DAGROBI]`) y **StatsFirmCo** (`[STATSFIRMCO]`).

## 2. Reglas Obligatorias

### 2.1 Identificación de Unidad y Tarifario Oficial
- Todo ítem facturado o creado en la Suite Contable **DEBE** llevar el prefijo de unidad: **`[DAGROBI]`** (plataforma SaaS, DataMaster-AI, analítica agro) o **`[STATSFIRMCO]`** (consultoría BPMN, ciencia de datos, DAMA, FinOps, ingeniería de software).
- Las cotizaciones **DEBEN** regirse por la tabla vigente en `Base/prices/README.md` y el catálogo de la Suite Contable (`S1–S5` al 50% + `S6 Ingeniería de Software` \$2M / \$4M / \$10M).
- Los descuentos automáticos por paquete multi-servicio son fijos: 2 servicios `-12%`, 3 servicios `-20%`, 4 servicios `-28%`, 5 o 6 servicios `-35%` (tope máximo).
- **NO DEBE** ofrecerse un descuento adicional fuera de la matriz sin aprobación escrita de `DIR`.

### 2.2 Emisión de Facturas y Contabilización
- Todo cliente nuevo **DEBE** registrarse con NIT validado bajo el algoritmo oficial DIAN Módulo-11 antes de facturar.
- Toda factura **DEBE** emitirse con `NIT 1019606600-1`, liquidar correctamente IVA (19% o 0% según régimen) y retenciones aplicables, y quedar contabilizada automáticamente en partida doble (`Σ Débitos = Σ Créditos`).
- **NO DEBE** eliminarse ni sobrescribirse una factura ya emitida; toda corrección o anulación **DEBE** realizarse mediante contra-asiento contable inverso (botón *Anular* o nota crédito) para preservar la pista de auditoría.

### 2.3 Recaudos y Gastos Operativos
- Los proyectos de consultoría (`S1–S6`) **DEBEN** pactar preferiblemente **50% de anticipo** contra firma/orden de compra y **50% contra entrega**.
- Todo gasto operativo (Cloud Run, Databricks, licencias, honorarios, pauta) **DEBE** registrarse en la Suite Contable dentro de los **5 días calendario** siguientes con su soporte tributario y cuenta PUC correspondiente.
- Gastos mayores a **\$1.000.000 COP** requieren aprobación previa de `DIR`.
