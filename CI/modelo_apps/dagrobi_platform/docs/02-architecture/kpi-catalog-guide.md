# Guía del Catálogo Versionado de KPIs (`kpis_v1.yaml`)

**Versión del Catálogo**: `1` · **Archivo fuente**: [kpis_v1.yaml](../../src/bi_empresarial/catalog/kpis_v1.yaml) · **Cargador**: [registry.py](../../src/bi_empresarial/catalog/registry.py)

> Toda cifra presentada en la API o en `bi-dash` proviene de funciones puras Python (`pandas`/`numpy`/`Decimal`), incluye fórmula, fuente, período y cobertura (`coverage_pct`), y es estrictamente un **indicador de gestión** (no asesoría contable, tributaria, laboral ni legal).

## 1. Finanzas (17 KPIs)

| ID | Nombre | Unidad | Fórmula Determinística | Fuente Canónica |
|---|---|---|---|---|
| `ingresos` | Ingresos Operacionales | `COP` | `SUM(monto_cop)` donde `tipo_movimiento='ingreso'` (respaldo PUC `4*`) | `finanzas` / `contabilidad` |
| `margen_bruto` | Margen Bruto (%) | `%` | `((Ingresos - Costos) / Ingresos) * 100` | `finanzas` / `contabilidad` |
| `margen_operativo` | Margen Operativo (%) | `%` | `(Utilidad Operacional / Ingresos) * 100` | `finanzas` / `contabilidad` |
| `margen_neto` | Margen Neto (%) | `%` | `(Utilidad Neta / Ingresos) * 100` | `finanzas` / `contabilidad` |
| `ebitda` | EBITDA | `COP` | `Utilidad Operacional + Depreciaciones y Amortizaciones` | `finanzas` / `contabilidad` |
| `flujo_caja` | Flujo de Caja Operativo | `COP` | `Utilidad Neta + Depreciación y Amortización` | `finanzas` / `contabilidad` |
| `capital_trabajo` | Capital de Trabajo Neto | `COP` | `Activo Corriente (11*-14*) - Pasivo Corriente (21*-25*)` | `contabilidad` |
| `razon_corriente` | Razón Corriente | `x` | `Activo Corriente / Pasivo Corriente` | `contabilidad` |
| `prueba_acida` | Prueba Ácida | `x` | `(Activo Corriente - Inventarios 14*) / Pasivo Corriente` | `contabilidad` |
| `endeudamiento` | Nivel de Endeudamiento (%) | `%` | `(Total Pasivo 2* / Total Activo 1*) * 100` | `contabilidad` |
| `roa` | Retorno sobre Activos (ROA) | `%` | `(Utilidad Neta / Total Activo 1*) * 100` | `finanzas` + `contabilidad` |
| `roe` | Retorno sobre Patrimonio (ROE) | `%` | `(Utilidad Neta / Total Patrimonio 3*) * 100` | `finanzas` + `contabilidad` |
| `dso` | Días de Cartera (DSO) | `días` | `(Cuentas por Cobrar 13* / Ingresos) * 365` | `finanzas` + `contabilidad` |
| `dpo` | Días de Proveedores (DPO) | `días` | `(Cuentas por Pagar 22* / Costos) * 365` | `finanzas` + `contabilidad` |
| `ciclo_conversion` | Ciclo de Conversión de Efectivo | `días` | `DSO + DIO - DPO` | `finanzas` + `contabilidad` |
| `punto_equilibrio` | Punto de Equilibrio en Ventas | `COP` | `Gastos Fijos / (Margen Bruto / 100)` | `finanzas` |
| `variacion_presupuesto` | Variación vs Presupuesto (%) | `%` | `((Real - Presupuesto) / Presupuesto) * 100` | `finanzas` (`presupuesto_cop`) |

## 2. Contabilidad (6 KPIs)

| ID | Nombre | Unidad | Descripción / Regla | Marca Especial |
|---|---|---|---|---|
| `balance_prueba` | Balance de Prueba (Débitos vs Créditos) | `COP` | Suma agregada de movimientos por clase PUC `1–7` | Verificación partida doble |
| `cuadre_contable` | Cuadre Contable (Partida Doble) | `COP` | `SUM(debito_cop) - SUM(credito_cop)` + verificación `Activo = Pasivo + Patrimonio` | Tolerancia `<= $0.01 COP` |
| `conciliaciones` | Conciliación de Cuentas de Control | `%` | Porcentaje de asientos cuadrados en cuentas `11xx`, `13xx`, `22xx` | Control interno |
| `antiguedad_cartera` | Antigüedad de Cartera (CxC) | `COP` | Tramos `0-30`, `31-60`, `61-90`, `>90` días sobre cuenta `13*` | Aging cartera |
| `antiguedad_proveedores` | Antigüedad de Proveedores (CxP) | `COP` | Tramos `0-30`, `31-60`, `61-90`, `>90` días sobre cuenta `22*` | Aging proveedores |
| `iva_retenciones_estimacion` | Estimación de IVA y Retenciones | `COP` | IVA `2408*` + Retenciones `2365*` vs Anticipos `1355*` | **`is_estimate=True` (ESTIMACIÓN)** |

## 3. Talento Humano (8 KPIs · Privacidad `n >= 5`)

| ID | Nombre | Unidad | Privacidad / Regla |
|---|---|---|---|
| `headcount` | Headcount Activo | `personas` | Desglose por área suprime grupos con `n < 5` |
| `rotacion_personal` | Tasa de Rotación (%) | `%` | Desglose voluntaria/involuntaria; bloquea si muestra total `< 5` |
| `ausentismo` | Tasa de Ausentismo (%) | `%` | Sobre `Headcount * 22 días hábiles * períodos`; mínimo `n >= 5` |
| `costo_nomina` | Costo Total de Nómina y Carga | `COP` | **`is_estimate=True` (ESTIMACIÓN)** (+51.85% ref. Colombia); desglose enmascarado salvo `rrhh`/`owner` |
| `antiguedad_promedio` | Antigüedad Promedio | `meses` | `AVG((fecha_corte - fecha_ingreso) / 30.4375)` |
| `tiempo_contratacion` | Tiempo de Contratación | `días` | `AVG(fecha_ingreso - fecha_requisicion)` (`no_calculable` si falta requisición) |
| `productividad_empleado` | Productividad por Empleado | `COP/persona` | `Ingresos Operacionales / Headcount Activo` |
| `distribucion_salarial` | Distribución Salarial Agregada | `COP` | Exige `n >= 5`; `viewer` bloqueado; `gerencia`/`analista` solo ven media/mediana global; `rrhh`/`owner` ven P25/P75 y áreas `>= 5` |
