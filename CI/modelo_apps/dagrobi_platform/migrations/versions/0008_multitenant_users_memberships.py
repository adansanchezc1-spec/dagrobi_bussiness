"""Add multi-tenant users and memberships with idempotent company backfill."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0008_multitenant_identity"
down_revision = "0007_agent_token_ledger"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS identity")

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(254), nullable=False, unique=True),
        sa.Column("full_name", sa.String(140), nullable=False, server_default=""),
        sa.Column("password_hash", sa.String(300), nullable=False),
        sa.Column("email_verified", sa.Boolean(), nullable=False, server_default=sa.text("FALSE")),
        sa.Column("is_platform_admin", sa.Boolean(), nullable=False, server_default=sa.text("FALSE")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("TRUE")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="identity",
    )
    op.create_index("ix_identity_users_email", "users", ["email"], schema="identity")

    op.create_table(
        "memberships",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("identity.users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "company_id",
            sa.Integer(),
            sa.ForeignKey("identity.companies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", sa.String(32), nullable=False, server_default="owner"),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.text("TRUE")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.UniqueConstraint("user_id", "company_id", name="uq_identity_membership_user_company"),
        sa.CheckConstraint("role IN ('owner', 'analyst', 'viewer')", name="ck_identity_membership_role"),
        schema="identity",
    )
    op.create_index("ix_identity_memberships_user_id", "memberships", ["user_id"], schema="identity")
    op.create_index("ix_identity_memberships_company_id", "memberships", ["company_id"], schema="identity")

    # Backfill existing single-user company accounts into users + owner memberships.
    op.execute(
        """
        INSERT INTO identity.users (email, full_name, password_hash, email_verified, is_platform_admin, is_active, created_at)
        SELECT LOWER(c.corporate_email), c.legal_name, c.password_hash, c.email_verified, FALSE, TRUE, c.created_at
        FROM identity.companies c
        ON CONFLICT (email) DO NOTHING
        """
    )
    op.execute(
        """
        INSERT INTO identity.memberships (user_id, company_id, role, is_default, created_at)
        SELECT u.id, c.id, 'owner', TRUE, c.created_at
        FROM identity.companies c
        JOIN identity.users u ON LOWER(u.email) = LOWER(c.corporate_email)
        ON CONFLICT (user_id, company_id) DO NOTHING
        """
    )


def downgrade() -> None:
    op.drop_table("memberships", schema="identity")
    op.drop_table("users", schema="identity")
