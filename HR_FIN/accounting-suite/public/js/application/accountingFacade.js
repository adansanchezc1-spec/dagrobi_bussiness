/**
 * Accounting & Invoicing Application Facade (GoF Facade Pattern).
 * Orchestrates atomic SQLite transactions: Invoicing, Payments, Expenses,
 * Double-Entry Ledger, Financial Statements, and Audit Trail.
 */

import {
  DEFAULT_RETEFUENTE_RATE,
  DEFAULT_RETEICA_RATE,
  DEFAULT_RETENTION_SURCHARGE_RATE,
  evaluateAnnualIvaStatus,
} from "../domain/ivaThresholdPolicy.js";
import {
  assertCanEmitOfficialInvoice,
  buildAccountingCode,
  evaluateInvoiceGate,
} from "../domain/invoiceLifecycle.js";
import { computeMaintenanceCostSummary } from "../domain/maintenanceCostEngine.js";
import {
  buildExpenseJournalLines,
  buildPaymentJournalLines,
  buildSalesInvoiceJournalLines,
  validateBalancedLines,
} from "../domain/ledgerEngine.js";
import { mulRateCents, toCents } from "../domain/money.js";
import { computeDianNitDv, sanitizeNitDigits } from "../domain/nitValidator.js";
import { priceInvoiceItems } from "../domain/pricingEngine.js";
import {
  DAGROBI_SERVICES,
  findServiceByCode,
  formatServiceNameWithBrand,
  normalizeBrandKey,
} from "../domain/serviceCatalog.js";
import { resolveTaxStrategy } from "../domain/taxEngine.js";

export class AccountingFacade {
  constructor(store, auth) {
    this.store = store;
    this.auth = auth;
  }

  _nextCode(table, column, prefix) {
    const row = this.store.queryOne(`SELECT COUNT(*) AS cnt FROM ${table}`);
    const nextNum = Number(row?.cnt || 0) + 1;
    return `${prefix}-${String(nextNum).padStart(4, "0")}`;
  }

  _audit(action, entity, entityRef, details) {
    const email = this.auth.currentUser?.email || "system@dagrobi.com";
    this.store.run(
      `INSERT INTO audit_log (user_email, action, entity, entity_ref, details, created_at)
       VALUES (?, ?, ?, ?, ?, ?)`,
      [email, action, entity, String(entityRef ?? ""), details, new Date().toISOString()]
    );
  }

  _insertJournalEntry({ entryDate, description, sourceType, sourceRef, lines }) {
    validateBalancedLines(lines);
    const entryNumber = this._nextCode("journal_entries", "entry_number", "AS");
    const email = this.auth.currentUser?.email || "system@dagrobi.com";
    const now = new Date().toISOString();

    const entryId = this.store.run(
      `INSERT INTO journal_entries (entry_number, entry_date, description, source_type, source_ref, created_by_email, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)`,
      [entryNumber, entryDate, description, sourceType, sourceRef, email, now]
    );

    for (const line of lines) {
      this.store.run(
        `INSERT INTO journal_lines (entry_id, account_code, description, debit_cents, credit_cents)
         VALUES (?, ?, ?, ?, ?)`,
        [entryId, line.accountCode, line.description, line.debitCents, line.creditCents]
      );
    }
    return { entryId, entryNumber };
  }

  // -------------------- CUSTOM SERVICES (DAGROBI / STATSOLBI) --------------------
  listCustomServices() {
    const rows = this.store.queryAll("SELECT * FROM custom_services ORDER BY id DESC");
    return rows.map((r) => ({
      id: r.id,
      code: r.code,
      brand: normalizeBrandKey(r.brand),
      family: r.family,
      tier: r.tier,
      name: formatServiceNameWithBrand(r.brand, r.name),
      priceCop: Number(r.price_cop),
      pucRevenueCode: r.puc_revenue_code,
      bundleEligible: Number(r.bundle_eligible) === 1,
      isCustom: true,
    }));
  }

  listAllServices(brandFilter = "ALL") {
    const all = [...DAGROBI_SERVICES, ...this.listCustomServices()];
    if (!brandFilter || brandFilter === "ALL") return all;
    const normalizedFilter = normalizeBrandKey(brandFilter);
    return all.filter((s) => normalizeBrandKey(s.brand) === normalizedFilter);
  }

  async createCustomService({
    brand,
    code,
    name,
    tier = "Personalizado",
    priceCop,
    pucRevenueCode = "415505",
    bundleEligible = false,
  }) {
    this.auth.assertPermission("create_invoice");
    const rawBrand = String(brand || "").toUpperCase();
    if (rawBrand !== "DAGROBI" && rawBrand !== "STATSOLBI" && rawBrand !== "STATSFIRMCO") {
      throw new Error("La unidad de negocio debe ser STATSOLBI o DAGROBI.");
    }
    const cleanBrand = normalizeBrandKey(rawBrand);
    const prefixCode = cleanBrand === "DAGROBI" ? "DG" : "SB";
    const rawCode = String(code || "")
      .trim()
      .toUpperCase()
      .replace(/[^A-Z0-9-]/g, "");
    if (!rawCode) {
      throw new Error("Ingresa un código corto válido para el servicio (ej. API-PRO).");
    }
    const finalCode = rawCode.startsWith(`${prefixCode}-`) ? rawCode : `${prefixCode}-${rawCode}`;
    const finalName = formatServiceNameWithBrand(cleanBrand, name);
    const numericPrice = Number(priceCop);
    if (!Number.isFinite(numericPrice) || numericPrice <= 0) {
      throw new Error("El precio en COP debe ser mayor a cero.");
    }
    const now = new Date().toISOString();

    return this.store.transaction(() => {
      const id = this.store.run(
        `INSERT INTO custom_services (
          code, brand, family, tier, name, price_cop, puc_revenue_code, bundle_eligible, created_by_email, created_at
        ) VALUES (?, ?, 'CUSTOM', ?, ?, ?, ?, ?, ?, ?)`,
        [
          finalCode,
          cleanBrand,
          String(tier || "Personalizado").trim(),
          finalName,
          numericPrice,
          pucRevenueCode,
          bundleEligible ? 1 : 0,
          this.auth.currentUser.email,
          now,
        ]
      );
      this._audit("CREATE_SERVICE", "custom_services", finalCode, `${finalName} · $${numericPrice} COP`);
      return { id, code: finalCode, name: finalName, brand: cleanBrand };
    });
  }

  // -------------------- THIRD PARTIES --------------------
  async createThirdParty({ partyType, legalName, nitDigits, taxRegime, email, phone, city }) {
    this.auth.assertPermission("manage_parties");
    const cleanNit = sanitizeNitDigits(nitDigits);
    const dv = computeDianNitDv(cleanNit);
    const now = new Date().toISOString();

    return this.store.transaction(() => {
      const id = this.store.run(
        `INSERT INTO third_parties (party_type, legal_name, nit_digits, nit_dv, tax_regime, email, phone, city, created_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
        [
          partyType || "CLIENTE",
          String(legalName || "").trim(),
          cleanNit,
          dv,
          taxRegime || "NO_RESPONSABLE_IVA",
          String(email || "").trim(),
          String(phone || "").trim(),
          String(city || "").trim(),
          now,
        ]
      );
      this._audit("CREATE_THIRD_PARTY", "third_parties", id, `${legalName} (NIT ${cleanNit}-${dv})`);
      return { id, nitDigits: cleanNit, nitDv: dv };
    });
  }

  listThirdParties(partyType = null) {
    if (partyType) {
      return this.store.queryAll(
        `SELECT * FROM third_parties WHERE party_type = ? OR party_type = 'AMBOS' ORDER BY legal_name ASC`,
        [partyType]
      );
    }
    return this.store.queryAll("SELECT * FROM third_parties ORDER BY id DESC");
  }

  // -------------------- ANNUAL IVA THRESHOLD ($54M COP) --------------------
  getAnnualIvaThresholdStatus(year = null) {
    const fiscalYear = String(year || new Date().toISOString().slice(0, 4));
    const yearPrefix = `${fiscalYear}-%`;
    const revRow = this.store.queryOne(
      `SELECT COALESCE(SUM(
                CASE WHEN i.internal_net_retained_cents > 0 THEN i.internal_net_retained_cents
                     ELSE i.subtotal_cents
                END
              ), 0) AS net_invoiced_cents
         FROM invoices i
        WHERE i.status != 'ANULADA'
          AND i.issue_date LIKE ?`,
      [yearPrefix]
    );
    const expRow = this.store.queryOne(
      `SELECT COALESCE(SUM(base_cents), 0) AS exp_base_cents
         FROM expenses
        WHERE expense_date LIKE ?`,
      [yearPrefix]
    );
    const annualNetProfitWithoutTaxCents = Math.max(
      0,
      Number(revRow?.net_invoiced_cents || 0) - Number(expRow?.exp_base_cents || 0)
    );
    return {
      fiscalYear,
      ...evaluateAnnualIvaStatus({ annualNetProfitWithoutTaxCents }),
    };
  }

  // -------------------- INVOICING --------------------
  async createInvoice({
    customerId,
    issueDate,
    dueDate,
    items,
    autoBundleDiscount = true,
    ivaRate = null,
    retefuenteRate = DEFAULT_RETEFUENTE_RATE,
    reteicaRate = DEFAULT_RETEICA_RATE,
    addRetentionSurcharge = true,
    retentionSurchargeRate = DEFAULT_RETENTION_SURCHARGE_RATE,
    notes = "",
  }) {
    this.auth.assertPermission("create_invoice");
    const customer = this.store.queryOne("SELECT * FROM third_parties WHERE id = ?", [Number(customerId)]);
    if (!customer) {
      throw new Error("Debes seleccionar un cliente válido.");
    }

    const today = issueDate || new Date().toISOString().slice(0, 10);
    const due = dueDate || today;
    const ivaStatus = this.getAnnualIvaThresholdStatus(today.slice(0, 4));
    const pricing = priceInvoiceItems(items, autoBundleDiscount);
    const strategy = resolveTaxStrategy(customer.tax_regime, {
      isIvaResponsible: ivaStatus.isIvaResponsible,
    });
    const effectiveIvaRate = ivaStatus.isIvaResponsible
      ? (ivaRate !== null && ivaRate !== undefined ? Number(ivaRate) : ivaStatus.applicableIvaRate)
      : 0;

    const tax = strategy.calculate({
      subtotalCents: pricing.subtotalCents,
      ivaRate: effectiveIvaRate,
      retefuenteRate,
      reteicaRate,
      addRetentionSurcharge,
      retentionSurchargeRate,
    });

    const now = new Date().toISOString();
    const email = this.auth.currentUser.email;

    return this.store.transaction(() => {
      const seqRow = this.store.queryOne("SELECT COUNT(*) AS cnt FROM invoices");
      const nextSeq = Number(seqRow?.cnt || 0) + 1;
      const invoiceNumber = `FE-${String(nextSeq).padStart(4, "0")}`;
      const accountingCode = buildAccountingCode(nextSeq, Number(today.slice(0, 4)));
      const journalLines = buildSalesInvoiceJournalLines({
        invoiceNumber,
        pricedItems: pricing.items,
        taxBreakdown: tax,
      });

      const { entryId, entryNumber } = this._insertJournalEntry({
        entryDate: today,
        description: `Pre-Factura / Facturación StatsolBI & DagroBI — ${accountingCode} / ${invoiceNumber} (${customer.legal_name})`,
        sourceType: "INVOICE",
        sourceRef: invoiceNumber,
        lines: journalLines,
      });

      const invoiceId = this.store.run(
        `INSERT INTO invoices (
          invoice_number, accounting_code, official_emitted, customer_id, issue_date, due_date, status,
          gross_cents, discount_cents, bundle_discount_rate,
          base_subtotal_cents, retention_surcharge_rate, retention_surcharge_cents,
          subtotal_cents, iva_rate, iva_cents, retefuente_rate, retefuente_cents,
          reteica_rate, reteica_cents, total_receivable_cents, internal_net_retained_cents, paid_cents,
          journal_entry_id, notes, created_by_email, created_at
        ) VALUES (?, ?, 0, ?, ?, ?, 'EMITIDA', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?)`,
        [
          invoiceNumber,
          accountingCode,
          customer.id,
          today,
          due,
          pricing.grossCents,
          pricing.discountCents,
          pricing.bundleDiscountRate,
          tax.baseSubtotalCents,
          tax.retentionSurchargeRate,
          tax.retentionSurchargeCents,
          tax.subtotalCents,
          tax.ivaRate,
          tax.ivaCents,
          tax.retefuenteRate,
          tax.retefuenteCents,
          tax.reteicaRate,
          tax.reteicaCents,
          tax.totalReceivableCents,
          tax.internalNetRetainedCents,
          entryId,
          notes,
          email,
          now,
        ]
      );

      for (const item of pricing.items) {
        this.store.run(
          `INSERT INTO invoice_items (
            invoice_id, service_code, description, quantity,
            unit_price_cents, discount_rate, discount_cents, net_subtotal_cents, puc_revenue_code
          ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
          [
            invoiceId,
            item.serviceCode,
            item.description,
            item.quantity,
            item.unitPriceCents,
            item.discountRate,
            item.discountCents,
            item.netSubtotalCents,
            item.pucRevenueCode,
          ]
        );
      }

      this._audit(
        "CREATE_PRE_INVOICE",
        "invoices",
        accountingCode,
        `Cliente ${customer.legal_name} · ${invoiceNumber} · Asiento ${entryNumber}`
      );
      return { invoiceId, invoiceNumber, accountingCode, entryNumber };
    });
  }

  async emitOfficialInvoice(invoiceId) {
    this.auth.assertPermission("create_invoice");
    const invoice = this.store.queryOne("SELECT * FROM invoices WHERE id = ?", [Number(invoiceId)]);
    if (!invoice) throw new Error("Factura no encontrada.");

    assertCanEmitOfficialInvoice({
      totalReceivableCents: invoice.total_receivable_cents,
      paidCents: invoice.paid_cents,
      officialEmitted: Number(invoice.official_emitted) === 1,
      status: invoice.status,
    });

    const now = new Date().toISOString();
    return this.store.transaction(() => {
      this.store.run(
        "UPDATE invoices SET official_emitted = 1, official_emitted_at = ?, status = 'PAGADA' WHERE id = ?",
        [now, invoice.id]
      );
      this._audit(
        "EMIT_OFFICIAL_INVOICE",
        "invoices",
        invoice.invoice_number,
        `Pago 100% verificado (${invoice.accounting_code || invoice.invoice_number}) · Factura Oficial emitida`
      );
      return {
        invoiceId: invoice.id,
        invoiceNumber: invoice.invoice_number,
        accountingCode: invoice.accounting_code || invoice.invoice_number,
        officialEmittedAt: now,
      };
    });
  }

  getInvoiceGateStatus(invoice) {
    return evaluateInvoiceGate({
      totalReceivableCents: invoice.total_receivable_cents,
      paidCents: invoice.paid_cents,
      officialEmitted: Number(invoice.official_emitted) === 1,
      status: invoice.status,
    });
  }

  // -------------------- DEPLOYED APP MAINTENANCE COSTS --------------------
  listAppMaintenanceCosts() {
    return this.store.queryAll("SELECT * FROM app_maintenance_costs ORDER BY period DESC, id DESC");
  }

  async saveAppMaintenanceCost({
    id = null,
    appName,
    unit = "DAGROBI",
    clientName = "",
    period,
    cloudCop = 0,
    domainSslCop = 0,
    apisLlmCop = 0,
    supportHoursCop = 0,
    thirdPartyLicensesCop = 0,
    otherCop = 0,
    clientFeeCop = 0,
    notes = "",
  }) {
    this.auth.assertPermission("create_expense");
    const summary = computeMaintenanceCostSummary({
      appName,
      unit,
      period,
      cloudCop,
      domainSslCop,
      apisLlmCop,
      supportHoursCop,
      thirdPartyLicensesCop,
      otherCop,
      clientFeeCop,
    });
    const now = new Date().toISOString();
    const email = this.auth.currentUser.email;

    return this.store.transaction(() => {
      if (id) {
        this.store.run(
          `UPDATE app_maintenance_costs
              SET app_name = ?, unit = ?, client_name = ?, period = ?,
                  cloud_cents = ?, domain_ssl_cents = ?, apis_llm_cents = ?,
                  support_hours_cents = ?, third_party_licenses_cents = ?, other_cents = ?,
                  total_cost_cents = ?, client_fee_cents = ?, net_margin_cents = ?,
                  notes = ?, updated_at = ?
            WHERE id = ?`,
          [
            summary.appName,
            summary.unit,
            String(clientName || "").trim(),
            summary.period,
            summary.cloudCents,
            summary.domainSslCents,
            summary.apisLlmCents,
            summary.supportHoursCents,
            summary.thirdPartyLicensesCents,
            summary.otherCents,
            summary.totalCostCents,
            summary.clientFeeCents,
            summary.netMarginCents,
            String(notes || "").trim(),
            now,
            Number(id),
          ]
        );
        this._audit("UPDATE_APP_MAINT_COST", "app_maintenance_costs", id, `${summary.appName} (${summary.period})`);
        return { id: Number(id), ...summary };
      }

      const newId = this.store.run(
        `INSERT INTO app_maintenance_costs (
          app_name, unit, client_name, period,
          cloud_cents, domain_ssl_cents, apis_llm_cents,
          support_hours_cents, third_party_licenses_cents, other_cents,
          total_cost_cents, client_fee_cents, net_margin_cents,
          notes, created_by_email, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
        [
          summary.appName,
          summary.unit,
          String(clientName || "").trim(),
          summary.period,
          summary.cloudCents,
          summary.domainSslCents,
          summary.apisLlmCents,
          summary.supportHoursCents,
          summary.thirdPartyLicensesCents,
          summary.otherCents,
          summary.totalCostCents,
          summary.clientFeeCents,
          summary.netMarginCents,
          String(notes || "").trim(),
          email,
          now,
        ]
      );
      this._audit("CREATE_APP_MAINT_COST", "app_maintenance_costs", newId, `${summary.appName} (${summary.period})`);
      return { id: newId, ...summary };
    });
  }

  async deleteAppMaintenanceCost(id) {
    this.auth.assertPermission("create_expense");
    return this.store.transaction(() => {
      this.store.run("DELETE FROM app_maintenance_costs WHERE id = ?", [Number(id)]);
      this._audit("DELETE_APP_MAINT_COST", "app_maintenance_costs", id, "Registro eliminado");
      return { deleted: true };
    });
  }

  listInvoices() {
    return this.store.queryAll(
      `SELECT i.*, tp.legal_name AS customer_name, tp.nit_digits, tp.nit_dv, tp.email AS customer_email, tp.city AS customer_city
         FROM invoices i
         JOIN third_parties tp ON tp.id = i.customer_id
        ORDER BY i.id DESC`
    );
  }

  getInvoiceDetails(invoiceId) {
    const invoice = this.store.queryOne(
      `SELECT i.*, tp.legal_name AS customer_name, tp.nit_digits, tp.nit_dv, tp.tax_regime, tp.email AS customer_email, tp.phone AS customer_phone, tp.city AS customer_city
         FROM invoices i
         JOIN third_parties tp ON tp.id = i.customer_id
        WHERE i.id = ?`,
      [Number(invoiceId)]
    );
    if (!invoice) return null;
    const items = this.store.queryAll("SELECT * FROM invoice_items WHERE invoice_id = ? ORDER BY id ASC", [
      invoice.id,
    ]);
    const payments = this.store.queryAll("SELECT * FROM payments WHERE invoice_id = ? ORDER BY id DESC", [
      invoice.id,
    ]);
    return { invoice, items, payments };
  }

  async recordPayment({ invoiceId, paymentDate, amountCop, method, treasuryAccountCode = "111005", reference = "" }) {
    this.auth.assertPermission("record_payment");
    const invoice = this.store.queryOne("SELECT * FROM invoices WHERE id = ?", [Number(invoiceId)]);
    if (!invoice) throw new Error("Factura no encontrada.");
    if (invoice.status === "ANULADA") throw new Error("No se puede registrar pago sobre una factura anulada.");

    const amountCents = toCents(amountCop);
    const pendingCents = Number(invoice.total_receivable_cents) - Number(invoice.paid_cents);
    if (amountCents <= 0 || amountCents > pendingCents) {
      throw new Error("El valor del recaudo debe ser mayor a 0 y no superar el saldo pendiente.");
    }

    const pDate = paymentDate || new Date().toISOString().slice(0, 10);
    const now = new Date().toISOString();

    return this.store.transaction(() => {
      const lines = buildPaymentJournalLines({
        invoiceNumber: invoice.invoice_number,
        amountCents,
        treasuryAccountCode,
      });
      const { entryId, entryNumber } = this._insertJournalEntry({
        entryDate: pDate,
        description: `Recaudo ${invoice.invoice_number} vía ${method}`,
        sourceType: "PAYMENT",
        sourceRef: invoice.invoice_number,
        lines,
      });

      this.store.run(
        `INSERT INTO payments (invoice_id, payment_date, amount_cents, method, treasury_account_code, reference, journal_entry_id, created_by_email, created_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
        [invoice.id, pDate, amountCents, method, treasuryAccountCode, reference, entryId, this.auth.currentUser.email, now]
      );

      const newPaidCents = Number(invoice.paid_cents) + amountCents;
      const newStatus = newPaidCents >= Number(invoice.total_receivable_cents) ? "PAGADA" : "PARCIAL";
      this.store.run("UPDATE invoices SET paid_cents = ?, status = ? WHERE id = ?", [
        newPaidCents,
        newStatus,
        invoice.id,
      ]);

      this._audit("RECORD_PAYMENT", "invoices", invoice.invoice_number, `Recaudo ${amountCents} cts · Asiento ${entryNumber}`);
      return { newStatus, entryNumber };
    });
  }

  async voidInvoice(invoiceId) {
    this.auth.assertPermission("void_invoice");
    const invoice = this.store.queryOne("SELECT * FROM invoices WHERE id = ?", [Number(invoiceId)]);
    if (!invoice) throw new Error("Factura no encontrada.");
    if (invoice.status === "ANULADA") throw new Error("La factura ya está anulada.");
    if (Number(invoice.paid_cents) > 0) {
      throw new Error("No se puede anular directamente una factura con recaudos registrados; realiza una nota crédito manual.");
    }

    const originalLines = this.store.queryAll("SELECT * FROM journal_lines WHERE entry_id = ?", [
      invoice.journal_entry_id,
    ]);
    const reversedLines = originalLines.map((ln) => ({
      accountCode: ln.account_code,
      description: `Reversión anulación ${invoice.invoice_number}`,
      debitCents: Number(ln.credit_cents),
      creditCents: Number(ln.debit_cents),
    }));

    return this.store.transaction(() => {
      const { entryNumber } = this._insertJournalEntry({
        entryDate: new Date().toISOString().slice(0, 10),
        description: `Anulación (contra-asiento) Factura ${invoice.invoice_number}`,
        sourceType: "INVOICE_VOID",
        sourceRef: invoice.invoice_number,
        lines: reversedLines,
      });
      this.store.run("UPDATE invoices SET status = 'ANULADA' WHERE id = ?", [invoice.id]);
      this._audit("VOID_INVOICE", "invoices", invoice.invoice_number, `Contra-asiento ${entryNumber}`);
      return { entryNumber };
    });
  }

  // -------------------- EXPENSES --------------------
  async createExpense({
    supplierId = null,
    expenseDate,
    concept,
    expenseAccountCode,
    paymentAccountCode = "111005",
    baseCop,
    ivaRate = 0,
    retefuenteRate = 0,
  }) {
    this.auth.assertPermission("create_expense");
    const baseCents = toCents(baseCop);
    const ivaCents = mulRateCents(baseCents, ivaRate);
    const retefuenteCents = mulRateCents(baseCents, retefuenteRate);
    const netPayableCents = baseCents + ivaCents - retefuenteCents;
    const eDate = expenseDate || new Date().toISOString().slice(0, 10);
    const now = new Date().toISOString();

    return this.store.transaction(() => {
      const expenseNumber = this._nextCode("expenses", "expense_number", "EG");
      const lines = buildExpenseJournalLines({
        concept: `${expenseNumber} — ${concept}`,
        expenseAccountCode,
        baseCents,
        ivaCents,
        retefuenteCents,
        paymentAccountCode,
      });

      const { entryId, entryNumber } = this._insertJournalEntry({
        entryDate: eDate,
        description: `Gasto / Egreso ${expenseNumber}: ${concept}`,
        sourceType: "EXPENSE",
        sourceRef: expenseNumber,
        lines,
      });

      this.store.run(
        `INSERT INTO expenses (
          expense_number, supplier_id, expense_date, concept,
          expense_account_code, payment_account_code,
          base_cents, iva_cents, retefuente_cents, net_payable_cents,
          journal_entry_id, created_by_email, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
        [
          expenseNumber,
          supplierId ? Number(supplierId) : null,
          eDate,
          concept,
          expenseAccountCode,
          paymentAccountCode,
          baseCents,
          ivaCents,
          retefuenteCents,
          netPayableCents,
          entryId,
          this.auth.currentUser.email,
          now,
        ]
      );

      this._audit("CREATE_EXPENSE", "expenses", expenseNumber, `${concept} · Asiento ${entryNumber}`);
      return { expenseNumber, entryNumber };
    });
  }

  listExpenses() {
    return this.store.queryAll(
      `SELECT e.*, p.name AS expense_account_name, tp.legal_name AS supplier_name
         FROM expenses e
         JOIN puc_accounts p ON p.code = e.expense_account_code
         LEFT JOIN third_parties tp ON tp.id = e.supplier_id
        ORDER BY e.id DESC`
    );
  }

  // -------------------- MANUAL JOURNAL --------------------
  async createManualJournalEntry({ entryDate, description, lines }) {
    this.auth.assertPermission("create_journal");
    const preparedLines = lines.map((ln) => ({
      accountCode: ln.accountCode,
      description: ln.description || description,
      debitCents: toCents(ln.debitCop || 0),
      creditCents: toCents(ln.creditCop || 0),
    }));

    return this.store.transaction(() => {
      const { entryNumber } = this._insertJournalEntry({
        entryDate: entryDate || new Date().toISOString().slice(0, 10),
        description,
        sourceType: "MANUAL",
        sourceRef: "MANUAL",
        lines: preparedLines,
      });
      this._audit("CREATE_MANUAL_ENTRY", "journal_entries", entryNumber, description);
      return { entryNumber };
    });
  }

  getJournalEntries() {
    const entries = this.store.queryAll("SELECT * FROM journal_entries ORDER BY id DESC");
    const allLines = this.store.queryAll(
      `SELECT jl.*, p.name AS account_name
         FROM journal_lines jl
         JOIN puc_accounts p ON p.code = jl.account_code
        ORDER BY jl.entry_id DESC, jl.id ASC`
    );
    const byEntry = new Map();
    for (const ln of allLines) {
      if (!byEntry.has(ln.entry_id)) byEntry.set(ln.entry_id, []);
      byEntry.get(ln.entry_id).push(ln);
    }
    return entries.map((e) => ({
      ...e,
      lines: byEntry.get(e.id) || [],
    }));
  }

  // -------------------- FINANCIAL STATEMENTS --------------------
  getTrialBalance() {
    const rows = this.store.queryAll(
      `SELECT p.code, p.name, p.account_class, p.nature,
              COALESCE(SUM(jl.debit_cents), 0) AS total_debit_cents,
              COALESCE(SUM(jl.credit_cents), 0) AS total_credit_cents
         FROM puc_accounts p
         LEFT JOIN journal_lines jl ON jl.account_code = p.code
        WHERE length(p.code) >= 6
        GROUP BY p.code, p.name, p.account_class, p.nature
       HAVING total_debit_cents > 0 OR total_credit_cents > 0
        ORDER BY p.code ASC`
    );

    let sumDebitCents = 0;
    let sumCreditCents = 0;
    const enriched = rows.map((r) => {
      const d = Number(r.total_debit_cents);
      const c = Number(r.total_credit_cents);
      sumDebitCents += d;
      sumCreditCents += c;
      const balanceCents = r.nature === "DEBIT" ? d - c : c - d;
      return { ...r, totalDebitCents: d, totalCreditCents: c, balanceCents };
    });

    return {
      rows: enriched,
      sumDebitCents,
      sumCreditCents,
      isBalanced: sumDebitCents === sumCreditCents,
    };
  }

  getIncomeStatement() {
    const tb = this.getTrialBalance();
    const revenues = tb.rows.filter((r) => r.account_class === "INGRESO");
    const costs = tb.rows.filter((r) => r.account_class === "COSTO");
    const expenses = tb.rows.filter((r) => r.account_class === "GASTO");

    const totalRevenueCents = revenues.reduce((acc, r) => acc + r.balanceCents, 0);
    const totalCostCents = costs.reduce((acc, r) => acc + r.balanceCents, 0);
    const totalExpenseCents = expenses.reduce((acc, r) => acc + r.balanceCents, 0);
    const netIncomeCents = totalRevenueCents - totalCostCents - totalExpenseCents;

    return {
      revenues,
      costs,
      expenses,
      totalRevenueCents,
      totalCostCents,
      totalExpenseCents,
      grossProfitCents: totalRevenueCents - totalCostCents,
      netIncomeCents,
    };
  }

  getBalanceSheet() {
    const tb = this.getTrialBalance();
    const pnl = this.getIncomeStatement();

    const assets = tb.rows.filter((r) => r.account_class === "ACTIVO");
    const liabilities = tb.rows.filter((r) => r.account_class === "PASIVO");
    const equity = tb.rows.filter((r) => r.account_class === "PATRIMONIO");

    const totalAssetsCents = assets.reduce((acc, r) => acc + r.balanceCents, 0);
    // Note: 240802 IVA Descontable is PASIVO class with DEBIT nature, so subtract DEBIT-nature liabilities
    const totalLiabilitiesCents = liabilities.reduce(
      (acc, r) => acc + (r.nature === "CREDIT" ? r.balanceCents : -r.balanceCents),
      0
    );
    const totalBaseEquityCents = equity.reduce((acc, r) => acc + r.balanceCents, 0);
    const totalEquityWithResultCents = totalBaseEquityCents + pnl.netIncomeCents;

    return {
      assets,
      liabilities,
      equity,
      netIncomeCents: pnl.netIncomeCents,
      totalAssetsCents,
      totalLiabilitiesCents,
      totalEquityWithResultCents,
      equationBalanced: totalAssetsCents === totalLiabilitiesCents + totalEquityWithResultCents,
    };
  }

  getDashboardKpis() {
    const pnl = this.getIncomeStatement();
    const bs = this.getBalanceSheet();
    const invStats = this.store.queryOne(
      `SELECT COUNT(*) AS total_count,
              COALESCE(SUM(CASE WHEN status != 'ANULADA' THEN total_receivable_cents ELSE 0 END), 0) AS billed_cents,
              COALESCE(SUM(CASE WHEN status != 'ANULADA' THEN paid_cents ELSE 0 END), 0) AS collected_cents,
              COALESCE(SUM(CASE WHEN status IN ('EMITIDA','PARCIAL') THEN total_receivable_cents - paid_cents ELSE 0 END), 0) AS ar_cents
         FROM invoices`
    );
    const cashRow = this.store.queryOne(
      `SELECT COALESCE(SUM(debit_cents - credit_cents), 0) AS cash_cents
         FROM journal_lines WHERE account_code IN ('110505','111005')`
    );
    const ivaNetRow = this.store.queryOne(
      `SELECT COALESCE(SUM(CASE WHEN account_code='240801' THEN credit_cents - debit_cents ELSE 0 END), 0)
            - COALESCE(SUM(CASE WHEN account_code='240802' THEN debit_cents - credit_cents ELSE 0 END), 0) AS iva_payable_cents
         FROM journal_lines WHERE account_code IN ('240801','240802')`
    );

    return {
      revenueCents: pnl.totalRevenueCents,
      expensesCents: pnl.totalCostCents + pnl.totalExpenseCents,
      netIncomeCents: pnl.netIncomeCents,
      cashCents: Number(cashRow?.cash_cents || 0),
      accountsReceivableCents: Number(invStats?.ar_cents || 0),
      ivaPayableCents: Number(ivaNetRow?.iva_payable_cents || 0),
      invoicesCount: Number(invStats?.total_count || 0),
      equationBalanced: bs.equationBalanced,
      ivaThresholdStatus: this.getAnnualIvaThresholdStatus(),
    };
  }

  listPucAuxiliaryAccounts() {
    return this.store.queryAll("SELECT * FROM puc_accounts WHERE length(code) >= 6 ORDER BY code ASC");
  }

  getAuditLog(limit = 100) {
    return this.store.queryAll("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", [limit]);
  }

  // -------------------- OPTIONAL DEMO SEED --------------------
  async seedSampleBusinessData() {
    this.auth.assertPermission("create_journal");
    const existing = this.store.queryOne("SELECT COUNT(*) AS cnt FROM third_parties");
    if (Number(existing?.cnt || 0) > 0) {
      throw new Error("Ya existen terceros/movimientos en la base de datos.");
    }

    // 1. Capital inicial en Bancos (Partida Doble: 111005 vs 310505)
    await this.createManualJournalEntry({
      entryDate: new Date().toISOString().slice(0, 10),
      description: "Aporte de capital inicial DagroBI · StatsFirm Colombia",
      lines: [
        { accountCode: "111005", description: "Consignación capital inicial", debitCop: 25000000, creditCop: 0 },
        { accountCode: "310505", description: "Capital suscrito y pagado", debitCop: 0, creditCop: 25000000 },
      ],
    });

    // 2. Clientes y Proveedores reales de ejemplo
    const client1 = await this.createThirdParty({
      partyType: "CLIENTE",
      legalName: "Comercializadora Agrícola Corabastos S.A.S.",
      nitDigits: "900456789",
      taxRegime: "RESPONSABLE_IVA",
      email: "compras@agrocorabastos.co",
      phone: "+57 310 555 0101",
      city: "Bogotá D.C.",
    });
    const supplier1 = await this.createThirdParty({
      partyType: "PROVEEDOR",
      legalName: "Google Cloud Colombia / Infraestructura Cloud",
      nitDigits: "900777888",
      taxRegime: "RESPONSABLE_IVA",
      email: "billing@cloud.example.com",
      phone: "+57 601 555 0199",
      city: "Bogotá D.C.",
    });

    // 3. Factura multi-servicio (2 servicios S2 + S3 -> -12% automático + IVA 19% + ReteFuente 6%)
    const demoServices = ["S2-STD", "S3-STD"].map((code) => {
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

    const inv = await this.createInvoice({
      customerId: client1.id,
      issueDate: new Date().toISOString().slice(0, 10),
      dueDate: new Date(Date.now() + 30 * 86400000).toISOString().slice(0, 10),
      items: demoServices,
      autoBundleDiscount: true,
      ivaRate: 0.19,
      retefuenteRate: 0.06,
      reteicaRate: 0.00966,
      notes: "Bundle 2 servicios (-12% aplicado automáticamente según Matriz DagroBI).",
    });

    // 4. Recaudo del 50% de anticipo
    const det = this.getInvoiceDetails(inv.invoiceId);
    const halfCop = Math.round(Number(det.invoice.total_receivable_cents) / 2) / 100;
    await this.recordPayment({
      invoiceId: inv.invoiceId,
      amountCop: halfCop,
      method: "Transferencia Bancaria PSE",
      treasuryAccountCode: "111005",
      reference: "TRX-ANTICIPO-50",
    });

    // 5. Gasto operativo Cloud Run + Databricks
    await this.createExpense({
      supplierId: supplier1.id,
      concept: "Infraestructura Cloud Run & Databricks SQL Warehouse",
      expenseAccountCode: "513505",
      paymentAccountCode: "111005",
      baseCop: 1450000,
      ivaRate: 0.19,
      retefuenteRate: 0,
    });
  }
}
