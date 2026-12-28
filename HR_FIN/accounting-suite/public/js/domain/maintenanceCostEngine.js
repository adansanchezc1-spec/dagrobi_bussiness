/**
 * Deployed App Maintenance Cost Engine (GRASP Information Expert + SRP).
 * Computes editable monthly operational costs for deployed applications,
 * net margin vs. client maintenance fee, and PUC cost classification.
 */

import { toCents } from "./money.js";

export const MAINTENANCE_COST_RUBROS = Object.freeze([
  { key: "cloudCop", label: "Infraestructura Cloud (Cloud Run / SQL / Storage)", pucCode: "513505" },
  { key: "domainSslCop", label: "Dominio, DNS y SSL", pucCode: "513535" },
  { key: "apisLlmCop", label: "APIs / LLM / Tokens (DeepSeek, Databricks, Supabase)", pucCode: "513505" },
  { key: "supportHoursCop", label: "Soporte, Monitoreo y Horas de Mantenimiento", pucCode: "511095" },
  { key: "thirdPartyLicensesCop", label: "Licencias de Terceros (Jira, Linear, Correo)", pucCode: "512095" },
  { key: "otherCop", label: "Otros Costos de Operación / Contingencia", pucCode: "519595" },
]);

function validateNonNegativeCop(value, label) {
  const num = Number(value ?? 0);
  if (!Number.isFinite(num) || num < 0) {
    throw new Error(`El rubro "${label}" debe ser un número mayor o igual a cero.`);
  }
  return toCents(num);
}

/**
 * Computes monthly cost totals and net margin in integer cents.
 */
export function computeMaintenanceCostSummary({
  appName,
  unit = "DAGROBI",
  period = "",
  cloudCop = 0,
  domainSslCop = 0,
  apisLlmCop = 0,
  supportHoursCop = 0,
  thirdPartyLicensesCop = 0,
  otherCop = 0,
  clientFeeCop = 0,
}) {
  const cleanName = String(appName || "").trim();
  if (!cleanName) {
    throw new Error("Debes especificar el nombre de la aplicación desplegada.");
  }
  const rawUnit = String(unit || "DAGROBI").toUpperCase();
  const cleanUnit = rawUnit === "STATSOLBI" || rawUnit === "STATSFIRMCO" ? "STATSOLBI" : "DAGROBI";

  const breakdown = {
    cloudCents: validateNonNegativeCop(cloudCop, "Infraestructura Cloud"),
    domainSslCents: validateNonNegativeCop(domainSslCop, "Dominio, DNS y SSL"),
    apisLlmCents: validateNonNegativeCop(apisLlmCop, "APIs / LLM / Tokens"),
    supportHoursCents: validateNonNegativeCop(supportHoursCop, "Soporte y Horas"),
    thirdPartyLicensesCents: validateNonNegativeCop(thirdPartyLicensesCop, "Licencias de Terceros"),
    otherCents: validateNonNegativeCop(otherCop, "Otros Costos"),
  };

  const totalCostCents =
    breakdown.cloudCents +
    breakdown.domainSslCents +
    breakdown.apisLlmCents +
    breakdown.supportHoursCents +
    breakdown.thirdPartyLicensesCents +
    breakdown.otherCents;

  const clientFeeCents = validateNonNegativeCop(clientFeeCop, "Tarifa Mantenimiento Cliente");
  const netMarginCents = clientFeeCents - totalCostCents;
  const marginRate = clientFeeCents > 0 ? netMarginCents / clientFeeCents : 0;

  return {
    appName: cleanName,
    unit: cleanUnit,
    period: String(period || new Date().toISOString().slice(0, 7)),
    ...breakdown,
    totalCostCents,
    clientFeeCents,
    netMarginCents,
    marginRate,
    isProfitable: netMarginCents >= 0,
  };
}
