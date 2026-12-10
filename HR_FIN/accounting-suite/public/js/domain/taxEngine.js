/**
 * Colombian Tax Calculation Strategies (GoF Strategy Pattern + Factory Method).
 * Exact integer-cents arithmetic aligned with AgroStatsApp/src/finance/tax_engine.py.
 */

import { mulRateCents } from "./money.js";

export class StandardVatTaxStrategy {
  calculate({ subtotalCents, ivaRate = 0.19, retefuenteRate = 0, reteicaRate = 0 }) {
    if (!Number.isInteger(subtotalCents) || subtotalCents < 0) {
      throw new Error("El subtotal en centavos debe ser un entero no negativo.");
    }
    const ivaCents = mulRateCents(subtotalCents, ivaRate);
    const retefuenteCents = mulRateCents(subtotalCents, retefuenteRate);
    const reteicaCents = mulRateCents(subtotalCents, reteicaRate);
    const totalReceivableCents = subtotalCents + ivaCents - retefuenteCents - reteicaCents;

    return Object.freeze({
      subtotalCents,
      ivaRate: Number(ivaRate),
      ivaCents,
      retefuenteRate: Number(retefuenteRate),
      retefuenteCents,
      reteicaRate: Number(reteicaRate),
      reteicaCents,
      grossInvoiceCents: subtotalCents + ivaCents,
      totalReceivableCents,
    });
  }
}

export class ExemptTaxStrategy {
  calculate({ subtotalCents }) {
    if (!Number.isInteger(subtotalCents) || subtotalCents < 0) {
      throw new Error("El subtotal en centavos debe ser un entero no negativo.");
    }
    return Object.freeze({
      subtotalCents,
      ivaRate: 0,
      ivaCents: 0,
      retefuenteRate: 0,
      retefuenteCents: 0,
      reteicaRate: 0,
      reteicaCents: 0,
      grossInvoiceCents: subtotalCents,
      totalReceivableCents: subtotalCents,
    });
  }
}

export function resolveTaxStrategy(taxRegime) {
  const normalized = String(taxRegime || "").trim().toLowerCase();
  if (normalized === "no_responsable_iva" || normalized === "exento" || normalized === "exterior") {
    return new ExemptTaxStrategy();
  }
  return new StandardVatTaxStrategy();
}
