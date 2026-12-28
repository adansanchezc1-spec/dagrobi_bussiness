/**
 * Annual IVA Responsibility Threshold Policy (SRP · Business Rule Policy).
 *
 * Corporate fiscal rule:
 *   - Entity is currently NO RESPONSABLE DE IVA (IVA = 0%).
 *   - IVA (19%) cost/charge is ONLY activated when accumulated annual net profit
 *     without taxes exceeds $54.000.000 COP.
 *   - Standard withholding structure on invoiced services: 11% total
 *     (10% ReteFuente + 1% ReteICA), added to the invoice upon emission while
 *     tracking internal net retained value ("lo que nos queda sin impuestos")
 *     strictly outside the client invoice.
 */

export const ANNUAL_IVA_PROFIT_THRESHOLD_COP = 54_000_000;
export const ANNUAL_IVA_PROFIT_THRESHOLD_CENTS = ANNUAL_IVA_PROFIT_THRESHOLD_COP * 100;

export const DEFAULT_RETEFUENTE_RATE = 0.10;
export const DEFAULT_RETEICA_RATE = 0.01;
export const DEFAULT_RETENTION_SURCHARGE_RATE = 0.11;
export const STANDARD_IVA_RATE = 0.19;

/**
 * Evaluates whether the organization has exceeded the $54.000.000 COP
 * annual tax-free net profit threshold that activates IVA responsibility.
 *
 * @param {{ annualNetProfitWithoutTaxCents: number, thresholdCents?: number }} params
 */
export function evaluateAnnualIvaStatus({
  annualNetProfitWithoutTaxCents = 0,
  thresholdCents = ANNUAL_IVA_PROFIT_THRESHOLD_CENTS,
} = {}) {
  const profitCents = Math.max(0, Math.round(Number(annualNetProfitWithoutTaxCents) || 0));
  const limitCents = Math.max(1, Math.round(Number(thresholdCents) || ANNUAL_IVA_PROFIT_THRESHOLD_CENTS));

  const isIvaResponsible = profitCents > limitCents;
  const remainingBeforeIvaCents = Math.max(0, limitCents - profitCents);
  const usageRatio = profitCents / limitCents;
  const usagePercent = Math.min(100, Math.round(usageRatio * 1000) / 10);

  let alertLevel = "OK";
  if (isIvaResponsible) {
    alertLevel = "EXCEEDED_IVA_ACTIVE";
  } else if (usageRatio >= 0.95) {
    alertLevel = "CRITICAL_95";
  } else if (usageRatio >= 0.8) {
    alertLevel = "WARNING_80";
  }

  return Object.freeze({
    annualNetProfitWithoutTaxCents: profitCents,
    thresholdCents: limitCents,
    isIvaResponsible,
    applicableIvaRate: isIvaResponsible ? STANDARD_IVA_RATE : 0,
    remainingBeforeIvaCents,
    usageRatio,
    usagePercent,
    alertLevel,
    regimeLabel: isIvaResponsible
      ? "Responsable de IVA (Umbral > $54M superado)"
      : "No Responsable de IVA (Beneficio anual sin impuestos ≤ $54M)",
    invoiceLegalLegend: isIvaResponsible
      ? "Responsable de IVA — Tarifa General 19% (Art. 468 E.T.)."
      : "No Responsable de IVA (Art. 437 Par. 3 E.T. · Beneficio anual sin impuestos ≤ $54.000.000 COP).",
  });
}
