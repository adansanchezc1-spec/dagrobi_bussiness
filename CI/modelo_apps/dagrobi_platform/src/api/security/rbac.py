"""Role-Based Access Control (RBAC) and Principal resolution without hardcoded credentials."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

VALID_TENANT_ROLES: frozenset[str] = frozenset({"owner", "analyst", "viewer"})
PLATFORM_ADMIN_ROLE = "platform_admin"


@dataclass(frozen=True)
class Principal:
    """Authenticated security principal bound to an active tenant and RBAC roles."""

    tenant_id: int
    user_id: int | None
    email: str
    roles: frozenset[str]
    is_platform_admin: bool
    account_key: str

    def has_role(self, *allowed_roles: str) -> bool:
        """Return True if the principal is platform admin or holds any allowed role."""
        if self.is_platform_admin:
            return True
        normalized = {role.strip().lower() for role in allowed_roles if role.strip()}
        return bool(self.roles.intersection(normalized))


def platform_admin_emails() -> frozenset[str]:
    """Read authorized platform administrator emails from the environment."""
    raw = os.getenv("PLATFORM_ADMIN_EMAILS", "")
    return frozenset(item.strip().lower() for item in raw.split(",") if item.strip())


def _parse_optional_int(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value > 0 else None
    text = str(value or "").strip()
    if text.isdigit():
        parsed = int(text)
        return parsed if parsed > 0 else None
    return None


def _lookup_db_platform_admin(session: Any, user_id: int | None, email: str) -> bool:
    if session is None:
        return False
    try:
        from sqlalchemy import select

        from src.api.db.models import User

        if user_id is not None:
            flag = session.scalar(
                select(User.is_platform_admin).where(User.id == user_id, User.is_active.is_(True))
            )
            if flag is not None:
                return bool(flag)
        if email:
            flag = session.scalar(
                select(User.is_platform_admin).where(User.email == email, User.is_active.is_(True))
            )
            if flag is not None:
                return bool(flag)
    except Exception:
        return False
    return False


def resolve_principal(claims: dict[str, Any], session: Any = None) -> Principal:
    """Resolve a backward-compatible Principal from JWT claims and optional DB session."""
    email = str(claims.get("email") or "").strip().lower()
    raw_tid = claims.get("tid") if claims.get("tid") is not None else claims.get("sub")
    tenant_id = _parse_optional_int(raw_tid) or 0
    user_id = _parse_optional_int(claims.get("uid"))

    raw_roles = claims.get("roles")
    if isinstance(raw_roles, (list, tuple, set, frozenset)):
        roles_set = {str(item).strip().lower() for item in raw_roles if str(item).strip()}
    else:
        roles_set = {"owner"}

    is_admin = (
        PLATFORM_ADMIN_ROLE in roles_set
        or (bool(email) and email in platform_admin_emails())
        or _lookup_db_platform_admin(session, user_id, email)
    )
    if is_admin:
        roles_set.add(PLATFORM_ADMIN_ROLE)

    fallback_key = str(tenant_id) if tenant_id > 0 else email
    account_key = str(claims.get("sub") or fallback_key or "default_company")
    return Principal(
        tenant_id=tenant_id,
        user_id=user_id,
        email=email,
        roles=frozenset(roles_set),
        is_platform_admin=is_admin,
        account_key=account_key,
    )


def admin_license_metadata(email: str) -> dict[str, Any]:
    """Build DataMaster-AI administrator license metadata from configuration."""
    return {
        "transaction_id": "ADMIN-FULL-ACCESS",
        "mode": "admin",
        "status": "active",
        "role": "administrator",
        "product": "Agente Analítico Autónomo DataMaster-AI (Acceso Total Administrador)",
        "company_name": os.getenv("PLATFORM_ADMIN_ORG_NAME", "DagroBI · Administrador"),
        "company_nit": os.getenv("PLATFORM_ADMIN_NIT", "N/A"),
        "billing_email": email,
        "payment_method": "invoice",
        "payment_method_label": "Cuenta Administrador · Acceso Total",
        "payment_reference": "ROOT-ADMIN-2026",
        "amount_cop": 0,
        "activated_at": "Acceso permanente",
    }
