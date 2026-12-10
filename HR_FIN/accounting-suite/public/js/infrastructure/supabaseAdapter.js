/**
 * Optional Supabase PostgreSQL + Auth Cloud Adapter (Dependency Inversion - SOLID).
 * Allows connecting the GitHub Pages frontend to a shared cloud Postgres database.
 */

const CONFIG_STORAGE_KEY = "dagrobi_supabase_config";

export class SupabaseAdapter {
  constructor() {
    this.config = this.loadConfig();
  }

  loadConfig() {
    try {
      const raw = localStorage.getItem(CONFIG_STORAGE_KEY);
      if (!raw) return { url: "", anonKey: "", enabled: false };
      return JSON.parse(raw);
    } catch {
      return { url: "", anonKey: "", enabled: false };
    }
  }

  saveConfig({ url, anonKey, enabled }) {
    const cleanUrl = String(url || "").trim().replace(/\/+$/, "");
    const cleanKey = String(anonKey || "").trim();
    this.config = {
      url: cleanUrl,
      anonKey: cleanKey,
      enabled: Boolean(enabled && cleanUrl && cleanKey),
    };
    localStorage.setItem(CONFIG_STORAGE_KEY, JSON.stringify(this.config));
    return this.config;
  }

  async testConnection() {
    if (!this.config.url || !this.config.anonKey) {
      throw new Error("Configura SUPABASE_URL y SUPABASE_ANON_KEY primero.");
    }
    const response = await fetch(`${this.config.url}/rest/v1/puc_accounts?select=code&limit=1`, {
      headers: {
        apikey: this.config.anonKey,
        Authorization: `Bearer ${this.config.anonKey}`,
      },
    });
    if (!response.ok) {
      throw new Error(`Supabase respondió HTTP ${response.status}. Verifica URL, Anon Key y que hayas ejecutado supabase/schema.sql.`);
    }
    return { ok: true, status: response.status };
  }
}
