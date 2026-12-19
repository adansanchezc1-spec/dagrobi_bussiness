import assert from "node:assert/strict";
import test from "node:test";

import {
  buildExpenseJournalLines,
  buildPaymentJournalLines,
  buildSalesInvoiceJournalLines,
  validateBalancedLines,
} from "../public/js/domain/ledgerEngine.js";
import { toCents } from "../public/js/domain/money.js";
import { computeDianNitDv, validateNitWithDv } from "../public/js/domain/nitValidator.js";
import { getBundleDiscountRate, priceInvoiceItems } from "../public/js/domain/pricingEngine.js";
import {
  DAGROBI_SERVICES,
  findServiceByCode,
  formatServiceNameWithBrand,
} from "../public/js/domain/serviceCatalog.js";
import { resolveTaxStrategy } from "../public/js/domain/taxEngine.js";
import { hashPassword, verifyPassword } from "../public/js/infrastructure/authCrypto.js";
import { sanitizeCsvCell } from "../public/js/infrastructure/csvExporter.js";

test("DIAN Modulo-11 NIT verification digit matches Colombian official algorithm", () => {
  // Known Colombian NITs: 800197268 -> DV 4 (DIAN), 900123456 -> DV 8
  assert.equal(computeDianNitDv("800197268"), "4");
  assert.equal(validateNitWithDv("800.197.268", "4"), true);
  assert.equal(validateNitWithDv("800197268", "9"), false);
  assert.throws(() => computeDianNitDv(""));
});

test("Progressive multi-service bundle discount matches -50% adjusted DagroBI catalog COP totals", () => {
  assert.equal(getBundleDiscountRate(1), 0);
  assert.equal(getBundleDiscountRate(2), 0.12);
  assert.equal(getBundleDiscountRate(3), 0.2);
  assert.equal(getBundleDiscountRate(4), 0.28);
  assert.equal(getBundleDiscountRate(5), 0.35);

  // All 5 Standard services S1-S5 (-50%): Gross = 12,300,000 COP -> -35% = 7,995,000 COP
  const fiveStandard = ["S1-STD", "S2-STD", "S3-STD", "S4-STD", "S5-STD"].map((code) => {
    const svc = findServiceByCode(code);
    return {
      serviceCode: svc.code,
      family: svc.family,
      description: svc.name,
      quantity: 1,
      unitPriceCop: svc.priceCop,
      pucRevenueCode: svc.pucRevenueCode,
      bundleEligible: svc.bundleEligible,
    };
  });

  const result = priceInvoiceItems(fiveStandard, true);
  assert.equal(result.eligibleServiceCount, 5);
  assert.equal(result.bundleDiscountRate, 0.35);
  assert.equal(result.grossCents, toCents(12300000));
  assert.equal(result.discountCents, toCents(4305000));
  assert.equal(result.subtotalCents, toCents(7995000));
});

test("S6 Ingenieria de Software suma como servicio y mantiene el tope de -35%", () => {
  const s6 = DAGROBI_SERVICES.filter((s) => s.family === "S6");
  assert.deepEqual(
    s6.map((s) => [s.code, s.priceCop]),
    [["SF-S6-EXP", 2000000], ["SF-S6-STD", 4000000], ["SF-S6-CRP", 10000000]]
  );

  const sixStandard = ["S1-STD", "S2-STD", "S3-STD", "S4-STD", "S5-STD", "S6-STD"].map((code) => {
    const svc = findServiceByCode(code);
    return {
      serviceCode: svc.code,
      family: svc.family,
      description: svc.name,
      quantity: 1,
      unitPriceCop: svc.priceCop,
      pucRevenueCode: svc.pucRevenueCode,
      bundleEligible: svc.bundleEligible,
    };
  });
  const result = priceInvoiceItems(sixStandard, true);
  assert.equal(result.eligibleServiceCount, 6);
  assert.equal(result.bundleDiscountRate, 0.35);
  assert.equal(result.grossCents, toCents(16300000));
  assert.equal(result.subtotalCents, toCents(10595000));

  const twoServices = priceInvoiceItems([sixStandard[0], sixStandard[5]], true);
  assert.equal(twoServices.bundleDiscountRate, 0.12);
});

test("Catalogo distingue prefijos [DAGROBI] y [STATSFIRMCO] en servicios base y personalizados", () => {
  assert.ok(DAGROBI_SERVICES.every((s) => s.name.startsWith(`[${s.brand}] `)));
  assert.equal(
    formatServiceNameWithBrand("DAGROBI", "Dashboard Especializado"),
    "[DAGROBI] Dashboard Especializado"
  );
  assert.equal(
    formatServiceNameWithBrand("STATSFIRMCO", "[STATSFIRMCO] Consultoria ERP"),
    "[STATSFIRMCO] Consultoria ERP"
  );
});

test("NIT corporativo 1019606600 tiene digito de verificacion 1 (DIAN Modulo-11)", () => {
  assert.equal(computeDianNitDv("1019606600"), "1");
  assert.equal(validateNitWithDv("1019606600", "1"), true);
});

test("Colombian tax strategies compute IVA 19%, ReteFuente, ReteICA and Exempt regimes cleanly", () => {
  const standard = resolveTaxStrategy("RESPONSABLE_IVA");
  const breakdown = standard.calculate({
    subtotalCents: toCents(10000000),
    ivaRate: 0.19,
    retefuenteRate: 0.06,
    reteicaRate: 0.00966,
  });
  assert.equal(breakdown.ivaCents, toCents(1900000));
  assert.equal(breakdown.retefuenteCents, toCents(600000));
  assert.equal(breakdown.reteicaCents, toCents(96600));
  assert.equal(breakdown.totalReceivableCents, toCents(11203400));

  const exempt = resolveTaxStrategy("EXTERIOR");
  const zeroBreakdown = exempt.calculate({ subtotalCents: toCents(5000000) });
  assert.equal(zeroBreakdown.ivaCents, 0);
  assert.equal(zeroBreakdown.totalReceivableCents, toCents(5000000));
});

test("Double-entry ledger engine enforces strict equilibrium across invoices, payments, and expenses", () => {
  const priced = priceInvoiceItems(
    [
      {
        serviceCode: "S2-STD",
        family: "S2",
        description: "S2 ML",
        quantity: 1,
        unitPriceCop: 5900000,
        pucRevenueCode: "415505",
        bundleEligible: true,
      },
      {
        serviceCode: "SAAS-PRO",
        family: "SAAS",
        description: "Suite SaaS",
        quantity: 1,
        unitPriceCop: 1200000,
        pucRevenueCode: "413505",
        bundleEligible: false,
      },
    ],
    true
  );

  const tax = resolveTaxStrategy("RESPONSABLE_IVA").calculate({
    subtotalCents: priced.subtotalCents,
    ivaRate: 0.19,
    retefuenteRate: 0.04,
    reteicaRate: 0,
  });

  const invLines = buildSalesInvoiceJournalLines({
    invoiceNumber: "FE-0001",
    pricedItems: priced.items,
    taxBreakdown: tax,
  });
  const invTotals = validateBalancedLines(invLines);
  assert.equal(invTotals.totalDebitCents, invTotals.totalCreditCents);

  const payLines = buildPaymentJournalLines({
    invoiceNumber: "FE-0001",
    amountCents: tax.totalReceivableCents,
  });
  assert.equal(validateBalancedLines(payLines).totalDebitCents, tax.totalReceivableCents);

  const expLines = buildExpenseJournalLines({
    concept: "Cloud Run",
    expenseAccountCode: "513505",
    baseCents: toCents(1000000),
    ivaCents: toCents(190000),
    retefuenteCents: toCents(40000),
    paymentAccountCode: "111005",
  });
  assert.equal(validateBalancedLines(expLines).totalDebitCents, toCents(1190000));

  // Unbalanced entry MUST throw
  assert.throws(() =>
    validateBalancedLines([
      { accountCode: "111005", debitCents: 1000, creditCents: 0 },
      { accountCode: "310505", debitCents: 0, creditCents: 900 },
    ])
  );
});

test("PBKDF2-SHA256 authentication hashes and verifies securely without plaintext", async () => {
  const hash = await hashPassword("DagroBI#2026!");
  assert.ok(hash.startsWith("pbkdf2_sha256$200000$"));
  assert.equal(await verifyPassword("DagroBI#2026!", hash), true);
  assert.equal(await verifyPassword("WrongPassword", hash), false);
  await assert.rejects(() => hashPassword("short"));
});

test("OWASP Anti-CSV Formula Injection neutralizes formula prefixes", () => {
  assert.equal(sanitizeCsvCell("=SUM(A1:A5)"), "'=SUM(A1:A5)");
  assert.equal(sanitizeCsvCell("+cmd|' /C calc'!A0"), "'+cmd|' /C calc'!A0");
  assert.equal(sanitizeCsvCell("DagroBI, S.A.S."), '"DagroBI, S.A.S."');
});
