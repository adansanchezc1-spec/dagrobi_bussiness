/**
 * DagroBI Accounting & Invoicing SPA Controller (Presentation Layer).
 * Strict XSS escaping, RBAC UI gating, live tax/bundle calculations, and print/PDF support.
 */

import { AccountingFacade } from "../application/accountingFacade.js";
import { AuthService } from "../application/authService.js";
import { formatCOP, fromCents } from "../domain/money.js";
import { computeDianNitDv } from "../domain/nitValidator.js";
import { priceInvoiceItems } from "../domain/pricingEngine.js";
import { computeMaintenanceCostSummary } from "../domain/maintenanceCostEngine.js";
import { DAGROBI_COMPANY_INFO, DAGROBI_SERVICES, WOMPI_PAYMENT_INFO, findServiceByCode } from "../domain/serviceCatalog.js";
import { resolveTaxStrategy } from "../domain/taxEngine.js";
import {
  buildWompiInvoiceReference,
  buildWompiWebCheckoutUrl,
  computeWompiIntegritySignature,
} from "../domain/wompiCheckout.js";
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
      (s) =>
        `<option value="${esc(s.code)}">${esc(s.code)} · ${esc(s.name)} [${s.billingType === "MONTHLY" ? "Mensual" : "Pago Único"}] (${formatCOP(s.priceCop * 100)})</option>`
    )
    .join("");

  const btnGrid = document.getElementById("inv-service-buttons");
  if (btnGrid) {
    btnGrid.innerHTML = services
      .map((s) => {
        const isMonthly = s.billingType === "MONTHLY";
        const shortLabel = s.name.replace(/^\[(DAGROBI|STATSFIRMCO|STATSOLBI)\]\s*/i, "").slice(0, 36);
        return `<button type="button" class="svc-quick-btn" data-quick-service="${esc(s.code)}" title="${esc(s.name)}">
          <span>+ ${esc(s.code)}</span>
          <span>${esc(shortLabel)}</span>
          <span class="tag-period ${isMonthly ? "monthly" : ""}">${isMonthly ? "Mensual" : "Pago Único"}</span>
        </button>`;
      })
      .join("");
  }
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
  else if (state.activeView === "maintenance") renderMaintenanceCosts();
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
  const ivaStatus = kpis.ivaThresholdStatus;
  const ivaPillClass =
    ivaStatus.alertLevel === "EXCEEDED_IVA_ACTIVE"
      ? "pill-danger"
      : ivaStatus.alertLevel === "CRITICAL_95" || ivaStatus.alertLevel === "WARNING_80"
        ? "pill-warn"
        : "pill-ok";
  document.getElementById("dash-integrity-panel").innerHTML = `
    <div class="stack">
      <div><strong>Partida Doble Libro Diario:</strong> <span class="pill ${tb.isBalanced ? "pill-ok" : "pill-danger"}">${tb.isBalanced ? "CUADRADO (ΣD = ΣC)" : "DESCUADRADO"}</span></div>
      <div><strong>Ecuación Patrimonial (A = P + Pat):</strong> <span class="pill ${kpis.equationBalanced ? "pill-ok" : "pill-danger"}">${kpis.equationBalanced ? "VERIFICADA" : "REVISAR"}</span></div>
      <div><strong>Régimen IVA (${esc(ivaStatus.fiscalYear)}):</strong> <span class="pill ${ivaPillClass}">${esc(ivaStatus.regimeLabel)}</span></div>
      <div class="small muted">Beneficio anual sin impuestos: <strong>${esc(formatCOP(ivaStatus.annualNetProfitWithoutTaxCents))}</strong> / ${esc(formatCOP(ivaStatus.thresholdCents))} (${ivaStatus.usagePercent}%) · Restante antes de IVA: <strong>${esc(formatCOP(ivaStatus.remainingBeforeIvaCents))}</strong></div>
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
  const banner = document.getElementById("inv-iva-threshold-banner");
  const ivaStatus = facade.getAnnualIvaThresholdStatus();
  const ivaSelect = document.getElementById("inv-iva-rate");
  if (ivaSelect) {
    if (!ivaStatus.isIvaResponsible) {
      ivaSelect.value = "0";
      ivaSelect.disabled = true;
    } else {
      ivaSelect.disabled = false;
    }
  }
  if (banner) {
    banner.innerHTML = ivaStatus.isIvaResponsible
      ? `<strong>Umbral anual de $54M superado (${esc(formatCOP(ivaStatus.annualNetProfitWithoutTaxCents))}):</strong> Responsabilidad de IVA habilitada (19%).`
      : `<strong>No Responsable de IVA (0%):</strong> Beneficio anual sin impuestos acumulado ${esc(formatCOP(ivaStatus.annualNetProfitWithoutTaxCents))} de ${esc(formatCOP(ivaStatus.thresholdCents))} (${ivaStatus.usagePercent}%). El IVA solo aplica al superar $54.000.000 COP anuales.`;
  }

  if (!state.invoiceDraftItems.length) {
    box.innerHTML = `<span class="muted">Agrega al menos un servicio StatsolBI o DagroBI para calcular retenciones (10% + 1%) y rebajas.</span>`;
    return;
  }
  try {
    const autoBundle = document.getElementById("inv-auto-bundle").checked;
    const customerSelect = document.getElementById("inv-customer");
    const selectedCustomer = facade.listThirdParties("CLIENTE").find((c) => String(c.id) === customerSelect.value);
    const pricing = priceInvoiceItems(state.invoiceDraftItems, autoBundle);
    const strategy = resolveTaxStrategy(selectedCustomer?.tax_regime || "NO_RESPONSABLE_IVA", {
      isIvaResponsible: ivaStatus.isIvaResponsible,
    });
    const tax = strategy.calculate({
      subtotalCents: pricing.subtotalCents,
      ivaRate: ivaStatus.isIvaResponsible ? Number(document.getElementById("inv-iva-rate").value) : 0,
      retefuenteRate: Number(document.getElementById("inv-retefuente-rate").value),
      reteicaRate: Number(document.getElementById("inv-reteica-rate").value),
    });

    box.innerHTML = `
      <div><div class="small muted">Bruto Servicios</div><strong>${esc(formatCOP(pricing.grossCents))}</strong></div>
      <div><div class="small muted">Rebaja Bundle (${Math.round(pricing.bundleDiscountRate * 100)}%)</div><strong>-${esc(formatCOP(pricing.discountCents))}</strong></div>
      <div><div class="small muted">Valor Servicios</div><strong>${esc(formatCOP(tax.subtotalCents))}</strong></div>
      <div><div class="small muted">ReteFuente (${Math.round(tax.retefuenteRate * 100)}%)</div><strong>+${esc(formatCOP(tax.retefuenteCents))}</strong></div>
      <div><div class="small muted">ReteICA (${(Number(tax.reteicaRate) * 100).toFixed(1).replace(/\.0$/, "")}%)</div><strong>+${esc(formatCOP(tax.reteicaCents))}</strong></div>
      <div><div class="small muted">IVA (${Math.round(tax.ivaRate * 100)}%)</div><strong>+${esc(formatCOP(tax.ivaCents))}</strong></div>
      <div><div class="small muted">Total Factura a Cobrar</div><strong style="font-size:1.1rem;color:var(--emerald-dark)">${esc(formatCOP(tax.totalReceivableCents))}</strong></div>
      <div style="grid-column:1 / -1;border-top:1px dashed var(--border);padding-top:0.45rem;margin-top:0.2rem;">
        <span class="small muted"><strong>Control Interno (NO va en la factura):</strong> Lo que nos queda sin impuestos:</span>
        <strong style="margin-left:0.35rem;color:#1C1F26;">${esc(formatCOP(tax.internalNetRetainedCents))}</strong>
      </div>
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
      <th>Código / N°</th><th>Fecha</th><th>Cliente</th><th>Estado / Compuerta</th>
      <th class="text-right">Neto Cobrar</th><th class="text-right">Abonado</th>
      <th class="text-right">Saldo</th><th>Acciones</th>
    </tr></thead>
    <tbody>${invoices
      .map((inv) => {
        const gate = facade.getInvoiceGateStatus(inv);
        const pending = gate.balanceDueCents;
        const codeText = inv.accounting_code ? `${inv.accounting_code} · ${inv.invoice_number}` : inv.invoice_number;
        return `<tr>
          <td><strong>${esc(codeText)}</strong></td>
          <td>${esc(inv.issue_date)}</td>
          <td>${esc(inv.customer_name)}</td>
          <td><span class="pill ${gate.officialEmitted ? "pill-ok" : gate.isPaidInFull ? "pill-emerald" : statusPill(inv.status)}">${esc(gate.label)}</span></td>
          <td class="text-right"><strong>${esc(formatCOP(inv.total_receivable_cents))}</strong></td>
          <td class="text-right">${esc(formatCOP(inv.paid_cents))} (${gate.paidPercent}%)</td>
          <td class="text-right">${esc(formatCOP(pending))}</td>
          <td class="inline-controls">
            <button class="btn btn-outline btn-sm" data-view-invoice="${inv.id}">Ver/PDF</button>
            ${pending > 0 && inv.status !== "ANULADA" ? `<button class="btn btn-primary btn-sm" data-wompi-invoice="${inv.id}" title="Abrir Wompi con el valor exacto pendiente">💳 Pagar ${esc(formatCOP(pending))} Wompi</button>` : ""}
            ${pending > 0 && inv.status !== "ANULADA" && auth.can("record_payment") ? `<button class="btn btn-secondary btn-sm" data-pay-invoice="${inv.id}">+ Abono / Cobrar</button>` : ""}
            ${gate.canEmitOfficial && auth.can("create_invoice") ? `<button class="btn btn-primary btn-sm" data-emit-official="${inv.id}">✅ Emitir Oficial</button>` : ""}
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
  const gate = facade.getInvoiceGateStatus(invoice);
  const docHeader = gate.officialEmitted
    ? `FACTURA OFICIAL DE VENTA ${invoice.invoice_number}`
    : `PRE-FACTURA / CUENTA DE COBRO ${invoice.accounting_code || invoice.invoice_number}`;
  const html = `
    <div class="invoice-sheet">
      <div class="flex-between" style="align-items:center;gap:1rem;">
        <div style="display:flex;align-items:center;gap:0.85rem;">
          <img src="${esc(DAGROBI_COMPANY_INFO.logoAsset)}" alt="Logo DagroBI" style="height:56px;object-fit:contain;" />
          <div>
            <h2 style="margin:0;color:var(--emerald-dark)">${esc(DAGROBI_COMPANY_INFO.brandName)}</h2>
            <div class="small muted">NIT ${esc(DAGROBI_COMPANY_INFO.nit)} · ${esc(DAGROBI_COMPANY_INFO.regime)}</div>
            <div class="small muted">${esc(DAGROBI_COMPANY_INFO.city)} · ${esc(DAGROBI_COMPANY_INFO.email)}</div>
          </div>
        </div>
        <div class="text-right">
          <div class="pill ${gate.officialEmitted ? "pill-ok" : "pill-warn"}">${esc(gate.label)}</div>
          <h3 style="margin:0.3rem 0">${esc(docHeader)}</h3>
          <div class="small">Código Contable: <code>${esc(invoice.accounting_code || invoice.invoice_number)}</code> · Emisión: ${esc(invoice.issue_date)} · Vence: ${esc(invoice.due_date)}</div>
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
        <div>Subtotal Servicios: <strong>${esc(formatCOP(invoice.subtotal_cents))}</strong></div>
        <div>Retención en la Fuente (${Math.round(invoice.retefuente_rate * 100)}%): <strong>+${esc(formatCOP(invoice.retefuente_cents))}</strong> · ReteICA (${(Number(invoice.reteica_rate) * 100).toFixed(1).replace(/\.0$/, "")}%): <strong>+${esc(formatCOP(invoice.reteica_cents))}</strong></div>
        ${Number(invoice.iva_cents) > 0
          ? `<div>IVA (${Math.round(invoice.iva_rate * 100)}%): <strong>+${esc(formatCOP(invoice.iva_cents))}</strong></div>`
          : `<div class="small muted">No Responsable de IVA (Art. 437 Par. 3 E.T. · Tarifa IVA: 0%)</div>`}
        <h3 style="margin:0.5rem 0;color:var(--emerald-dark)">Total a Pagar: ${esc(formatCOP(invoice.total_receivable_cents))}</h3>
        <div class="small muted">Abonado: ${esc(formatCOP(invoice.paid_cents))} (${gate.paidPercent}%) · Saldo pendiente: <strong>${esc(formatCOP(gate.balanceDueCents))}</strong></div>
      </div>
      <div class="wompi-payment-box">
        <div style="flex:1;">
          <strong style="color:var(--emerald-dark)">Pago en línea por ${esc(WOMPI_PAYMENT_INFO.provider)} (${esc(WOMPI_PAYMENT_INFO.methodsLabel)})</strong>
          ${gate.balanceDueCents > 0 && invoice.status !== "ANULADA"
            ? `<div class="small muted" style="margin:0.3rem 0 0.55rem;">Wompi se abrirá con el <strong>valor exacto a pagar (${esc(formatCOP(gate.balanceDueCents))})</strong> firmado con SHA-256 (sin tener que digitar el monto manualmente). Si deseas generar el cobro por un abono parcial exacto, ajusta el valor antes de abrir Wompi:</div>
               <div class="inline-controls no-print" style="flex-wrap:wrap;gap:0.45rem;margin-bottom:0.45rem;">
                 <label class="small" style="display:flex;align-items:center;gap:0.35rem;margin:0;">
                   Monto exacto (COP):
                   <input type="number" id="modal-wompi-exact-cop" min="1000" max="${fromCents(gate.balanceDueCents)}" step="1" value="${fromCents(gate.balanceDueCents)}" style="width:145px;font-weight:700;" />
                 </label>
                 <button type="button" class="btn btn-primary btn-sm" id="modal-wompi-pay-exact-btn">💳 Pagar Valor Exacto en Wompi ↗</button>
                 <button type="button" class="btn btn-secondary btn-sm" id="modal-wompi-widget-btn">Abrir Widget aquí</button>
                 <button type="button" class="btn btn-outline btn-sm" id="modal-wompi-copy-btn">Copiar Link Exacto</button>
               </div>
               <div id="modal-wompi-signed-url-box" class="small muted" style="word-break:break-all;"></div>`
            : `<div class="small muted" style="margin:0.3rem 0;">Esta factura no tiene saldo pendiente por pagar.</div>`}
        </div>
        <img src="${esc(WOMPI_PAYMENT_INFO.qrAsset)}" alt="Código QR Pago Wompi" />
      </div>
      ${invoice.notes ? `<p class="small muted mt-1"><strong>Notas:</strong> ${esc(invoice.notes)}</p>` : ""}
      ${payments.length ? `<hr /><h4>Abonos y Recaudos Aplicados</h4><ul class="small">${payments.map((p) => `<li>${esc(p.payment_date)} · ${esc(formatCOP(p.amount_cents))} · ${esc(p.method)} (${esc(p.reference || "Sin ref.")})</li>`).join("")}</ul>` : ""}
    </div>
    <div class="flex-end mt-1 no-print" style="gap:0.5rem;">
      ${gate.canEmitOfficial && auth.can("create_invoice") ? `<button class="btn btn-primary" id="modal-emit-official-btn">✅ Verificar 100% y Emitir Factura Oficial</button>` : ""}
      <button class="btn btn-outline" onclick="window.print()">Imprimir / Guardar PDF</button>
    </div>`;
  showModal(docHeader, html);

  const readModalExactCents = () => {
    const input = document.getElementById("modal-wompi-exact-cop");
    const rawCop = input ? Number(input.value) : fromCents(gate.balanceDueCents);
    const cents = Math.round(rawCop * 100);
    if (!Number.isInteger(cents) || cents <= 0 || cents > gate.balanceDueCents) {
      throw new Error(`El monto a pagar debe estar entre $1.000 y el saldo pendiente (${formatCOP(gate.balanceDueCents)}).`);
    }
    return cents;
  };

  document.getElementById("modal-wompi-pay-exact-btn")?.addEventListener("click", async () => {
    try {
      await launchExactWompiPayment(invoiceId, { mode: "tab", customAmountCents: readModalExactCents() });
    } catch (err) {
      toast(err.message, true);
    }
  });
  document.getElementById("modal-wompi-widget-btn")?.addEventListener("click", async () => {
    try {
      await launchExactWompiPayment(invoiceId, { mode: "widget", customAmountCents: readModalExactCents() });
    } catch (err) {
      toast(err.message, true);
    }
  });
  document.getElementById("modal-wompi-copy-btn")?.addEventListener("click", async () => {
    try {
      await launchExactWompiPayment(invoiceId, { mode: "copy", customAmountCents: readModalExactCents() });
    } catch (err) {
      toast(err.message, true);
    }
  });
  const emitBtn = document.getElementById("modal-emit-official-btn");
  if (emitBtn) {
    emitBtn.addEventListener("click", async () => {
      try {
        await facade.emitOfficialInvoice(invoiceId);
        toast(`Factura Oficial ${invoice.invoice_number} emitida tras verificación del 100% pagado.`);
        closeModal();
        renderInvoicing();
      } catch (err) {
        toast(err.message, true);
      }
    });
  }
}

function openPaymentModal(invoiceId) {
  const details = facade.getInvoiceDetails(invoiceId);
  if (!details) return;
  const { invoice } = details;
  const pendingCop = fromCents(Number(invoice.total_receivable_cents) - Number(invoice.paid_cents));
  const html = `
    <form id="modal-payment-form" class="stack">
      <p>Código <strong>${esc(invoice.accounting_code || invoice.invoice_number)}</strong> — Saldo pendiente: <strong>${esc(formatCOP(invoice.total_receivable_cents - invoice.paid_cents))}</strong></p>
      <p class="small muted">Puedes ingresar un <strong>abono parcial</strong> o el <strong>pago total</strong>. Al quedar saldo en $0 se desbloquea la emisión de la Factura Oficial.</p>
      <div class="grid-2">
        <label>Fecha de Abono / Recaudo <input type="date" id="pay-date" value="${todayISO(0)}" required /></label>
        <label>Valor Abono o Pago Total (COP) <input type="number" id="pay-amount" value="${pendingCop}" min="1" max="${pendingCop}" step="any" required /></label>
      </div>
      <div class="grid-2">
        <label>Medio de Pago
          <select id="pay-method">
            <option value="Wompi (PSE / Tarjeta / Nequi)">Wompi (PSE / Tarjeta / Nequi)</option>
            <option value="Transferencia Bancaria PSE">Transferencia Bancaria PSE</option>
            <option value="Consignación Bancolombia">Consignación Bancaria</option>
            <option value="Efectivo / Caja">Efectivo / Caja</option>
          </select>
        </label>
        <label>Cuenta Tesorería PUC
          <select id="pay-treasury">
            <option value="111005">111005 — Bancos Moneda Nacional</option>
            <option value="110505">110505 — Caja General</option>
          </select>
        </label>
      </div>
      <label>Referencia Wompi / Comprobante <input type="text" id="pay-ref" placeholder="WMP-TRX-009281" /></label>
      <button type="submit" class="btn btn-primary">Registrar Abono / Pago y Contabilizar</button>
    </form>`;
  showModal(`Registrar Abono o Pago — ${invoice.accounting_code || invoice.invoice_number}`, html);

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

  refreshWompiAdminStatus();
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

  ["inv-customer", "inv-auto-bundle", "inv-add-retention-11", "inv-iva-rate", "inv-retefuente-rate", "inv-reteica-rate"].forEach((id) => {
    document.getElementById(id)?.addEventListener("change", updateInvoiceLiveSummary);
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
        addRetentionSurcharge: document.getElementById("inv-add-retention-11")?.checked ?? true,
        retentionSurchargeRate: 0.11,
        ivaRate: Number(document.getElementById("inv-iva-rate").value),
        retefuenteRate: Number(document.getElementById("inv-retefuente-rate").value),
        reteicaRate: Number(document.getElementById("inv-reteica-rate").value),
        notes: document.getElementById("inv-notes").value,
      });
      toast(`Pre-Factura ${res.accountingCode} (${res.invoiceNumber}) creada y contabilizada (${res.entryNumber}). Registra abonos o pago total para emitir la Factura Oficial.`);
      renderInvoicing();
    } catch (err) {
      toast(err.message, true);
    }
  });

  document.getElementById("inv-service-buttons")?.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-quick-service]");
    if (btn) {
      addServiceToDraft(btn.dataset.quickService);
      toast(`Servicio ${btn.dataset.quickService} agregado a la pre-factura.`);
    }
  });

  document.getElementById("invoices-table-container").addEventListener("click", async (e) => {
    const viewBtn = e.target.closest("[data-view-invoice]");
    if (viewBtn) return openInvoicePrintModal(viewBtn.dataset.viewInvoice);

    const wompiBtn = e.target.closest("[data-wompi-invoice]");
    if (wompiBtn) return launchExactWompiPayment(wompiBtn.dataset.wompiInvoice, { mode: "tab" });

    const payBtn = e.target.closest("[data-pay-invoice]");
    if (payBtn) return openPaymentModal(payBtn.dataset.payInvoice);

    const emitBtn = e.target.closest("[data-emit-official]");
    if (emitBtn) {
      try {
        const res = await facade.emitOfficialInvoice(emitBtn.dataset.emitOfficial);
        toast(`✅ Factura Oficial ${res.invoiceNumber} (${res.accountingCode}) emitida tras verificar el 100% pagado.`);
        renderInvoicing();
      } catch (err) {
        toast(err.message, true);
      }
      return;
    }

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

  // Deployed App Maintenance Costs Form & Table
  const maintInputs = ["maint-app-name", "maint-unit", "maint-period", "maint-cloud", "maint-domain", "maint-apis", "maint-support", "maint-licenses", "maint-other", "maint-fee"];
  maintInputs.forEach((id) => {
    document.getElementById(id)?.addEventListener("input", updateMaintenanceLiveSummary);
  });

  document.getElementById("maint-reset-btn")?.addEventListener("click", resetMaintenanceForm);

  document.getElementById("maintenance-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const editId = document.getElementById("maint-id").value;
      await facade.saveAppMaintenanceCost({
        id: editId ? Number(editId) : null,
        appName: document.getElementById("maint-app-name").value,
        unit: document.getElementById("maint-unit").value,
        clientName: document.getElementById("maint-client").value,
        period: document.getElementById("maint-period").value,
        cloudCop: document.getElementById("maint-cloud").value,
        domainSslCop: document.getElementById("maint-domain").value,
        apisLlmCop: document.getElementById("maint-apis").value,
        supportHoursCop: document.getElementById("maint-support").value,
        thirdPartyLicensesCop: document.getElementById("maint-licenses").value,
        otherCop: document.getElementById("maint-other").value,
        clientFeeCop: document.getElementById("maint-fee").value,
        notes: document.getElementById("maint-notes").value,
      });
      toast(editId ? "Costo de mantenimiento actualizado." : "Costo de mantenimiento guardado en SQLite.");
      resetMaintenanceForm();
      renderMaintenanceCosts();
    } catch (err) {
      toast(err.message, true);
    }
  });

  document.getElementById("maintenance-table-container")?.addEventListener("click", async (e) => {
    const editBtn = e.target.closest("[data-edit-maint]");
    if (editBtn) {
      const row = facade.listAppMaintenanceCosts().find((r) => String(r.id) === editBtn.dataset.editMaint);
      if (!row) return;
      document.getElementById("maint-id").value = row.id;
      document.getElementById("maint-form-title").textContent = `Editando Costo #${row.id}: ${row.app_name}`;
      document.getElementById("maint-app-name").value = row.app_name;
      document.getElementById("maint-unit").value = row.unit;
      document.getElementById("maint-client").value = row.client_name || "";
      document.getElementById("maint-period").value = row.period;
      document.getElementById("maint-cloud").value = fromCents(row.cloud_cents);
      document.getElementById("maint-domain").value = fromCents(row.domain_ssl_cents);
      document.getElementById("maint-apis").value = fromCents(row.apis_llm_cents);
      document.getElementById("maint-support").value = fromCents(row.support_hours_cents);
      document.getElementById("maint-licenses").value = fromCents(row.third_party_licenses_cents);
      document.getElementById("maint-other").value = fromCents(row.other_cents);
      document.getElementById("maint-fee").value = fromCents(row.client_fee_cents);
      document.getElementById("maint-notes").value = row.notes || "";
      updateMaintenanceLiveSummary();
      return;
    }

    const billBtn = e.target.closest("[data-bill-maint]");
    if (billBtn) {
      const row = facade.listAppMaintenanceCosts().find((r) => String(r.id) === billBtn.dataset.billMaint);
      if (!row) return;
      const isStatsol = row.unit === "STATSOLBI" || row.unit === "STATSFIRMCO";
      const prefix = isStatsol ? "[STATSOLBI]" : "[DAGROBI]";
      state.invoiceDraftItems.push({
        serviceCode: `${isStatsol ? "SB" : "DG"}-MANT-${row.id}`,
        family: "MAINT",
        description: `${prefix} Mantenimiento Mensual App: ${row.app_name} (${row.period})`,
        quantity: 1,
        unitPriceCop: fromCents(row.client_fee_cents || row.total_cost_cents),
        pucRevenueCode: "415505",
        bundleEligible: false,
      });
      switchView("invoicing");
      toast(`Mantenimiento mensual de "${row.app_name}" agregado a Facturación.`);
      return;
    }

    const delBtn = e.target.closest("[data-del-maint]");
    if (delBtn && confirm("¿Eliminar este registro de costos de mantenimiento?")) {
      try {
        await facade.deleteAppMaintenanceCost(delBtn.dataset.delMaint);
        toast("Registro de mantenimiento eliminado.");
        renderMaintenanceCosts();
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

  document.getElementById("wompi-config-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await saveWompiCredentials({
        publicKey: document.getElementById("wompi-pub-key").value,
        integritySecret: document.getElementById("wompi-integrity-secret").value,
        redirectUrl: document.getElementById("wompi-redirect-url").value,
      });
      document.getElementById("wompi-integrity-secret").value = "";
      await refreshWompiAdminStatus();
      toast("Credenciales de Wompi Colombia guardadas para pagos con monto exacto.");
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
    const normalizedUnit = msg.unit === "STATSFIRMCO" ? "STATSOLBI" : msg.unit;
    if (brandSel && (normalizedUnit === "DAGROBI" || normalizedUnit === "STATSOLBI")) {
      brandSel.value = normalizedUnit;
      refreshServicePicker();
    }
    const notesEl = document.getElementById("inv-notes");
    if (notesEl) {
      notesEl.value = `Referencia CRM #${msg.dealNumber}: ${msg.title}`;
    }
    toast(`Deal #${msg.dealNumber} precargado en Facturación ([${msg.unit}]).`);
  });
}

// -------------------- DEPLOYED APP MAINTENANCE COSTS --------------------
function resetMaintenanceForm() {
  const form = document.getElementById("maintenance-form");
  if (!form) return;
  form.reset();
  document.getElementById("maint-id").value = "";
  document.getElementById("maint-form-title").textContent = "Registrar / Editar Costo de Mantenimiento de App";
  document.getElementById("maint-period").value = todayISO(0).slice(0, 7);
  updateMaintenanceLiveSummary();
}

function updateMaintenanceLiveSummary() {
  const box = document.getElementById("maint-live-summary");
  if (!box) return;
  try {
    const appName = document.getElementById("maint-app-name").value.trim() || "App en edición";
    const summary = computeMaintenanceCostSummary({
      appName,
      unit: document.getElementById("maint-unit").value,
      period: document.getElementById("maint-period").value,
      cloudCop: document.getElementById("maint-cloud").value,
      domainSslCop: document.getElementById("maint-domain").value,
      apisLlmCop: document.getElementById("maint-apis").value,
      supportHoursCop: document.getElementById("maint-support").value,
      thirdPartyLicensesCop: document.getElementById("maint-licenses").value,
      otherCop: document.getElementById("maint-other").value,
      clientFeeCop: document.getElementById("maint-fee").value,
    });
    const pct = (summary.marginRate * 100).toFixed(1);
    box.innerHTML = `
      <div><div class="small muted">Costo Total Mensual</div><strong>${esc(formatCOP(summary.totalCostCents))}</strong></div>
      <div><div class="small muted">Tarifa Mensual Cliente</div><strong>${esc(formatCOP(summary.clientFeeCents))}</strong></div>
      <div><div class="small muted">Margen Neto</div><strong style="color:${summary.isProfitable ? "var(--success)" : "var(--danger)"}">${esc(formatCOP(summary.netMarginCents))} (${pct}%)</strong></div>
    `;
  } catch (err) {
    box.innerHTML = `<span style="color:var(--danger)">${esc(err.message)}</span>`;
  }
}

function renderMaintenanceCosts() {
  const periodEl = document.getElementById("maint-period");
  if (periodEl && !periodEl.value) periodEl.value = todayISO(0).slice(0, 7);
  updateMaintenanceLiveSummary();

  const rows = facade.listAppMaintenanceCosts();
  const container = document.getElementById("maintenance-table-container");
  if (!container) return;
  if (!rows.length) {
    container.innerHTML = `<p class="muted">Aún no hay costos de mantenimiento de apps desplegadas registrados. Rellena el formulario superior para comenzar.</p>`;
    return;
  }

  container.innerHTML = `<div class="table-wrap"><table class="data-table">
    <thead><tr>
      <th>Período</th><th>App Desplegada</th><th>Unidad</th>
      <th class="text-right">Costo Total</th><th class="text-right">Tarifa Cliente</th>
      <th class="text-right">Margen Neto</th><th>Acciones</th>
    </tr></thead>
    <tbody>${rows
      .map(
        (r) => `<tr>
          <td><code>${esc(r.period)}</code></td>
          <td><strong>${esc(r.app_name)}</strong>${r.client_name ? `<div class="small muted">${esc(r.client_name)}</div>` : ""}</td>
          <td><span class="pill pill-info">[${esc(r.unit)}]</span></td>
          <td class="text-right">${esc(formatCOP(r.total_cost_cents))}</td>
          <td class="text-right">${esc(formatCOP(r.client_fee_cents))}</td>
          <td class="text-right" style="color:${Number(r.net_margin_cents) >= 0 ? "var(--success)" : "var(--danger)"};font-weight:700;">${esc(formatCOP(r.net_margin_cents))}</td>
          <td class="inline-controls">
            <button class="btn btn-outline btn-sm" data-edit-maint="${r.id}">Editar</button>
            <button class="btn btn-primary btn-sm" data-bill-maint="${r.id}">Facturar →</button>
            <button class="btn btn-danger btn-sm" data-del-maint="${r.id}">✕</button>
          </td>
        </tr>`
      )
      .join("")}</tbody></table></div>`;
}

// -------------------- WOMPI EXACT-AMOUNT CHECKOUT (INICIO RÁPIDO) --------------------
const WOMPI_LOCAL_CFG_KEY = "statsolbi_wompi_local_cfg";

function getPortalAuthHeaders() {
  const token = localStorage.getItem("dagrobi_admin_jwt") || sessionStorage.getItem("dagrobi_admin_jwt") || "";
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  return headers;
}

function readLocalWompiConfig() {
  try {
    const raw = localStorage.getItem(WOMPI_LOCAL_CFG_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

async function refreshWompiAdminStatus() {
  const badge = document.getElementById("wompi-config-status-badge");
  const pubInput = document.getElementById("wompi-pub-key");
  const redInput = document.getElementById("wompi-redirect-url");
  if (!badge) return;
  try {
    const res = await fetch("/admin-api/wompi/config");
    if (res.ok) {
      const cfg = await res.json();
      if (cfg.configured) {
        if (pubInput && !pubInput.value) pubInput.value = cfg.public_key || "";
        if (redInput && !redInput.value) redInput.value = cfg.redirect_url || "";
        badge.innerHTML = `<span class="pill pill-ok">Activo en BFF (${esc(cfg.environment)})</span>`;
        return;
      }
    }
  } catch {
    // Standalone mode fallback
  }
  const localCfg = readLocalWompiConfig();
  if (localCfg?.publicKey && localCfg?.integritySecret) {
    if (pubInput && !pubInput.value) pubInput.value = localCfg.publicKey;
    if (redInput && !redInput.value) redInput.value = localCfg.redirectUrl || "";
    badge.innerHTML = `<span class="pill pill-info">Activo Local</span>`;
  } else {
    badge.innerHTML = `<span class="pill pill-warn">Pendiente configurar llaves</span>`;
  }
}

async function saveWompiCredentials({ publicKey, integritySecret, redirectUrl = "" }) {
  const pub = String(publicKey || "").trim();
  const sec = String(integritySecret || "").trim();
  const red = String(redirectUrl || "").trim();
  if (!pub.startsWith("pub_prod_") && !pub.startsWith("pub_test_")) {
    throw new Error("La Llave Pública Wompi debe iniciar con 'pub_prod_' o 'pub_test_'.");
  }
  if (!sec) {
    throw new Error("Debes ingresar el Secreto de Integridad de Wompi (prod_integrity_... o test_integrity_...).");
  }

  let savedToBff = false;
  try {
    const res = await fetch("/admin-api/wompi/config", {
      method: "PUT",
      headers: getPortalAuthHeaders(),
      body: JSON.stringify({ public_key: pub, integrity_secret: sec, redirect_url: red }),
    });
    if (res.ok) {
      savedToBff = true;
      localStorage.removeItem(WOMPI_LOCAL_CFG_KEY);
    }
  } catch {
    // BFF unreachable (e.g. GitHub Pages standalone)
  }

  if (!savedToBff) {
    localStorage.setItem(WOMPI_LOCAL_CFG_KEY, JSON.stringify({ publicKey: pub, integritySecret: sec, redirectUrl: red }));
  }
  return { savedToBff };
}

async function requestSignedWompiSession({
  reference,
  amountInCents,
  customerEmail = "",
  customerName = "",
  customerNit = "",
  customerPhone = "",
}) {
  // 1. Prefer secure backend SHA-256 signing via BFF (/admin-api/wompi/checkout-session)
  try {
    const res = await fetch("/admin-api/wompi/checkout-session", {
      method: "POST",
      headers: getPortalAuthHeaders(),
      body: JSON.stringify({
        reference,
        amount_in_cents: amountInCents,
        currency: "COP",
        customer_email: customerEmail,
        customer_name: customerName,
        customer_nit: customerNit,
        customer_phone: customerPhone,
      }),
    });
    if (res.ok) {
      return await res.json();
    }
    if (res.status !== 503 && res.status !== 404) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || `Error Wompi BFF (${res.status})`);
    }
  } catch (err) {
    if (err.message && err.message.startsWith("Error Wompi BFF")) throw err;
  }

  // 2. Fallback to standalone local configuration if available
  const localCfg = readLocalWompiConfig();
  if (localCfg?.publicKey && localCfg?.integritySecret) {
    const signatureIntegrity = await computeWompiIntegritySignature({
      reference,
      amountInCents,
      currency: "COP",
      integritySecret: localCfg.integritySecret,
    });
    const checkoutUrl = buildWompiWebCheckoutUrl({
      publicKey: localCfg.publicKey,
      amountInCents,
      currency: "COP",
      reference,
      signatureIntegrity,
      redirectUrl: localCfg.redirectUrl || "",
      customerEmail,
      customerName,
      customerNit,
      customerPhone,
    });
    return {
      configured: true,
      public_key: localCfg.publicKey,
      currency: "COP",
      amount_in_cents: amountInCents,
      reference,
      signature_integrity: signatureIntegrity,
      redirect_url: localCfg.redirectUrl || "",
      checkout_url: checkoutUrl,
      customer_data: {
        email: customerEmail,
        fullName: customerName,
        phoneNumber: customerPhone,
        legalId: String(customerNit || "").replace(/[^0-9]/g, ""),
        legalIdType: "NIT",
      },
    };
  }

  return null;
}

function openWompiSetupPrompt(invoiceId, retryOptions) {
  showModal(
    "Configurar Wompi Colombia — Pago con Monto Exacto",
    `<form id="modal-wompi-setup-form" class="stack">
      <div class="alert-info">
        Para abrir Wompi con el <strong>valor exacto de cada factura</strong> bloqueado mediante firma SHA-256 (guía oficial <em>Inicio Rápido Wompi</em>), ingresa una única vez tu <strong>Llave Pública</strong> y tu <strong>Secreto de Integridad</strong> desde <code>comercios.wompi.co → Desarrolladores</code>.
      </div>
      <label>
        Llave Pública (<code>pub_prod_...</code> o <code>pub_test_...</code>) *
        <input type="text" id="mw-pub" required placeholder="pub_prod_..." />
      </label>
      <label>
        Secreto de Integridad (<code>prod_integrity_...</code> o <code>test_integrity_...</code>) *
        <input type="password" id="mw-sec" required placeholder="prod_integrity_..." />
      </label>
      <label>
        URL de Retorno Opcional
        <input type="url" id="mw-red" placeholder="https://dagrobi.com" />
      </label>
      <div class="flex-end" style="gap:0.5rem;">
        <button type="submit" class="btn btn-primary">Guardar y Abrir Wompi con Monto Exacto ↗</button>
      </div>
    </form>`
  );
  document.getElementById("modal-wompi-setup-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await saveWompiCredentials({
        publicKey: document.getElementById("mw-pub").value,
        integritySecret: document.getElementById("mw-sec").value,
        redirectUrl: document.getElementById("mw-red").value,
      });
      closeModal();
      toast("Llaves Wompi guardadas. Abriendo pasarela con el monto exacto…");
      await launchExactWompiPayment(invoiceId, retryOptions);
    } catch (err) {
      toast(err.message, true);
    }
  });
}

async function launchExactWompiPayment(invoiceId, { mode = "tab", customAmountCents = null } = {}) {
  const details = facade.getInvoiceDetails(invoiceId);
  if (!details) return toast("Factura no encontrada.", true);
  const { invoice } = details;
  const gate = facade.getInvoiceGateStatus(invoice);
  if (invoice.status === "ANULADA") return toast("No se puede cobrar una factura anulada.", true);
  if (gate.balanceDueCents <= 0) return toast("Esta factura ya se encuentra pagada al 100%.", true);

  const exactAmountCents = customAmountCents ?? gate.balanceDueCents;
  const reference = buildWompiInvoiceReference(
    invoice.accounting_code || invoice.invoice_number,
    Date.now().toString(36).toUpperCase()
  );

  const session = await requestSignedWompiSession({
    reference,
    amountInCents: exactAmountCents,
    customerEmail: invoice.customer_email || "",
    customerName: invoice.customer_name || "",
    customerNit: `${invoice.nit_digits || ""}${invoice.nit_dv || ""}`,
    customerPhone: invoice.customer_phone || "",
  });

  if (!session) {
    openWompiSetupPrompt(invoiceId, { mode, customAmountCents: exactAmountCents });
    return;
  }

  const urlBox = document.getElementById("modal-wompi-signed-url-box");
  if (urlBox) {
    urlBox.innerHTML = `Link firmado (${esc(formatCOP(exactAmountCents))} · Ref <code>${esc(session.reference)}</code>): <a href="${esc(session.checkout_url)}" target="_blank" rel="noopener">Abrir Checkout Exacto ↗</a>`;
  }

  if (mode === "copy") {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(session.checkout_url);
      toast(`Link Wompi por ${formatCOP(exactAmountCents)} copiado al portapapeles.`);
    } else {
      toast(`Link generado para ${formatCOP(exactAmountCents)}.`);
    }
    return;
  }

  if (mode === "widget" && typeof window.WidgetCheckout === "function") {
    const widgetCfg = {
      currency: session.currency || "COP",
      amountInCents: session.amount_in_cents,
      reference: session.reference,
      publicKey: session.public_key,
      signature: { integrity: session.signature_integrity },
    };
    if (session.redirect_url) widgetCfg.redirectUrl = session.redirect_url;
    if (session.customer_data && Object.keys(session.customer_data).length > 0) {
      widgetCfg.customerData = session.customer_data;
    }
    const checkout = new window.WidgetCheckout(widgetCfg);
    checkout.open(async (result) => {
      const tx = result?.transaction;
      if (!tx) return;
      if (tx.status === "APPROVED" && auth.can("record_payment")) {
        try {
          await facade.recordPayment({
            invoiceId: invoice.id,
            paymentDate: todayISO(0),
            amountCop: fromCents(exactAmountCents),
            method: "WOMPI",
            treasuryAccountCode: "111005",
            reference: `WOMPI-${tx.id} (${session.reference})`,
          });
          toast(`✅ Pago Wompi APROBADO (${formatCOP(exactAmountCents)}) registrado automáticamente.`);
          closeModal();
          renderInvoicing();
        } catch (err) {
          toast(`Pago aprobado en Wompi (${tx.id}), regístralo manualmente: ${err.message}`, true);
        }
      } else {
        toast(`Estado transacción Wompi (${tx.id || session.reference}): ${tx.status}`);
      }
    });
    return;
  }

  window.open(session.checkout_url, "_blank", "noopener,noreferrer");
  toast(`Abriendo Wompi por el valor exacto: ${formatCOP(exactAmountCents)} (Ref: ${session.reference})`);
}

initApp();
