/**
 * Double-Entry Accounting Engine (Partida Doble - Decreto 2650 / NIIF PyMEs).
 * Guarantees strict equilibrium: SUM(debitCents) === SUM(creditCents) on every journal entry.
 */

export function validateBalancedLines(lines) {
  if (!Array.isArray(lines) || lines.length < 2) {
    throw new Error("Todo asiento contable debe tener al menos 2 líneas (partida doble).");
  }
  let totalDebitCents = 0;
  let totalCreditCents = 0;

  for (const line of lines) {
    const debit = Number(line.debitCents || 0);
    const credit = Number(line.creditCents || 0);
    if (!line.accountCode) {
      throw new Error("Cada línea del asiento debe especificar un código PUC.");
    }
    if (!Number.isInteger(debit) || !Number.isInteger(credit) || debit < 0 || credit < 0) {
      throw new Error("Débitos y créditos deben ser enteros no negativos en centavos.");
    }
    if (debit > 0 && credit > 0) {
      throw new Error(`La cuenta ${line.accountCode} no puede tener débito y crédito simultáneos.`);
    }
    if (debit === 0 && credit === 0) {
      throw new Error(`La cuenta ${line.accountCode} debe tener valor mayor a cero.`);
    }
    totalDebitCents += debit;
    totalCreditCents += credit;
  }

  if (totalDebitCents !== totalCreditCents || totalDebitCents <= 0) {
    throw new Error(
      `Asiento descuadrado: Débitos (${totalDebitCents}) != Créditos (${totalCreditCents}).`
    );
  }

  return { totalDebitCents, totalCreditCents };
}

/**
 * Generates balanced double-entry lines for a sales invoice.
 * Debit: 130505 (Total Receivable = Services + ReteFuente 10% + ReteICA 1% + [IVA 19% if > $54M])
 * Credit: 41xxxx (Service Revenue), 236540 (ReteFuente 10%), 236805 (ReteICA 1%), [240801 IVA if > $54M]
 */
export function buildSalesInvoiceJournalLines({ invoiceNumber, pricedItems, taxBreakdown }) {
  const lines = [];

  if (taxBreakdown.totalReceivableCents > 0) {
    lines.push({
      accountCode: "130505",
      description: `CxC Clientes Nacionales — Factura ${invoiceNumber}`,
      debitCents: taxBreakdown.totalReceivableCents,
      creditCents: 0,
    });
  }

  // Group net service revenue by PUC revenue account (413505 / 415505 / 415510)
  const revenueByPuc = new Map();
  for (const item of pricedItems) {
    const code = item.pucRevenueCode || "415505";
    revenueByPuc.set(code, (revenueByPuc.get(code) || 0) + item.netSubtotalCents);
  }

  for (const [accountCode, amountCents] of revenueByPuc.entries()) {
    if (amountCents > 0) {
      lines.push({
        accountCode,
        description: `Ingreso operacional (servicios) — Factura ${invoiceNumber}`,
        debitCents: 0,
        creditCents: amountCents,
      });
    }
  }

  if (taxBreakdown.retefuenteCents > 0) {
    lines.push({
      accountCode: "236540",
      description: `Retención en la Fuente (${Math.round(taxBreakdown.retefuenteRate * 100)}%) — Factura ${invoiceNumber}`,
      debitCents: 0,
      creditCents: taxBreakdown.retefuenteCents,
    });
  }

  if (taxBreakdown.reteicaCents > 0) {
    lines.push({
      accountCode: "236805",
      description: `ReteICA (${(Number(taxBreakdown.reteicaRate) * 100).toFixed(1).replace(/\.0$/, "")}%) — Factura ${invoiceNumber}`,
      debitCents: 0,
      creditCents: taxBreakdown.reteicaCents,
    });
  }

  if (taxBreakdown.ivaCents > 0) {
    lines.push({
      accountCode: "240801",
      description: `IVA Generado — Factura ${invoiceNumber}`,
      debitCents: 0,
      creditCents: taxBreakdown.ivaCents,
    });
  }

  validateBalancedLines(lines);
  return lines;
}

/**
 * Generates balanced double-entry lines for collecting an invoice payment.
 */
export function buildPaymentJournalLines({ invoiceNumber, amountCents, treasuryAccountCode = "111005" }) {
  const lines = [
    {
      accountCode: treasuryAccountCode,
      description: `Recaudo Factura ${invoiceNumber}`,
      debitCents: amountCents,
      creditCents: 0,
    },
    {
      accountCode: "130505",
      description: `Abono CxC Factura ${invoiceNumber}`,
      debitCents: 0,
      creditCents: amountCents,
    },
  ];
  validateBalancedLines(lines);
  return lines;
}

/**
 * Generates balanced double-entry lines for an operational expense/purchase.
 */
export function buildExpenseJournalLines({
  concept,
  expenseAccountCode,
  baseCents,
  ivaCents = 0,
  retefuenteCents = 0,
  paymentAccountCode = "111005",
}) {
  const netPayableCents = baseCents + ivaCents - retefuenteCents;
  if (netPayableCents < 0) {
    throw new Error("Las retenciones no pueden superar el total del gasto.");
  }

  const lines = [
    {
      accountCode: expenseAccountCode,
      description: concept,
      debitCents: baseCents,
      creditCents: 0,
    },
  ];

  if (ivaCents > 0) {
    lines.push({
      accountCode: "240802",
      description: `IVA Descontable — ${concept}`,
      debitCents: ivaCents,
      creditCents: 0,
    });
  }

  if (retefuenteCents > 0) {
    lines.push({
      accountCode: "236540",
      description: `ReteFuente por Pagar — ${concept}`,
      debitCents: 0,
      creditCents: retefuenteCents,
    });
  }

  if (netPayableCents > 0) {
    lines.push({
      accountCode: paymentAccountCode,
      description: `Pago / CxP — ${concept}`,
      debitCents: 0,
      creditCents: netPayableCents,
    });
  }

  validateBalancedLines(lines);
  return lines;
}
