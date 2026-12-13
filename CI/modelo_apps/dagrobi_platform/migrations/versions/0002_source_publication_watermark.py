"""Add source publication metadata and watermark."""

from alembic import op
import sqlalchemy as sa

revision = "0002_source_metadata"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("source_runs", sa.Column("published_at", sa.DateTime(timezone=True)), schema="analytics")
    op.add_column("source_runs", sa.Column("watermark", sa.String(100)), schema="analytics")


def downgrade() -> None:
    op.drop_column("source_runs", "watermark", schema="analytics")
    op.drop_column("source_runs", "published_at", schema="analytics")
