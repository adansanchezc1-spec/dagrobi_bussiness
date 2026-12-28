/**
 * Plan Único de Cuentas (PUC Colombia — Decreto 2650 / NIIF PyMEs) for DagroBI SaaS & Consulting.
 * Synchronized with AgroStatsApp/src/finance/seed_puc.py.
 */

export const COLOMBIA_PUC_ACCOUNTS = Object.freeze([
  // 1 · ACTIVO
  { code: "1", name: "ACTIVO", accountClass: "ACTIVO", nature: "DEBIT", parentCode: null },
  { code: "11", name: "DISPONIBLE", accountClass: "ACTIVO", nature: "DEBIT", parentCode: "1" },
  { code: "110505", name: "Caja General", accountClass: "ACTIVO", nature: "DEBIT", parentCode: "11" },
  { code: "111005", name: "Bancos Moneda Nacional", accountClass: "ACTIVO", nature: "DEBIT", parentCode: "11" },
  { code: "13", name: "DEUDORES", accountClass: "ACTIVO", nature: "DEBIT", parentCode: "1" },
  { code: "130505", name: "Clientes Nacionales B2B", accountClass: "ACTIVO", nature: "DEBIT", parentCode: "13" },
  { code: "135515", name: "Anticipo Retención en la Fuente", accountClass: "ACTIVO", nature: "DEBIT", parentCode: "13" },
  { code: "135518", name: "Anticipo Impuesto Industria y Comercio (ReteICA)", accountClass: "ACTIVO", nature: "DEBIT", parentCode: "13" },
  // 2 · PASIVO
  { code: "2", name: "PASIVO", accountClass: "PASIVO", nature: "CREDIT", parentCode: null },
  { code: "22", name: "PROVEEDORES", accountClass: "PASIVO", nature: "CREDIT", parentCode: "2" },
  { code: "220505", name: "Proveedores Nacionales", accountClass: "PASIVO", nature: "CREDIT", parentCode: "22" },
  { code: "23", name: "CUENTAS POR PAGAR", accountClass: "PASIVO", nature: "CREDIT", parentCode: "2" },
  { code: "233550", name: "Servicios Públicos, Cloud y Telecomunicaciones", accountClass: "PASIVO", nature: "CREDIT", parentCode: "23" },
  { code: "236540", name: "Retención en la Fuente por Pagar (10%)", accountClass: "PASIVO", nature: "CREDIT", parentCode: "23" },
  { code: "236805", name: "ReteICA por Pagar (1%)", accountClass: "PASIVO", nature: "CREDIT", parentCode: "23" },
  { code: "24", name: "IMPUESTOS, GRAVÁMENES Y TASAS", accountClass: "PASIVO", nature: "CREDIT", parentCode: "2" },
  { code: "240801", name: "IVA Generado por Ventas (19%)", accountClass: "PASIVO", nature: "CREDIT", parentCode: "24" },
  { code: "240802", name: "IVA Descontable en Compras", accountClass: "PASIVO", nature: "DEBIT", parentCode: "24" },
  // 3 · PATRIMONIO
  { code: "3", name: "PATRIMONIO", accountClass: "PATRIMONIO", nature: "CREDIT", parentCode: null },
  { code: "310505", name: "Capital Suscrito y Pagado", accountClass: "PATRIMONIO", nature: "CREDIT", parentCode: "3" },
  { code: "360505", name: "Utilidad del Ejercicio", accountClass: "PATRIMONIO", nature: "CREDIT", parentCode: "3" },
  // 4 · INGRESOS
  { code: "4", name: "INGRESOS", accountClass: "INGRESO", nature: "CREDIT", parentCode: null },
  { code: "41", name: "INGRESOS OPERACIONALES", accountClass: "INGRESO", nature: "CREDIT", parentCode: "4" },
  { code: "413505", name: "Ingresos Suscripciones SaaS Suite DagroBI", accountClass: "INGRESO", nature: "CREDIT", parentCode: "41" },
  { code: "415505", name: "Ingresos Consultoría Ciencia de Datos y BPMN", accountClass: "INGRESO", nature: "CREDIT", parentCode: "41" },
  { code: "415510", name: "Ingresos Licenciamiento Agente DataMaster-AI", accountClass: "INGRESO", nature: "CREDIT", parentCode: "41" },
  // 5 · GASTOS
  { code: "5", name: "GASTOS", accountClass: "GASTO", nature: "DEBIT", parentCode: null },
  { code: "51", name: "GASTOS OPERACIONALES DE ADMINISTRACIÓN", accountClass: "GASTO", nature: "DEBIT", parentCode: "5" },
  { code: "510506", name: "Sueldos y Honorarios Equipo Ingeniería", accountClass: "GASTO", nature: "DEBIT", parentCode: "51" },
  { code: "511025", name: "Asesoría Contable, Legal y Tributaria", accountClass: "GASTO", nature: "DEBIT", parentCode: "51" },
  { code: "513505", name: "Infraestructura Cloud (Google Cloud / Databricks)", accountClass: "GASTO", nature: "DEBIT", parentCode: "51" },
  { code: "513595", name: "Licencias Software y Herramientas SaaS", accountClass: "GASTO", nature: "DEBIT", parentCode: "51" },
  { code: "519530", name: "Mercadeo Digital y Pauta B2B", accountClass: "GASTO", nature: "DEBIT", parentCode: "51" },
  { code: "530505", name: "Gastos Bancarios y Comisiones Pasarela", accountClass: "GASTO", nature: "DEBIT", parentCode: "5" },
  // 6 · COSTOS
  { code: "6", name: "COSTOS", accountClass: "COSTO", nature: "DEBIT", parentCode: null },
  { code: "613505", name: "Costos Directos de Cómputo y Consultoría", accountClass: "COSTO", nature: "DEBIT", parentCode: "6" },
]);

export function isAuxiliaryAccount(code) {
  return String(code).length >= 6;
}
