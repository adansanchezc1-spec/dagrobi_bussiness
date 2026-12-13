"""CLI helper to create or update an active, verified company account."""

import argparse
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Load .env if present
env_file = ROOT / ".env"
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

from src.api.db.models import Company  # noqa: E402
from src.api.db.session import SessionLocal  # noqa: E402
from src.api.security.passwords import hash_password  # noqa: E402


def create_or_update_user(
    email: str,
    password: str,
    legal_name: str = "Empresa Cliente",
    operation_type: str = "comercializadora",
    monthly_volume_tons: float = 100.0,
) -> None:
    session = SessionLocal()
    try:
        company = (
            session.query(Company)
            .filter(Company.corporate_email == email.strip().lower())
            .first()
        )
        if company:
            company.password_hash = hash_password(password)
            company.email_verified = True
            company.legal_name = legal_name
            company.operation_type = operation_type
            company.monthly_volume_tons = monthly_volume_tons
            session.commit()
            print(f"[OK] Usuario existente '{email}' actualizado y verificado.")
        else:
            company = Company(
                legal_name=legal_name,
                corporate_email=email.strip().lower(),
                password_hash=hash_password(password),
                operation_type=operation_type,
                monthly_volume_tons=monthly_volume_tons,
                email_verified=True,
                created_at=datetime.now(UTC),
            )
            session.add(company)
            session.commit()
            print(f"[OK] Usuario nuevo '{email}' creado y verificado exitosamente.")
    finally:
        session.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Crear o actualizar usuario en DagroBI")
    parser.add_argument("--email", required=True, help="Correo corporativo del usuario")
    parser.add_argument("--password", required=True, help="Contrasena (minimo 8 caracteres)")
    parser.add_argument("--name", default="Empresa Cliente", help="Razon social de la empresa")
    parser.add_argument("--operation", default="comercializadora", help="Tipo de operacion")
    parser.add_argument("--volume", type=float, default=150.0, help="Volumen mensual en toneladas")
    args = parser.parse_args()

    create_or_update_user(
        email=args.email,
        password=args.password,
        legal_name=args.name,
        operation_type=args.operation,
        monthly_volume_tons=args.volume,
    )
