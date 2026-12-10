/**
 * Exact integer-cents monetary arithmetic (COP) — eliminates IEEE 754 float errors.
 */

export function toCents(amount) {
  const num = Number(amount);
  if (!Number.isFinite(num)) {
    throw new Error(`Monto monetario inválido: ${amount}`);
  }
  return Math.round(num * 100);
}

export function fromCents(cents) {
  return Math.round(cents) / 100;
}

export function mulRateCents(baseCents, rate) {
  const numericRate = Number(rate);
  if (!Number.isFinite(numericRate) || numericRate < 0) {
    throw new Error(`Tasa inválida: ${rate}`);
  }
  return Math.round(baseCents * numericRate);
}

export function formatCOP(cents) {
  const value = fromCents(cents);
  return new Intl.NumberFormat("es-CO", {
    style: "currency",
    currency: "COP",
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  }).format(value);
}
