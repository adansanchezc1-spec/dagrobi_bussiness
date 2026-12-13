"""Add durable staging for bounded ingestion before atomic promotion."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0005_bounded_ingestion"
down_revision = "0004_reference_data"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ingestion_staging",
        sa.Column("run_id", sa.String(36), nullable=False),
        sa.Column("source_id", sa.String(80), nullable=False),
        sa.Column("observation_key", sa.String(200), nullable=False),
        sa.Column("period", sa.String(40)),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.PrimaryKeyConstraint("run_id", "observation_key", name="pk_ingestion_staging"),
        schema="analytics",
    )
    op.create_index("ix_ingestion_staging_run", "ingestion_staging", ["run_id"], schema="analytics")


def downgrade() -> None:
    op.drop_index("ix_ingestion_staging_run", table_name="ingestion_staging", schema="analytics")
    op.drop_table("ingestion_staging", schema="analytics")
