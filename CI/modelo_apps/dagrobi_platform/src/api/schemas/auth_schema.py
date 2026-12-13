"""Strict request and response models for corporate authentication."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CompanyRegisterDTO(BaseModel):
    """Registration payload for a Colombian agroindustrial company."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    legal_name: str = Field(min_length=2, max_length=180)
    corporate_email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    monthly_volume_tons: float | None = Field(default=None, gt=0, le=100_000_000)
    operation_type: Literal["comercializadora", "procesadora", "agroindustria", "otra"]

class CompanyLoginDTO(BaseModel):
    """Login request for an existing company account."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    corporate_email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    tenant_id: int | None = Field(default=None, ge=1)


class TokenDTO(BaseModel):
    """Bearer token response."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    company_id: int
    tenant_id: int | None = None
    roles: list[str] = Field(default_factory=lambda: ["owner"])


class VerificationDTO(BaseModel):
    """One-time token received through the email verification link."""
    model_config = ConfigDict(extra="forbid")
    token: str = Field(min_length=32, max_length=200)


class RegistrationPendingDTO(BaseModel):
    """Registration accepted but awaiting mailbox ownership confirmation."""
    model_config = ConfigDict(extra="forbid")
    message: str
