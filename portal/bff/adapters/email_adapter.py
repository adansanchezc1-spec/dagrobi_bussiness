"""Corporate Email Adapter (EmailProviderPort + Protected Variations).

Supports real SMTP sending when credentials are configured in .env,
and safely stores local drafts/outbox records while credentials are pending.
"""

from __future__ import annotations

import smtplib
import uuid
from datetime import datetime, timezone
from email.message import EmailMessage
from typing import Any


class CorporateEmailAdapter:
    """Decoupled email provider for sending/receiving corporate emails."""

    def __init__(
        self,
        *,
        smtp_host: str = "",
        smtp_port: int = 587,
        user: str = "",
        password: str = "",
    ) -> None:
        self._smtp_host = smtp_host.strip()
        self._smtp_port = int(smtp_port or 587)
        self._user = user.strip()
        self._password = password.strip()
        self._local_messages: list[dict[str, Any]] = []

    @property
    def is_configured(self) -> bool:
        return bool(self._smtp_host and self._user and self._password)

    def reconfigure(
        self,
        *,
        smtp_host: str = "",
        smtp_port: int = 587,
        user: str = "",
        password: str = "",
    ) -> None:
        self._smtp_host = smtp_host.strip()
        self._smtp_port = int(smtp_port or 587)
        self._user = user.strip()
        self._password = password.strip()

    def list_messages(self, folder: str = "ALL") -> list[dict[str, Any]]:
        if folder == "ALL":
            return list(reversed(self._local_messages))
        return [m for m in reversed(self._local_messages) if m["folder"] == folder]

    def send_email(
        self,
        *,
        sender_name: str,
        to_email: str,
        subject: str,
        body: str,
    ) -> dict[str, Any]:
        msg_id = f"MAIL-{uuid.uuid4().hex[:8].upper()}"
        now = datetime.now(timezone.utc).isoformat()
        if self.is_configured:
            email_obj = EmailMessage()
            email_obj["From"] = f"{sender_name} <{self._user}>"
            email_obj["To"] = to_email
            email_obj["Subject"] = subject
            email_obj.set_content(body)
            with smtplib.SMTP(self._smtp_host, self._smtp_port, timeout=15) as server:
                server.starttls()
                server.login(self._user, self._password)
                server.send_message(email_obj)
            status = "SENT"
            folder = "SENT"
        else:
            status = "DRAFT_PENDING_SMTP"
            folder = "DRAFTS"

        record = {
            "id": msg_id,
            "folder": folder,
            "from": self._user or f"{sender_name} (pendiente SMTP)",
            "to": to_email,
            "subject": subject,
            "body": body,
            "status": status,
            "created_at": now,
        }
        self._local_messages.append(record)
        return record
