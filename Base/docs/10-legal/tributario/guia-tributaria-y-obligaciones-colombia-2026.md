# Guía Tributaria, Contable y de Cumplimiento Legal en Colombia (2026) — StatsolBI & DagroBI

**Código Documental:** `LEG-TRI-01`  
**Versión:** `2.0` · **Fecha:** `2026-12-27`  
**Entidad / Unidades:** StatsolBI (`[STATSOLBI]` — *Datos, BI y software que resuelven*) & DagroBI (`[DAGROBI]`)  
**NIT Oficial:** `1019606600-1` · **Domicilio:** Bogotá D.C., Colombia  
**Régimen Tributario Vigente:** **No Responsable de IVA (`0%`)** mientras el beneficio neto anual sin impuestos no exceda **`$54.000.000 COP`**.  
**Marco Normativo:** Estatuto Tributario (ET), Art. 437 Par. 3 ET, Ley 2277 de 2022, Resolución DIAN 000238 de 2025 (UVT 2026 = `$52.374`), Acuerdo Distrital 1084 de 2026 (ICA Bogotá), Decreto 2650 / NIIF PyMEs (PUC Colombia), Ley 1581 de 2012, Ley 527 de 1999.

---

## 1. Reglas Fiscales Operativas Vigentes (StatsolBI & DagroBI)

| Parámetro Fiscal | Regla Vigente | Condición / Aplicación |
| :--- | :--- | :--- |
| **Responsabilidad de IVA** | **No Responsable de IVA (`0%`)** | **NO se cobra ni liquida IVA (`0%`)** mientras el beneficio neto anual sin impuestos sea **≤ `$54.000.000 COP`**. Solo al superar **`$54.000.000 COP`** de beneficio anual sin impuestos se activa el costo/liquidación de IVA (`19%`, Art. 468 ET). *(Referencia legal DIAN Persona Natural: 3.500 UVT = `$183.309.000 COP` en ingresos brutos, Art. 437 Par. 3 ET).* |
| **Retenciones Totales al Facturar** | **`11%` total** (`10% ReteFuente` + `1% ReteICA`) | Al emitir cada factura se **añade el `+11%`** al valor base neto para absorber las retenciones practicadas por el cliente agente retenedor. |
| **Retención en la Fuente (Renta)** | **`10%`** sobre subtotal facturado | Contabilizada en cuenta PUC `135515` (Anticipo ReteFuente). |
| **Retención de ICA (ReteICA)** | **`1%`** (`10 × 1.000`) sobre subtotal facturado | Contabilizada en cuenta PUC `135518` (Anticipo ReteICA). |
| **Beneficio Neto Interno (Sin Impuestos)** | **Uso estrictamente interno (NO va en la factura)** | Lo que nos queda libre de impuestos se controla en el Dashboard Contable y en el Monitor de Umbral Anual (`$54.000.000 COP`), **nunca** se imprime ni muestra en la factura al cliente. |
| **UVT 2026 / Sanción Mínima DIAN** | `$52.374 COP` / `$523.740 COP` (10 UVT) | Resolución DIAN 000238 de 2025 · Art. 639 ET. |

---

## 2. Códigos CIIU en el RUT (`NIT 1019606600-1`)

| Prioridad RUT | CIIU | Descripción Oficial DANE | Servicios Asociados | ICA Bogotá 2026 |
| :---: | :---: | :--- | :--- | :---: |
| **Principal** | **`6201`** | Desarrollo de sistemas informáticos (planificación, análisis, diseño, programación, pruebas) | `[STATSOLBI]` `S6` Software, `S2` ML/Simplex, `PanchaAI` | `10 × 1.000` (`1,0%`) |
| **Secundaria 1** | **`6311`** | Procesamiento de datos, alojamiento (*hosting*) y actividades relacionadas | `[DAGROBI]` Suite SaaS, `DataMaster-AI`, `[STATSOLBI]` `S4` Curaduría DAMA | `10 × 1.000` (`1,0%`) |
| **Secundaria 2** | **`7020`** | Actividades de consultoría de gestión | `[STATSOLBI]` `S1` BPMN 2.0, `S5` FinOps, `[DAGROBI]` `S3` Analítica BI | `10 × 1.000` / `8 × 1.000` |
| **Secundaria 3** | **`6202`** | Consultoría informática y administración de instalaciones informáticas | Mantenimiento mensual de apps desplegadas y soporte SLA | `10 × 1.000` (`1,0%`) |

---

## 3. Matriz Tributaria y Contable por Servicio (`StatsolBI` & `DagroBI`)

| Código / Familia | Unidad | Modalidad | Base Neta (COP) | Emisión (+11%) | IVA Actual (≤ $54M) | IVA (> $54M) | ReteFuente | ReteICA | PUC |
| :--- | :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`S1`** Procesos BPMN 2.0 | `[STATSOLBI]` | Pago Único | `$950K – $4,45M` | `+11%` | **0% (No Resp.)** | 19% | **10%** | **1%** | `415505` |
| **`S2`** Ciencia de Datos (ML/Simplex) | `[STATSOLBI]` | Pago Único | `$1,45M – $6,25M` | `+11%` | **0% (No Resp.)** | 19% | **10%** | **1%** | `415505` |
| **`S3`** Analítica y BI Nacional | `[DAGROBI]` | Pago Único | `$950K – $4,25M` | `+11%` | **0% (No Resp.)** | 19% | **10%** | **1%** | `415505` |
| **`S4`** Curaduría DAMA-DMBOK 2 | `[STATSOLBI]` | Pago Único | `$1,10M – $4,75M` | `+11%` | **0% (No Resp.)** | 19% | **10%** | **1%** | `415505` |
| **`S5`** FinOps y Eficiencia | `[STATSOLBI]` | Pago Único | `$1,20M – $4,95M` | `+11%` | **0% (No Resp.)** | 19% | **10%** | **1%** | `415505` |
| **`S6`** Ingeniería de Software | `[STATSOLBI]` | Pago Único | `$2,00M – $10,00M` | `+11%` | **0% (No Resp.)** | 19% | **10%** | **1%** | `415505` |
| **`DG-SAAS`** Suite DagroBI SaaS | `[DAGROBI]` | Mensual | `$600K – $1,40M` | `+11%` | **0% (No Resp.)** | 0% Excl.* / 19% | **10%** | **1%** | `413505` |
| **`DG-AI-DM`** DataMaster-AI | `[DAGROBI]` | Mensual | `$475.000 / mes` | `+11%` | **0% (No Resp.)** | 0% Excl.* / 19% | **10%** | **1%** | `415510` |
| **Exportación de Servicios (Exterior)** | Ambas | Único / Mensual | Tarifa USD/COP | `0%` | **0% (Exento Art. 481-c ET)** | 0% Exento | **0%** | **0%** | `415505` |

---

## 4. Simulación Contable en Partida Doble (Régimen Actual: No Responsable de IVA)

**Ejemplo:** `[STATSOLBI] S6 · Ingeniería de Software (Estándar)` — Valor base neto interno: `$4.000.000 COP` *(no se imprime en la factura)*.
- **Subtotal Facturado (`Base × 1,11`):** **`$4.440.000 COP`**
- **IVA (`0%` — No Responsable de IVA, beneficio anual sin impuestos ≤ `$54M`):** **`$0 COP`**
- **Retención en la Fuente (`10%`):** **`-$444.000 COP`**
- **ReteICA (`1%`):** **`-$44.400 COP`**
- **Total Neto a Recaudar del Cliente:** **`$3.951.600 COP`**

| Cuenta PUC | Nombre de la Cuenta | Débito (COP) | Crédito (COP) |
| :---: | :--- | ---: | ---: |
| `130505` | Clientes Nacionales B2B *(Neto por cobrar)* | `$3.951.600` | `$0` |
| `135515` | Anticipo Retención en la Fuente (`10%`) | `$444.000` | `$0` |
| `135518` | Anticipo ReteICA (`1%`) | `$44.400` | `$0` |
| `415505` | Ingresos Consultoría, Ciencia de Datos y Software | `$0` | `$4.440.000` |
| **TOTAL** | **Partida Doble Cuadrada (`Σ Débitos = Σ Créditos`)** | **`$4.440.000`** | **`$4.440.000`** |

*(Solo cuando el beneficio anual sin impuestos acumulado exceda **`$54.000.000 COP`**, el sistema contable habilitará la cuenta `240801 IVA Generado (19%)` en el crédito y ajustará la factura conforme a las obligaciones de Responsable de IVA ante la DIAN.)*

---

## 5. Obligaciones Formales y Legales en Colombia

1. **RUT Actualizado (`NIT 1019606600-1`):** Responsabilidad `49` (No Responsable de IVA) mientras aplique la condición; migración oportuna a responsabilidad `48` si se supera el umbral de `$54.000.000 COP` / tope legal DIAN.
2. **Cuenta de Cobro / Facturación:** Indicar explícitamente la calidad de **No Responsable de IVA** y discriminar únicamente los valores facturados y las retenciones de ley (`10% ReteFuente` + `1% ReteICA`).
3. **Documento Soporte Electrónico (DSE):** Exigible en pagos a contratistas/proveedores no obligados a facturar para deducibilidad en Renta.
4. **Seguridad Social de Contratistas (UGPP):** Verificar planilla PILA sobre el 40% del valor mensualizado (IBC ≥ 1 SMMLV) en contratos ≥ 1 SMMLV.
5. **Protección de Datos Personales (Ley 1581 de 2012):** Recolectar autorización previa y expresa, publicar Política de Privacidad y atender consultas/reclamos ARCO en 10 y 15 días hábiles respectivamente.
