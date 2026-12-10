# DagroBI Accounting & Invoicing Suite (GitHub Pages)

Sistema automatizado de **contabilidad colombiana (PUC Decreto 2650 / NIIF PyMEs)**, **facturación B2B sobre el catálogo oficial de DagroBI (`S1–S5`, `Suite DagroBI SaaS`, `DataMaster-AI`)**, **base de datos relacional SQLite 3 (WASM + IndexedDB)** y **autenticación segura (`PBKDF2-SHA256` + RBAC)** listo para desplegar en **GitHub Pages**.

## Características principales
- **Base de datos relacional real en navegador:** SQLite 3 (`sql.js`) con claves foráneas (`PRAGMA foreign_keys = ON`), transacciones atómicas, persistencia en IndexedDB, consola SQL de auditoría y exportación/importación binaria `.sqlite`.
- **Modo Nube Multi-Usuario opcional:** Incluye `supabase/schema.sql` (PostgreSQL 16 + Trigger diferido de Partida Doble + Row-Level Security) y adaptador configurable desde el panel Admin.
- **Autenticación y RBAC:** Asistente seguro de creación de Administrador en el primer inicio (sin contraseñas hardcodeadas), hashing `PBKDF2-SHA256` (200k iteraciones + salt aleatorio) y roles `ADMIN`, `CONTADOR`, `FACTURADOR`, `AUDITOR`.
- **Facturación DagroBI con Rebajas Multi-Servicio:** Aplica automáticamente `-12%` (2 servicios), `-20%` (3), `-28%` (4) y `-35%` (5 servicios `S1–S5`), liquida IVA 19%, ReteFuente y ReteICA, genera factura imprimible/PDF y contabiliza automáticamente en el Libro Diario.

## Probar en local
```powershell
# 1. Ejecutar pruebas unitarias del motor contable y tributario
node --test HR_FIN/accounting-suite/tests/*.test.mjs

# 2. Servir la aplicación estática en local
python -m http.server 8090 --directory HR_FIN/accounting-suite/public
# Abrir http://localhost:8090
```

## Desplegar en GitHub Pages
- **URL en producción (GitHub Pages):** `https://adansanchezc1-spec.github.io/dagrobi-accounting/`
- **Repositorio público de despliegue:** `https://github.com/adansanchezc1-spec/dagrobi-accounting`
- **Repositorio corporativo privado (fuente + Quality Gate CI):** `https://github.com/adansanchezc1-spec/dagrobi_bussiness` (carpeta local `Agrostatsbussiness`)

El workflow `.github/workflows/deploy-accounting-pages.yml` ejecuta las pruebas unitarias (`node --test`) como Quality Gate en el repositorio privado, manteniendo la documentación corporativa 100% privada mientras la app estática corre públicamente en GitHub Pages.
