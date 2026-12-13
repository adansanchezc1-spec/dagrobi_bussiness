"""Adaptador de cifrado simétrico Fernet para credenciales externas (ADR-012)."""

from __future__ import annotations

import base64
import hashlib
import os


class SecretConfigurationError(RuntimeError):
    """Error lanzado cuando falta la llave maestra de cifrado de secretos."""


class FernetCipherAdapter:
    """Cifrado simétrico autenticado (AES-128-CBC + HMAC) para DSNs de clientes."""

    def __init__(self, raw_key: str | None = None) -> None:
        from cryptography.fernet import Fernet

        key_bytes = self._resolve_fernet_key(raw_key)
        self._fernet = Fernet(key_bytes)

    @staticmethod
    def _resolve_fernet_key(raw_key: str | None) -> bytes:
        candidate = (raw_key if raw_key is not None else os.getenv("BI_SECRETS_KEY", "")).strip()
        if candidate:
            raw_bytes = candidate.encode("utf-8")
            # Acepta llave Fernet base64 directa de 44 bytes o deriva 32 bytes si >= 32 chars.
            if len(raw_bytes) == 44:
                return raw_bytes
            if len(raw_bytes) >= 32 and not candidate.startswith("replace-with-"):
                digest = hashlib.sha256(raw_bytes).digest()
                return base64.urlsafe_b64encode(digest)
            raise SecretConfigurationError("BI_SECRETS_KEY debe tener al menos 32 bytes.")

        jwt_fallback = os.getenv("JWT_SECRET_KEY", "").strip()
        if len(jwt_fallback.encode("utf-8")) >= 32 and not jwt_fallback.startswith("replace-with-"):
            digest = hashlib.sha256(f"bi-secrets:{jwt_fallback}".encode()).digest()
            return base64.urlsafe_b64encode(digest)
        raise SecretConfigurationError(
            "Configura BI_SECRETS_KEY (llave Fernet) para cifrar credenciales de bases externas."
        )

    def encrypt(self, plaintext: str) -> str:
        """Cifra un secreto y retorna token Fernet URL-safe."""
        if not plaintext:
            raise ValueError("El secreto a cifrar no puede estar vacío.")
        return self._fernet.encrypt(plaintext.encode("utf-8")).decode("ascii")

    def decrypt(self, ciphertext: str) -> str:
        """Descifra un token Fernet previamente cifrado."""
        return self._fernet.decrypt(ciphertext.encode("ascii")).decode("utf-8")
