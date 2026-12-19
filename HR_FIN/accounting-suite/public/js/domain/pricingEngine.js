/**
 * Progressive Multi-Service Bundle Discount Engine (Information Expert - GRASP).
 * Rules from Base/prices/README.md (S6 Ingeniería de Software se suma como familia elegible):
 *   2 distinct S1-S6 services -> -12%
 *   3 distinct S1-S6 services -> -20%
 *   4 distinct S1-S6 services -> -28%
 *   5 or more distinct S1-S6 services -> -35% (tope)
 */

import { mulRateCents, toCents } from "./money.js";

const BUNDLE_DISCOUNT_BY_COUNT = Object.freeze({
  1: 0,
  2: 0.12,
  3: 0.20,
  4: 0.28,
  5: 0.35,
});

export function getBundleDiscountRate(distinctEligibleFamiliesCount) {
  if (distinctEligibleFamiliesCount <= 1) return 0;
  if (distinctEligibleFamiliesCount >= 5) return 0.35;
  return BUNDLE_DISCOUNT_BY_COUNT[distinctEligibleFamiliesCount] ?? 0;
}

/**
 * Computes line subtotals, automatic bundle discount, and net subtotal in integer cents.
 * @param {Array<{serviceCode:string, family:string, description:string, quantity:number, unitPriceCop:number, pucRevenueCode:string, bundleEligible?:boolean}>} items
 * @param {boolean} autoBundleDiscount
 */
export function priceInvoiceItems(items, autoBundleDiscount = true) {
  if (!Array.isArray(items) || items.length === 0) {
    throw new Error("La factura debe contener al menos un servicio o ítem.");
  }

  const eligibleFamilies = new Set(
    items
      .filter((it) => it.bundleEligible && /^S[1-6]$/.test(String(it.family || "")))
      .map((it) => it.family)
  );
  const bundleRate = autoBundleDiscount ? getBundleDiscountRate(eligibleFamilies.size) : 0;

  let grossCents = 0;
  let totalDiscountCents = 0;

  const pricedItems = items.map((item) => {
    const qty = Number(item.quantity);
    if (!Number.isFinite(qty) || qty <= 0) {
      throw new Error(`Cantidad inválida para ${item.description}`);
    }
    const unitCents = toCents(item.unitPriceCop);
    if (unitCents < 0) {
      throw new Error(`Precio unitario negativo en ${item.description}`);
    }
    const lineGrossCents = Math.round(unitCents * qty);
    const appliesBundle = Boolean(item.bundleEligible && bundleRate > 0);
    const lineDiscountRate = appliesBundle ? bundleRate : 0;
    const lineDiscountCents = mulRateCents(lineGrossCents, lineDiscountRate);
    const lineNetCents = lineGrossCents - lineDiscountCents;

    grossCents += lineGrossCents;
    totalDiscountCents += lineDiscountCents;

    return {
      ...item,
      quantity: qty,
      unitPriceCents: unitCents,
      grossCents: lineGrossCents,
      discountRate: lineDiscountRate,
      discountCents: lineDiscountCents,
      netSubtotalCents: lineNetCents,
      pucRevenueCode: item.pucRevenueCode || "415505",
    };
  });

  return {
    items: pricedItems,
    eligibleServiceCount: eligibleFamilies.size,
    bundleDiscountRate: bundleRate,
    grossCents,
    discountCents: totalDiscountCents,
    subtotalCents: grossCents - totalDiscountCents,
  };
}
