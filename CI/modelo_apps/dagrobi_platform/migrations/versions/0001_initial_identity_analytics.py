"""Initial identity and analytics schemas."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("companies",
        sa.Column("id", sa.Integer(), primary_key=True), sa.Column("nit", sa.String(20), nullable=False, unique=True),
        sa.Column("legal_name", sa.String(180), nullable=False), sa.Column("corporate_email", sa.String(254), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(300), nullable=False), sa.Column("monthly_volume_tons", sa.Float()),
        sa.Column("operation_type", sa.String(40), nullable=False), sa.Column("email_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), schema="identity")
    op.create_index("ix_identity_companies_corporate_email", "companies", ["corporate_email"], schema="identity")
    op.create_table("email_verification_tokens",
        sa.Column("id", sa.Integer(), primary_key=True), sa.Column("company_id", sa.Integer(), nullable=False),
        sa.Column("token_hash", sa.String(64), nullable=False, unique=True), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("consumed_at", sa.DateTime(timezone=True)), schema="identity")
    op.create_index("ix_identity_email_verification_tokens_company_id", "email_verification_tokens", ["company_id"], schema="identity")
    op.create_table("market_observations",
        sa.Column("id", sa.Integer(), primary_key=True), sa.Column("source_id", sa.String(80), nullable=False),
        sa.Column("observation_key", sa.String(200), nullable=False), sa.Column("period", sa.String(40)),
        sa.Column("payload", postgresql.JSONB(), nullable=False), sa.Column("extracted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True)), sa.Column("revision_status", sa.String(40), nullable=False),
        sa.UniqueConstraint("source_id", "observation_key", name="uq_market_observation"), schema="analytics")
    op.create_index("ix_analytics_market_observations_source_id", "market_observations", ["source_id"], schema="analytics")
    op.create_index("ix_analytics_market_observations_period", "market_observations", ["period"], schema="analytics")
    op.create_table("source_runs",
        sa.Column("id", sa.Integer(), primary_key=True), sa.Column("source_id", sa.String(80), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False), sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(20), nullable=False), sa.Column("row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("sha256", sa.String(64)), sa.Column("message", sa.Text()), schema="analytics")
    op.create_index("ix_analytics_source_runs_source_id", "source_runs", ["source_id"], schema="analytics")


def downgrade() -> None:
    op.drop_table("source_runs", schema="analytics")
    op.drop_table("market_observations", schema="analytics")
    op.drop_table("email_verification_tokens", schema="identity")
    op.drop_table("companies", schema="identity")
