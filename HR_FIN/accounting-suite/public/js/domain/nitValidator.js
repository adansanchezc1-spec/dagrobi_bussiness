/**
 * Official Colombian DIAN Modulo-11 NIT Verification Digit (DV) validator.
 * Aligned with AgroStatsApp/src/finance/tax_engine.py.
 */

const NIT_WEIGHTS = Object.freeze([3, 7, 13, 17, 19, 23, 29, 37, 41, 43, 47, 53, 59, 67, 71]);

export function sanitizeNitDigits(rawNit) {
  return String(rawNit ?? "").replace(/\D/g, "");
}

export function computeDianNitDv(rawNit) {
  const digits = sanitizeNitDigits(rawNit);
  if (!digits || digits.length > NIT_WEIGHTS.length) {
    throw new Error("El NIT debe contener entre 1 y 15 dígitos numéricos.");
  }
  let total = 0;
  for (let i = 0; i < digits.length; i += 1) {
    const digit = Number(digits[digits.length - 1 - i]);
    total += digit * NIT_WEIGHTS[i];
  }
  const remainder = total % 11;
  return remainder === 0 || remainder === 1 ? String(remainder) : String(11 - remainder);
}

export function formatColombianNit(rawNit) {
  const digits = sanitizeNitDigits(rawNit);
  const dv = computeDianNitDv(digits);
  const formatted = digits.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return `${formatted}-${dv}`;
}

export function validateNitWithDv(rawNit, providedDv) {
  const expected = computeDianNitDv(rawNit);
  return expected === String(providedDv ?? "").trim();
}
