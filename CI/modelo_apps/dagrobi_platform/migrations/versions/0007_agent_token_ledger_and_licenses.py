"""Add DataMaster-AI persistent licenses, FinOps token wallets, and immutable LLM token ledger."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0007_agent_token_ledger"
down_revision = "0006_clients_finance_accounting"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS analytics")

    op.create_table(
        "agent_licenses",
        sa.Column("account_key", sa.String(160), primary_key=True),
        sa.Column("email", sa.String(254)),
        sa.Column("mode", sa.String(24), nullable=False, server_default="demo"),
        sa.Column("status", sa.String(24), nullable=False, server_default="demo"),
        sa.Column(
            "product",
            sa.String(180),
            nullable=False,
            server_default="Agente Analítico Autónomo DataMaster-AI",
        ),
        sa.Column("activated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="analytics",
    )
    op.create_index("ix_analytics_agent_licenses_email", "agent_licenses", ["email"], schema="analytics")

    op.create_table(
        "agent_token_wallets",
        sa.Column("account_key", sa.String(160), primary_key=True),
        sa.Column("email", sa.String(254)),
        sa.Column("plan_tier", sa.String(24), nullable=False, server_default="free_demo"),
        sa.Column("daily_limit_weighted_tokens", sa.BigInteger(), nullable=False, server_default="10000"),
        sa.Column("monthly_limit_weighted_tokens", sa.BigInteger(), nullable=False, server_default="40000"),
        sa.Column("daily_used_weighted_tokens", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("monthly_used_weighted_tokens", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("monthly_used_usd", sa.Numeric(12, 6), nullable=False, server_default="0.000000"),
        sa.Column("daily_window_key", sa.String(10), nullable=False),
        sa.Column("monthly_window_key", sa.String(7), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.CheckConstraint("daily_used_weighted_tokens >= 0", name="ck_agent_wallet_daily_nonneg"),
        sa.CheckConstraint("monthly_used_weighted_tokens >= 0", name="ck_agent_wallet_monthly_nonneg"),
        sa.CheckConstraint("monthly_used_usd >= 0", name="ck_agent_wallet_usd_nonneg"),
        schema="analytics",
    )
    op.create_index("ix_analytics_agent_wallets_email", "agent_token_wallets", ["email"], schema="analytics")

    op.create_table(
        "agent_token_ledger",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("account_key", sa.String(160), nullable=False),
        sa.Column("email", sa.String(254)),
        sa.Column("model_id", sa.String(80), nullable=False),
        sa.Column("route_mode", sa.String(40), nullable=False),
        sa.Column("intent", sa.String(60)),
        sa.Column("input_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("output_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("thinking_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("cached_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("weighted_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("estimated_cost_usd", sa.Numeric(12, 6), nullable=False, server_default="0.000000"),
        sa.Column("cache_hit", sa.Boolean(), nullable=False, server_default=sa.text("FALSE")),
        sa.Column("degraded", sa.Boolean(), nullable=False, server_default=sa.text("FALSE")),
        sa.Column("latency_ms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="analytics",
    )
    op.create_index("ix_analytics_agent_ledger_account", "agent_token_ledger", ["account_key"], schema="analytics")
    op.create_index("ix_analytics_agent_ledger_created", "agent_token_ledger", ["created_at"], schema="analytics")


def downgrade() -> None:
    op.drop_table("agent_token_ledger", schema="analytics")
    op.drop_table("agent_token_wallets", schema="analytics")
    op.drop_table("agent_licenses", schema="analytics")
