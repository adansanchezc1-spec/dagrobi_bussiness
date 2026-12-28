"""Wompi Colombia Web Checkout & Widget Integrity Adapter (Hexagonal Architecture).

Implements official Wompi Colombia Inicio Rápido specification:
  https://docs.wompi.co/docs/colombia/inicio-rapido/

Security rules:
  - `integrity_secret` (`prod_integrity_...` or `test_integrity_...`) NEVER leaves the backend.
  - Exact integer `amount_in_cents` (COP * 100) is cryptographically locked via SHA-256:
      SHA256(f"{reference}{amount_in_cents}{currency}{expiration_time or ''}{integrity_secret}")
"""

from __future__ import annotations

import hashlib
import re
import urllib.parse
from dataclasses import dataclass
from typing import Any

WOMPI_WEB_CHECKOUT_URL = "https://checkout.wompi.co/p/"
SAFE_REF_RE = re.compile(r"[^A-Za-z0-9_-]+")


def sanitize_wompi_reference(raw_ref: str) -> str:
    cleaned = SAFE_REF_RE.sub("-", str(raw_ref or "").strip()).strip("-")
    if not cleaned:
        raise ValueError("La referencia de pago Wompi no puede estar vacía.")
    return cleaned[:64]


def compute_wompi_integrity_signature(
    *,
    reference: str,
    amount_in_cents: int,
    currency: str = "COP",
    integrity_secret: str,
    expiration_time: str | None = None,
) -> str:
    """Compute official Wompi SHA-256 integrity signature hex digest."""
    if not isinstance(amount_in_cents, int) or isinstance(amount_in_cents, bool) or amount_in_cents <= 0:
        raise ValueError("El monto en centavos (amount_in_cents) debe ser un entero positivo.")
    clean_ref = sanitize_wompi_reference(reference)
    clean_currency = str(currency or "COP").strip().upper()
    if clean_currency != "COP":
        raise ValueError("Wompi Colombia requiere moneda 'COP'.")
    secret = str(integrity_secret or "").strip()
    if not secret:
        raise ValueError("WOMPI_INTEGRITY_SECRET no está configurado.")

    exp = str(expiration_time or "").strip()
    concatenated = (
        f"{clean_ref}{amount_in_cents}{clean_currency}{exp}{secret}"
        if exp
        else f"{clean_ref}{amount_in_cents}{clean_currency}{secret}"
    )
    return hashlib.sha256(concatenated.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class WompiCheckoutAdapter:
    """Creates signed exact-amount Wompi Web Checkout URLs & WidgetCheckout payloads."""

    public_key: str
    integrity_secret: str
    default_redirect_url: str = ""

    @property
    def configured(self) -> bool:
        pub = self.public_key.strip()
        sec = self.integrity_secret.strip()
        return bool((pub.startswith("pub_prod_") or pub.startswith("pub_test_")) and sec)

    @property
    def environment(self) -> str:
        pub = self.public_key.strip()
        if pub.startswith("pub_prod_"):
            return "production"
        if pub.startswith("pub_test_"):
            return "sandbox"
        return "unconfigured"

    def create_checkout_session(
        self,
        *,
        reference: str,
        amount_in_cents: int,
        currency: str = "COP",
        redirect_url: str = "",
        expiration_time: str | None = None,
        customer_email: str = "",
        customer_name: str = "",
        customer_nit: str = "",
        customer_phone: str = "",
    ) -> dict[str, Any]:
        if not self.configured:
            raise ValueError(
                "Credenciales de Wompi (WOMPI_PUBLIC_KEY y WOMPI_INTEGRITY_SECRET) no configuradas."
            )
        clean_ref = sanitize_wompi_reference(reference)
        clean_currency = str(currency or "COP").strip().upper()
        signature = compute_wompi_integrity_signature(
            reference=clean_ref,
            amount_in_cents=amount_in_cents,
            currency=clean_currency,
            integrity_secret=self.integrity_secret,
            expiration_time=expiration_time,
        )

        params: list[tuple[str, str]] = [
            ("public-key", self.public_key.strip()),
            ("currency", clean_currency),
            ("amount-in-cents", str(amount_in_cents)),
            ("reference", clean_ref),
            ("signature:integrity", signature),
        ]
        if expiration_time:
            params.append(("expiration-time", expiration_time.strip()))

        final_redirect = (redirect_url or self.default_redirect_url).strip()
        if final_redirect:
            params.append(("redirect-url", final_redirect))

        clean_email = customer_email.strip()
        clean_name = customer_name.strip()
        clean_nit = re.sub(r"[^0-9]", "", customer_nit or "")
        clean_phone = re.sub(r"[^0-9+]", "", customer_phone or "")

        if clean_email:
            params.append(("customer-data:email", clean_email))
        if clean_name:
            params.append(("customer-data:full-name", clean_name))
        if clean_phone:
            params.append(("customer-data:phone-number", clean_phone))
        if clean_nit:
            params.append(("customer-data:legal-id", clean_nit))
            params.append(("customer-data:legal-id-type", "NIT"))

        query_string = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        checkout_url = f"{WOMPI_WEB_CHECKOUT_URL}?{query_string}"

        customer_data: dict[str, str] = {}
        if clean_email:
            customer_data["email"] = clean_email
        if clean_name:
            customer_data["fullName"] = clean_name
        if clean_phone:
            customer_data["phoneNumber"] = clean_phone
        if clean_nit:
            customer_data["legalId"] = clean_nit
            customer_data["legalIdType"] = "NIT"

        return {
            "configured": True,
            "environment": self.environment,
            "public_key": self.public_key.strip(),
            "currency": clean_currency,
            "amount_in_cents": amount_in_cents,
            "reference": clean_ref,
            "signature_integrity": signature,
            "redirect_url": final_redirect,
            "checkout_url": checkout_url,
            "customer_data": customer_data,
        }
