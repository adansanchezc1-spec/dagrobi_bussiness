"""Identity persistence operations on the isolated PostgreSQL schema."""

from datetime import datetime, timedelta, timezone
import hashlib
import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.api.db.models import Company, Membership, User, VerificationToken


def create_pending_company(session: Session, **values) -> tuple[Company, str]:
    company = Company(**values, email_verified=False)
    session.add(company)
    session.flush()

    email_lower = str(company.corporate_email).lower()
    user = find_user_by_email(session, email_lower)
    if user is None:
        user = User(
            email=email_lower,
            full_name=company.legal_name,
            password_hash=company.password_hash,
            email_verified=False,
            is_platform_admin=False,
            is_active=True,
        )
        session.add(user)
        session.flush()
    session.add(
        Membership(
            user_id=user.id,
            company_id=company.id,
            role="owner",
            is_default=True,
        )
    )

    raw_token = secrets.token_urlsafe(40)
    session.add(VerificationToken(
        company_id=company.id,
        token_hash=hashlib.sha256(raw_token.encode()).hexdigest(),
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
    ))
    return company, raw_token


def verify_email(session: Session, raw_token: str) -> Company | None:
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    row = session.scalar(select(VerificationToken).where(VerificationToken.token_hash == token_hash))
    now = datetime.now(timezone.utc)
    if row is None or row.consumed_at is not None or row.expires_at <= now:
        return None
    company = session.get(Company, row.company_id)
    if company is None:
        return None
    company.email_verified = True
    user = find_user_by_email(session, company.corporate_email)
    if user is not None:
        user.email_verified = True
    row.consumed_at = now
    return company


def find_company(session: Session, email: str) -> Company | None:
    return session.scalar(select(Company).where(Company.corporate_email == email.lower()))


def find_user_by_email(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(User.email == email.strip().lower()))


def list_user_memberships(session: Session, user_id: int) -> list[tuple[Membership, Company]]:
    rows = session.execute(
        select(Membership, Company)
        .join(Company, Company.id == Membership.company_id)
        .where(Membership.user_id == user_id)
        .order_by(Membership.is_default.desc(), Company.id.asc())
    ).all()
    return [(m, c) for m, c in rows]


def resolve_login_membership(
    session: Session,
    email: str,
    requested_tenant_id: int | None = None,
) -> tuple[User | None, Company | None, str]:
    """Resolve user, active tenant Company, and role for login (with legacy fallback)."""
    normalized = email.strip().lower()
    user = find_user_by_email(session, normalized)
    if user is not None:
        memberships = list_user_memberships(session, user.id)
        if requested_tenant_id is not None:
            for m, c in memberships:
                if c.id == requested_tenant_id:
                    return user, c, m.role
            return user, None, ""
        if memberships:
            m, c = memberships[0]
            return user, c, m.role
    company = find_company(session, normalized)
    return user, company, "owner"
