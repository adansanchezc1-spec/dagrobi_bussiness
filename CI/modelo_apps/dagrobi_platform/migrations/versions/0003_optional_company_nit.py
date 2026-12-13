"""Allow accounts to register without a NIT."""

from alembic import op
import sqlalchemy as sa


revision = "0003_optional_nit"
down_revision = "0002_source_metadata"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "companies",
        "nit",
        schema="identity",
        existing_type=sa.String(length=20),
        nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "companies",
        "nit",
        schema="identity",
        existing_type=sa.String(length=20),
        nullable=False,
    )
