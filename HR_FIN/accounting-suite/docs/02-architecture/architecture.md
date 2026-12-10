# Arquitectura de Software y ADRs — DagroBI Accounting & Invoicing Suite

**Versión:** 1.0.0  
**Fecha:** 2026-12-09  
**Fase PDCO:** `PLAN → DEVELOPMENT` (`Skill 02 — Arquitectura y Patrones`)  
**Estilo Arquitectónico:** Arquitectura Hexagonal (Ports & Adapters) + Local-First SQLite WASM / Cloud Adapter (Supabase PostgreSQL)

---

## 1. Visión Arquitectónica

Dado que **GitHub Pages** sirve únicamente activos estáticos (HTTPS), la arquitectura separa estrictamente el **Dominio Contable puro** (independiente de framework y navegador) de los **Adaptadores de Persistencia y Autenticación**:

```mermaid
graph TB
    subgraph Presentation["Presentación (GitHub Pages SPA)"]
        UI["UI Editorial DagroBI (HTML5 + CSS3 + ES Modules)"]
        PRINT["Plantilla Imprimible / PDF Factura Electrónica"]
    end

    subgraph Application["Aplicación (Casos de Uso)"]
        AUTH_SVC["AuthService (PBKDF2 + Session + RBAC)"]
        INV_SVC["InvoicingService (Cotizar, Emitir, Cobrar)"]
        ACC_SVC["AccountingFacade (Libro Diario, Gastos, Estados Financieros)"]
    end

    subgraph Domain["Dominio Puro (Zero Dependencies, 100% Testeable en Node)"]
        MONEY["Money / Cents Arithmetic (Zero Float Error)"]
        NIT["DIAN Modulo-11 NIT Validator"]
        TAX["TaxStrategy (IVA 19%, ReteFuente, ReteICA, Exento)"]
        PRICING["Progressive Bundle Discount Engine (-12%..-35%)"]
        LEDGER["Double-Entry Ledger Rules & PUC (Decreto 2650)"]
    end

    subgraph Infrastructure["Infraestructura (Adapters Intercambiables - DIP)"]
        SQLITE["SQLite3 WASM (sql.js) + IndexedDB Persistence"]
        CLOUD["Optional Supabase Adapter (PostgreSQL 16 + Auth + RLS)"]
        EXPORT["Backup (.sqlite / .json) & Anti-CSV Injection Exporter"]
    end

    UI --> AUTH_SVC
    UI --> INV_SVC
    UI --> ACC_SVC
    UI --> PRINT
    INV_SVC --> PRICING
    INV_SVC --> TAX
    INV_SVC --> NIT
    INV_SVC --> LEDGER
    ACC_SVC --> LEDGER
    ACC_SVC --> MONEY
    AUTH_SVC --> SQLITE
    INV_SVC --> SQLITE
    ACC_SVC --> SQLITE
    SQLITE -.->|"Sync / Switch"| CLOUD
    ACC_SVC --> EXPORT
```

---

## 2. Patrones GoF / GRASP y Validación SOLID

| Patrón | Tipo | Componente | Problema que resuelve |
| :--- | :--- | :--- | :--- |
| **Strategy** | GoF Comportamiento | `taxEngine.js` (`StandardVatTaxStrategy`, `ExemptTaxStrategy`) | Liquidar impuestos según régimen tributario colombiano sin condicionales rígidos (OCP). |
| **Repository** | Arquitectónico / DIP | `sqliteRepository.js` & `supabaseAdapter.js` | Desacoplar la lógica contable del motor de base de datos (SQLite WASM local vs Supabase PostgreSQL nube). |
| **Facade** | GoF Estructural | `accountingService.js` | Unificar emisión de factura + cálculo tributario + generación de asiento contable + auditoría en una sola transacción atómica. |
| **Factory Method** | GoF Creacional | `resolveTaxStrategy()` & `buildJournalLines()` | Instanciar estrategias tributarias y líneas contables balanceadas por tipo de operación. |
| **Information Expert** | GRASP | `ledgerEngine.js` & `pricingEngine.js` | Cada módulo calcula sus propios balances, descuentos progresivos y verificaciones de partida doble. |

### Antipatrones Evitados Activamente
- **Floating Point Money Error:** Todos los cálculos internos usan centavos enteros (`Math.round(amount * 100)`), evitando imprecisiones IEEE 754.
- **Hard Coding de Credenciales:** Sin contraseñas quemadas en código; el primer arranque ejecuta un asistente seguro de creación del administrador inicial con `PBKDF2-SHA256` (200,000 iteraciones + salt aleatorio).
- **God Object:** Separación limpia entre `domain/`, `application/`, `infrastructure/` y `presentation/`.
- **CSV Formula Injection (OWASP):** Celdas que inicien con `=`, `+`, `-`, `@` se neutralizan al exportar CSV.

---

## 3. ADR-001: Base de Datos SQLite WASM + IndexedDB + Schema PostgreSQL (Supabase)
- **Estado:** Aceptado
- **Contexto:** GitHub Pages no ejecuta servidor backend, pero el negocio requiere SQL relacional funcional de inmediato y escalabilidad multi-usuario a futuro.
- **Decisión:** Utilizar **SQLite 3 compilado a WebAssembly (`sql.js`)** con persistencia automática en **IndexedDB** como motor por defecto en GitHub Pages (permitiendo `FOREIGN KEY`, triggers, exportación de archivo `.sqlite` real y cero costos), complementado por `supabase/schema.sql` y un adaptador REST/Auth de Supabase para equipos multi-usuario concurrentes.
- **Consecuencias:** Funciona instantáneamente en cualquier navegador moderno al abrir la GitHub Page; los respaldos `.sqlite` se pueden abrir en DBeaver, Python `sqlite3` o migrar a PostgreSQL/Cloud SQL.
