/**
 * Official StatsolBI & DagroBI B2B Service Catalog & Pricing Matrix (COP).
 * Source of truth: Base/prices/README.md (tarifas base netas sin impuestos;
 * al emitir factura el motor tributario aplica +11% por retenciones:
 * 10% ReteFuente + 1% ReteICA, y 0% IVA hasta superar $54M de beneficio anual sin impuestos).
 *
 * Every service carries an explicit unit prefix ([STATSOLBI] or [DAGROBI])
 * and billingType ("ONE_TIME" for development/consulting S1-S6, "MONTHLY" for recurring SaaS/AI).
 */

export const BRAND_UNITS = Object.freeze({
  STATSOLBI: { key: "STATSOLBI", prefix: "[STATSOLBI]", label: "StatsolBI (Datos, BI y Software)" },
  DAGROBI: { key: "DAGROBI", prefix: "[DAGROBI]", label: "DagroBI (Plataforma & Analítica Agro)" },
});

export const BILLING_TYPES = Object.freeze({
  ONE_TIME: "ONE_TIME",
  MONTHLY: "MONTHLY",
});

export const DAGROBI_COMPANY_INFO = Object.freeze({
  brandName: "StatsolBI & DagroBI",
  tagline: "Datos, BI y software que resuelven",
  nit: "1019606600-1",
  email: "contacto@dagrobi.com",
  website: "https://dagrobi.com · https://statsolbi.com",
  city: "Bogotá D.C., Colombia",
  regime: "No Responsable de IVA (Beneficio anual sin impuestos ≤ $54.000.000 COP)",
  logoAsset: "./assets/statsolbi-symbol.png",
  dagrobiLogoAsset: "./assets/dagrobi-isotipo.png",
});

export const WOMPI_PAYMENT_INFO = Object.freeze({
  provider: "Wompi Bancolombia",
  checkoutUrl: "https://checkout.wompi.co/l/VPOS_RzGW6s",
  qrAsset: "./assets/wompi-qr-pago.png",
  methodsLabel: "PSE · Tarjeta Crédito/Débito · Nequi · Bancolombia",
});

export function normalizeBrandKey(brandKey) {
  const upper = String(brandKey || "").trim().toUpperCase();
  if (upper === "STATSFIRMCO" || upper === "STATSOLBI") return "STATSOLBI";
  return "DAGROBI";
}

export function formatServiceNameWithBrand(brandKey, rawName) {
  const normalized = normalizeBrandKey(brandKey);
  const unit = BRAND_UNITS[normalized] || BRAND_UNITS.DAGROBI;
  const clean = String(rawName || "")
    .trim()
    .replace(/^\[(DAGROBI|STATSFIRMCO|STATSOLBI)\]\s*/i, "");
  return `${unit.prefix} ${clean}`;
}

export const DAGROBI_SERVICES = Object.freeze([
  // [STATSOLBI] S1 — Ingeniería de Procesos (BPMN 2.0) — PAGO ÚNICO (Base Neta)
  { code: "SB-S1-EXP", brand: "STATSOLBI", family: "S1", tier: "Express", billingType: "ONE_TIME", name: "[STATSOLBI] S1 · Ingeniería de Procesos BPMN 2.0 (Express)", priceCop: 950000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S1-STD", brand: "STATSOLBI", family: "S1", tier: "Estándar", billingType: "ONE_TIME", name: "[STATSOLBI] S1 · Ingeniería de Procesos BPMN 2.0 (Estándar)", priceCop: 2250000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S1-CRP", brand: "STATSOLBI", family: "S1", tier: "Corporativo", billingType: "ONE_TIME", name: "[STATSOLBI] S1 · Ingeniería de Procesos BPMN 2.0 (Corporativo)", priceCop: 4450000, pucRevenueCode: "415505", bundleEligible: true },
  // [STATSOLBI] S2 — Ciencia de Datos (ML & Simplex) — PAGO ÚNICO (Base Neta)
  { code: "SB-S2-EXP", brand: "STATSOLBI", family: "S2", tier: "Express", billingType: "ONE_TIME", name: "[STATSOLBI] S2 · Ciencia de Datos ML & Simplex (Express)", priceCop: 1450000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S2-STD", brand: "STATSOLBI", family: "S2", tier: "Estándar", billingType: "ONE_TIME", name: "[STATSOLBI] S2 · Ciencia de Datos ML & Simplex (Estándar)", priceCop: 2950000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S2-CRP", brand: "STATSOLBI", family: "S2", tier: "Corporativo", billingType: "ONE_TIME", name: "[STATSOLBI] S2 · Ciencia de Datos ML & Simplex (Corporativo)", priceCop: 6250000, pucRevenueCode: "415505", bundleEligible: true },
  // [DAGROBI] S3 — Analítica y BI de Mercado Nacional — PAGO ÚNICO (Base Neta)
  { code: "DG-S3-EXP", brand: "DAGROBI", family: "S3", tier: "Express", billingType: "ONE_TIME", name: "[DAGROBI] S3 · Analítica y BI Mercado Nacional (Express)", priceCop: 950000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "DG-S3-STD", brand: "DAGROBI", family: "S3", tier: "Estándar", billingType: "ONE_TIME", name: "[DAGROBI] S3 · Analítica y BI Mercado Nacional (Estándar)", priceCop: 2100000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "DG-S3-CRP", brand: "DAGROBI", family: "S3", tier: "Corporativo", billingType: "ONE_TIME", name: "[DAGROBI] S3 · Analítica y BI Mercado Nacional (Corporativo)", priceCop: 4250000, pucRevenueCode: "415505", bundleEligible: true },
  // [STATSOLBI] S4 — Curaduría y Calidad DAMA-DMBOK 2 — PAGO ÚNICO (Base Neta)
  { code: "SB-S4-EXP", brand: "STATSOLBI", family: "S4", tier: "Express", billingType: "ONE_TIME", name: "[STATSOLBI] S4 · Curaduría y Calidad DAMA-DMBOK 2 (Express)", priceCop: 1100000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S4-STD", brand: "STATSOLBI", family: "S4", tier: "Estándar", billingType: "ONE_TIME", name: "[STATSOLBI] S4 · Curaduría y Calidad DAMA-DMBOK 2 (Estándar)", priceCop: 2400000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S4-CRP", brand: "STATSOLBI", family: "S4", tier: "Corporativo", billingType: "ONE_TIME", name: "[STATSOLBI] S4 · Curaduría y Calidad DAMA-DMBOK 2 (Corporativo)", priceCop: 4750000, pucRevenueCode: "415505", bundleEligible: true },
  // [STATSOLBI] S5 — FinOps y Eficiencia Operativa — PAGO ÚNICO (Base Neta)
  { code: "SB-S5-EXP", brand: "STATSOLBI", family: "S5", tier: "Express", billingType: "ONE_TIME", name: "[STATSOLBI] S5 · FinOps y Eficiencia Operativa (Express)", priceCop: 1200000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S5-STD", brand: "STATSOLBI", family: "S5", tier: "Estándar", billingType: "ONE_TIME", name: "[STATSOLBI] S5 · FinOps y Eficiencia Operativa (Estándar)", priceCop: 2600000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S5-CRP", brand: "STATSOLBI", family: "S5", tier: "Corporativo", billingType: "ONE_TIME", name: "[STATSOLBI] S5 · FinOps y Eficiencia Operativa (Corporativo)", priceCop: 4950000, pucRevenueCode: "415505", bundleEligible: true },
  // [STATSOLBI] S6 — Ingeniería de Software — PAGO ÚNICO (Base Neta)
  { code: "SB-S6-EXP", brand: "STATSOLBI", family: "S6", tier: "Express", billingType: "ONE_TIME", name: "[STATSOLBI] S6 · Ingeniería de Software (Express)", priceCop: 2000000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S6-STD", brand: "STATSOLBI", family: "S6", tier: "Estándar", billingType: "ONE_TIME", name: "[STATSOLBI] S6 · Ingeniería de Software (Estándar)", priceCop: 4000000, pucRevenueCode: "415505", bundleEligible: true },
  { code: "SB-S6-CRP", brand: "STATSOLBI", family: "S6", tier: "Corporativo", billingType: "ONE_TIME", name: "[STATSOLBI] S6 · Ingeniería de Software (Corporativo)", priceCop: 10000000, pucRevenueCode: "415505", bundleEligible: true },
  // [DAGROBI] Suscripciones SaaS & Agente IA — MENSUAL RECURRENTE
  { code: "DG-SAAS-PRO", brand: "DAGROBI", family: "SAAS", tier: "Mensual", billingType: "MONTHLY", name: "[DAGROBI] Suite Analítica DagroBI SaaS (Suscripción Mensual)", priceCop: 600000, pucRevenueCode: "413505", bundleEligible: false },
  { code: "DG-SAAS-ENT", brand: "DAGROBI", family: "SAAS", tier: "Corporativo", billingType: "MONTHLY", name: "[DAGROBI] Suite Analítica DagroBI SaaS (Licencia Corporativa Mensual)", priceCop: 1400000, pucRevenueCode: "413505", bundleEligible: false },
  { code: "DG-AI-DM", brand: "DAGROBI", family: "AI", tier: "Mensual", billingType: "MONTHLY", name: "[DAGROBI] Licenciamiento Agente DataMaster-AI (Mensual)", priceCop: 475000, pucRevenueCode: "415510", bundleEligible: false },
]);

export function findServiceByCode(code, extraServices = []) {
  const all = [...DAGROBI_SERVICES, ...extraServices];
  const raw = String(code || "").trim().toUpperCase();
  const migrated = raw.startsWith("SF-") ? `SB-${raw.slice(3)}` : raw;
  return (
    all.find((svc) => svc.code === raw || svc.code === migrated) ??
    all.find((svc) => svc.code.endsWith(`-${raw}`) || svc.code.endsWith(`-${migrated}`)) ??
    null
  );
}
