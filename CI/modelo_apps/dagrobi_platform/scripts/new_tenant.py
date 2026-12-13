"""CLI de aprovisionamiento multi-tenant en un comando a partir de manifiesto YAML."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.bi_empresarial.adapters.bi_repository import (  # noqa: E402
    BiRepositoryProtocol,
    InMemoryBiRepository,
)
from src.bi_empresarial.dashboards.generator import DashboardGenerator  # noqa: E402
from src.bi_empresarial.domain.client_spec import (  # noqa: E402
    TenantManifest,
    parse_tenant_manifest_yaml,
)
from src.bi_empresarial.domain.mapping import (  # noqa: E402
    MappingConfirmationItem,
    MappingConfirmationRequest,
)
from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService  # noqa: E402
from src.bi_empresarial.insights.engine import StatisticalInsightsEngine  # noqa: E402
from src.bi_empresarial.kpi_engine.engine import KPIEngine  # noqa: E402

_SAFE_LOGO_EXTENSIONS = frozenset({".svg", ".png", ".jpg", ".jpeg", ".webp"})
_SVG_DANGEROUS_RE = re.compile(r"<script|javascript:|onload=|onerror=|<!ENTITY", re.IGNORECASE)
_MAX_LOGO_BYTES = 2 * 1024 * 1024


def _safe_resolve_under(base_dir: Path, relative_path: str) -> Path:
    """Resuelve rutas relativas evitando path traversal (OWASP A01)."""
    rel = Path(relative_path)
    if rel.is_absolute():
        raise ValueError(f"Ruta absoluta no permitida en manifiesto: '{relative_path}'.")
    resolved_base = base_dir.resolve()
    candidate = (resolved_base / rel).resolve()
    try:
        candidate.relative_to(resolved_base)
    except ValueError as err:
        raise ValueError(f"Path traversal detectado en '{relative_path}'.") from err
    return candidate


def _install_branding_assets(
    manifest: TenantManifest,
    *,
    assets_dir: Path,
    tenant_dir: Path,
) -> dict[str, Any]:
    branding_payload: dict[str, Any] = {
        "tenant": manifest.tenant,
        "company_name": manifest.empresa.nombre,
        "color_principal": manifest.branding.color_principal,
        "logo_path": None,
        "logo_installed": False,
    }
    logo_rel = manifest.branding.logo
    if not logo_rel:
        return branding_payload

    src_logo = _safe_resolve_under(assets_dir, logo_rel)
    if not src_logo.exists():
        return branding_payload

    ext = src_logo.suffix.lower()
    if ext not in _SAFE_LOGO_EXTENSIONS:
        raise ValueError(f"Extensión de logo no permitida '{ext}'.")
    raw = src_logo.read_bytes()
    if len(raw) > _MAX_LOGO_BYTES:
        raise ValueError("El logo supera el límite máximo permitido de 2 MiB.")
    if ext == ".svg":
        txt = raw.decode("utf-8", errors="replace")
        if _SVG_DANGEROUS_RE.search(txt):
            raise ValueError("SVG rechazado por contener script o entidad peligrosa.")

    dest_dir = tenant_dir / "assets"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_logo = dest_dir / src_logo.name
    dest_logo.write_bytes(raw)
    branding_payload["logo_path"] = f"/portal/tenants/{manifest.tenant}/assets/{src_logo.name}"
    branding_payload["logo_installed"] = True
    return branding_payload


def _render_nginx_subdomain_config(manifest: TenantManifest, *, base_domain: str) -> str:
    slug = manifest.tenant
    domain = f"{slug}.{base_domain}"
    return (
        f"# Subdominio generado automáticamente para tenant '{slug}' ({manifest.empresa.nombre})\n"
        f"server {{\n"
        f"    listen 80;\n"
        f"    server_name {domain};\n"
        f"    add_header X-Content-Type-Options \"nosniff\" always;\n"
        f"    add_header X-BI-Tenant-Slug \"{slug}\" always;\n"
        f"    location / {{\n"
        f"        proxy_pass http://web:80;\n"
        f"        proxy_set_header Host $host;\n"
        f"        proxy_set_header X-Tenant-Slug \"{slug}\";\n"
        f"        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n"
        f"    }}\n"
        f"}}\n"
    )


def _auto_confirm_mapping(proposal_dict: dict[str, Any]) -> MappingConfirmationRequest:
    items = [
        MappingConfirmationItem(
            source_column=item["source_column"],
            canonical_field=item.get("canonical_field"),
            confirmed=True,
        )
        for item in proposal_dict.get("items", [])
        if item.get("canonical_field")
    ]
    return MappingConfirmationRequest(domain=proposal_dict["domain"], items=items)


def _create_db_tenant_and_owner(
    manifest: TenantManifest,
    *,
    admin_email: str,
    admin_password: str,
) -> tuple[int, int]:
    """Crea Company, User y Membership owner en PostgreSQL cuando --use-db está activo."""
    from datetime import UTC, datetime

    from src.api.db.models import Company, Membership, User
    from src.api.db.session import SessionLocal
    from src.api.security.passwords import hash_password

    session = SessionLocal()
    try:
        email = admin_email.strip().lower()
        company = session.query(Company).filter(Company.corporate_email == email).first()
        if company is None:
            company = Company(
                legal_name=manifest.empresa.nombre,
                corporate_email=email,
                password_hash=hash_password(admin_password),
                operation_type=manifest.empresa.sector,
                monthly_volume_tons=100.0,
                email_verified=True,
                email_verified_at=datetime.now(UTC),
            )
            session.add(company)
            session.flush()

        user = session.query(User).filter(User.email == email).first()
        if user is None:
            user = User(
                email=email,
                full_name=f"Administrador {manifest.empresa.nombre}",
                password_hash=hash_password(admin_password),
                email_verified=True,
                is_active=True,
            )
            session.add(user)
            session.flush()

        membership = (
            session.query(Membership)
            .filter(Membership.tenant_id == company.id, Membership.user_id == user.id)
            .first()
        )
        if membership is None:
            session.add(Membership(tenant_id=company.id, user_id=user.id, role="owner"))
        session.commit()
        return int(company.id), int(user.id)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def provision_tenant_from_manifest(
    manifest_path: Path,
    *,
    output_dir: Path,
    assets_dir: Path | None = None,
    data_dir: Path | None = None,
    base_domain: str = "dagrobi.co",
    admin_email: str | None = None,
    admin_password: str | None = None,
    use_db: bool = False,
    tenant_id: int = 100,
    repo: BiRepositoryProtocol | None = None,
) -> dict[str, Any]:
    """Crea tenant, carga ClientSpec, aplica branding, ingesta fuentes y genera subdominio."""
    yaml_text = manifest_path.read_text(encoding="utf-8")
    manifest = parse_tenant_manifest_yaml(yaml_text)

    effective_tid = tenant_id
    effective_uid = 1
    if use_db:
        email = admin_email or f"admin@{manifest.tenant}.{base_domain}"
        pwd = admin_password or os.getenv("DEFAULT_TENANT_ADMIN_PASSWORD", "")
        if len(pwd) < 8:
            raise ValueError(
                "En modo --use-db debes pasar --password (>= 8 caracteres) o "
                "definir DEFAULT_TENANT_ADMIN_PASSWORD."
            )
        effective_tid, effective_uid = _create_db_tenant_and_owner(
            manifest, admin_email=email, admin_password=pwd
        )

    spec_input = manifest.to_client_spec_input()

    tenant_dir = output_dir / manifest.tenant
    tenant_dir.mkdir(parents=True, exist_ok=True)

    active_repo: BiRepositoryProtocol
    if repo is not None:
        active_repo = repo
    elif use_db:
        from src.bi_empresarial.adapters.bi_repository import SqlAlchemyBiRepository
        from src.bi_empresarial.adapters.db import BiSessionLocal, apply_rls_context

        db_sess = BiSessionLocal()
        apply_rls_context(db_sess, effective_tid, effective_uid)
        active_repo = SqlAlchemyBiRepository(db_sess)
    else:
        active_repo = InMemoryBiRepository()

    svc = BiOnboardingIngestionService(active_repo)
    saved_spec = svc.save_client_spec(effective_tid, effective_uid, spec_input)

    # Branding y subdominio Nginx.
    branding_data = _install_branding_assets(
        manifest,
        assets_dir=assets_dir or manifest_path.parent,
        tenant_dir=tenant_dir,
    )
    (tenant_dir / "branding.json").write_text(
        json.dumps(branding_data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (tenant_dir / "client_spec.json").write_text(
        saved_spec.model_dump_json(indent=2), encoding="utf-8"
    )
    nginx_conf = _render_nginx_subdomain_config(manifest, base_domain=base_domain)
    nginx_file = tenant_dir / "nginx-subdomain.conf"
    nginx_file.write_text(nginx_conf, encoding="utf-8")

    # Ingesta inicial automática de fuentes declaradas cuando existan en data_dir.
    base_data_dir = data_dir or manifest_path.parent
    ingested_sources: list[dict[str, Any]] = []
    datasets_by_domain: dict[str, list[dict[str, Any]]] = {
        "finanzas": [],
        "contabilidad": [],
        "talento_humano": [],
    }
    source_names: dict[str, str] = {}

    for src_decl in manifest.fuentes:
        if not src_decl.archivo:
            continue
        src_file = _safe_resolve_under(base_data_dir, src_decl.archivo)
        if not src_file.exists():
            continue
        raw_bytes = src_file.read_bytes()
        uploaded = svc.ingest_uploaded_file(
            effective_tid,
            effective_uid,
            domain=src_decl.dominio,
            filename=src_file.name,
            payload=raw_bytes,
            llm_enabled=False,
        )
        source_id = int(uploaded["source_id"])
        confirmation = _auto_confirm_mapping(uploaded["mapping_proposal"])
        validated = svc.confirm_mapping_and_validate(
            effective_tid,
            effective_uid,
            source_id=source_id,
            confirmation=confirmation,
        )
        q_report = validated["quality_report"]
        saved_rows = int(validated["persisted_rows"])
        ingested_sources.append(
            {
                "source_id": source_id,
                "domain": src_decl.dominio,
                "file": src_file.name,
                "quality_score": q_report["score"],
                "blocked": q_report["status"] == "blocked",
                "rows_ingested": saved_rows,
            }
        )
        source_names[src_decl.dominio] = src_file.name
        for _dom, _per, row_payload in active_repo.list_canonical_records(
            effective_tid, domain=src_decl.dominio
        ):
            datasets_by_domain[src_decl.dominio].append(row_payload)

    kpis = KPIEngine().compute_for_spec(
        spec=saved_spec,
        datasets_by_domain=datasets_by_domain,  # type: ignore[arg-type]
        period="acumulado",
        source_names=source_names,  # type: ignore[arg-type]
    )
    insights = StatisticalInsightsEngine().generate_from_kpis(kpis)
    dash = DashboardGenerator().build(
        spec=saved_spec,
        kpis=kpis,
        insights=insights,
        period="acumulado",
        available_periods=["acumulado"],
    )
    (tenant_dir / "dashboard_preview_spec.json").write_text(
        dash.model_dump_json(indent=2), encoding="utf-8"
    )

    return {
        "status": "operational",
        "tenant_id": effective_tid,
        "tenant_slug": manifest.tenant,
        "subdomain": f"{manifest.tenant}.{base_domain}",
        "studio_url": f"https://{manifest.tenant}.{base_domain}/bi/studio/",
        "dash_url": f"https://{manifest.tenant}.{base_domain}/bi/dash/",
        "spec_version": saved_spec.version,
        "branding": branding_data,
        "nginx_config_path": str(nginx_file),
        "ingested_sources": ingested_sources,
        "kpis_evaluated": len(kpis),
        "dashboard_pages": len(dash.pages),
    }


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Provisiona un tenant DagroBI desde YAML.")
    parser.add_argument("--manifest", required=True, type=Path, help="Ruta al manifiesto YAML.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "tenants",
        help="Directorio de salida para artefactos y subdominio Nginx.",
    )
    parser.add_argument("--assets-dir", type=Path, default=None, help="Directorio base de logos.")
    parser.add_argument("--data-dir", type=Path, default=None, help="Directorio base de datos.")
    parser.add_argument("--base-domain", default="dagrobi.co", help="Dominio base SaaS.")
    parser.add_argument("--admin-email", default=None, help="Correo del usuario owner.")
    parser.add_argument("--password", default=None, help="Contraseña del usuario owner.")
    parser.add_argument("--tenant-id", type=int, default=100, help="ID de tenant offline.")
    parser.add_argument("--use-db", action="store_true", help="Persistir en PostgreSQL activo.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    result = provision_tenant_from_manifest(
        args.manifest,
        output_dir=args.output_dir,
        assets_dir=args.assets_dir,
        data_dir=args.data_dir,
        base_domain=args.base_domain,
        admin_email=args.admin_email,
        admin_password=args.password,
        use_db=args.use_db,
        tenant_id=args.tenant_id,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
