"""Create metadata and derived-data storage for the reference warehouse."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0004_reference_data"
down_revision = "0003_optional_nit"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS reference")
    op.create_table(
        "import_runs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("source_sha256", sa.String(64), nullable=False, unique=True),
        sa.Column("source_name", sa.String(255), nullable=False),
        sa.Column("source_size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("schema_sha256", sa.String(64), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("manifest", postgresql.JSONB(), nullable=False, server_default="{}"),
        schema="reference",
    )
    op.create_table(
        "table_imports",
        sa.Column("run_id", sa.BigInteger(), nullable=False),
        sa.Column("table_name", sa.String(120), nullable=False),
        sa.Column("row_count", sa.BigInteger(), nullable=False),
        sa.Column("source_schema_sha256", sa.String(64), nullable=False),
        sa.PrimaryKeyConstraint("run_id", "table_name", name="pk_reference_table_imports"),
        schema="reference",
    )
    op.create_table(
        "source_views",
        sa.Column("view_name", sa.String(120), primary_key=True),
        sa.Column("source_sql", sa.Text(), nullable=False),
        sa.Column("source_sha256", sa.String(64), nullable=False),
        schema="reference",
    )
    op.create_table(
        "data_quality_findings",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("table_name", sa.String(120), nullable=False),
        sa.Column("check_name", sa.String(120), nullable=False),
        sa.Column("severity", sa.String(20), nullable=False),
        sa.Column("affected_rows", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("details", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("source_sha256", sa.String(64), nullable=False),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=False),
        schema="reference",
    )
    op.create_index("ix_reference_import_runs_status", "import_runs", ["status"], schema="reference")
    op.create_table(
        "imputed_observations",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("source_table", sa.String(120), nullable=False),
        sa.Column("source_record_id", sa.String(200), nullable=False),
        sa.Column("target_column", sa.String(120), nullable=False),
        sa.Column("source_sha256", sa.String(64), nullable=False),
        sa.Column("original_value", sa.Float()),
        sa.Column("imputed_value", sa.Float(), nullable=False),
        sa.Column("method", sa.String(120), nullable=False),
        sa.Column("run_id", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint(
            "source_table", "source_record_id", "target_column", "run_id",
            name="uq_imputed_observation_run",
        ),
        schema="analytics",
    )
    op.create_index(
        "ix_analytics_imputed_observations_source",
        "imputed_observations", ["source_table", "source_record_id"], schema="analytics",
    )


def downgrade() -> None:
    op.drop_table("imputed_observations", schema="analytics")
    op.drop_index("ix_reference_import_runs_status", table_name="import_runs", schema="reference")
    op.drop_table("source_views", schema="reference")
    op.drop_table("data_quality_findings", schema="reference")
    op.drop_table("table_imports", schema="reference")
    op.drop_table("import_runs", schema="reference")
