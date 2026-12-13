"""Create isolated `bi` schema, RLS policies, and restricted `bi_app` role."""

from __future__ import annotations

import os

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0009_bi_schema_rls"
down_revision = "0008_multitenant_identity"
branch_labels = None
depends_on = None


def _sql_literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS bi")

    op.create_table(
        "workspaces",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("name", sa.String(180), nullable=False),
        sa.Column("sector", sa.String(80), nullable=False, server_default="general"),
        sa.Column("status", sa.String(24), nullable=False, server_default="activo"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        schema="bi",
    )
    op.create_index("ix_bi_workspaces_tenant_id", "workspaces", ["tenant_id"], schema="bi")

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("action", sa.String(80), nullable=False),
        sa.Column("resource_type", sa.String(60), nullable=False),
        sa.Column("resource_id", sa.String(120), nullable=True),
        sa.Column(
            "details",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        schema="bi",
    )
    op.create_index("ix_bi_audit_logs_tenant_id", "audit_logs", ["tenant_id"], schema="bi")
    op.create_index("ix_bi_audit_logs_action", "audit_logs", ["action"], schema="bi")
    op.create_index("ix_bi_audit_logs_created_at", "audit_logs", ["created_at"], schema="bi")

    # Enforce strict PostgreSQL Row-Level Security even for table owners.
    for table_name in ("workspaces", "audit_logs"):
        op.execute(f"ALTER TABLE bi.{table_name} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE bi.{table_name} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"""
            CREATE POLICY tenant_isolation_{table_name} ON bi.{table_name}
            USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::integer)
            WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::integer)
            """
        )

    bi_app_password = os.getenv("BI_APP_DB_PASSWORD", "bi_app_local_dev_change_me")
    op.execute(
        f"""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'bi_app') THEN
                CREATE ROLE bi_app LOGIN PASSWORD {_sql_literal(bi_app_password)} NOINHERIT NOBYPASSRLS;
            ELSE
                ALTER ROLE bi_app WITH LOGIN PASSWORD {_sql_literal(bi_app_password)} NOINHERIT NOBYPASSRLS;
            END IF;
        END
        $$;
        """
    )
    op.execute("GRANT USAGE ON SCHEMA bi TO bi_app")
    op.execute("GRANT USAGE ON SCHEMA identity TO bi_app")
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA bi TO bi_app")
    op.execute("GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA bi TO bi_app")
    op.execute(
        "GRANT SELECT ON identity.companies, identity.users, identity.memberships TO bi_app"
    )
    op.execute(
        "ALTER DEFAULT PRIVILEGES IN SCHEMA bi GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO bi_app"
    )
    op.execute(
        "ALTER DEFAULT PRIVILEGES IN SCHEMA bi GRANT USAGE, SELECT ON SEQUENCES TO bi_app"
    )


def downgrade() -> None:
    op.execute(
        "REVOKE SELECT ON identity.companies, identity.users, identity.memberships FROM bi_app"
    )
    op.execute("REVOKE ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA bi FROM bi_app")
    op.execute("REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA bi FROM bi_app")
    op.execute("REVOKE USAGE ON SCHEMA identity FROM bi_app")
    op.execute("REVOKE USAGE ON SCHEMA bi FROM bi_app")
    for table_name in ("audit_logs", "workspaces"):
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{table_name} ON bi.{table_name}")
        op.execute(f"ALTER TABLE bi.{table_name} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE bi.{table_name} DISABLE ROW LEVEL SECURITY")
    op.drop_table("audit_logs", schema="bi")
    op.drop_table("workspaces", schema="bi")
