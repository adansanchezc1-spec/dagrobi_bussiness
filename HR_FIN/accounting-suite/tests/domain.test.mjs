import assert from "node:assert/strict";
import test from "node:test";

import {
  ANNUAL_IVA_PROFIT_THRESHOLD_CENTS,
  evaluateAnnualIvaStatus,
} from "../public/js/domain/ivaThresholdPolicy.js";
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

test("Progressive multi-service bundle discount matches clean net base STATSOLBI & DAGROBI catalog COP totals", () => {
  assert.equal(getBundleDiscountRate(1), 0);
  assert.equal(getBundleDiscountRate(2), 0.12);
  assert.equal(getBundleDiscountRate(3), 0.2);
  assert.equal(getBundleDiscountRate(4), 0.28);
  assert.equal(getBundleDiscountRate(5), 0.35);

  // All 5 Standard services S1-S5 (base net without +11% double-charge):
  // 2,250,000 + 2,950,000 + 2,100,000 + 2,400,000 + 2,600,000 = 12,300,000 COP
  // -35% = 7,995,000 COP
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

  // Verify DAGROBI prices remained unchanged
  const dagrobiExpected = [
    ["DG-S3-EXP", 950000],
    ["DG-S3-STD", 2100000],
    ["DG-S3-CRP", 4250000],
    ["DG-SAAS-PRO", 600000],
    ["DG-SAAS-ENT", 1400000],
    ["DG-AI-DM", 475000],
  ];
  assert.deepEqual(
    DAGROBI_SERVICES.filter((s) => s.brand === "DAGROBI").map((s) => [s.code, s.priceCop]),
    dagrobiExpected
  );
});

test("S6 Ingenieria de Software suma como servicio STATSOLBI y mantiene el tope de -35%", () => {
  const s6 = DAGROBI_SERVICES.filter((s) => s.family === "S6");
  assert.deepEqual(
    s6.map((s) => [s.code, s.priceCop]),
    [["SB-S6-EXP", 2000000], ["SB-S6-STD", 4000000], ["SB-S6-CRP", 10000000]]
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

test("Catalogo distingue prefijos [DAGROBI] y [STATSOLBI] y migra alias heredados STATSFIRMCO", () => {
  assert.ok(DAGROBI_SERVICES.every((s) => s.name.startsWith(`[${s.brand}] `)));
  assert.equal(
    formatServiceNameWithBrand("DAGROBI", "Dashboard Especializado"),
    "[DAGROBI] Dashboard Especializado"
  );
  assert.equal(
    formatServiceNameWithBrand("STATSOLBI", "[STATSFIRMCO] Consultoria ERP"),
    "[STATSOLBI] Consultoria ERP"
  );
  assert.equal(findServiceByCode("SF-S6-STD")?.code, "SB-S6-STD");
});

test("NIT corporativo 1019606600 tiene digito de verificacion 1 (DIAN Modulo-11)", () => {
  assert.equal(computeDianNitDv("1019606600"), "1");
  assert.equal(validateNitWithDv("1019606600", "1"), true);
});

test("Annual IVA $54M threshold policy keeps IVA at 0% until tax-free profit exceeds $54.000.000 COP", () => {
  assert.equal(ANNUAL_IVA_PROFIT_THRESHOLD_CENTS, toCents(54000000));

  const below = evaluateAnnualIvaStatus({ annualNetProfitWithoutTaxCents: toCents(53999999) });
  assert.equal(below.isIvaResponsible, false);
  assert.equal(below.applicableIvaRate, 0);
  assert.equal(below.alertLevel, "CRITICAL_95");

  const exact = evaluateAnnualIvaStatus({ annualNetProfitWithoutTaxCents: toCents(54000000) });
  assert.equal(exact.isIvaResponsible, false);
  assert.equal(exact.applicableIvaRate, 0);

  const exceeded = evaluateAnnualIvaStatus({ annualNetProfitWithoutTaxCents: toCents(54000001) });
  assert.equal(exceeded.isIvaResponsible, true);
  assert.equal(exceeded.applicableIvaRate, 0.19);
  assert.equal(exceeded.alertLevel, "EXCEEDED_IVA_ACTIVE");
});

test("Colombian tax strategies add 10% ReteFuente + 1% ReteICA (+11%) to service value, with 0% IVA until > $54M", () => {
  // Default (No Responsable de IVA): Services $1,000,000 + ReteFuente 10% ($100,000) + ReteICA 1% ($10,000) = $1,110,000
  const noIva = resolveTaxStrategy("RESPONSABLE_IVA", { isIvaResponsible: false });
  const noIvaBreakdown = noIva.calculate({
    subtotalCents: toCents(1000000),
  });
  assert.equal(noIvaBreakdown.subtotalCents, toCents(1000000));
  assert.equal(noIvaBreakdown.ivaCents, 0);
  assert.equal(noIvaBreakdown.retefuenteCents, toCents(100000));
  assert.equal(noIvaBreakdown.reteicaCents, toCents(10000));
  assert.equal(noIvaBreakdown.totalReceivableCents, toCents(1110000));
  // Internal net retained without taxes equals exact service value ($1,000,000)
  assert.equal(noIvaBreakdown.internalNetRetainedCents, toCents(1000000));

  // When annual tax-free profit exceeds $54M -> Responsable de IVA (+19%)
  // Services $10,000,000 + ReteFuente 10% ($1,000,000) + ReteICA 1% ($100,000) + IVA 19% ($1,900,000) = $13,000,000
  const standard = resolveTaxStrategy("RESPONSABLE_IVA", { isIvaResponsible: true });
  const breakdown = standard.calculate({
    subtotalCents: toCents(10000000),
    ivaRate: 0.19,
    retefuenteRate: 0.10,
    reteicaRate: 0.01,
  });
  assert.equal(breakdown.ivaCents, toCents(1900000));
  assert.equal(breakdown.retefuenteCents, toCents(1000000));
  assert.equal(breakdown.reteicaCents, toCents(100000));
  assert.equal(breakdown.totalReceivableCents, toCents(13000000));
  assert.equal(breakdown.internalNetRetainedCents, toCents(10000000));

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


import {
  assertCanEmitOfficialInvoice,
  buildAccountingCode,
  evaluateInvoiceGate,
  INVOICE_STAGES,
} from "../public/js/domain/invoiceLifecycle.js";
import { computeMaintenanceCostSummary } from "../public/js/domain/maintenanceCostEngine.js";
import { WOMPI_PAYMENT_INFO } from "../public/js/domain/serviceCatalog.js";

test("Service catalog differentiates ONE_TIME (S1-S6 development) vs MONTHLY (SaaS/AI) and exposes Wompi checkout info", () => {
  const s6 = findServiceByCode("SF-S6-STD");
  const saas = findServiceByCode("DG-SAAS-PRO");
  assert.equal(s6.billingType, "ONE_TIME");
  assert.equal(saas.billingType, "MONTHLY");
  assert.equal(WOMPI_PAYMENT_INFO.checkoutUrl, "https://checkout.wompi.co/l/VPOS_RzGW6s");
  assert.equal(WOMPI_PAYMENT_INFO.qrAsset, "./assets/wompi-qr-pago.png");
});

test("MaintenanceCostEngine computes editable deployed app costs and net margin in integer cents", () => {
  const summary = computeMaintenanceCostSummary({
    appName: "AgroStatsApp Producción",
    unit: "DAGROBI",
    period: "2026-12",
    cloudCop: 240000,
    domainSslCop: 35000,
    apisLlmCop: 110000,
    supportHoursCop: 280000,
    thirdPartyLicensesCop: 85000,
    otherCop: 0,
    clientFeeCop: 1400000,
  });
  assert.equal(summary.totalCostCents, toCents(750000));
  assert.equal(summary.clientFeeCents, toCents(1400000));
  assert.equal(summary.netMarginCents, toCents(650000));
  assert.equal(summary.isProfitable, true);

  assert.throws(() => computeMaintenanceCostSummary({ appName: "Test", cloudCop: -100 }));
});

test("InvoiceLifecycle enforces partial installments and blocks official invoice emission until 100% paid", () => {
  assert.equal(buildAccountingCode(42, 2026), "CONT-2026-0042");

  // 1. Pre-invoice with 0 paid -> blocked
  const pre = evaluateInvoiceGate({ totalReceivableCents: toCents(1000000), paidCents: 0, officialEmitted: false });
  assert.equal(pre.stage, INVOICE_STAGES.PRE_INVOICE);
  assert.equal(pre.canEmitOfficial, false);
  assert.throws(() => assertCanEmitOfficialInvoice({ totalReceivableCents: toCents(1000000), paidCents: 0 }));

  // 2. Partial installment (40% paid) -> still blocked
  const partial = evaluateInvoiceGate({ totalReceivableCents: toCents(1000000), paidCents: toCents(400000), officialEmitted: false });
  assert.equal(partial.stage, INVOICE_STAGES.PARTIALLY_PAID);
  assert.equal(partial.balanceDueCents, toCents(600000));
  assert.equal(partial.canEmitOfficial, false);
  assert.throws(() => assertCanEmitOfficialInvoice({ totalReceivableCents: toCents(1000000), paidCents: toCents(400000) }));

  // 3. Full payment (100% paid) -> unlocked for official emission
  const full = assertCanEmitOfficialInvoice({ totalReceivableCents: toCents(1000000), paidCents: toCents(1000000), officialEmitted: false });
  assert.equal(full.stage, INVOICE_STAGES.PAID_IN_FULL);
  assert.equal(full.canEmitOfficial, true);
  assert.equal(full.balanceDueCents, 0);

  // 4. Already officially emitted -> cannot re-emit
  const issued = evaluateInvoiceGate({ totalReceivableCents: toCents(1000000), paidCents: toCents(1000000), officialEmitted: true });
  assert.equal(issued.stage, INVOICE_STAGES.OFFICIAL_ISSUED);
  assert.equal(issued.canEmitOfficial, false);
  assert.throws(() => assertCanEmitOfficialInvoice({ totalReceivableCents: toCents(1000000), paidCents: toCents(1000000), officialEmitted: true }));
});

import {
  buildWompiInvoiceReference,
  buildWompiWebCheckoutUrl,
  computeWompiIntegritySignature,
} from "../public/js/domain/wompiCheckout.js";

test("Wompi Inicio Rapido SHA-256 integrity signature and Web Checkout URL lock exact invoice amount-in-cents", async () => {
  // Official Wompi docs test vector:
  // concatenated = "sk8-438k4-xmxm392-sn2m" + "2490000" + "COP" + "prod_integrity_Z5mMke9x0k8gpErbDqwrJXMqsI6SFli6"
  const officialSig = await computeWompiIntegritySignature({
    reference: "sk8-438k4-xmxm392-sn2m",
    amountInCents: 2490000,
    currency: "COP",
    integritySecret: "prod_integrity_Z5mMke9x0k8gpErbDqwrJXMqsI6SFli6",
  });
  assert.equal(officialSig, "37c8407747e595535433ef8f6a811d853cd943046624a0ec04662b17bbf33bf5");

  // Exact invoice receivable: $1.110.000 COP -> 111000000 cents
  const ref = buildWompiInvoiceReference("CONT-2026-0001", "AB12");
  assert.equal(ref, "CONT-2026-0001-AB12");
  const exactCents = toCents(1110000);
  assert.equal(exactCents, 111000000);

  const sig = await computeWompiIntegritySignature({
    reference: ref,
    amountInCents: exactCents,
    currency: "COP",
    integritySecret: "test_integrity_secret123",
  });
  const url = buildWompiWebCheckoutUrl({
    publicKey: "pub_test_Q5yDA9xoKdePzhSGeVe9HAez7HgGORGf",
    amountInCents: exactCents,
    currency: "COP",
    reference: ref,
    signatureIntegrity: sig,
    customerEmail: "cliente@empresa.co",
    customerName: "Agro Industrial S.A.S.",
    customerNit: "900123456-8",
  });

  const parsed = new URL(url);
  assert.equal(parsed.origin + parsed.pathname, "https://checkout.wompi.co/p/");
  assert.equal(parsed.searchParams.get("amount-in-cents"), "111000000");
  assert.equal(parsed.searchParams.get("currency"), "COP");
  assert.equal(parsed.searchParams.get("reference"), "CONT-2026-0001-AB12");
  assert.equal(parsed.searchParams.get("signature:integrity"), sig);
  assert.equal(parsed.searchParams.get("customer-data:legal-id"), "9001234568");
  assert.equal(parsed.searchParams.get("customer-data:legal-id-type"), "NIT");
});
