/**
 * Wompi Colombia Exact-Amount Web Checkout & Widget Domain Module.
 * Official spec: https://docs.wompi.co/docs/colombia/inicio-rapido/
 *
 * Integrity signature concatenation order (no separators):
 *   `${reference}${amountInCents}${currency}${integritySecret}`
 */

export const WOMPI_WEB_CHECKOUT_BASE_URL = "https://checkout.wompi.co/p/";

/**
 * Sanitizes and builds a unique Wompi transaction reference tied to an invoice.
 * Wompi requires a unique reference per transaction attempt.
 */
export function buildWompiInvoiceReference(invoiceCode, suffix = Date.now()) {
  const base = String(invoiceCode || "FE")
    .trim()
    .replace(/[^A-Za-z0-9_-]+/g, "-")
    .replace(/^-+|-+$/g, "");
  const cleanSuffix = String(suffix ?? "")
    .trim()
    .replace(/[^A-Za-z0-9_-]+/g, "");
  const combined = cleanSuffix ? `${base}-${cleanSuffix}` : base;
  return combined.slice(0, 64);
}

/**
 * Computes SHA-256 Wompi integrity signature in hex using Web Crypto API.
 * Note: In Unified Hub mode, signing happens server-side on `/admin-api/wompi/checkout-session`
 * so `WOMPI_INTEGRITY_SECRET` never leaves the BFF server. This helper supports unit testing
 * and standalone local-only mode (e.g., GitHub Pages without BFF).
 */
export async function computeWompiIntegritySignature({
  reference,
  amountInCents,
  currency = "COP",
  integritySecret,
  expirationTime = "",
}) {
  if (!Number.isInteger(amountInCents) || amountInCents <= 0) {
    throw new Error("El monto a pagar en centavos debe ser un entero mayor a cero.");
  }
  const cleanRef = String(reference || "").trim();
  if (!cleanRef) {
    throw new Error("La referencia Wompi es obligatoria.");
  }
  const cleanCurrency = String(currency || "COP").trim().toUpperCase();
  if (cleanCurrency !== "COP") {
    throw new Error("Wompi Colombia exige moneda COP.");
  }
  const secret = String(integritySecret || "").trim();
  if (!secret) {
    throw new Error("El secreto de integridad Wompi es obligatorio para firmar el monto exacto.");
  }
  const exp = String(expirationTime || "").trim();
  const raw = exp
    ? `${cleanRef}${amountInCents}${cleanCurrency}${exp}${secret}`
    : `${cleanRef}${amountInCents}${cleanCurrency}${secret}`;

  const encoded = new TextEncoder().encode(raw);
  const hashBuffer = await crypto.subtle.digest("SHA-256", encoded);
  return Array.from(new Uint8Array(hashBuffer))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

/**
 * Builds the official Wompi Web Checkout URL (`https://checkout.wompi.co/p/?...`)
 * locked to the exact `amountInCents`.
 */
export function buildWompiWebCheckoutUrl({
  publicKey,
  amountInCents,
  currency = "COP",
  reference,
  signatureIntegrity,
  redirectUrl = "",
  customerEmail = "",
  customerName = "",
  customerNit = "",
  customerPhone = "",
}) {
  const pub = String(publicKey || "").trim();
  if (!pub.startsWith("pub_prod_") && !pub.startsWith("pub_test_")) {
    throw new Error("La Llave Pública Wompi debe iniciar con 'pub_prod_' o 'pub_test_'.");
  }
  if (!Number.isInteger(amountInCents) || amountInCents <= 0) {
    throw new Error("El monto exacto en centavos debe ser un entero positivo.");
  }
  const ref = String(reference || "").trim();
  const sig = String(signatureIntegrity || "").trim();
  if (!ref || !/^[a-f0-9]{64}$/i.test(sig)) {
    throw new Error("Referencia o firma SHA-256 de integridad inválida.");
  }

  const params = new URLSearchParams();
  params.set("public-key", pub);
  params.set("currency", String(currency || "COP").toUpperCase());
  params.set("amount-in-cents", String(amountInCents));
  params.set("reference", ref);
  params.set("signature:integrity", sig);

  if (redirectUrl && String(redirectUrl).trim()) {
    params.set("redirect-url", String(redirectUrl).trim());
  }
  if (customerEmail && String(customerEmail).trim()) {
    params.set("customer-data:email", String(customerEmail).trim());
  }
  if (customerName && String(customerName).trim()) {
    params.set("customer-data:full-name", String(customerName).trim());
  }
  const cleanPhone = String(customerPhone || "").replace(/[^0-9+]/g, "");
  if (cleanPhone) {
    params.set("customer-data:phone-number", cleanPhone);
  }
  const cleanNit = String(customerNit || "").replace(/[^0-9]/g, "");
  if (cleanNit) {
    params.set("customer-data:legal-id", cleanNit);
    params.set("customer-data:legal-id-type", "NIT");
  }

  return `${WOMPI_WEB_CHECKOUT_BASE_URL}?${params.toString()}`;
}
