-- ============================================================================
-- DagroBI Accounting & Invoicing Suite — PostgreSQL 16 / Supabase Cloud Schema
-- Decreto 2650 (PUC Colombia) · NIIF PyMEs · Double-Entry Trigger · RLS
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. Plan Único de Cuentas (PUC)
CREATE TABLE IF NOT EXISTS public.puc_accounts (
    code VARCHAR(12) PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    account_class VARCHAR(20) NOT NULL CHECK (account_class IN ('ACTIVO','PASIVO','PATRIMONIO','INGRESO','GASTO','COSTO')),
    nature VARCHAR(10) NOT NULL CHECK (nature IN ('DEBIT','CREDIT')),
    parent_code VARCHAR(12) REFERENCES public.puc_accounts(code),
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- 2. Terceros (Clientes y Proveedores B2B)
CREATE TABLE IF NOT EXISTS public.third_parties (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    party_type VARCHAR(20) NOT NULL CHECK (party_type IN ('CLIENTE','PROVEEDOR','AMBOS')),
    legal_name VARCHAR(180) NOT NULL,
    nit_digits VARCHAR(15) NOT NULL UNIQUE,
    nit_dv CHAR(1) NOT NULL,
    tax_regime VARCHAR(30) NOT NULL DEFAULT 'RESPONSABLE_IVA',
    email VARCHAR(160),
    phone VARCHAR(40),
    city VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. Asientos Contables (Libro Diario)
CREATE TABLE IF NOT EXISTS public.journal_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entry_number VARCHAR(30) NOT NULL UNIQUE,
    entry_date DATE NOT NULL DEFAULT CURRENT_DATE,
    description TEXT NOT NULL,
    source_type VARCHAR(30) NOT NULL DEFAULT 'MANUAL',
    source_ref VARCHAR(60),
    created_by UUID REFERENCES auth.users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.journal_lines (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entry_id UUID NOT NULL REFERENCES public.journal_entries(id) ON DELETE CASCADE,
    account_code VARCHAR(12) NOT NULL REFERENCES public.puc_accounts(code),
    description TEXT NOT NULL,
    debit_cents BIGINT NOT NULL DEFAULT 0 CHECK (debit_cents >= 0),
    credit_cents BIGINT NOT NULL DEFAULT 0 CHECK (credit_cents >= 0),
    CHECK ((debit_cents > 0 AND credit_cents = 0) OR (credit_cents > 0 AND debit_cents = 0))
);

-- Trigger diferido de Partida Doble estricta (SUM(debit) = SUM(credit))
CREATE OR REPLACE FUNCTION public.enforce_double_entry_balance()
RETURNS TRIGGER AS $$
DECLARE
    v_entry_id UUID;
    v_debit BIGINT;
    v_credit BIGINT;
BEGIN
    v_entry_id := COALESCE(NEW.entry_id, OLD.entry_id);
    SELECT COALESCE(SUM(debit_cents), 0), COALESCE(SUM(credit_cents), 0)
      INTO v_debit, v_credit
      FROM public.journal_lines
     WHERE entry_id = v_entry_id;

    IF v_debit <> v_credit OR v_debit <= 0 THEN
        RAISE EXCEPTION 'Violación Partida Doble en asiento %: Débitos=% != Créditos=%', v_entry_id, v_debit, v_credit;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_enforce_double_entry ON public.journal_lines;
CREATE CONSTRAINT TRIGGER trg_enforce_double_entry
AFTER INSERT OR UPDATE OR DELETE ON public.journal_lines
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION public.enforce_double_entry_balance();

-- 4. Facturas de Venta y Líneas
CREATE TABLE IF NOT EXISTS public.invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_number VARCHAR(30) NOT NULL UNIQUE,
    customer_id UUID NOT NULL REFERENCES public.third_parties(id),
    issue_date DATE NOT NULL DEFAULT CURRENT_DATE,
    due_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'EMITIDA' CHECK (status IN ('EMITIDA','PARCIAL','PAGADA','ANULADA')),
    subtotal_cents BIGINT NOT NULL,
    discount_cents BIGINT NOT NULL DEFAULT 0,
    iva_cents BIGINT NOT NULL DEFAULT 0,
    retefuente_cents BIGINT NOT NULL DEFAULT 0,
    reteica_cents BIGINT NOT NULL DEFAULT 0,
    total_receivable_cents BIGINT NOT NULL,
    paid_cents BIGINT NOT NULL DEFAULT 0,
    journal_entry_id UUID REFERENCES public.journal_entries(id),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.invoice_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID NOT NULL REFERENCES public.invoices(id) ON DELETE CASCADE,
    service_code VARCHAR(30) NOT NULL,
    description TEXT NOT NULL,
    quantity NUMERIC(10,2) NOT NULL CHECK (quantity > 0),
    unit_price_cents BIGINT NOT NULL CHECK (unit_price_cents >= 0),
    discount_cents BIGINT NOT NULL DEFAULT 0,
    net_subtotal_cents BIGINT NOT NULL,
    puc_revenue_code VARCHAR(12) NOT NULL REFERENCES public.puc_accounts(code)
);

-- 5. Recaudos / Pagos y Gastos
CREATE TABLE IF NOT EXISTS public.payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID NOT NULL REFERENCES public.invoices(id),
    payment_date DATE NOT NULL DEFAULT CURRENT_DATE,
    amount_cents BIGINT NOT NULL CHECK (amount_cents > 0),
    method VARCHAR(40) NOT NULL,
    treasury_account_code VARCHAR(12) NOT NULL REFERENCES public.puc_accounts(code),
    reference VARCHAR(80),
    journal_entry_id UUID REFERENCES public.journal_entries(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.expenses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    expense_number VARCHAR(30) NOT NULL UNIQUE,
    supplier_id UUID REFERENCES public.third_parties(id),
    expense_date DATE NOT NULL DEFAULT CURRENT_DATE,
    concept TEXT NOT NULL,
    expense_account_code VARCHAR(12) NOT NULL REFERENCES public.puc_accounts(code),
    payment_account_code VARCHAR(12) NOT NULL REFERENCES public.puc_accounts(code),
    base_cents BIGINT NOT NULL CHECK (base_cents > 0),
    iva_cents BIGINT NOT NULL DEFAULT 0,
    retefuente_cents BIGINT NOT NULL DEFAULT 0,
    net_payable_cents BIGINT NOT NULL,
    journal_entry_id UUID REFERENCES public.journal_entries(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 6. Row-Level Security (RLS) — Solo usuarios autenticados
ALTER TABLE public.puc_accounts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.third_parties ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.journal_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.journal_lines ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.invoices ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.invoice_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.expenses ENABLE ROW LEVEL SECURITY;

CREATE POLICY "authenticated_full_access_puc" ON public.puc_accounts FOR ALL TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY "authenticated_full_access_parties" ON public.third_parties FOR ALL TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY "authenticated_full_access_entries" ON public.journal_entries FOR ALL TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY "authenticated_full_access_lines" ON public.journal_lines FOR ALL TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY "authenticated_full_access_invoices" ON public.invoices FOR ALL TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY "authenticated_full_access_items" ON public.invoice_items FOR ALL TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY "authenticated_full_access_payments" ON public.payments FOR ALL TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY "authenticated_full_access_expenses" ON public.expenses FOR ALL TO authenticated USING (true) WITH CHECK (true);
