/**
 * Invoice Lifecycle & Full-Payment Verification Gate (GoF State Pattern + SRP).
 * Enforces P-MIS-04:
 *   PRE_INVOICE -> PARTIALLY_PAID (abonos) -> PAID_IN_FULL (100% verificado) -> OFFICIAL_ISSUED.
 * Official invoice emission is strictly blocked while balanceDueCents > 0.
 */

export const INVOICE_STAGES = Object.freeze({
  PRE_INVOICE: "PRE_INVOICE",
  PARTIALLY_PAID: "PARTIALLY_PAID",
  PAID_IN_FULL: "PAID_IN_FULL",
  OFFICIAL_ISSUED: "OFFICIAL_ISSUED",
  VOIDED: "VOIDED",
});

export function buildAccountingCode(sequenceNumber, year = new Date().getFullYear()) {
  const seq = Math.max(1, Number(sequenceNumber) || 1);
  return `CONT-${year}-${String(seq).padStart(4, "0")}`;
}

export function evaluateInvoiceGate({
  totalReceivableCents,
  paidCents,
  officialEmitted = false,
  status = "EMITIDA",
}) {
  const total = Math.max(0, Number(totalReceivableCents) || 0);
  const paid = Math.max(0, Number(paidCents) || 0);
  const balanceDueCents = Math.max(0, total - paid);
  const paidPercent = total > 0 ? Math.min(100, Math.round((paid / total) * 1000) / 10) : 0;

  if (String(status).toUpperCase() === "ANULADA") {
    return {
      stage: INVOICE_STAGES.VOIDED,
      label: "ANULADA",
      balanceDueCents: 0,
      paidPercent,
      isPaidInFull: false,
      canEmitOfficial: false,
      officialEmitted: false,
    };
  }

  const isPaidInFull = total > 0 && balanceDueCents === 0;
  const isOfficial = Boolean(officialEmitted) && isPaidInFull;

  let stage = INVOICE_STAGES.PRE_INVOICE;
  let label = "PRE-FACTURA (Pendiente Pago)";
  if (isOfficial) {
    stage = INVOICE_STAGES.OFFICIAL_ISSUED;
    label = "FACTURA OFICIAL EMITIDA";
  } else if (isPaidInFull) {
    stage = INVOICE_STAGES.PAID_IN_FULL;
    label = "PAGADA 100% (Lista para Emitir)";
  } else if (paid > 0) {
    stage = INVOICE_STAGES.PARTIALLY_PAID;
    label = "ABONO PARCIAL (Con Saldo)";
  }

  return {
    stage,
    label,
    balanceDueCents,
    paidPercent,
    isPaidInFull,
    canEmitOfficial: isPaidInFull && !isOfficial,
    officialEmitted: isOfficial,
  };
}

export function assertCanEmitOfficialInvoice(invoiceState) {
  const gate = evaluateInvoiceGate(invoiceState);
  if (gate.stage === INVOICE_STAGES.VOIDED) {
    throw new Error("No se puede emitir una factura anulada.");
  }
  if (gate.officialEmitted) {
    throw new Error("La Factura Oficial ya fue emitida previamente.");
  }
  if (!gate.isPaidInFull) {
    throw new Error(
      `Emisión bloqueada: falta recaudar el 100% del monto (avance actual: ${gate.paidPercent}%). Registra el abono o saldo pendiente primero.`
    );
  }
  return gate;
}
