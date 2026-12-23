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
import logging
import os
import secrets
import sqlite3
import threading
import time
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LOGGER = logging.getLogger(__name__)
PBKDF2_ITERATIONS = 200_000
TOKEN_TTL_SECONDS = 8 * 60 * 60  # 8 hours
MIN_SECRET_LENGTH = 32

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
    """SQLite or JSON-backed user directory + HMAC-SHA256 session token authority.

    Use a `.json` path (e.g. `/data/hub_users.json` on a Cloud Run GCS FUSE volume)
    for stateless container deployments where SQLite file locking is unsupported.
    """

    def __init__(self, db_path: Path, secret_key: str | None = None) -> None:
        self._db_path = db_path
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._is_json = db_path.suffix.lower() == ".json"
        self._json_lock = threading.Lock()
        self._secret = (secret_key or self._resolve_secret()).encode("utf-8")
        self._init_schema()

    def _resolve_secret(self) -> str:
        env_secret = os.getenv("HUB_AUTH_SECRET", "").strip()
        if env_secret:
            if len(env_secret) >= MIN_SECRET_LENGTH:
                return env_secret
            LOGGER.warning(
                "HUB_AUTH_SECRET tiene %d caracteres (mínimo requerido: %d). "
                "Se ignorará y se usará .hub_auth_secret.",
                len(env_secret),
                MIN_SECRET_LENGTH,
            )
        secret_file = self._db_path.parent / ".hub_auth_secret"
        if secret_file.exists():
            return secret_file.read_text(encoding="utf-8").strip()
        generated = secrets.token_hex(32)
        secret_file.write_text(generated, encoding="utf-8")
        return generated

    def _read_json_records(self) -> list[dict[str, Any]]:
        if not self._db_path.exists():
            return []
        raw = self._db_path.read_text(encoding="utf-8").strip()
        if not raw:
            return []
        data = json.loads(raw)
        if not isinstance(data, list):
            return []
        return data

    def _write_json_records(self, records: list[dict[str, Any]]) -> None:
        tmp_path = self._db_path.with_suffix(".json.tmp")
        tmp_path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        os.replace(tmp_path, self._db_path)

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
        if self._is_json:
            with self._json_lock:
                if not self._db_path.exists():
                    self._write_json_records([])
            return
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
        if self._is_json:
            with self._json_lock:
                return len(self._read_json_records()) > 0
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
        if self._is_json:
            with self._json_lock:
                records = self._read_json_records()
                if any(str(r.get("email", "")).lower() == clean_email for r in records):
                    raise sqlite3.IntegrityError("UNIQUE constraint failed: hub_users.email")
                user_id = max((int(r.get("id", 0)) for r in records), default=0) + 1
                records.append(
                    {
                        "id": user_id,
                        "full_name": clean_name,
                        "email": clean_email,
                        "password_hash": pw_hash,
                        "role": clean_role,
                        "is_active": True,
                        "created_at": now,
                    }
                )
                self._write_json_records(records)
        else:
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
        if self._is_json:
            with self._json_lock:
                records = sorted(self._read_json_records(), key=lambda r: int(r["id"]))
            return [
                {
                    "id": int(r["id"]),
                    "full_name": str(r["full_name"]),
                    "email": str(r["email"]),
                    "role": str(r["role"]),
                    "is_active": bool(r["is_active"]),
                    "created_at": str(r["created_at"]),
                }
                for r in records
            ]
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
        if self._is_json:
            with self._json_lock:
                records = self._read_json_records()
                for rec in records:
                    if int(rec["id"]) == user_id:
                        rec["is_active"] = bool(is_active)
                        break
                self._write_json_records(records)
            return
        with self._connect() as conn:
            conn.execute(
                "UPDATE hub_users SET is_active = ? WHERE id = ?",
                (1 if is_active else 0, user_id),
            )
            conn.commit()

    def authenticate(self, email: str, password: str) -> tuple[AuthenticatedUser, str]:
        clean_email = email.strip().lower()
        row: Any = None
        if self._is_json:
            with self._json_lock:
                for rec in self._read_json_records():
                    if str(rec.get("email", "")).lower() == clean_email:
                        row = rec
                        break
        else:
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
        row: Any = None
        if self._is_json:
            with self._json_lock:
                for rec in self._read_json_records():
                    if int(rec.get("id", 0)) == user_id:
                        row = rec
                        break
        else:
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
