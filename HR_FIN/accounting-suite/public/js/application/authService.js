/**
 * Authentication & RBAC Service (PBKDF2-SHA256 + Session TTL + Audit Log).
 */

import { generateSessionToken, hashPassword, verifyPassword } from "../infrastructure/authCrypto.js";

const SESSION_KEY = "dagrobi_accounting_session_token";
const SESSION_TTL_MS = 60 * 60 * 1000; // 60 minutes

const ROLE_PERMISSIONS = Object.freeze({
  ADMIN: new Set([
    "view",
    "manage_users",
    "manage_parties",
    "create_invoice",
    "void_invoice",
    "record_payment",
    "create_expense",
    "create_journal",
    "backup_db",
    "sql_console",
  ]),
  CONTADOR: new Set([
    "view",
    "manage_parties",
    "create_invoice",
    "void_invoice",
    "record_payment",
    "create_expense",
    "create_journal",
    "backup_db",
    "sql_console",
  ]),
  FACTURADOR: new Set([
    "view",
    "manage_parties",
    "create_invoice",
    "record_payment",
  ]),
  AUDITOR: new Set(["view", "sql_console"]),
});

export class AuthService {
  constructor(store) {
    this.store = store;
    this.currentUser = null;
  }

  hasAnyUsers() {
    const row = this.store.queryOne("SELECT COUNT(*) AS cnt FROM users");
    return Number(row?.cnt || 0) > 0;
  }

  can(permission) {
    if (!this.currentUser) return false;
    const perms = ROLE_PERMISSIONS[this.currentUser.role];
    return Boolean(perms && perms.has(permission));
  }

  assertPermission(permission) {
    if (!this.can(permission)) {
      throw new Error(`Permiso denegado (${permission}) para el rol ${this.currentUser?.role || "ANON"}.`);
    }
  }

  async bootstrapAdmin({ fullName, email, password }) {
    if (this.hasAnyUsers()) {
      throw new Error("El administrador inicial ya fue configurado.");
    }
    const cleanEmail = String(email || "").trim().toLowerCase();
    if (!cleanEmail.includes("@")) {
      throw new Error("Ingresa un correo corporativo válido.");
    }
    const passwordHash = await hashPassword(password);
    const now = new Date().toISOString();

    await this.store.transaction(() => {
      const userId = this.store.run(
        `INSERT INTO users (full_name, email, password_hash, role, is_active, created_at)
         VALUES (?, ?, ?, 'ADMIN', 1, ?)`,
        [String(fullName || "Administrador DagroBI").trim(), cleanEmail, passwordHash, now]
      );
      this.store.run(
        `INSERT INTO audit_log (user_email, action, entity, entity_ref, details, created_at)
         VALUES (?, 'BOOTSTRAP_ADMIN', 'users', ?, 'Inicialización segura de cuenta ADMIN', ?)`,
        [cleanEmail, String(userId), now]
      );
    });

    return this.login({ email: cleanEmail, password });
  }

  async login({ email, password }) {
    const cleanEmail = String(email || "").trim().toLowerCase();
    const user = this.store.queryOne(
      "SELECT id, full_name, email, password_hash, role, is_active FROM users WHERE email = ?",
      [cleanEmail]
    );
    if (!user || Number(user.is_active) !== 1) {
      throw new Error("Credenciales inválidas o usuario inactivo.");
    }
    const valid = await verifyPassword(password, user.password_hash);
    if (!valid) {
      throw new Error("Credenciales inválidas.");
    }

    const token = generateSessionToken();
    const now = new Date();
    const expiresAt = new Date(now.getTime() + SESSION_TTL_MS).toISOString();

    await this.store.transaction(() => {
      this.store.run("DELETE FROM sessions WHERE expires_at < ?", [now.toISOString()]);
      this.store.run(
        "INSERT INTO sessions (token, user_id, expires_at, created_at) VALUES (?, ?, ?, ?)",
        [token, user.id, expiresAt, now.toISOString()]
      );
      this.store.run(
        `INSERT INTO audit_log (user_email, action, entity, entity_ref, details, created_at)
         VALUES (?, 'LOGIN', 'sessions', ?, ?, ?)`,
        [user.email, String(user.id), `Inicio de sesión rol ${user.role}`, now.toISOString()]
      );
    });

    sessionStorage.setItem(SESSION_KEY, token);
    this.currentUser = {
      id: user.id,
      fullName: user.full_name,
      email: user.email,
      role: user.role,
    };
    return this.currentUser;
  }

  restoreSession() {
    const token = sessionStorage.getItem(SESSION_KEY);
    if (!token) {
      this.currentUser = null;
      return null;
    }
    const row = this.store.queryOne(
      `SELECT u.id, u.full_name, u.email, u.role, s.expires_at
         FROM sessions s
         JOIN users u ON u.id = s.user_id
        WHERE s.token = ? AND u.is_active = 1`,
      [token]
    );
    if (!row || Date.parse(row.expires_at) < Date.now()) {
      sessionStorage.removeItem(SESSION_KEY);
      this.currentUser = null;
      return null;
    }
    this.currentUser = {
      id: row.id,
      fullName: row.full_name,
      email: row.email,
      role: row.role,
    };
    return this.currentUser;
  }

  async logout() {
    const token = sessionStorage.getItem(SESSION_KEY);
    if (token) {
      await this.store.transaction(() => {
        this.store.run("DELETE FROM sessions WHERE token = ?", [token]);
      });
    }
    sessionStorage.removeItem(SESSION_KEY);
    this.currentUser = null;
  }

  async createUser({ fullName, email, password, role }) {
    this.assertPermission("manage_users");
    const cleanEmail = String(email || "").trim().toLowerCase();
    const allowedRoles = ["ADMIN", "CONTADOR", "FACTURADOR", "AUDITOR"];
    if (!allowedRoles.includes(role)) {
      throw new Error(`Rol inválido: ${role}`);
    }
    const passwordHash = await hashPassword(password);
    const now = new Date().toISOString();

    await this.store.transaction(() => {
      const userId = this.store.run(
        `INSERT INTO users (full_name, email, password_hash, role, is_active, created_at)
         VALUES (?, ?, ?, ?, 1, ?)`,
        [String(fullName || "").trim(), cleanEmail, passwordHash, role, now]
      );
      this.store.run(
        `INSERT INTO audit_log (user_email, action, entity, entity_ref, details, created_at)
         VALUES (?, 'CREATE_USER', 'users', ?, ?, ?)`,
        [this.currentUser.email, String(userId), `Nuevo usuario ${cleanEmail} (${role})`, now]
      );
    });
  }

  listUsers() {
    this.assertPermission("view");
    return this.store.queryAll(
      "SELECT id, full_name, email, role, is_active, created_at FROM users ORDER BY id ASC"
    );
  }
}
