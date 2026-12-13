"""Pruebas de integración sobre PostgreSQL real: migraciones, backfill y aislamiento RLS."""

from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urlparse, urlunparse

import pytest

pytestmark = pytest.mark.integration

sa = pytest.importorskip("sqlalchemy")
orm = pytest.importorskip("sqlalchemy.orm")
alembic_cmd = pytest.importorskip("alembic.command")
alembic_cfg = pytest.importorskip("alembic.config")


def _admin_db_url() -> str:
    url = os.getenv("TEST_DATABASE_URL", "").strip()
    if not url:
        pytest.skip("TEST_DATABASE_URL no está configurada; omitiendo pruebas de integración PG.")
    return url


def _bi_app_url(admin_url: str) -> str:
    explicit = os.getenv("TEST_BI_APP_DATABASE_URL", "").strip()
    if explicit:
        return explicit
    password = os.getenv("BI_APP_DB_PASSWORD", "bi_app_local_dev_change_me")
    parsed = urlparse(admin_url)
    host = parsed.hostname or "localhost"
    port = f":{parsed.port}" if parsed.port else ""
    netloc = f"bi_app:{password}@{host}{port}"
    return urlunparse(parsed._replace(netloc=netloc))


def test_alembic_migrations_backfill_and_bi_rls_isolation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    admin_url = _admin_db_url()
    monkeypatch.setenv("DATABASE_URL", admin_url)
    monkeypatch.setenv("BI_APP_DB_PASSWORD", os.getenv("BI_APP_DB_PASSWORD", "bi_app_ci_secret"))

    root = Path(__file__).resolve().parents[2]
    cfg = alembic_cfg.Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "migrations"))
    alembic_cmd.upgrade(cfg, "head")

    from sqlalchemy.exc import DBAPIError

    from src.api.db.models import Company, Membership, User
    from src.api.security.passwords import hash_password
    from src.bi_empresarial.adapters.bi_repository import SqlAlchemyBiRepository
    from src.bi_empresarial.adapters.db import apply_rls_context
    from src.bi_empresarial.adapters.models import BiWorkspace
    from src.bi_empresarial.domain.client_spec import ClientSpecInput
    from src.bi_empresarial.ingestion.service import BiOnboardingIngestionService

    admin_engine = sa.create_engine(admin_url, future=True)
    with orm.Session(admin_engine) as admin_session:
        # Clean previous test rows idempotently if re-run locally.
        for tbl in (
            "bi.canonical_records",
            "bi.quality_reports",
            "bi.mapping_specs",
            "bi.source_stagings",
            "bi.data_sources",
            "bi.client_specs",
            "bi.audit_logs",
            "bi.workspaces",
            "identity.memberships",
            "identity.users",
            "identity.companies",
        ):
            admin_session.execute(sa.text(f"DELETE FROM {tbl}"))

        c1 = Company(
            nit="900111222-1",
            legal_name="Empresa Uno SAS",
            corporate_email="uno@empresa1.co",
            password_hash=hash_password("clave-segura-1234"),
            operation_type="agroindustria",
            email_verified=True,
        )
        c2 = Company(
            nit="900333444-2",
            legal_name="Empresa Dos SAS",
            corporate_email="dos@empresa2.co",
            password_hash=hash_password("clave-segura-5678"),
            operation_type="comercializadora",
            email_verified=True,
        )
        admin_session.add_all([c1, c2])
        admin_session.flush()
        t1_id, t2_id = c1.id, c2.id

        # Simulate migration 0008 backfill on newly seeded companies.
        for comp in (c1, c2):
            u = User(
                email=comp.corporate_email,
                full_name=comp.legal_name,
                password_hash=comp.password_hash,
                email_verified=True,
            )
            admin_session.add(u)
            admin_session.flush()
            admin_session.add(
                Membership(user_id=u.id, company_id=comp.id, role="owner", is_default=True)
            )
        admin_session.commit()

    bi_engine = sa.create_engine(_bi_app_url(admin_url), future=True)

    # 1. Tenant 1 inserts and reads its own workspace under RLS.
    with orm.Session(bi_engine) as s1:
        apply_rls_context(s1, t1_id, user_id=1)
        s1.add(BiWorkspace(tenant_id=t1_id, name="Finanzas Empresa 1", sector="agro"))
        s1.commit()

    with orm.Session(bi_engine) as s1_read:
        apply_rls_context(s1_read, t1_id)
        rows = s1_read.scalars(sa.select(BiWorkspace)).all()
        assert len(rows) == 1
        assert rows[0].tenant_id == t1_id

    # 2. Tenant 2 sees ZERO rows from Tenant 1 even with unfiltered SELECT.
    with orm.Session(bi_engine) as s2_read:
        apply_rls_context(s2_read, t2_id)
        rows = s2_read.scalars(sa.select(BiWorkspace)).all()
        assert rows == []

    # 3. Without app.tenant_id configured, bi_app sees ZERO rows.
    with orm.Session(bi_engine) as s_unset:
        rows = s_unset.scalars(sa.select(BiWorkspace)).all()
        assert rows == []

    # 4. Cross-tenant INSERT is rejected by RLS WITH CHECK policy.
    with orm.Session(bi_engine) as s2_attack:
        apply_rls_context(s2_attack, t2_id)
        s2_attack.add(BiWorkspace(tenant_id=t1_id, name="Intento Cruzado", sector="agro"))
        with pytest.raises(DBAPIError):
            s2_attack.commit()
        s2_attack.rollback()

    # 5. Migration 0010 tables (client_specs, data_sources) also enforce RLS under bi_app.
    with orm.Session(bi_engine) as s1_bi:
        apply_rls_context(s1_bi, t1_id, user_id=1)
        svc1 = BiOnboardingIngestionService(SqlAlchemyBiRepository(s1_bi))
        svc1.save_client_spec(
            t1_id,
            1,
            ClientSpecInput(
                company_name="Empresa Uno SAS",
                sector="agroindustria",
                areas=["finanzas"],
            ),
        )
        s1_bi.commit()

    with orm.Session(bi_engine) as s2_bi:
        apply_rls_context(s2_bi, t2_id, user_id=2)
        svc2 = BiOnboardingIngestionService(SqlAlchemyBiRepository(s2_bi))
        assert svc2.get_latest_client_spec(t1_id) is None
        assert svc2.get_latest_client_spec(t2_id) is None

    admin_engine.dispose()
    bi_engine.dispose()
