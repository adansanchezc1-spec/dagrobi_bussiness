"""Corporate registration with mandatory email ownership verification."""

import os
import smtplib
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.api.dependencies import get_current_claims, get_database_session, get_principal
from src.api.repositories.identity_repository import (
    create_pending_company,
    list_user_memberships,
    resolve_login_membership,
    verify_email,
)
from src.api.schemas.auth_schema import (
    CompanyLoginDTO, CompanyRegisterDTO, RegistrationPendingDTO, TokenDTO, VerificationDTO,
)
from src.api.security.jwt_handler import create_access_token
from src.api.security.passwords import hash_password, verify_password
from src.api.security.rbac import Principal, platform_admin_emails

router = APIRouter(prefix="/auth", tags=["authentication"])


def _send_verification_email(email: str, token: str) -> None:
    host = os.getenv("SMTP_HOST")
    if not host:
        raise HTTPException(status_code=503, detail="El correo de verificación no está configurado.")
    port = int(os.getenv("SMTP_PORT", "587"))
    sender = os.getenv("SMTP_FROM", "")
    if not sender:
        raise HTTPException(status_code=503, detail="SMTP_FROM no está configurado.")
    url = os.getenv("PUBLIC_BASE_URL", "http://localhost").rstrip("/") + "/verify?token=" + token
    message = EmailMessage()
    message["Subject"] = "Confirma tu correo para DagroBI"
    message["From"] = sender
    message["To"] = email
    message.set_content(f"Confirma el correo de tu empresa en DagroBI siguiendo este enlace (vence en 24 horas):\n\n{url}\n")
    with smtplib.SMTP(host, port, timeout=10) as smtp:
        if os.getenv("SMTP_STARTTLS", "true").lower() == "true":
            smtp.starttls()
        username, password = os.getenv("SMTP_USERNAME"), os.getenv("SMTP_PASSWORD")
        if username and password:
            smtp.login(username, password)
        smtp.send_message(message)


@router.post("/register", response_model=RegistrationPendingDTO, status_code=status.HTTP_202_ACCEPTED)
def register_company(payload: CompanyRegisterDTO, session: Session = Depends(get_database_session)) -> RegistrationPendingDTO:
    """Create a pending account and email a single-use verification link."""
    try:
        company, raw_token = create_pending_company(
            session,
            legal_name=payload.legal_name,
            corporate_email=str(payload.corporate_email).lower(),
            password_hash=hash_password(payload.password),
            monthly_volume_tons=payload.monthly_volume_tons,
            operation_type=payload.operation_type,
        )
        _send_verification_email(company.corporate_email, raw_token)
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(status_code=409, detail="Ya existe una cuenta con ese correo.") from error
    except HTTPException:
        session.rollback()
        raise
    except Exception as error:
        # A failed SMTP send rolls back the pending account so the company can retry.
        session.rollback()
        raise HTTPException(status_code=503, detail="No se pudo enviar el correo de verificación; inténtalo más tarde.") from error
    return RegistrationPendingDTO(message="Revisa el correo corporativo para confirmar la cuenta.")


@router.post("/verify", response_model=dict[str, str])
def verify_company(payload: VerificationDTO, session: Session = Depends(get_database_session)) -> dict[str, str]:
    """Consume a non-expired, single-use verification token."""
    company = verify_email(session, payload.token)
    if company is None:
        session.rollback()
        raise HTTPException(status_code=400, detail="El enlace de verificación no es válido o ya venció.")
    session.commit()
    return {"status": "verified", "message": "Correo confirmado. Ya puedes iniciar sesión."}


@router.post("/login", response_model=TokenDTO)
def login_company(payload: CompanyLoginDTO, session: Session = Depends(get_database_session)) -> TokenDTO:
    """Authenticate a verified account and issue a short-lived multi-tenant token."""
    user, company, role = resolve_login_membership(
        session, str(payload.corporate_email), requested_tenant_id=payload.tenant_id
    )
    password_hash = user.password_hash if user is not None else (company.password_hash if company is not None else "")
    if (user is None and company is None) or not verify_password(payload.password, password_hash):
        raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos.")
    if user is not None and not user.is_active:
        raise HTTPException(status_code=403, detail="La cuenta de usuario está desactivada.")
    is_verified = (user.email_verified if user is not None else False) or (
        company.email_verified if company is not None else False
    )
    if not is_verified:
        raise HTTPException(status_code=403, detail="Confirma tu correo antes de iniciar sesión.")
    if company is None:
        raise HTTPException(status_code=403, detail="No tienes acceso al espacio cliente solicitado.")

    roles = [role or "owner"]
    normalized_email = user.email if user is not None else company.corporate_email
    if (user is not None and user.is_platform_admin) or normalized_email in platform_admin_emails():
        if "platform_admin" not in roles:
            roles.append("platform_admin")

    try:
        token, expires = create_access_token(
            company.id,
            normalized_email,
            user_id=user.id if user is not None else None,
            tenant_id=company.id,
            roles=roles,
        )
    except (RuntimeError, ValueError) as error:
        raise HTTPException(status_code=503, detail="La autenticación no está configurada.") from error
    return TokenDTO(
        access_token=token,
        expires_in=expires,
        company_id=company.id,
        tenant_id=company.id,
        roles=roles,
    )


@router.post("/logout", status_code=204)
def logout() -> None:
    """JWT is stateless; the client discards its session token."""
    return None


@router.get("/me")
def me(
    claims: dict = Depends(get_current_claims),
    principal: Principal = Depends(get_principal),
    session: Session = Depends(get_database_session),
) -> dict[str, object]:
    """Return the authenticated company/tenant identity without exposing credentials."""
    from src.api.db.models import Company

    tenant_id = principal.tenant_id or int(claims["sub"])
    company = session.get(Company, tenant_id)
    if company is None or not company.email_verified:
        raise HTTPException(status_code=401, detail="La cuenta no está activa.")
    return {
        "corporate_email": principal.email or company.corporate_email,
        "legal_name": company.legal_name,
        "tenant_id": company.id,
        "roles": sorted(principal.roles),
        "is_platform_admin": principal.is_platform_admin,
    }


@router.get("/tenants")
def list_my_tenants(
    principal: Principal = Depends(get_principal),
    session: Session = Depends(get_database_session),
) -> list[dict[str, object]]:
    """List tenant workspaces accessible to the authenticated user."""
    if principal.user_id is not None:
        memberships = list_user_memberships(session, principal.user_id)
        return [
            {
                "tenant_id": company.id,
                "legal_name": company.legal_name,
                "role": membership.role,
                "is_default": membership.is_default,
            }
            for membership, company in memberships
        ]
    from src.api.db.models import Company

    if principal.tenant_id > 0:
        company = session.get(Company, principal.tenant_id)
        if company is not None:
            return [
                {
                    "tenant_id": company.id,
                    "legal_name": company.legal_name,
                    "role": "owner",
                    "is_default": True,
                }
            ]
    return []
