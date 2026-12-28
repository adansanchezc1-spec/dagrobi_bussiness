/**
 * Colombian Tax & Withholding Calculation Strategies (GoF Strategy Pattern + Factory Method).
 *
 * Billing formula (StatsolBI & DagroBI):
 *   Total Factura = Valor Servicios (base neta) + ReteFuente (10%) + ReteICA (1%) [+ IVA (19% solo si beneficio anual > $54M)]
 *
 * Rules:
 *   1. Services are billed at their exact net value (`subtotalCents`) and taxes/withholdings
 *      are ADDED on top (`+10% ReteFuente` + `+1% ReteICA` = `+11%`).
 *   2. Entity is NO RESPONSABLE DE IVA by default (`IVA = 0%`). IVA (`19%`) is ONLY
 *      added when accumulated annual net profit without taxes exceeds `$54.000.000 COP`.
 *   3. Internal net value ("lo que nos queda sin impuestos") equals `subtotalCents`
 *      and is tracked strictly for internal dashboards / $54M threshold (NOT printed as an internal margin row on the invoice).
 */

import {
  DEFAULT_RETEFUENTE_RATE,
  DEFAULT_RETEICA_RATE,
  STANDARD_IVA_RATE,
} from "./ivaThresholdPolicy.js";
import { mulRateCents } from "./money.js";

function assertValidSubtotal(subtotalCents) {
  if (!Number.isInteger(subtotalCents) || subtotalCents < 0) {
    throw new Error("El subtotal en centavos debe ser un entero no negativo.");
  }
}

/**
 * Default Strategy: NO RESPONSABLE DE IVA (IVA = 0%).
 * Adds +10% ReteFuente and +1% ReteICA (+11% total) on top of the service subtotal.
 */
export class NoResponsableIvaStrategy {
  calculate({
    subtotalCents,
    retefuenteRate = DEFAULT_RETEFUENTE_RATE,
    reteicaRate = DEFAULT_RETEICA_RATE,
  }) {
    assertValidSubtotal(subtotalCents);
    const retefuenteCents = mulRateCents(subtotalCents, retefuenteRate);
    const reteicaCents = mulRateCents(subtotalCents, reteicaRate);
    const totalTaxesCents = retefuenteCents + reteicaCents;
    const totalReceivableCents = subtotalCents + totalTaxesCents;

    return Object.freeze({
      baseSubtotalCents: subtotalCents,
      retentionSurchargeRate: Number(retefuenteRate) + Number(reteicaRate),
      retentionSurchargeCents: totalTaxesCents,
      subtotalCents,
      ivaRate: 0,
      ivaCents: 0,
      retefuenteRate: Number(retefuenteRate),
      retefuenteCents,
      reteicaRate: Number(reteicaRate),
      reteicaCents,
      grossInvoiceCents: totalReceivableCents,
      totalReceivableCents,
      // Internal metric: exact service revenue without taxes ("lo que nos queda sin impuestos")
      internalNetRetainedCents: subtotalCents,
      isIvaResponsible: false,
    });
  }
}

/**
 * Responsable de IVA Strategy: ONLY activated when annual net profit without taxes
 * exceeds $54.000.000 COP. Adds +10% ReteFuente, +1% ReteICA, and +19% IVA to service subtotal.
 */
export class StandardVatTaxStrategy {
  calculate({
    subtotalCents,
    ivaRate = STANDARD_IVA_RATE,
    retefuenteRate = DEFAULT_RETEFUENTE_RATE,
    reteicaRate = DEFAULT_RETEICA_RATE,
  }) {
    assertValidSubtotal(subtotalCents);
    const ivaCents = mulRateCents(subtotalCents, ivaRate);
    const retefuenteCents = mulRateCents(subtotalCents, retefuenteRate);
    const reteicaCents = mulRateCents(subtotalCents, reteicaRate);
    const totalReceivableCents = subtotalCents + retefuenteCents + reteicaCents + ivaCents;

    return Object.freeze({
      baseSubtotalCents: subtotalCents,
      retentionSurchargeRate: Number(retefuenteRate) + Number(reteicaRate),
      retentionSurchargeCents: retefuenteCents + reteicaCents,
      subtotalCents,
      ivaRate: Number(ivaRate),
      ivaCents,
      retefuenteRate: Number(retefuenteRate),
      retefuenteCents,
      reteicaRate: Number(reteicaRate),
      reteicaCents,
      grossInvoiceCents: totalReceivableCents,
      totalReceivableCents,
      // Internal metric: exact service revenue without taxes (excludes retentions & IVA)
      internalNetRetainedCents: subtotalCents,
      isIvaResponsible: true,
    });
  }
}

/**
 * Exempt / Foreign Export Strategy (Art. 481 lit. c ET): 0% IVA, 0% local withholdings.
 */
export class ExemptTaxStrategy {
  calculate({ subtotalCents }) {
    assertValidSubtotal(subtotalCents);
    return Object.freeze({
      baseSubtotalCents: subtotalCents,
      retentionSurchargeRate: 0,
      retentionSurchargeCents: 0,
      subtotalCents,
      ivaRate: 0,
      ivaCents: 0,
      retefuenteRate: 0,
      retefuenteCents: 0,
      reteicaRate: 0,
      reteicaCents: 0,
      grossInvoiceCents: subtotalCents,
      totalReceivableCents: subtotalCents,
      internalNetRetainedCents: subtotalCents,
      isIvaResponsible: false,
    });
  }
}

/**
 * Resolves the appropriate tax strategy combining customer regime and
 * the entity's annual $54M IVA responsibility status.
 *
 * @param {string} taxRegime
 * @param {{ isIvaResponsible?: boolean }} options
 */
export function resolveTaxStrategy(taxRegime, { isIvaResponsible = false } = {}) {
  const normalized = String(taxRegime || "").trim().toLowerCase();
  if (normalized === "exento" || normalized === "exterior") {
    return new ExemptTaxStrategy();
  }
  if (!isIvaResponsible || normalized === "no_responsable_iva") {
    return new NoResponsableIvaStrategy();
  }
  return new StandardVatTaxStrategy();
}
