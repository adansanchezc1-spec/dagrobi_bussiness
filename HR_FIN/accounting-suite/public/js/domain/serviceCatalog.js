/**
 * Official DagroBI & StatsFirmCo B2B Service Catalog & Pricing Matrix (COP).
 * Source of truth: Base/prices/README.md (tarifas STATSFIRMCO +11% vigente; DAGROBI sin cambios).
 * Every service carries an explicit unit prefix: [DAGROBI] or [STATSFIRMCO].
 */

export const BRAND_UNITS = Object.freeze({
  DAGROBI: { key: "DAGROBI", prefix: "[DAGROBI]", label: "DagroBI (Plataforma & Analítica Agro)" },
  STATSFIRMCO: { key: "STATSFIRMCO", prefix: "[STATSFIRMCO]", label: "StatsFirmCo (Consultoría, Datos & Software)" },
});

export const DAGROBI_COMPANY_INFO = Object.freeze({
  brandName: "DagroBI & StatsFirmCo",
  nit: "1019606600-1",
  email: "contacto@dagrobi.com",
  website: "https://dagrobi.com · https://dagrobi.com/statsfirmco",
  city: "Bogotá D.C., Colombia",
  regime: "Responsable de IVA · Régimen Ordinario",
});

export function formatServiceNameWithBrand(brandKey, rawName) {
  const unit = BRAND_UNITS[String(brandKey || "").toUpperCase()] || BRAND_UNITS.DAGROBI;
  const clean = String(rawName || "").trim().replace(/^\[(DAGROBI|STATSFIRMCO)\]\s*/i, "");
  return `${unit.prefix} ${clean}`;
}

export const DAGROBI_SERVICES = Object.freeze([
  // [STATSFIRMCO] S1 — Ingeniería de Procesos (BPMN 2.0) (+11% tarifa vigente)
  { code: "SF-S1-EXP", brand: "STATSFIRMCO", family: "S1", tier: "Express", name: "[STATSFIRMCO] S1 · Ingeniería de Procesos BPMN 2.0 (Express)", priceCop: 1054500, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S1-STD", brand: "STATSFIRMCO", family: "S1", tier: "Estándar", name: "[STATSFIRMCO] S1 · Ingeniería de Procesos BPMN 2.0 (Estándar)", priceCop: 2497500, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S1-CRP", brand: "STATSFIRMCO", family: "S1", tier: "Corporativo", name: "[STATSFIRMCO] S1 · Ingeniería de Procesos BPMN 2.0 (Corporativo)", priceCop: 4939500, pucRevenueCode: "415505", bundleEligible: true },
  // [STATSFIRMCO] S2 — Ciencia de Datos (ML & Simplex) (+11% tarifa vigente)
  { code: "SF-S2-EXP", brand: "STATSFIRMCO", family: "S2", tier: "Express", name: "[STATSFIRMCO] S2 · Ciencia de Datos ML & Simplex (Express)", priceCop: 1609500, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S2-STD", brand: "STATSFIRMCO", family: "S2", tier: "Estándar", name: "[STATSFIRMCO] S2 · Ciencia de Datos ML & Simplex (Estándar)", priceCop: 3274500, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S2-CRP", brand: "STATSFIRMCO", family: "S2", tier: "Corporativo", name: "[STATSFIRMCO] S2 · Ciencia de Datos ML & Simplex (Corporativo)", priceCop: 6937500, pucRevenueCode: "415505", bundleEligible: true },
  // [DAGROBI] S3 — Analítica y BI de Mercado Nacional (-50% tarifa vigente, sin cambios)
  { code: "DG-S3-EXP", brand: "DAGROBI", family: "S3", tier: "Express", name: "[DAGROBI] S3 · Analítica y BI Mercado Nacional (Express)", priceCop: 950000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "DG-S3-STD", brand: "DAGROBI", family: "S3", tier: "Estándar", name: "[DAGROBI] S3 · Analítica y BI Mercado Nacional (Estándar)", priceCop: 2100000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "DG-S3-CRP", brand: "DAGROBI", family: "S3", tier: "Corporativo", name: "[DAGROBI] S3 · Analítica y BI Mercado Nacional (Corporativo)", priceCop: 4250000, pucRevenueCode: "415505", bundleEligible: true },
  // [STATSFIRMCO] S4 — Curaduría y Calidad DAMA-DMBOK 2 (+11% tarifa vigente)
  { code: "SF-S4-EXP", brand: "STATSFIRMCO", family: "S4", tier: "Express", name: "[STATSFIRMCO] S4 · Curaduría y Calidad DAMA-DMBOK 2 (Express)", priceCop: 1221000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S4-STD", brand: "STATSFIRMCO", family: "S4", tier: "Estándar", name: "[STATSFIRMCO] S4 · Curaduría y Calidad DAMA-DMBOK 2 (Estándar)", priceCop: 2664000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S4-CRP", brand: "STATSFIRMCO", family: "S4", tier: "Corporativo", name: "[STATSFIRMCO] S4 · Curaduría y Calidad DAMA-DMBOK 2 (Corporativo)", priceCop: 5272500, pucRevenueCode: "415505", bundleEligible: true },
  // [STATSFIRMCO] S5 — FinOps y Eficiencia Operativa (+11% tarifa vigente)
  { code: "SF-S5-EXP", brand: "STATSFIRMCO", family: "S5", tier: "Express", name: "[STATSFIRMCO] S5 · FinOps y Eficiencia Operativa (Express)", priceCop: 1332000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S5-STD", brand: "STATSFIRMCO", family: "S5", tier: "Estándar", name: "[STATSFIRMCO] S5 · FinOps y Eficiencia Operativa (Estándar)", priceCop: 2886000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S5-CRP", brand: "STATSFIRMCO", family: "S5", tier: "Corporativo", name: "[STATSFIRMCO] S5 · FinOps y Eficiencia Operativa (Corporativo)", priceCop: 5494500, pucRevenueCode: "415505", bundleEligible: true },
  // [STATSFIRMCO] S6 — Ingeniería de Software (+11% tarifa vigente)
  { code: "SF-S6-EXP", brand: "STATSFIRMCO", family: "S6", tier: "Express", name: "[STATSFIRMCO] S6 · Ingeniería de Software (Express)", priceCop: 2220000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S6-STD", brand: "STATSFIRMCO", family: "S6", tier: "Estándar", name: "[STATSFIRMCO] S6 · Ingeniería de Software (Estándar)", priceCop: 4440000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SF-S6-CRP", brand: "STATSFIRMCO", family: "S6", tier: "Corporativo", name: "[STATSFIRMCO] S6 · Ingeniería de Software (Corporativo)", priceCop: 11100000, pucRevenueCode: "415505", bundleEligible: true },
  // [DAGROBI] Suscripciones SaaS & Agente IA (-50% tarifa vigente, sin cambios)
  { code: "DG-SAAS-PRO", brand: "DAGROBI", family: "SAAS", tier: "Mensual", name: "[DAGROBI] Suite Analítica DagroBI SaaS (Suscripción Mensual)", priceCop: 600000, pucRevenueCode: "413505", bundleEligible: false },
  { code: "DG-SAAS-ENT", brand: "DAGROBI", family: "SAAS", tier: "Corporativo", name: "[DAGROBI] Suite Analítica DagroBI SaaS (Licencia Corporativa Mensual)", priceCop: 1400000, pucRevenueCode: "413505", bundleEligible: false },
  { code: "DG-AI-DM", brand: "DAGROBI", family: "AI", tier: "Mensual", name: "[DAGROBI] Licenciamiento Agente DataMaster-AI (Mensual)", priceCop: 475000, pucRevenueCode: "415510", bundleEligible: false },
]);

export function findServiceByCode(code, extraServices = []) {
  const all = [...DAGROBI_SERVICES, ...extraServices];
  return (
    all.find((svc) => svc.code === code) ??
    all.find((svc) => svc.code.endsWith(`-${code}`)) ??
    null
  );
}
