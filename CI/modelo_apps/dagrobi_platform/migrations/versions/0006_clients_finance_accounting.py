"""Add QuantIX Clients, CRM Leads, Finance, and Double-Entry Accounting schema (PUC Colombia)."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0006_clients_finance_accounting"
down_revision = "0005_bounded_ingestion"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS finance")

    op.create_table(
        "clients",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("identity.companies.id", ondelete="SET NULL"), unique=True),
        sa.Column("nit", sa.String(20), nullable=False, unique=True),
        sa.Column("dv", sa.String(2), nullable=False),
        sa.Column("legal_name", sa.String(180), nullable=False),
        sa.Column("person_type", sa.String(20), nullable=False, server_default="juridica"),
        sa.Column("tax_regime", sa.String(40), nullable=False, server_default="responsable_iva"),
        sa.Column("ciiu_code", sa.String(10)),
        sa.Column("billing_email", sa.String(254), nullable=False),
        sa.Column("phone_whatsapp", sa.String(30)),
        sa.Column("address", sa.String(240)),
        sa.Column("divipola_code", sa.String(5)),
        sa.Column("payment_terms_days", sa.Integer(), nullable=False, server_default="30"),
        sa.Column("credit_limit_cop", sa.Numeric(18, 2), nullable=False, server_default="0.00"),
        sa.Column("status", sa.String(20), nullable=False, server_default="activo"),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="finance",
    )
    op.create_index("ix_finance_clients_nit", "clients", ["nit"], schema="finance")
    op.create_index("ix_finance_clients_status", "clients", ["status"], schema="finance")

    op.create_table(
        "service_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("reference_code", sa.String(32), nullable=False, unique=True),
        sa.Column("client_id", sa.Integer(), sa.ForeignKey("finance.clients.id", ondelete="SET NULL")),
        sa.Column("contact_name", sa.String(140), nullable=False),
        sa.Column("company_name", sa.String(180), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("phone_whatsapp", sa.String(30)),
        sa.Column("service_code", sa.String(40), nullable=False),
        sa.Column("monthly_volume_tons", sa.Numeric(14, 2)),
        sa.Column("message", sa.Text()),
        sa.Column("source_channel", sa.String(40), nullable=False, server_default="web_landing"),
        sa.Column("estimated_value_cop", sa.Numeric(18, 2)),
        sa.Column("status", sa.String(24), nullable=False, server_default="nuevo"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="finance",
    )
    op.create_index("ix_finance_leads_status", "service_requests", ["status"], schema="finance")
    op.create_index("ix_finance_leads_service", "service_requests", ["service_code"], schema="finance")

    op.create_table(
        "contracts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("client_id", sa.Integer(), sa.ForeignKey("finance.clients.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("contract_code", sa.String(40), nullable=False, unique=True),
        sa.Column("service_line", sa.String(60), nullable=False),
        sa.Column("billing_cycle", sa.String(24), nullable=False, server_default="mensual"),
        sa.Column("monthly_value_cop", sa.Numeric(18, 2), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date()),
        sa.Column("status", sa.String(24), nullable=False, server_default="activo"),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.CheckConstraint("monthly_value_cop >= 0", name="ck_contracts_monthly_value_nonneg"),
        schema="finance",
    )
    op.create_index("ix_finance_contracts_client", "contracts", ["client_id"], schema="finance")

    op.create_table(
        "chart_of_accounts",
        sa.Column("code", sa.String(16), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("account_class", sa.String(24), nullable=False),
        sa.Column("nature", sa.String(10), nullable=False),
        sa.Column("parent_code", sa.String(16), sa.ForeignKey("finance.chart_of_accounts.code", ondelete="SET NULL")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("TRUE")),
        schema="finance",
    )
    op.create_index("ix_finance_puc_class", "chart_of_accounts", ["account_class"], schema="finance")

    op.create_table(
        "invoices",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("invoice_number", sa.String(40), nullable=False, unique=True),
        sa.Column("cufe", sa.String(128), unique=True),
        sa.Column("client_id", sa.Integer(), sa.ForeignKey("finance.clients.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("contract_id", sa.Integer(), sa.ForeignKey("finance.contracts.id", ondelete="SET NULL")),
        sa.Column("issue_date", sa.Date(), nullable=False),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column("subtotal_cop", sa.Numeric(18, 2), nullable=False),
        sa.Column("iva_rate", sa.Numeric(5, 4), nullable=False, server_default="0.1900"),
        sa.Column("iva_amount_cop", sa.Numeric(18, 2), nullable=False, server_default="0.00"),
        sa.Column("retefuente_cop", sa.Numeric(18, 2), nullable=False, server_default="0.00"),
        sa.Column("reteica_cop", sa.Numeric(18, 2), nullable=False, server_default="0.00"),
        sa.Column("total_cop", sa.Numeric(18, 2), nullable=False),
        sa.Column("balance_due_cop", sa.Numeric(18, 2), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="emitida"),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.CheckConstraint("subtotal_cop >= 0", name="ck_invoices_subtotal_nonneg"),
        sa.CheckConstraint("total_cop >= 0", name="ck_invoices_total_nonneg"),
        sa.CheckConstraint("balance_due_cop >= 0", name="ck_invoices_balance_nonneg"),
        schema="finance",
    )
    op.create_index("ix_finance_invoices_client", "invoices", ["client_id"], schema="finance")
    op.create_index("ix_finance_invoices_status", "invoices", ["status"], schema="finance")
    op.create_index("ix_finance_invoices_due_date", "invoices", ["due_date"], schema="finance")

    op.create_table(
        "invoice_lines",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("invoice_id", sa.Integer(), sa.ForeignKey("finance.invoices.id", ondelete="CASCADE"), nullable=False),
        sa.Column("service_code", sa.String(40), nullable=False),
        sa.Column("description", sa.String(240), nullable=False),
        sa.Column("quantity", sa.Numeric(12, 2), nullable=False, server_default="1.00"),
        sa.Column("unit_price_cop", sa.Numeric(18, 2), nullable=False),
        sa.Column("tax_rate", sa.Numeric(5, 4), nullable=False, server_default="0.1900"),
        sa.Column("line_total_cop", sa.Numeric(18, 2), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_invoice_lines_qty_pos"),
        sa.CheckConstraint("unit_price_cop >= 0", name="ck_invoice_lines_price_nonneg"),
        schema="finance",
    )
    op.create_index("ix_finance_invoice_lines_inv", "invoice_lines", ["invoice_id"], schema="finance")

    op.create_table(
        "payments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("invoice_id", sa.Integer(), sa.ForeignKey("finance.invoices.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("payment_date", sa.Date(), nullable=False),
        sa.Column("amount_cop", sa.Numeric(18, 2), nullable=False),
        sa.Column("payment_method", sa.String(32), nullable=False, server_default="transferencia"),
        sa.Column("bank_reference", sa.String(120)),
        sa.Column("reconciled", sa.Boolean(), nullable=False, server_default=sa.text("FALSE")),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.CheckConstraint("amount_cop > 0", name="ck_payments_amount_pos"),
        schema="finance",
    )
    op.create_index("ix_finance_payments_invoice", "payments", ["invoice_id"], schema="finance")
    op.create_index("ix_finance_payments_date", "payments", ["payment_date"], schema="finance")

    op.create_table(
        "expenses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("vendor_nit", sa.String(20), nullable=False),
        sa.Column("vendor_name", sa.String(180), nullable=False),
        sa.Column(
            "puc_code",
            sa.String(16),
            sa.ForeignKey("finance.chart_of_accounts.code", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("category", sa.String(60), nullable=False),
        sa.Column("description", sa.String(240), nullable=False),
        sa.Column("expense_date", sa.Date(), nullable=False),
        sa.Column("subtotal_cop", sa.Numeric(18, 2), nullable=False),
        sa.Column("iva_amount_cop", sa.Numeric(18, 2), nullable=False, server_default="0.00"),
        sa.Column("withholding_cop", sa.Numeric(18, 2), nullable=False, server_default="0.00"),
        sa.Column("total_cop", sa.Numeric(18, 2), nullable=False),
        sa.Column("payment_status", sa.String(24), nullable=False, server_default="pagado"),
        sa.Column("support_doc_ref", sa.String(180)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.CheckConstraint("total_cop >= 0", name="ck_expenses_total_nonneg"),
        schema="finance",
    )
    op.create_index("ix_finance_expenses_date", "expenses", ["expense_date"], schema="finance")
    op.create_index("ix_finance_expenses_puc", "expenses", ["puc_code"], schema="finance")

    op.create_table(
        "journal_entries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("entry_number", sa.String(40), nullable=False, unique=True),
        sa.Column("entry_date", sa.Date(), nullable=False),
        sa.Column("period_yyyymm", sa.String(6), nullable=False),
        sa.Column("description", sa.String(260), nullable=False),
        sa.Column("source_type", sa.String(32), nullable=False, server_default="manual"),
        sa.Column("source_id", sa.Integer()),
        sa.Column("status", sa.String(20), nullable=False, server_default="posted"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        schema="finance",
    )
    op.create_index("ix_finance_journal_period", "journal_entries", ["period_yyyymm"], schema="finance")

    op.create_table(
        "journal_entry_lines",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "entry_id",
            sa.Integer(),
            sa.ForeignKey("finance.journal_entries.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "puc_code",
            sa.String(16),
            sa.ForeignKey("finance.chart_of_accounts.code", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("debit_cop", sa.Numeric(18, 2), nullable=False, server_default="0.00"),
        sa.Column("credit_cop", sa.Numeric(18, 2), nullable=False, server_default="0.00"),
        sa.Column("cost_center", sa.String(40)),
        sa.Column("memo", sa.String(200)),
        sa.CheckConstraint("debit_cop >= 0", name="ck_journal_debit_nonneg"),
        sa.CheckConstraint("credit_cop >= 0", name="ck_journal_credit_nonneg"),
        sa.CheckConstraint(
            "(debit_cop > 0 AND credit_cop = 0) OR (credit_cop > 0 AND debit_cop = 0)",
            name="ck_journal_one_sided",
        ),
        schema="finance",
    )
    op.create_index("ix_finance_journal_lines_entry", "journal_entry_lines", ["entry_id"], schema="finance")
    op.create_index("ix_finance_journal_lines_puc", "journal_entry_lines", ["puc_code"], schema="finance")

    # Deferred constraint trigger guaranteeing double-entry balance (SUM(debit) = SUM(credit)) at COMMIT
    op.execute(
        """
        CREATE OR REPLACE FUNCTION finance.fn_enforce_balanced_journal()
        RETURNS TRIGGER AS $$
        DECLARE
            v_entry_id INTEGER;
            v_status VARCHAR(20);
            v_debit NUMERIC(18, 2);
            v_credit NUMERIC(18, 2);
        BEGIN
            IF TG_TABLE_NAME = 'journal_entries' THEN
                v_entry_id := NEW.id;
            ELSE
                v_entry_id := COALESCE(NEW.entry_id, OLD.entry_id);
            END IF;

            SELECT status INTO v_status FROM finance.journal_entries WHERE id = v_entry_id;
            IF v_status IS NULL OR v_status <> 'posted' THEN
                RETURN NULL;
            END IF;

            SELECT COALESCE(SUM(debit_cop), 0), COALESCE(SUM(credit_cop), 0)
            INTO v_debit, v_credit
            FROM finance.journal_entry_lines
            WHERE entry_id = v_entry_id;

            IF v_debit <= 0 OR v_debit <> v_credit THEN
                RAISE EXCEPTION 'Asiento contable % descuadrado (Débito=% vs Crédito=%)', v_entry_id, v_debit, v_credit;
            END IF;
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_journal_entries_balanced
        AFTER INSERT OR UPDATE ON finance.journal_entries
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION finance.fn_enforce_balanced_journal();
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_journal_lines_balanced
        AFTER INSERT OR UPDATE OR DELETE ON finance.journal_entry_lines
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION finance.fn_enforce_balanced_journal();
        """
    )

    # Financial & Accounting Analytical Views (PUC Colombia / NIIF PyMEs)
    op.execute(
        """
        CREATE OR REPLACE VIEW finance.vw_trial_balance AS
        SELECT
            je.period_yyyymm,
            coa.code AS puc_code,
            coa.name AS account_name,
            coa.account_class,
            coa.nature,
            COALESCE(SUM(jl.debit_cop), 0)::NUMERIC(18, 2) AS total_debit_cop,
            COALESCE(SUM(jl.credit_cop), 0)::NUMERIC(18, 2) AS total_credit_cop,
            CASE
                WHEN coa.nature = 'DEBIT' THEN (COALESCE(SUM(jl.debit_cop), 0) - COALESCE(SUM(jl.credit_cop), 0))::NUMERIC(18, 2)
                ELSE (COALESCE(SUM(jl.credit_cop), 0) - COALESCE(SUM(jl.debit_cop), 0))::NUMERIC(18, 2)
            END AS net_balance_cop
        FROM finance.journal_entries je
        JOIN finance.journal_entry_lines jl ON jl.entry_id = je.id
        JOIN finance.chart_of_accounts coa ON coa.code = jl.puc_code
        WHERE je.status = 'posted'
        GROUP BY je.period_yyyymm, coa.code, coa.name, coa.account_class, coa.nature
        ORDER BY je.period_yyyymm DESC, coa.code ASC;
        """
    )

    op.execute(
        """
        CREATE OR REPLACE VIEW finance.vw_income_statement AS
        SELECT
            period_yyyymm,
            COALESCE(SUM(CASE WHEN account_class = 'INGRESO' THEN net_balance_cop ELSE 0 END), 0)::NUMERIC(18, 2) AS ingresos_cop,
            COALESCE(SUM(CASE WHEN account_class = 'COSTO' THEN net_balance_cop ELSE 0 END), 0)::NUMERIC(18, 2) AS costos_cop,
            COALESCE(SUM(CASE WHEN account_class = 'GASTO' THEN net_balance_cop ELSE 0 END), 0)::NUMERIC(18, 2) AS gastos_cop,
            (
                COALESCE(SUM(CASE WHEN account_class = 'INGRESO' THEN net_balance_cop ELSE 0 END), 0)
                - COALESCE(SUM(CASE WHEN account_class = 'COSTO' THEN net_balance_cop ELSE 0 END), 0)
                - COALESCE(SUM(CASE WHEN account_class = 'GASTO' THEN net_balance_cop ELSE 0 END), 0)
            )::NUMERIC(18, 2) AS utilidad_neta_cop
        FROM finance.vw_trial_balance
        GROUP BY period_yyyymm
        ORDER BY period_yyyymm DESC;
        """
    )

    op.execute(
        """
        CREATE OR REPLACE VIEW finance.vw_cash_flow_monthly AS
        WITH inflows AS (
            SELECT TO_CHAR(payment_date, 'YYYYMM') AS period_yyyymm, SUM(amount_cop) AS recaudos_cop
            FROM finance.payments
            GROUP BY 1
        ),
        outflows AS (
            SELECT TO_CHAR(expense_date, 'YYYYMM') AS period_yyyymm, SUM(total_cop) AS egresos_cop
            FROM finance.expenses
            WHERE payment_status = 'pagado'
            GROUP BY 1
        ),
        periods AS (
            SELECT period_yyyymm FROM inflows
            UNION
            SELECT period_yyyymm FROM outflows
        )
        SELECT
            p.period_yyyymm,
            COALESCE(i.recaudos_cop, 0)::NUMERIC(18, 2) AS recaudos_cop,
            COALESCE(o.egresos_cop, 0)::NUMERIC(18, 2) AS egresos_cop,
            (COALESCE(i.recaudos_cop, 0) - COALESCE(o.egresos_cop, 0))::NUMERIC(18, 2) AS flujo_neto_cop
        FROM periods p
        LEFT JOIN inflows i ON i.period_yyyymm = p.period_yyyymm
        LEFT JOIN outflows o ON o.period_yyyymm = p.period_yyyymm
        ORDER BY p.period_yyyymm DESC;
        """
    )

    op.execute(
        """
        CREATE OR REPLACE VIEW finance.vw_accounts_receivable_aging AS
        SELECT
            inv.id AS invoice_id,
            inv.invoice_number,
            c.nit,
            c.legal_name AS client_name,
            inv.issue_date,
            inv.due_date,
            inv.total_cop,
            inv.balance_due_cop,
            GREATEST(0, CURRENT_DATE - inv.due_date) AS days_past_due,
            CASE
                WHEN CURRENT_DATE <= inv.due_date THEN 'corriente'
                WHEN (CURRENT_DATE - inv.due_date) <= 30 THEN '1_30_dias'
                WHEN (CURRENT_DATE - inv.due_date) <= 60 THEN '31_60_dias'
                WHEN (CURRENT_DATE - inv.due_date) <= 90 THEN '61_90_dias'
                ELSE 'mas_90_dias'
            END AS aging_bucket,
            inv.status
        FROM finance.invoices inv
        JOIN finance.clients c ON c.id = inv.client_id
        WHERE inv.balance_due_cop > 0 AND inv.status NOT IN ('anulada', 'borrador')
        ORDER BY days_past_due DESC, inv.due_date ASC;
        """
    )


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS finance.vw_accounts_receivable_aging")
    op.execute("DROP VIEW IF EXISTS finance.vw_cash_flow_monthly")
    op.execute("DROP VIEW IF EXISTS finance.vw_income_statement")
    op.execute("DROP VIEW IF EXISTS finance.vw_trial_balance")
    op.execute("DROP TRIGGER IF EXISTS trg_journal_lines_balanced ON finance.journal_entry_lines")
    op.execute("DROP TRIGGER IF EXISTS trg_journal_entries_balanced ON finance.journal_entries")
    op.execute("DROP FUNCTION IF EXISTS finance.fn_enforce_balanced_journal()")
    for table in (
        "journal_entry_lines",
        "journal_entries",
        "expenses",
        "payments",
        "invoice_lines",
        "invoices",
        "chart_of_accounts",
        "contracts",
        "service_requests",
        "clients",
    ):
        op.drop_table(table, schema="finance")
