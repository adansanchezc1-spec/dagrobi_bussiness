/**
 * Real SQLite 3 WASM (sql.js) persistence engine backed by browser IndexedDB.
 * Provides ACID transactions, foreign keys, binary .sqlite export/import, and SQL queries.
 */

import { COLOMBIA_PUC_ACCOUNTS } from "../domain/pucCatalog.js";

const IDB_NAME = "DagroBIAccountingSQLite";
const IDB_STORE = "databases";
const IDB_KEY = "dagrobi_main_sqlite";
const SQLJS_CDN_BASE = "https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3";

const SCHEMA_SQL = `
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('ADMIN','CONTADOR','FACTURADOR','AUDITOR')),
  is_active INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
  token TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires_at TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_email TEXT NOT NULL,
  action TEXT NOT NULL,
  entity TEXT NOT NULL,
  entity_ref TEXT,
  details TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS puc_accounts (
  code TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  account_class TEXT NOT NULL CHECK (account_class IN ('ACTIVO','PASIVO','PATRIMONIO','INGRESO','GASTO','COSTO')),
  nature TEXT NOT NULL CHECK (nature IN ('DEBIT','CREDIT')),
  parent_code TEXT REFERENCES puc_accounts(code),
  is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS third_parties (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  party_type TEXT NOT NULL CHECK (party_type IN ('CLIENTE','PROVEEDOR','AMBOS')),
  legal_name TEXT NOT NULL,
  nit_digits TEXT NOT NULL UNIQUE,
  nit_dv TEXT NOT NULL,
  tax_regime TEXT NOT NULL DEFAULT 'NO_RESPONSABLE_IVA',
  email TEXT,
  phone TEXT,
  city TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS journal_entries (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  entry_number TEXT NOT NULL UNIQUE,
  entry_date TEXT NOT NULL,
  description TEXT NOT NULL,
  source_type TEXT NOT NULL DEFAULT 'MANUAL',
  source_ref TEXT,
  created_by_email TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS journal_lines (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  entry_id INTEGER NOT NULL REFERENCES journal_entries(id) ON DELETE CASCADE,
  account_code TEXT NOT NULL REFERENCES puc_accounts(code),
  description TEXT NOT NULL,
  debit_cents INTEGER NOT NULL DEFAULT 0 CHECK (debit_cents >= 0),
  credit_cents INTEGER NOT NULL DEFAULT 0 CHECK (credit_cents >= 0),
  CHECK ((debit_cents > 0 AND credit_cents = 0) OR (credit_cents > 0 AND debit_cents = 0))
);

CREATE TABLE IF NOT EXISTS invoices (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  invoice_number TEXT NOT NULL UNIQUE,
  customer_id INTEGER NOT NULL REFERENCES third_parties(id),
  issue_date TEXT NOT NULL,
  due_date TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'EMITIDA' CHECK (status IN ('EMITIDA','PARCIAL','PAGADA','ANULADA')),
  gross_cents INTEGER NOT NULL,
  discount_cents INTEGER NOT NULL DEFAULT 0,
  bundle_discount_rate REAL NOT NULL DEFAULT 0,
  subtotal_cents INTEGER NOT NULL,
  iva_rate REAL NOT NULL DEFAULT 0,
  iva_cents INTEGER NOT NULL DEFAULT 0,
  retefuente_rate REAL NOT NULL DEFAULT 0.10,
  retefuente_cents INTEGER NOT NULL DEFAULT 0,
  reteica_rate REAL NOT NULL DEFAULT 0.01,
  reteica_cents INTEGER NOT NULL DEFAULT 0,
  total_receivable_cents INTEGER NOT NULL,
  paid_cents INTEGER NOT NULL DEFAULT 0,
  journal_entry_id INTEGER REFERENCES journal_entries(id),
  notes TEXT,
  created_by_email TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS invoice_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  invoice_id INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
  service_code TEXT NOT NULL,
  description TEXT NOT NULL,
  quantity REAL NOT NULL CHECK (quantity > 0),
  unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0),
  discount_rate REAL NOT NULL DEFAULT 0,
  discount_cents INTEGER NOT NULL DEFAULT 0,
  net_subtotal_cents INTEGER NOT NULL,
  puc_revenue_code TEXT NOT NULL REFERENCES puc_accounts(code)
);

CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  invoice_id INTEGER NOT NULL REFERENCES invoices(id),
  payment_date TEXT NOT NULL,
  amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
  method TEXT NOT NULL,
  treasury_account_code TEXT NOT NULL REFERENCES puc_accounts(code),
  reference TEXT,
  journal_entry_id INTEGER REFERENCES journal_entries(id),
  created_by_email TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS expenses (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  expense_number TEXT NOT NULL UNIQUE,
  supplier_id INTEGER REFERENCES third_parties(id),
  expense_date TEXT NOT NULL,
  concept TEXT NOT NULL,
  expense_account_code TEXT NOT NULL REFERENCES puc_accounts(code),
  payment_account_code TEXT NOT NULL REFERENCES puc_accounts(code),
  base_cents INTEGER NOT NULL CHECK (base_cents > 0),
  iva_cents INTEGER NOT NULL DEFAULT 0,
  retefuente_cents INTEGER NOT NULL DEFAULT 0,
  net_payable_cents INTEGER NOT NULL,
  journal_entry_id INTEGER REFERENCES journal_entries(id),
  created_by_email TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS custom_services (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT NOT NULL UNIQUE,
  brand TEXT NOT NULL CHECK (brand IN ('DAGROBI','STATSOLBI','STATSFIRMCO')),
  family TEXT NOT NULL,
  tier TEXT NOT NULL,
  name TEXT NOT NULL,
  price_cop REAL NOT NULL CHECK (price_cop >= 0),
  puc_revenue_code TEXT NOT NULL REFERENCES puc_accounts(code),
  bundle_eligible INTEGER NOT NULL DEFAULT 0,
  created_by_email TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS app_maintenance_costs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  app_name TEXT NOT NULL,
  unit TEXT NOT NULL CHECK (unit IN ('DAGROBI','STATSOLBI','STATSFIRMCO')),
  client_name TEXT,
  period TEXT NOT NULL,
  cloud_cents INTEGER NOT NULL DEFAULT 0,
  domain_ssl_cents INTEGER NOT NULL DEFAULT 0,
  apis_llm_cents INTEGER NOT NULL DEFAULT 0,
  support_hours_cents INTEGER NOT NULL DEFAULT 0,
  third_party_licenses_cents INTEGER NOT NULL DEFAULT 0,
  other_cents INTEGER NOT NULL DEFAULT 0,
  total_cost_cents INTEGER NOT NULL DEFAULT 0,
  client_fee_cents INTEGER NOT NULL DEFAULT 0,
  net_margin_cents INTEGER NOT NULL DEFAULT 0,
  notes TEXT,
  created_by_email TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
`;

function openIdb() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(IDB_NAME, 1);
    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(IDB_STORE)) {
        db.createObjectStore(IDB_STORE);
      }
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function readBytesFromIdb() {
  const idb = await openIdb();
  return new Promise((resolve, reject) => {
    const tx = idb.transaction(IDB_STORE, "readonly");
    const req = tx.objectStore(IDB_STORE).get(IDB_KEY);
    req.onsuccess = () => resolve(req.result ? new Uint8Array(req.result) : null);
    req.onerror = () => reject(req.error);
  });
}

async function writeBytesToIdb(bytes) {
  const idb = await openIdb();
  return new Promise((resolve, reject) => {
    const tx = idb.transaction(IDB_STORE, "readwrite");
    tx.objectStore(IDB_STORE).put(bytes, IDB_KEY);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export class SqliteStore {
  constructor() {
    this.SQL = null;
    this.db = null;
    this._inTransaction = false;
  }

  async init() {
    if (typeof window.initSqlJs !== "function") {
      throw new Error("No se pudo cargar el motor SQLite WASM (sql.js). Verifica tu conexión a internet.");
    }
    this.SQL = await window.initSqlJs({
      locateFile: (file) => `${SQLJS_CDN_BASE}/${file}`,
    });

    const savedBytes = await readBytesFromIdb();
    this.db = savedBytes ? new this.SQL.Database(savedBytes) : new this.SQL.Database();
    this.db.run(SCHEMA_SQL);
    this._ensureV3Columns();
    this._seedPucAccounts();
    await this.persist();
  }

  _ensureV3Columns() {
    const cols = this.queryAll("PRAGMA table_info(invoices)").map((c) => c.name);
    if (!cols.includes("accounting_code")) {
      this.db.run("ALTER TABLE invoices ADD COLUMN accounting_code TEXT");
    }
    if (!cols.includes("official_emitted")) {
      this.db.run("ALTER TABLE invoices ADD COLUMN official_emitted INTEGER NOT NULL DEFAULT 0");
    }
    if (!cols.includes("official_emitted_at")) {
      this.db.run("ALTER TABLE invoices ADD COLUMN official_emitted_at TEXT");
    }
    if (!cols.includes("base_subtotal_cents")) {
      this.db.run("ALTER TABLE invoices ADD COLUMN base_subtotal_cents INTEGER NOT NULL DEFAULT 0");
    }
    if (!cols.includes("retention_surcharge_rate")) {
      this.db.run("ALTER TABLE invoices ADD COLUMN retention_surcharge_rate REAL NOT NULL DEFAULT 0.11");
    }
    if (!cols.includes("retention_surcharge_cents")) {
      this.db.run("ALTER TABLE invoices ADD COLUMN retention_surcharge_cents INTEGER NOT NULL DEFAULT 0");
    }
    if (!cols.includes("internal_net_retained_cents")) {
      this.db.run("ALTER TABLE invoices ADD COLUMN internal_net_retained_cents INTEGER NOT NULL DEFAULT 0");
    }
  }

  _seedPucAccounts() {
    const stmt = this.db.prepare(
      `INSERT OR IGNORE INTO puc_accounts (code, name, account_class, nature, parent_code, is_active)
       VALUES (?, ?, ?, ?, ?, 1)`
    );
    try {
      for (const acc of COLOMBIA_PUC_ACCOUNTS) {
        stmt.run([acc.code, acc.name, acc.accountClass, acc.nature, acc.parentCode]);
      }
    } finally {
      stmt.free();
    }
  }

  async persist() {
    if (!this.db) return;
    const data = this.db.export();
    await writeBytesToIdb(data);
  }

  run(sql, params = []) {
    this.db.run(sql, params);
    const res = this.db.exec("SELECT last_insert_rowid() AS id");
    return res.length > 0 ? Number(res[0].values[0][0]) : 0;
  }

  queryAll(sql, params = []) {
    const stmt = this.db.prepare(sql);
    try {
      stmt.bind(params);
      const rows = [];
      while (stmt.step()) {
        rows.push(stmt.getAsObject());
      }
      return rows;
    } finally {
      stmt.free();
    }
  }

  queryOne(sql, params = []) {
    const rows = this.queryAll(sql, params);
    return rows.length > 0 ? rows[0] : null;
  }

  async transaction(fn) {
    if (this._inTransaction) {
      return fn();
    }
    this._inTransaction = true;
    this.db.run("BEGIN TRANSACTION;");
    try {
      const result = await fn();
      this.db.run("COMMIT;");
      await this.persist();
      return result;
    } catch (error) {
      try {
        this.db.run("ROLLBACK;");
      } catch {
        // Ignore rollback failure if no transaction active
      }
      throw error;
    } finally {
      this._inTransaction = false;
    }
  }

  executeReadOnlySql(sql) {
    const trimmed = String(sql || "").trim();
    if (!/^(SELECT|WITH|PRAGMA)\b/i.test(trimmed)) {
      throw new Error("Por seguridad, la consola SQL solo permite consultas de lectura (SELECT / WITH / PRAGMA).");
    }
    if (trimmed.includes(";")) {
      const parts = trimmed.split(";").filter((s) => s.trim().length > 0);
      if (parts.length > 1) {
        throw new Error("Ejecuta una sola consulta SQL a la vez.");
      }
    }
    const result = this.db.exec(trimmed);
    if (!result.length) {
      return { columns: [], rows: [] };
    }
    return {
      columns: result[0].columns,
      rows: result[0].values,
    };
  }

  exportSqliteBytes() {
    return this.db.export();
  }

  async importSqliteBytes(uint8Array) {
    const candidate = new this.SQL.Database(uint8Array);
    candidate.run("PRAGMA foreign_keys = ON;");
    const tables = candidate.exec("SELECT name FROM sqlite_master WHERE type='table' AND name='puc_accounts'");
    if (!tables.length) {
      candidate.close();
      throw new Error("El archivo .sqlite no corresponde a una base de datos válida de DagroBI Accounting.");
    }
    if (this.db) this.db.close();
    this.db = candidate;
    this.db.run(SCHEMA_SQL);
    this._seedPucAccounts();
    await this.persist();
  }

  async resetDatabase() {
    if (this.db) this.db.close();
    this.db = new this.SQL.Database();
    this.db.run(SCHEMA_SQL);
    this._seedPucAccounts();
    await this.persist();
  }
}
