/**
 * DagroBI Accounting & Invoicing SPA Controller (Presentation Layer).
 * Strict XSS escaping, RBAC UI gating, live tax/bundle calculations, and print/PDF support.
 */

import { AccountingFacade } from "../application/accountingFacade.js";
import { AuthService } from "../application/authService.js";
import { formatCOP, fromCents } from "../domain/money.js";
import { computeDianNitDv } from "../domain/nitValidator.js";
import { priceInvoiceItems } from "../domain/pricingEngine.js";
import { DAGROBI_COMPANY_INFO, DAGROBI_SERVICES, findServiceByCode } from "../domain/serviceCatalog.js";
import { resolveTaxStrategy } from "../domain/taxEngine.js";
import { buildCsvContent, triggerDownload } from "../infrastructure/csvExporter.js";
import { SqliteStore } from "../infrastructure/sqliteStore.js";
import { SupabaseAdapter } from "../infrastructure/supabaseAdapter.js";

const store = new SqliteStore();
const auth = new AuthService(store);
const facade = new AccountingFacade(store, auth);
const supabase = new SupabaseAdapter();

const state = {
  activeView: "dashboard",
  invoiceDraftItems: [],
  journalDraftLines: [
    { accountCode: "111005", description: "", debitCop: "", creditCop: "" },
    { accountCode: "310505", description: "", debitCop: "", creditCop: "" },
  ],
};

function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function toast(message, isError = false) {
  const container = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = `toast ${isError ? "toast-err" : "toast-ok"}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => el.remove(), 4200);
}

function todayISO(offsetDays = 0) {
  return new Date(Date.now() + offsetDays * 86400000).toISOString().slice(0, 10);
}

function showModal(title, htmlContent) {
  document.getElementById("modal-title").textContent = title;
  document.getElementById("modal-body").innerHTML = htmlContent;
  document.getElementById("modal-overlay").classList.remove("hidden");
}

function closeModal() {
  document.getElementById("modal-overlay").classList.add("hidden");
}

// -------------------- BOOTSTRAP & AUTH --------------------
async function initApp() {
  const banner = document.getElementById("db-loading-banner");
  try {
    await store.init();
    banner.classList.add("hidden");
  } catch (err) {
    banner.textContent = `Error inicializando SQLite WASM: ${err.message}`;
    banner.style.background = "#fee2e2";
    banner.style.color = "#991b1b";
    return;
  }

  bindGlobalEvents();
  const user = auth.restoreSession();
  if (user) {
    enterWorkspace(user);
  } else {
    renderAuthForm();
  }
}

function renderAuthForm() {
  document.getElementById("app-shell").classList.add("hidden");
  document.getElementById("auth-screen").classList.remove("hidden");
  const hasUsers = auth.hasAnyUsers();
  document.getElementById("bootstrap-form").classList.toggle("hidden", hasUsers);
  document.getElementById("login-form").classList.toggle("hidden", !hasUsers);
}

function enterWorkspace(user) {
  document.getElementById("auth-screen").classList.add("hidden");
  document.getElementById("app-shell").classList.remove("hidden");
  document.getElementById("user-name-display").textContent = `${user.fullName} (${user.email})`;
  document.getElementById("user-role-badge").textContent = `ROL: ${user.role}`;

  // Set default dates
  document.getElementById("inv-date").value = todayISO(0);
  document.getElementById("inv-due-date").value = todayISO(30);
  document.getElementById("exp-date").value = todayISO(0);
  document.getElementById("jrn-date").value = todayISO(0);

  populateStaticPickers();
  if (state.invoiceDraftItems.length === 0) {
    addServiceToDraft("DG-S3-STD");
  }
  switchView("dashboard");
}

function refreshServicePicker() {
  const brandFilter = document.getElementById("inv-brand-filter")?.value || "ALL";
  const services = facade.listAllServices(brandFilter);
  const svcPicker = document.getElementById("inv-service-picker");
  svcPicker.innerHTML = services
    .map(
      (s) => `<option value="${esc(s.code)}">${esc(s.code)} · ${esc(s.name)} (${formatCOP(s.priceCop * 100)})</option>`
    )
    .join("");
}

function populateStaticPickers() {
  refreshServicePicker();

  const expAccountSelect = document.getElementById("exp-account");
  const expenseAccounts = facade
    .listPucAuxiliaryAccounts()
    .filter((a) => a.account_class === "GASTO" || a.account_class === "COSTO");
  expAccountSelect.innerHTML = expenseAccounts
    .map((a) => `<option value="${esc(a.code)}">${esc(a.code)} — ${esc(a.name)}</option>`)
    .join("");

  // Populate Supabase config
  document.getElementById("sb-url").value = supabase.config.url || "";
  document.getElementById("sb-key").value = supabase.config.anonKey || "";
}

function switchView(viewName) {
  state.activeView = viewName;
  document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
  document.getElementById(`view-${viewName}`).classList.remove("hidden");
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === viewName);
  });
  renderCurrentView();
}

function renderCurrentView() {
  if (state.activeView === "dashboard") renderDashboard();
  else if (state.activeView === "invoicing") renderInvoicing();
  else if (state.activeView === "parties") renderParties();
  else if (state.activeView === "expenses") renderExpenses();
  else if (state.activeView === "journal") renderJournal();
  else if (state.activeView === "reports") renderReports();
  else if (state.activeView === "admin") renderAdmin();
}

// -------------------- DASHBOARD --------------------
function renderDashboard() {
  const kpis = facade.getDashboardKpis();
  const hasParties = facade.listThirdParties().length > 0;
  document.getElementById("seed-demo-btn").classList.toggle("hidden", hasParties || !auth.can("create_journal"));

  document.getElementById("kpi-grid").innerHTML = [
    { label: "Ingresos Operacionales", value: formatCOP(kpis.revenueCents) },
    { label: "Costos y Gastos", value: formatCOP(kpis.expensesCents) },
    { label: "Utilidad Neta", value: formatCOP(kpis.netIncomeCents) },
    { label: "Disponible (Caja + Bancos)", value: formatCOP(kpis.cashCents) },
    { label: "Cartera por Cobrar (CxC)", value: formatCOP(kpis.accountsReceivableCents) },
    { label: "IVA Neto por Pagar", value: formatCOP(kpis.ivaPayableCents) },
  ]
    .map(
      (k) => `<div class="kpi-card"><div class="kpi-label">${esc(k.label)}</div><div class="kpi-value">${esc(k.value)}</div></div>`
    )
    .join("");

  const recent = facade.listInvoices().slice(0, 6);
  document.getElementById("dash-recent-invoices").innerHTML = recent.length
    ? `<div class="table-wrap"><table class="data-table"><thead><tr><th>N°</th><th>Cliente</th><th>Estado</th><th class="text-right">Neto Cobrar</th></tr></thead><tbody>${recent
        .map(
          (i) => `<tr>
            <td><strong>${esc(i.invoice_number)}</strong></td>
            <td>${esc(i.customer_name)}</td>
            <td><span class="pill ${statusPill(i.status)}">${esc(i.status)}</span></td>
            <td class="text-right">${esc(formatCOP(i.total_receivable_cents))}</td>
          </tr>`
        )
        .join("")}</tbody></table></div>`
    : `<p class="muted">Aún no hay facturas emitidas. Usa <strong>+ Nueva Factura</strong> o carga el escenario demo.</p>`;

  const tb = facade.getTrialBalance();
  document.getElementById("dash-integrity-panel").innerHTML = `
    <div class="stack">
      <div><strong>Partida Doble Libro Diario:</strong> <span class="pill ${tb.isBalanced ? "pill-ok" : "pill-danger"}">${tb.isBalanced ? "CUADRADO (ΣD = ΣC)" : "DESCUADRADO"}</span></div>
      <div><strong>Ecuación Patrimonial (A = P + Pat):</strong> <span class="pill ${kpis.equationBalanced ? "pill-ok" : "pill-danger"}">${kpis.equationBalanced ? "VERIFICADA" : "REVISAR"}</span></div>
      <div><strong>Total Facturas Registradas:</strong> ${kpis.invoicesCount}</div>
      <div><strong>Persistencia Activa:</strong> SQLite 3 WASM + IndexedDB (${supabase.config.enabled ? "Cloud Supabase configurado" : "Local-First"})</div>
    </div>`;
}

function statusPill(status) {
  if (status === "PAGADA") return "pill-ok";
  if (status === "PARCIAL") return "pill-warn";
  if (status === "ANULADA") return "pill-danger";
  return "pill-info";
}

// -------------------- INVOICING --------------------
function addServiceToDraft(serviceCode) {
  const svc = findServiceByCode(serviceCode, facade.listCustomServices());
  if (!svc) return;
  state.invoiceDraftItems.push({
    serviceCode: svc.code,
    family: svc.family,
    description: svc.name,
    quantity: 1,
    unitPriceCop: svc.priceCop,
    pucRevenueCode: svc.pucRevenueCode,
    bundleEligible: svc.bundleEligible,
  });
  renderInvoiceDraft();
}

function renderInvoiceDraft() {
  const tbody = document.getElementById("inv-items-tbody");
  tbody.innerHTML = state.invoiceDraftItems
    .map(
      (item, idx) => `<tr>
        <td><strong>${esc(item.serviceCode)}</strong></td>
        <td><input type="text" data-draft-field="description" data-idx="${idx}" value="${esc(item.description)}" /></td>
        <td><input type="number" min="1" step="1" style="width:70px" data-draft-field="quantity" data-idx="${idx}" value="${esc(item.quantity)}" /></td>
        <td><input type="number" min="0" step="1000" style="width:130px" data-draft-field="unitPriceCop" data-idx="${idx}" value="${esc(item.unitPriceCop)}" /></td>
        <td><code>${esc(item.pucRevenueCode)}</code></td>
        <td><button type="button" class="btn btn-outline btn-sm" data-remove-draft="${idx}">✕</button></td>
      </tr>`
    )
    .join("");

  updateInvoiceLiveSummary();
}

function updateInvoiceLiveSummary() {
  const box = document.getElementById("inv-live-summary");
  if (!state.invoiceDraftItems.length) {
    box.innerHTML = `<span class="muted">Agrega al menos un servicio DagroBI para calcular impuestos y rebajas.</span>`;
    return;
  }
  try {
    const autoBundle = document.getElementById("inv-auto-bundle").checked;
    const customerSelect = document.getElementById("inv-customer");
    const selectedCustomer = facade.listThirdParties("CLIENTE").find((c) => String(c.id) === customerSelect.value);
    const pricing = priceInvoiceItems(state.invoiceDraftItems, autoBundle);
    const strategy = resolveTaxStrategy(selectedCustomer?.tax_regime || "RESPONSABLE_IVA");
    const tax = strategy.calculate({
      subtotalCents: pricing.subtotalCents,
      ivaRate: Number(document.getElementById("inv-iva-rate").value),
      retefuenteRate: Number(document.getElementById("inv-retefuente-rate").value),
      reteicaRate: Number(document.getElementById("inv-reteica-rate").value),
    });

    box.innerHTML = `
      <div><div class="small muted">Bruto</div><strong>${esc(formatCOP(pricing.grossCents))}</strong></div>
      <div><div class="small muted">Rebaja Bundle (${Math.round(pricing.bundleDiscountRate * 100)}%)</div><strong>-${esc(formatCOP(pricing.discountCents))}</strong></div>
      <div><div class="small muted">Subtotal Neto</div><strong>${esc(formatCOP(tax.subtotalCents))}</strong></div>
      <div><div class="small muted">IVA (${Math.round(tax.ivaRate * 100)}%)</div><strong>+${esc(formatCOP(tax.ivaCents))}</strong></div>
      <div><div class="small muted">Retenciones</div><strong>-${esc(formatCOP(tax.retefuenteCents + tax.reteicaCents))}</strong></div>
      <div><div class="small muted">Total Neto a Cobrar</div><strong style="font-size:1.1rem;color:var(--emerald-dark)">${esc(formatCOP(tax.totalReceivableCents))}</strong></div>
    `;
  } catch (err) {
    box.innerHTML = `<span style="color:var(--danger)">${esc(err.message)}</span>`;
  }
}

function renderInvoicing() {
  const customers = facade.listThirdParties("CLIENTE");
  const select = document.getElementById("inv-customer");
  const prev = select.value;
  select.innerHTML = customers.length
    ? customers.map((c) => `<option value="${c.id}">${esc(c.legal_name)} (NIT ${esc(c.nit_digits)}-${esc(c.nit_dv)})</option>`).join("")
    : `<option value="">-- Primero crea un Cliente en Terceros --</option>`;
  if (prev && customers.some((c) => String(c.id) === prev)) select.value = prev;

  document.getElementById("invoice-builder-card").classList.toggle("hidden", !auth.can("create_invoice"));
  renderInvoiceDraft();

  const invoices = facade.listInvoices();
  const container = document.getElementById("invoices-table-container");
  if (!invoices.length) {
    container.innerHTML = `<p class="muted">No hay facturas emitidas aún.</p>`;
    return;
  }

  container.innerHTML = `<div class="table-wrap"><table class="data-table">
    <thead><tr>
      <th>Factura</th><th>Fecha</th><th>Cliente</th><th>Estado</th>
      <th class="text-right">Subtotal</th><th class="text-right">IVA</th>
      <th class="text-right">Neto Cobrar</th><th class="text-right">Saldo</th><th>Acciones</th>
    </tr></thead>
    <tbody>${invoices
      .map((inv) => {
        const pending = Number(inv.total_receivable_cents) - Number(inv.paid_cents);
        return `<tr>
          <td><strong>${esc(inv.invoice_number)}</strong></td>
          <td>${esc(inv.issue_date)}</td>
          <td>${esc(inv.customer_name)}</td>
          <td><span class="pill ${statusPill(inv.status)}">${esc(inv.status)}</span></td>
          <td class="text-right">${esc(formatCOP(inv.subtotal_cents))}</td>
          <td class="text-right">${esc(formatCOP(inv.iva_cents))}</td>
          <td class="text-right"><strong>${esc(formatCOP(inv.total_receivable_cents))}</strong></td>
          <td class="text-right">${esc(formatCOP(inv.status === "ANULADA" ? 0 : pending))}</td>
          <td class="inline-controls">
            <button class="btn btn-outline btn-sm" data-view-invoice="${inv.id}">Ver/PDF</button>
            ${pending > 0 && inv.status !== "ANULADA" && auth.can("record_payment") ? `<button class="btn btn-primary btn-sm" data-pay-invoice="${inv.id}">Cobrar</button>` : ""}
            ${inv.status === "EMITIDA" && Number(inv.paid_cents) === 0 && auth.can("void_invoice") ? `<button class="btn btn-danger btn-sm" data-void-invoice="${inv.id}">Anular</button>` : ""}
          </td>
        </tr>`;
      })
      .join("")}</tbody></table></div>`;
}

function openInvoicePrintModal(invoiceId) {
  const details = facade.getInvoiceDetails(invoiceId);
  if (!details) return;
  const { invoice, items, payments } = details;
  const html = `
    <div class="invoice-sheet">
      <div class="flex-between">
        <div>
          <h2 style="margin:0;color:var(--emerald-dark)">${esc(DAGROBI_COMPANY_INFO.brandName)}</h2>
          <div class="small muted">NIT ${esc(DAGROBI_COMPANY_INFO.nit)} · ${esc(DAGROBI_COMPANY_INFO.regime)}</div>
          <div class="small muted">${esc(DAGROBI_COMPANY_INFO.city)} · ${esc(DAGROBI_COMPANY_INFO.email)} · ${esc(DAGROBI_COMPANY_INFO.website)}</div>
        </div>
        <div class="text-right">
          <div class="pill ${statusPill(invoice.status)}">${esc(invoice.status)}</div>
          <h3 style="margin:0.3rem 0">FACTURA DE VENTA ${esc(invoice.invoice_number)}</h3>
          <div class="small">Emisión: ${esc(invoice.issue_date)} · Vence: ${esc(invoice.due_date)}</div>
        </div>
      </div>
      <hr />
      <div class="grid-2 small">
        <div><strong>Cliente:</strong> ${esc(invoice.customer_name)}<br/><strong>NIT:</strong> ${esc(invoice.nit_digits)}-${esc(invoice.nit_dv)} (${esc(invoice.tax_regime)})</div>
        <div><strong>Ciudad:</strong> ${esc(invoice.customer_city || "N/A")}<br/><strong>Correo:</strong> ${esc(invoice.customer_email || "N/A")}</div>
      </div>
      <table class="data-table mt-1">
        <thead><tr><th>Código</th><th>Descripción</th><th>Cant.</th><th class="text-right">Unitario</th><th class="text-right">Dcto.</th><th class="text-right">Subtotal</th></tr></thead>
        <tbody>${items
          .map(
            (it) => `<tr>
              <td>${esc(it.service_code)}</td>
              <td>${esc(it.description)}</td>
              <td>${esc(it.quantity)}</td>
              <td class="text-right">${esc(formatCOP(it.unit_price_cents))}</td>
              <td class="text-right">-${esc(formatCOP(it.discount_cents))}</td>
              <td class="text-right">${esc(formatCOP(it.net_subtotal_cents))}</td>
            </tr>`
          )
          .join("")}</tbody>
      </table>
      <div class="mt-1 text-right">
        <div>Subtotal: <strong>${esc(formatCOP(invoice.subtotal_cents))}</strong></div>
        <div>IVA (${Math.round(invoice.iva_rate * 100)}%): <strong>${esc(formatCOP(invoice.iva_cents))}</strong></div>
        <div>ReteFuente: <strong>-${esc(formatCOP(invoice.retefuente_cents))}</strong> · ReteICA: <strong>-${esc(formatCOP(invoice.reteica_cents))}</strong></div>
        <h3 style="margin:0.5rem 0;color:var(--emerald-dark)">Total Neto a Pagar: ${esc(formatCOP(invoice.total_receivable_cents))}</h3>
        <div class="small muted">Pagado: ${esc(formatCOP(invoice.paid_cents))} · Saldo pendiente: ${esc(formatCOP(Math.max(0, invoice.total_receivable_cents - invoice.paid_cents)))}</div>
      </div>
      ${invoice.notes ? `<p class="small muted mt-1"><strong>Notas:</strong> ${esc(invoice.notes)}</p>` : ""}
      ${payments.length ? `<hr /><h4>Recaudos Aplicados</h4><ul class="small">${payments.map((p) => `<li>${esc(p.payment_date)} · ${esc(formatCOP(p.amount_cents))} · ${esc(p.method)} (${esc(p.reference || "Sin ref.")})</li>`).join("")}</ul>` : ""}
    </div>
    <div class="flex-end mt-1 no-print">
      <button class="btn btn-primary" onclick="window.print()">Imprimir / Guardar PDF</button>
    </div>`;
  showModal(`Factura ${invoice.invoice_number}`, html);
}

function openPaymentModal(invoiceId) {
  const details = facade.getInvoiceDetails(invoiceId);
  if (!details) return;
  const { invoice } = details;
  const pendingCop = fromCents(Number(invoice.total_receivable_cents) - Number(invoice.paid_cents));
  const html = `
    <form id="modal-payment-form" class="stack">
      <p>Factura <strong>${esc(invoice.invoice_number)}</strong> — Saldo pendiente: <strong>${esc(formatCOP(invoice.total_receivable_cents - invoice.paid_cents))}</strong></p>
      <div class="grid-2">
        <label>Fecha de Recaudo <input type="date" id="pay-date" value="${todayISO(0)}" required /></label>
        <label>Valor Recibido (COP) <input type="number" id="pay-amount" value="${pendingCop}" min="1" max="${pendingCop}" step="any" required /></label>
      </div>
      <div class="grid-2">
        <label>Medio de Pago
          <select id="pay-method">
            <option value="Transferencia Bancaria PSE">Transferencia Bancaria PSE</option>
            <option value="Consignación Bancolombia">Consignación Bancaria</option>
            <option value="Efectivo / Caja">Efectivo / Caja</option>
            <option value="Tarjeta / Pasarela">Tarjeta / Pasarela</option>
          </select>
        </label>
        <label>Cuenta Tesorería PUC
          <select id="pay-treasury">
            <option value="111005">111005 — Bancos Moneda Nacional</option>
            <option value="110505">110505 — Caja General</option>
          </select>
        </label>
      </div>
      <label>Referencia / Comprobante <input type="text" id="pay-ref" placeholder="TRX-009281" /></label>
      <button type="submit" class="btn btn-primary">Registrar Recaudo y Contabilizar</button>
    </form>`;
  showModal(`Registrar Recaudo — ${invoice.invoice_number}`, html);

  document.getElementById("modal-payment-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await facade.recordPayment({
        invoiceId,
        paymentDate: document.getElementById("pay-date").value,
        amountCop: document.getElementById("pay-amount").value,
        method: document.getElementById("pay-method").value,
        treasuryAccountCode: document.getElementById("pay-treasury").value,
        reference: document.getElementById("pay-ref").value,
      });
      closeModal();
      toast(`Recaudo contabilizado (${res.entryNumber}). Estado: ${res.newStatus}.`);
      renderInvoicing();
    } catch (err) {
      toast(err.message, true);
    }
  });
}

// -------------------- THIRD PARTIES --------------------
function renderParties() {
  const parties = facade.listThirdParties();
  const container = document.getElementById("parties-table-container");
  if (!parties.length) {
    container.innerHTML = `<p class="muted">No hay terceros registrados aún.</p>`;
    return;
  }
  container.innerHTML = `<div class="table-wrap"><table class="data-table">
    <thead><tr><th>Tipo</th><th>Razón Social</th><th>NIT-DV</th><th>Régimen</th><th>Ciudad</th></tr></thead>
    <tbody>${parties
      .map(
        (p) => `<tr>
          <td><span class="pill pill-info">${esc(p.party_type)}</span></td>
          <td><strong>${esc(p.legal_name)}</strong><div class="small muted">${esc(p.email || "")}</div></td>
          <td><code>${esc(p.nit_digits)}-${esc(p.nit_dv)}</code></td>
          <td>${esc(p.tax_regime)}</td>
          <td>${esc(p.city || "")}</td>
        </tr>`
      )
      .join("")}</tbody></table></div>`;
}

// -------------------- EXPENSES --------------------
function renderExpenses() {
  const suppliers = facade.listThirdParties("PROVEEDOR");
  document.getElementById("exp-supplier").innerHTML =
    `<option value="">-- Proveedor genérico / sin asignar --</option>` +
    suppliers.map((s) => `<option value="${s.id}">${esc(s.legal_name)} (${esc(s.nit_digits)}-${esc(s.nit_dv)})</option>`).join("");

  const expenses = facade.listExpenses();
  const container = document.getElementById("expenses-table-container");
  if (!expenses.length) {
    container.innerHTML = `<p class="muted">No hay gastos registrados aún.</p>`;
    return;
  }
  container.innerHTML = `<div class="table-wrap"><table class="data-table">
    <thead><tr><th>Egreso</th><th>Fecha</th><th>Concepto</th><th>PUC</th><th class="text-right">Base</th><th class="text-right">Neto</th></tr></thead>
    <tbody>${expenses
      .map(
        (e) => `<tr>
          <td><strong>${esc(e.expense_number)}</strong></td>
          <td>${esc(e.expense_date)}</td>
          <td>${esc(e.concept)}<div class="small muted">${esc(e.supplier_name || "")}</div></td>
          <td><code>${esc(e.expense_account_code)}</code></td>
          <td class="text-right">${esc(formatCOP(e.base_cents))}</td>
          <td class="text-right"><strong>${esc(formatCOP(e.net_payable_cents))}</strong></td>
        </tr>`
      )
      .join("")}</tbody></table></div>`;
}

// -------------------- JOURNAL --------------------
function renderJournal() {
  const auxAccounts = facade.listPucAuxiliaryAccounts();
  const optionsHtml = auxAccounts
    .map((a) => `<option value="${esc(a.code)}">${esc(a.code)} — ${esc(a.name)}</option>`)
    .join("");

  const tbody = document.getElementById("jrn-lines-tbody");
  tbody.innerHTML = state.journalDraftLines
    .map(
      (ln, idx) => `<tr>
        <td><select data-jrn-field="accountCode" data-idx="${idx}">${optionsHtml}</select></td>
        <td><input type="text" data-jrn-field="description" data-idx="${idx}" value="${esc(ln.description)}" placeholder="Detalle" /></td>
        <td><input type="number" min="0" step="any" style="width:125px" data-jrn-field="debitCop" data-idx="${idx}" value="${esc(ln.debitCop)}" /></td>
        <td><input type="number" min="0" step="any" style="width:125px" data-jrn-field="creditCop" data-idx="${idx}" value="${esc(ln.creditCop)}" /></td>
        <td><button type="button" class="btn btn-outline btn-sm" data-remove-jrn="${idx}">✕</button></td>
      </tr>`
    )
    .join("");

  state.journalDraftLines.forEach((ln, idx) => {
    const sel = tbody.querySelector(`select[data-idx="${idx}"]`);
    if (sel) sel.value = ln.accountCode;
  });
  updateJournalBalanceIndicator();

  const entries = facade.getJournalEntries();
  const listEl = document.getElementById("journal-list-container");
  if (!entries.length) {
    listEl.innerHTML = `<p class="muted">No hay asientos contables en el Libro Diario.</p>`;
    return;
  }

  listEl.innerHTML = entries
    .map(
      (e) => `<div class="card" style="margin-bottom:0.85rem;background:#fbfcfa">
        <div class="flex-between">
          <div><strong>${esc(e.entry_number)}</strong> · ${esc(e.entry_date)} · ${esc(e.description)}</div>
          <span class="pill pill-info">${esc(e.source_type)}</span>
        </div>
        <table class="data-table mt-1">
          <thead><tr><th>PUC</th><th>Cuenta</th><th>Detalle</th><th class="text-right">Débito</th><th class="text-right">Crédito</th></tr></thead>
          <tbody>${e.lines
            .map(
              (l) => `<tr>
                <td><code>${esc(l.account_code)}</code></td>
                <td>${esc(l.account_name)}</td>
                <td>${esc(l.description)}</td>
                <td class="text-right">${l.debit_cents ? esc(formatCOP(l.debit_cents)) : "—"}</td>
                <td class="text-right">${l.credit_cents ? esc(formatCOP(l.credit_cents)) : "—"}</td>
              </tr>`
            )
            .join("")}</tbody>
        </table>
      </div>`
    )
    .join("");
}

function updateJournalBalanceIndicator() {
  const sumD = state.journalDraftLines.reduce((acc, l) => acc + (Number(l.debitCop) || 0), 0);
  const sumC = state.journalDraftLines.reduce((acc, l) => acc + (Number(l.creditCop) || 0), 0);
  const diff = Math.round((sumD - sumC) * 100);
  const el = document.getElementById("jrn-balance-indicator");
  el.textContent = `Débitos: ${formatCOP(sumD * 100)} | Créditos: ${formatCOP(sumC * 100)} | ${diff === 0 && sumD > 0 ? "CUADRADO" : `Diferencia: ${formatCOP(Math.abs(diff))}`}`;
  el.style.color = diff === 0 && sumD > 0 ? "var(--success)" : "var(--danger)";
}

// -------------------- REPORTS --------------------
function renderReports() {
  const pnl = facade.getIncomeStatement();
  const bs = facade.getBalanceSheet();
  const tb = facade.getTrialBalance();

  document.getElementById("report-income-statement").innerHTML = `
    <table class="data-table">
      <tbody>
        <tr><td><strong>Ingresos Operacionales (4)</strong></td><td class="text-right"><strong>${esc(formatCOP(pnl.totalRevenueCents))}</strong></td></tr>
        ${pnl.revenues.map((r) => `<tr><td class="small muted">&nbsp;&nbsp;${esc(r.code)} ${esc(r.name)}</td><td class="text-right small">${esc(formatCOP(r.balanceCents))}</td></tr>`).join("")}
        <tr><td><strong>Costos de Prestación (6)</strong></td><td class="text-right">-${esc(formatCOP(pnl.totalCostCents))}</td></tr>
        <tr><td><strong>Utilidad Bruta</strong></td><td class="text-right"><strong>${esc(formatCOP(pnl.grossProfitCents))}</strong></td></tr>
        <tr><td><strong>Gastos Operacionales (5)</strong></td><td class="text-right">-${esc(formatCOP(pnl.totalExpenseCents))}</td></tr>
        ${pnl.expenses.map((r) => `<tr><td class="small muted">&nbsp;&nbsp;${esc(r.code)} ${esc(r.name)}</td><td class="text-right small">${esc(formatCOP(r.balanceCents))}</td></tr>`).join("")}
        <tr style="background:var(--emerald-soft)"><td><strong>UTILIDAD NETA DEL EJERCICIO</strong></td><td class="text-right"><strong>${esc(formatCOP(pnl.netIncomeCents))}</strong></td></tr>
      </tbody>
    </table>`;

  document.getElementById("report-balance-sheet").innerHTML = `
    <table class="data-table">
      <tbody>
        <tr><td><strong>TOTAL ACTIVO (1)</strong></td><td class="text-right"><strong>${esc(formatCOP(bs.totalAssetsCents))}</strong></td></tr>
        ${bs.assets.map((r) => `<tr><td class="small muted">&nbsp;&nbsp;${esc(r.code)} ${esc(r.name)}</td><td class="text-right small">${esc(formatCOP(r.balanceCents))}</td></tr>`).join("")}
        <tr><td><strong>TOTAL PASIVO (2)</strong></td><td class="text-right"><strong>${esc(formatCOP(bs.totalLiabilitiesCents))}</strong></td></tr>
        ${bs.liabilities.map((r) => `<tr><td class="small muted">&nbsp;&nbsp;${esc(r.code)} ${esc(r.name)}</td><td class="text-right small">${esc(formatCOP(r.nature === "CREDIT" ? r.balanceCents : -r.balanceCents))}</td></tr>`).join("")}
        <tr><td><strong>PATRIMONIO + UTILIDAD (3)</strong></td><td class="text-right"><strong>${esc(formatCOP(bs.totalEquityWithResultCents))}</strong></td></tr>
        <tr style="background:var(--emerald-soft)"><td><strong>PASIVO + PATRIMONIO</strong></td><td class="text-right"><strong>${esc(formatCOP(bs.totalLiabilitiesCents + bs.totalEquityWithResultCents))}</strong> <span class="pill ${bs.equationBalanced ? "pill-ok" : "pill-danger"}">${bs.equationBalanced ? "OK" : "ERR"}</span></td></tr>
      </tbody>
    </table>`;

  document.getElementById("report-trial-balance").innerHTML = tb.rows.length
    ? `<div class="table-wrap"><table class="data-table">
        <thead><tr><th>PUC</th><th>Cuenta</th><th>Clase</th><th class="text-right">Débitos</th><th class="text-right">Créditos</th><th class="text-right">Saldo</th></tr></thead>
        <tbody>${tb.rows
          .map(
            (r) => `<tr>
              <td><code>${esc(r.code)}</code></td>
              <td>${esc(r.name)}</td>
              <td>${esc(r.account_class)}</td>
              <td class="text-right">${esc(formatCOP(r.totalDebitCents))}</td>
              <td class="text-right">${esc(formatCOP(r.totalCreditCents))}</td>
              <td class="text-right"><strong>${esc(formatCOP(r.balanceCents))}</strong></td>
            </tr>`
          )
          .join("")}
          <tr style="background:#f9faf9"><td colspan="3"><strong>TOTALES BALANCE DE PRUEBA</strong></td><td class="text-right"><strong>${esc(formatCOP(tb.sumDebitCents))}</strong></td><td class="text-right"><strong>${esc(formatCOP(tb.sumCreditCents))}</strong></td><td class="text-right"><span class="pill ${tb.isBalanced ? "pill-ok" : "pill-danger"}">${tb.isBalanced ? "CUADRADO" : "DESCUADRADO"}</span></td></tr>
        </tbody></table></div>`
    : `<p class="muted">Sin movimientos contables registrados aún.</p>`;
}

// -------------------- ADMIN & SQL CONSOLE --------------------
function renderAdmin() {
  const users = auth.listUsers();
  document.getElementById("users-table-container").innerHTML = `<table class="data-table">
    <thead><tr><th>Nombre</th><th>Correo</th><th>Rol</th></tr></thead>
    <tbody>${users.map((u) => `<tr><td>${esc(u.full_name)}</td><td>${esc(u.email)}</td><td><span class="pill pill-info">${esc(u.role)}</span></td></tr>`).join("")}</tbody></table>`;

  const logs = facade.getAuditLog(30);
  document.getElementById("audit-log-container").innerHTML = `<div class="table-wrap"><table class="data-table">
    <thead><tr><th>Fecha</th><th>Usuario</th><th>Acción</th><th>Entidad</th><th>Detalle</th></tr></thead>
    <tbody>${logs.map((l) => `<tr><td class="small">${esc(l.created_at.slice(0, 19).replace("T", " "))}</td><td>${esc(l.user_email)}</td><td><code>${esc(l.action)}</code></td><td>${esc(l.entity)} #${esc(l.entity_ref)}</td><td class="small">${esc(l.details)}</td></tr>`).join("")}</tbody></table></div>`;
}

// -------------------- EVENT BINDING --------------------
function bindGlobalEvents() {
  document.getElementById("bootstrap-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const user = await auth.bootstrapAdmin({
        fullName: document.getElementById("boot-name").value,
        email: document.getElementById("boot-email").value,
        password: document.getElementById("boot-password").value,
      });
      toast("Administrador creado con PBKDF2-SHA256.");
      enterWorkspace(user);
    } catch (err) {
      toast(err.message, true);
    }
  });

  document.getElementById("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const user = await auth.login({
        email: document.getElementById("login-email").value,
        password: document.getElementById("login-password").value,
      });
      toast(`Bienvenido, ${user.fullName}.`);
      enterWorkspace(user);
    } catch (err) {
      toast(err.message, true);
    }
  });

  document.getElementById("logout-btn").addEventListener("click", async () => {
    await auth.logout();
    renderAuthForm();
    toast("Sesión cerrada de forma segura.");
  });

  document.getElementById("nav-menu").addEventListener("click", (e) => {
    const btn = e.target.closest(".nav-item");
    if (btn) switchView(btn.dataset.view);
  });

  document.getElementById("quick-new-invoice-btn").addEventListener("click", () => switchView("invoicing"));
  document.getElementById("modal-close-btn").addEventListener("click", closeModal);

  document.getElementById("seed-demo-btn").addEventListener("click", async () => {
    try {
      await facade.seedSampleBusinessData();
      toast("Escenario Demo DagroBI cargado con asientos PUC balanceados.");
      renderCurrentView();
    } catch (err) {
      toast(err.message, true);
    }
  });

  // NIT DV Live Preview
  document.getElementById("party-nit").addEventListener("input", (e) => {
    const dvInput = document.getElementById("party-dv-preview");
    try {
      dvInput.value = e.target.value.replace(/\D/g, "") ? `DV = ${computeDianNitDv(e.target.value)}` : "";
    } catch {
      dvInput.value = "NIT inválido";
    }
  });

  document.getElementById("party-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await facade.createThirdParty({
        partyType: document.getElementById("party-type").value,
        taxRegime: document.getElementById("party-regime").value,
        legalName: document.getElementById("party-name").value,
        nitDigits: document.getElementById("party-nit").value,
        email: document.getElementById("party-email").value,
        phone: document.getElementById("party-phone").value,
        city: document.getElementById("party-city").value,
      });
      e.target.reset();
      document.getElementById("party-dv-preview").value = "";
      toast(`Tercero guardado (NIT ${res.nitDigits}-${res.nitDv}).`);
      renderParties();
    } catch (err) {
      toast(err.message, true);
    }
  });

  // Invoice Draft Interactions
  document.getElementById("inv-brand-filter").addEventListener("change", refreshServicePicker);

  document.getElementById("inv-add-service-btn").addEventListener("click", () => {
    addServiceToDraft(document.getElementById("inv-service-picker").value);
  });

  document.getElementById("custom-service-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const created = await facade.createCustomService({
        brand: document.getElementById("csvc-brand").value,
        code: document.getElementById("csvc-code").value,
        tier: document.getElementById("csvc-tier").value,
        priceCop: document.getElementById("csvc-price").value,
        name: document.getElementById("csvc-name").value,
        pucRevenueCode: document.getElementById("csvc-puc").value,
      });
      e.target.reset();
      refreshServicePicker();
      document.getElementById("inv-service-picker").value = created.code;
      toast(`Servicio creado: ${created.name} (${created.code}).`);
    } catch (err) {
      toast(err.message, true);
    }
  });

  document.getElementById("inv-items-tbody").addEventListener("input", (e) => {
    const field = e.target.dataset.draftField;
    const idx = Number(e.target.dataset.idx);
    if (field && state.invoiceDraftItems[idx]) {
      state.invoiceDraftItems[idx][field] = field === "description" ? e.target.value : Number(e.target.value);
      updateInvoiceLiveSummary();
    }
  });

  document.getElementById("inv-items-tbody").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-remove-draft]");
    if (btn) {
      state.invoiceDraftItems.splice(Number(btn.dataset.removeDraft), 1);
      renderInvoiceDraft();
    }
  });

  ["inv-customer", "inv-auto-bundle", "inv-iva-rate", "inv-retefuente-rate", "inv-reteica-rate"].forEach((id) => {
    document.getElementById(id).addEventListener("change", updateInvoiceLiveSummary);
  });

  document.getElementById("invoice-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await facade.createInvoice({
        customerId: document.getElementById("inv-customer").value,
        issueDate: document.getElementById("inv-date").value,
        dueDate: document.getElementById("inv-due-date").value,
        items: state.invoiceDraftItems,
        autoBundleDiscount: document.getElementById("inv-auto-bundle").checked,
        ivaRate: Number(document.getElementById("inv-iva-rate").value),
        retefuenteRate: Number(document.getElementById("inv-retefuente-rate").value),
        reteicaRate: Number(document.getElementById("inv-reteica-rate").value),
        notes: document.getElementById("inv-notes").value,
      });
      toast(`Factura ${res.invoiceNumber} emitida y contabilizada (${res.entryNumber}).`);
      renderInvoicing();
    } catch (err) {
      toast(err.message, true);
    }
  });

  document.getElementById("invoices-table-container").addEventListener("click", async (e) => {
    const viewBtn = e.target.closest("[data-view-invoice]");
    if (viewBtn) return openInvoicePrintModal(viewBtn.dataset.viewInvoice);

    const payBtn = e.target.closest("[data-pay-invoice]");
    if (payBtn) return openPaymentModal(payBtn.dataset.payInvoice);

    const voidBtn = e.target.closest("[data-void-invoice]");
    if (voidBtn) {
      if (!confirm("¿Confirmas anular esta factura generando un contra-asiento contable inverso?")) return;
      try {
        const res = await facade.voidInvoice(voidBtn.dataset.voidInvoice);
        toast(`Factura anulada con contra-asiento ${res.entryNumber}.`);
        renderInvoicing();
      } catch (err) {
        toast(err.message, true);
      }
    }
  });

  // Expense Form
  document.getElementById("expense-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await facade.createExpense({
        expenseDate: document.getElementById("exp-date").value,
        supplierId: document.getElementById("exp-supplier").value || null,
        concept: document.getElementById("exp-concept").value,
        expenseAccountCode: document.getElementById("exp-account").value,
        paymentAccountCode: document.getElementById("exp-payment-account").value,
        baseCop: document.getElementById("exp-base").value,
        ivaRate: Number(document.getElementById("exp-iva-rate").value),
        retefuenteRate: Number(document.getElementById("exp-rete-rate").value),
      });
      e.target.reset();
      document.getElementById("exp-date").value = todayISO(0);
      toast(`Egreso ${res.expenseNumber} contabilizado (${res.entryNumber}).`);
      renderExpenses();
    } catch (err) {
      toast(err.message, true);
    }
  });

  // Manual Journal
  document.getElementById("jrn-add-line-btn").addEventListener("click", () => {
    state.journalDraftLines.push({ accountCode: "111005", description: "", debitCop: "", creditCop: "" });
    renderJournal();
  });

  document.getElementById("jrn-lines-tbody").addEventListener("input", (e) => {
    const field = e.target.dataset.jrnField;
    const idx = Number(e.target.dataset.idx);
    if (field && state.journalDraftLines[idx]) {
      state.journalDraftLines[idx][field] = e.target.value;
      updateJournalBalanceIndicator();
    }
  });

  document.getElementById("jrn-lines-tbody").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-remove-jrn]");
    if (btn && state.journalDraftLines.length > 2) {
      state.journalDraftLines.splice(Number(btn.dataset.removeJrn), 1);
      renderJournal();
    }
  });

  document.getElementById("journal-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await facade.createManualJournalEntry({
        entryDate: document.getElementById("jrn-date").value,
        description: document.getElementById("jrn-desc").value,
        lines: state.journalDraftLines,
      });
      document.getElementById("jrn-desc").value = "";
      state.journalDraftLines = [
        { accountCode: "111005", description: "", debitCop: "", creditCop: "" },
        { accountCode: "310505", description: "", debitCop: "", creditCop: "" },
      ];
      toast(`Asiento manual ${res.entryNumber} contabilizado.`);
      renderJournal();
    } catch (err) {
      toast(err.message, true);
    }
  });

  // Admin: Users, SQLite Backup/Import, SQL Console, Supabase
  document.getElementById("user-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await auth.createUser({
        fullName: document.getElementById("usr-name").value,
        role: document.getElementById("usr-role").value,
        email: document.getElementById("usr-email").value,
        password: document.getElementById("usr-pass").value,
      });
      e.target.reset();
      toast("Usuario creado con hash PBKDF2-SHA256.");
      renderAdmin();
    } catch (err) {
      toast(err.message, true);
    }
  });

  document.getElementById("export-sqlite-btn").addEventListener("click", () => {
    try {
      auth.assertPermission("backup_db");
      const bytes = store.exportSqliteBytes();
      triggerDownload(`dagrobi-contabilidad-${todayISO(0)}.sqlite`, new Blob([bytes], { type: "application/x-sqlite3" }));
      toast("Archivo binario .sqlite descargado.");
    } catch (err) {
      toast(err.message, true);
    }
  });

  document.getElementById("import-sqlite-input").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      auth.assertPermission("backup_db");
      const buffer = await file.arrayBuffer();
      await store.importSqliteBytes(new Uint8Array(buffer));
      toast("Base de datos .sqlite restaurada correctamente.");
      renderCurrentView();
    } catch (err) {
      toast(err.message, true);
    } finally {
      e.target.value = "";
    }
  });

  document.getElementById("sql-run-btn").addEventListener("click", () => {
    const out = document.getElementById("sql-console-output");
    try {
      auth.assertPermission("sql_console");
      const res = store.executeReadOnlySql(document.getElementById("sql-console-input").value);
      if (!res.columns.length) {
        out.innerHTML = `<p class="muted">Consulta ejecutada sin filas retornadas.</p>`;
        return;
      }
      out.innerHTML = `<div class="table-wrap"><table class="data-table"><thead><tr>${res.columns.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${res.rows.map((r) => `<tr>${r.map((cell) => `<td>${esc(cell)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
    } catch (err) {
      out.innerHTML = `<p style="color:var(--danger)">${esc(err.message)}</p>`;
    }
  });

  document.getElementById("supabase-form").addEventListener("submit", (e) => {
    e.preventDefault();
    supabase.saveConfig({
      url: document.getElementById("sb-url").value,
      anonKey: document.getElementById("sb-key").value,
      enabled: true,
    });
    toast("Configuración de Supabase guardada en este navegador.");
  });

  document.getElementById("sb-test-btn").addEventListener("click", async () => {
    try {
      await supabase.testConnection();
      toast("Conexión exitosa a Supabase PostgreSQL.");
    } catch (err) {
      toast(err.message, true);
    }
  });

  // CSV Exports (OWASP Anti-CSV Injection)
  document.getElementById("export-invoices-csv").addEventListener("click", () => {
    const rows = facade.listInvoices().map((i) => [
      i.invoice_number, i.issue_date, i.due_date, i.customer_name, `${i.nit_digits}-${i.nit_dv}`,
      i.status, fromCents(i.subtotal_cents), fromCents(i.iva_cents), fromCents(i.retefuente_cents),
      fromCents(i.reteica_cents), fromCents(i.total_receivable_cents), fromCents(i.paid_cents),
    ]);
    const csv = buildCsvContent(
      ["Factura", "Emision", "Vencimiento", "Cliente", "NIT", "Estado", "Subtotal", "IVA", "ReteFuente", "ReteICA", "TotalCobrar", "Pagado"],
      rows
    );
    triggerDownload(`dagrobi-facturas-${todayISO(0)}.csv`, csv);
  });

  document.getElementById("export-journal-csv").addEventListener("click", () => {
    const rows = [];
    for (const e of facade.getJournalEntries()) {
      for (const l of e.lines) {
        rows.push([e.entry_number, e.entry_date, e.source_type, l.account_code, l.account_name, l.description, fromCents(l.debit_cents), fromCents(l.credit_cents)]);
      }
    }
    const csv = buildCsvContent(["Asiento", "Fecha", "Origen", "PUC", "Cuenta", "Detalle", "Debito", "Credito"], rows);
    triggerDownload(`dagrobi-libro-diario-${todayISO(0)}.csv`, csv);
  });

  document.getElementById("export-tb-csv").addEventListener("click", () => {
    const tb = facade.getTrialBalance();
    const rows = tb.rows.map((r) => [r.code, r.name, r.account_class, fromCents(r.totalDebitCents), fromCents(r.totalCreditCents), fromCents(r.balanceCents)]);
    const csv = buildCsvContent(["PUC", "Cuenta", "Clase", "Debitos", "Creditos", "Saldo"], rows);
    triggerDownload(`dagrobi-balance-prueba-${todayISO(0)}.csv`, csv);
  });

  // Same-origin bridge from Hub CRM ("Facturar ->" button)
  window.addEventListener("message", (event) => {
    if (event.origin !== window.location.origin) return;
    const msg = event.data;
    if (!msg || msg.type !== "DAGROBI_PREFILL_INVOICE") return;
    if (!auth.currentUser) {
      toast("Inicia sesión en Contabilidad para precargar la factura del Deal.");
      return;
    }
    switchView("invoicing");
    const brandSel = document.getElementById("inv-brand-filter");
    if (brandSel && (msg.unit === "DAGROBI" || msg.unit === "STATSFIRMCO")) {
      brandSel.value = msg.unit;
      refreshServicePicker();
    }
    const notesEl = document.getElementById("inv-notes");
    if (notesEl) {
      notesEl.value = `Referencia CRM #${msg.dealNumber}: ${msg.title}`;
    }
    toast(`Deal #${msg.dealNumber} precargado en Facturación ([${msg.unit}]).`);
  });
}

initApp();
