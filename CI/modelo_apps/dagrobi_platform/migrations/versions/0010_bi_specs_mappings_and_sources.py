"""Add BI specs, data sources, staging, mappings, quality reports, and canonical records with RLS."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0010_bi_ingestion_specs"
down_revision = "0009_bi_schema_rls"
branch_labels = None
depends_on = None

_TENANT_TABLES = (
    "client_specs",
    "data_sources",
    "source_stagings",
    "mapping_specs",
    "quality_reports",
    "canonical_records",
)


def upgrade() -> None:
    op.create_table(
        "client_specs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("spec_hash", sa.String(64), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="bi",
    )
    op.create_index("ix_bi_client_specs_tenant_id", "client_specs", ["tenant_id"], schema="bi")

    op.create_table(
        "data_sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("name", sa.String(180), nullable=False),
        sa.Column("source_type", sa.String(24), nullable=False),
        sa.Column("domain", sa.String(32), nullable=False),
        sa.Column("encrypted_dsn", sa.Text(), nullable=True),
        sa.Column("config", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="bi",
    )
    op.create_index("ix_bi_data_sources_tenant_id", "data_sources", ["tenant_id"], schema="bi")
    op.create_index("ix_bi_data_sources_domain", "data_sources", ["domain"], schema="bi")

    op.create_table(
        "source_stagings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "source_id",
            sa.Integer(),
            sa.ForeignKey("bi.data_sources.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("columns", postgresql.JSONB(), nullable=False),
        sa.Column("rows", postgresql.JSONB(), nullable=False),
        sa.Column("formula_cells_flagged", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="bi",
    )
    op.create_index("ix_bi_source_stagings_tenant_id", "source_stagings", ["tenant_id"], schema="bi")
    op.create_index("ix_bi_source_stagings_source_id", "source_stagings", ["source_id"], schema="bi")

    op.create_table(
        "mapping_specs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "source_id",
            sa.Integer(),
            sa.ForeignKey("bi.data_sources.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("domain", sa.String(32), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("mapping_hash", sa.String(64), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("confirmed_by", sa.Integer(), nullable=True),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="bi",
    )
    op.create_index("ix_bi_mapping_specs_tenant_id", "mapping_specs", ["tenant_id"], schema="bi")
    op.create_index("ix_bi_mapping_specs_source_id", "mapping_specs", ["source_id"], schema="bi")

    op.create_table(
        "quality_reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "source_id",
            sa.Integer(),
            sa.ForeignKey("bi.data_sources.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("mapping_version", sa.Integer(), nullable=True),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="bi",
    )
    op.create_index("ix_bi_quality_reports_tenant_id", "quality_reports", ["tenant_id"], schema="bi")
    op.create_index("ix_bi_quality_reports_source_id", "quality_reports", ["source_id"], schema="bi")
    op.create_index("ix_bi_quality_reports_status", "quality_reports", ["status"], schema="bi")

    op.create_table(
        "canonical_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "source_id",
            sa.Integer(),
            sa.ForeignKey("bi.data_sources.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("domain", sa.String(32), nullable=False),
        sa.Column("period", sa.String(32), nullable=True),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="bi",
    )
    op.create_index(
        "ix_bi_canonical_records_tenant_id", "canonical_records", ["tenant_id"], schema="bi"
    )
    op.create_index(
        "ix_bi_canonical_records_source_id", "canonical_records", ["source_id"], schema="bi"
    )
    op.create_index("ix_bi_canonical_records_domain", "canonical_records", ["domain"], schema="bi")
    op.create_index("ix_bi_canonical_records_period", "canonical_records", ["period"], schema="bi")

    for table_name in _TENANT_TABLES:
        op.execute(f"ALTER TABLE bi.{table_name} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE bi.{table_name} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"""
            CREATE POLICY tenant_isolation_{table_name} ON bi.{table_name}
            USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::integer)
            WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::integer)
            """
        )

    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA bi TO bi_app")
    op.execute("GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA bi TO bi_app")


def downgrade() -> None:
    for table_name in reversed(_TENANT_TABLES):
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{table_name} ON bi.{table_name}")
        op.execute(f"ALTER TABLE bi.{table_name} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE bi.{table_name} DISABLE ROW LEVEL SECURITY")
        op.drop_table(table_name, schema="bi")
