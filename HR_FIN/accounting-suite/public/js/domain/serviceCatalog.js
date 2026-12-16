/**
 * Official DagroBI B2B Service Catalog & Pricing Matrix (COP).
 * Source of truth: Base/prices/README.md (S1..S5 + Suite DagroBI SaaS + DataMaster-AI).
 */

export const DAGROBI_COMPANY_INFO = Object.freeze({
  brandName: "DagroBI · StatsFirm Colombia",
  nit: "901.452.880-1",
  email: "contacto@dagrobi.com",
  website: "https://dagrobi.com",
  city: "Bogotá D.C., Colombia",
  regime: "Responsable de IVA · Régimen Ordinario",
});

export const DAGROBI_SERVICES = Object.freeze([
  // S1 — Ingeniería de Procesos (BPMN 2.0) (-50% tarifa vigente)
  { code: "S1-EXP", family: "S1", tier: "Express", name: "S1 · Ingeniería de Procesos BPMN 2.0 (Express)", priceCop: 950000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S1-STD", family: "S1", tier: "Estándar", name: "S1 · Ingeniería de Procesos BPMN 2.0 (Estándar)", priceCop: 2250000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S1-CRP", family: "S1", tier: "Corporativo", name: "S1 · Ingeniería de Procesos BPMN 2.0 (Corporativo)", priceCop: 4450000, pucRevenueCode: "415505", bundleEligible: true },
  // S2 — Ciencia de Datos (ML & Simplex) (-50% tarifa vigente)
  { code: "S2-EXP", family: "S2", tier: "Express", name: "S2 · Ciencia de Datos ML & Simplex (Express)", priceCop: 1450000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S2-STD", family: "S2", tier: "Estándar", name: "S2 · Ciencia de Datos ML & Simplex (Estándar)", priceCop: 2950000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S2-CRP", family: "S2", tier: "Corporativo", name: "S2 · Ciencia de Datos ML & Simplex (Corporativo)", priceCop: 6250000, pucRevenueCode: "415505", bundleEligible: true },
  // S3 — Analítica y BI de Mercado Nacional (-50% tarifa vigente)
  { code: "S3-EXP", family: "S3", tier: "Express", name: "S3 · Analítica y BI Mercado Nacional (Express)", priceCop: 950000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S3-STD", family: "S3", tier: "Estándar", name: "S3 · Analítica y BI Mercado Nacional (Estándar)", priceCop: 2100000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S3-CRP", family: "S3", tier: "Corporativo", name: "S3 · Analítica y BI Mercado Nacional (Corporativo)", priceCop: 4250000, pucRevenueCode: "415505", bundleEligible: true },
  // S4 — Curaduría y Calidad DAMA-DMBOK 2 (-50% tarifa vigente)
  { code: "S4-EXP", family: "S4", tier: "Express", name: "S4 · Curaduría y Calidad DAMA-DMBOK 2 (Express)", priceCop: 1100000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S4-STD", family: "S4", tier: "Estándar", name: "S4 · Curaduría y Calidad DAMA-DMBOK 2 (Estándar)", priceCop: 2400000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S4-CRP", family: "S4", tier: "Corporativo", name: "S4 · Curaduría y Calidad DAMA-DMBOK 2 (Corporativo)", priceCop: 4750000, pucRevenueCode: "415505", bundleEligible: true },
  // S5 — FinOps y Eficiencia Operativa (-50% tarifa vigente)
  { code: "S5-EXP", family: "S5", tier: "Express", name: "S5 · FinOps y Eficiencia Operativa (Express)", priceCop: 1200000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S5-STD", family: "S5", tier: "Estándar", name: "S5 · FinOps y Eficiencia Operativa (Estándar)", priceCop: 2600000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "S5-CRP", family: "S5", tier: "Corporativo", name: "S5 · FinOps y Eficiencia Operativa (Corporativo)", priceCop: 4950000, pucRevenueCode: "415505", bundleEligible: true },
  // Suscripciones SaaS & Agente IA (-50% tarifa vigente)
  { code: "SAAS-PRO", family: "SAAS", tier: "Mensual", name: "Suite Analítica DagroBI SaaS (Suscripción Mensual)", priceCop: 600000, pucRevenueCode: "413505", bundleEligible: false },
  { code: "SAAS-ENT", family: "SAAS", tier: "Corporativo", name: "Suite Analítica DagroBI SaaS (Licencia Corporativa Mensual)", priceCop: 1400000, pucRevenueCode: "413505", bundleEligible: false },
  { code: "AI-DM", family: "AI", tier: "Mensual", name: "Licenciamiento Agente DataMaster-AI (Mensual)", priceCop: 475000, pucRevenueCode: "415510", bundleEligible: false },
]);

export function findServiceByCode(code) {
  return DAGROBI_SERVICES.find((svc) => svc.code === code) ?? null;
}
