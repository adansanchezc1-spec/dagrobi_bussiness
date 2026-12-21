"""PBKDF2-SHA256 + HMAC-SHA256 Token Auth & RBAC Store for the Unified Corporate Hub.

Security controls (OWASP ASVS / POL-01 / POL-03 / POL-06):
- Zero hardcoded passwords (first-run ADMIN bootstrap only when 0 users exist).
- PBKDF2-HMAC-SHA256 with 200,000 iterations and 16-byte random salt per user.
- Constant-time digest comparison via hmac.compare_digest.
- Signed stateless tokens (HMAC-SHA256) with explicit expiration (TTL 8 hours).
- Strict Role-Based Access Control (ADMIN, COMERCIAL, INGENIERIA, FINANZAS, AUDITOR).
"""

from __future__ import annotations

import base64
from contextlib import contextmanager
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PBKDF2_ITERATIONS = 200_000
TOKEN_TTL_SECONDS = 8 * 60 * 60  # 8 hours

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "ADMIN": {
        "hub:read",
        "crm:read",
        "crm:write",
        "jira:read",
        "jira:write",
        "accounting:access",
        "legal:read",
        "users:manage",
    },
    "COMERCIAL": {
        "hub:read",
        "crm:read",
        "crm:write",
        "jira:read",
    },
    "INGENIERIA": {
        "hub:read",
        "crm:read",
        "crm:write",
        "jira:read",
        "jira:write",
    },
    "FINANZAS": {
        "hub:read",
        "crm:read",
        "accounting:access",
        "legal:read",
    },
    "AUDITOR": {
        "hub:read",
        "crm:read",
        "jira:read",
        "legal:read",
    },
}

VALID_ROLES = tuple(ROLE_PERMISSIONS.keys())


@dataclass(frozen=True)
class AuthenticatedUser:
    id: int
    full_name: str
    email: str
    role: str
    permissions: tuple[str, ...]

    def has_permission(self, permission: str) -> bool:
        return permission in self.permissions


def hash_password(password: str) -> str:
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if not password or not stored_hash:
        return False
    parts = stored_hash.split("$")
    if len(parts) != 4 or parts[0] != "pbkdf2_sha256":
        return False
    try:
        iterations = int(parts[1])
        salt = bytes.fromhex(parts[2])
        expected = bytes.fromhex(parts[3])
    except ValueError:
        return False
    if iterations < 10_000:
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(actual, expected)


class HubAuthStore:
    """SQLite-backed user directory + HMAC-SHA256 session token authority."""

    def __init__(self, db_path: Path, secret_key: str | None = None) -> None:
        self._db_path = db_path
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._secret = (secret_key or self._resolve_secret()).encode("utf-8")
        self._init_schema()

    def _resolve_secret(self) -> str:
        env_secret = os.getenv("HUB_AUTH_SECRET", "").strip()
        if env_secret and len(env_secret) >= 32:
            return env_secret
        secret_file = self._db_path.parent / ".hub_auth_secret"
        if secret_file.exists():
            return secret_file.read_text(encoding="utf-8").strip()
        generated = secrets.token_hex(32)
        secret_file.write_text(generated, encoding="utf-8")
        return generated

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS hub_users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('ADMIN','COMERCIAL','INGENIERIA','FINANZAS','AUDITOR')),
                    is_active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def has_any_users(self) -> bool:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM hub_users").fetchone()
            return int(row["cnt"]) > 0

    def bootstrap_admin(self, *, full_name: str, email: str, password: str) -> dict[str, Any]:
        if self.has_any_users():
            raise PermissionError("El administrador inicial ya fue creado.")
        return self.create_user(
            full_name=full_name,
            email=email,
            password=password,
            role="ADMIN",
        )

    def create_user(
        self,
        *,
        full_name: str,
        email: str,
        password: str,
        role: str,
    ) -> dict[str, Any]:
        clean_email = email.strip().lower()
        clean_name = full_name.strip()
        clean_role = role.strip().upper()
        if "@" not in clean_email:
            raise ValueError("Correo corporativo inválido.")
        if not clean_name:
            raise ValueError("Nombre completo requerido.")
        if clean_role not in ROLE_PERMISSIONS:
            raise ValueError(f"Rol inválido. Permitidos: {', '.join(VALID_ROLES)}")

        pw_hash = hash_password(password)
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO hub_users (full_name, email, password_hash, role, is_active, created_at)
                VALUES (?, ?, ?, ?, 1, ?)
                """,
                (clean_name, clean_email, pw_hash, clean_role, now),
            )
            conn.commit()
            user_id = int(cur.lastrowid)
        return {
            "id": user_id,
            "full_name": clean_name,
            "email": clean_email,
            "role": clean_role,
            "is_active": True,
            "created_at": now,
        }

    def list_users(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, full_name, email, role, is_active, created_at FROM hub_users ORDER BY id ASC"
            ).fetchall()
        return [
            {
                "id": int(r["id"]),
                "full_name": str(r["full_name"]),
                "email": str(r["email"]),
                "role": str(r["role"]),
                "is_active": bool(r["is_active"]),
                "created_at": str(r["created_at"]),
            }
            for r in rows
        ]

    def set_user_active(self, user_id: int, is_active: bool) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE hub_users SET is_active = ? WHERE id = ?",
                (1 if is_active else 0, user_id),
            )
            conn.commit()

    def authenticate(self, email: str, password: str) -> tuple[AuthenticatedUser, str]:
        clean_email = email.strip().lower()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, full_name, email, password_hash, role, is_active FROM hub_users WHERE email = ?",
                (clean_email,),
            ).fetchone()
        if row is None or not bool(row["is_active"]):
            raise PermissionError("Correo o contraseña incorrectos.")
        if not verify_password(password, str(row["password_hash"])):
            raise PermissionError("Correo o contraseña incorrectos.")

        role = str(row["role"])
        user = AuthenticatedUser(
            id=int(row["id"]),
            full_name=str(row["full_name"]),
            email=str(row["email"]),
            role=role,
            permissions=tuple(sorted(ROLE_PERMISSIONS.get(role, set()))),
        )
        return user, self.issue_token(user)

    def issue_token(self, user: AuthenticatedUser) -> str:
        payload = {
            "sub": user.id,
            "email": user.email,
            "role": user.role,
            "exp": int(time.time()) + TOKEN_TTL_SECONDS,
        }
        payload_b64 = base64.urlsafe_b64encode(
            json.dumps(payload, separators=(",", ":")).encode("utf-8")
        ).decode("ascii")
        sig = hmac.new(self._secret, payload_b64.encode("ascii"), hashlib.sha256).hexdigest()
        return f"{payload_b64}.{sig}"

    def verify_token(self, token: str) -> AuthenticatedUser | None:
        if not token or "." not in token:
            return None
        payload_b64, provided_sig = token.rsplit(".", 1)
        expected_sig = hmac.new(
            self._secret, payload_b64.encode("ascii"), hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(provided_sig, expected_sig):
            return None
        try:
            payload = json.loads(base64.urlsafe_b64decode(payload_b64.encode("ascii")).decode("utf-8"))
        except Exception:
            return None
        if int(payload.get("exp", 0)) < int(time.time()):
            return None

        user_id = int(payload.get("sub", 0))
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, full_name, email, role, is_active FROM hub_users WHERE id = ?",
                (user_id,),
            ).fetchone()
        if row is None or not bool(row["is_active"]):
            return None
        role = str(row["role"])
        return AuthenticatedUser(
            id=int(row["id"]),
            full_name=str(row["full_name"]),
            email=str(row["email"]),
            role=role,
            permissions=tuple(sorted(ROLE_PERMISSIONS.get(role, set()))),
        )
