# Especificación de Requerimientos (SRS) — DagroBI Accounting & Invoicing Suite

**Empresa:** DagroBI · StatsFirm Colombia (`NIT 901.452.880-1`)  
**Ubicación:** `HR_FIN/accounting-suite/`  
**Versión:** 1.0.0  
**Fecha:** 2026-12-09  
**Fase PDCO:** `PLAN` (`Skill 01 — Análisis de Requerimientos`)  
**Estándares:** IEEE 830 / ISO 29148, Decreto 2650 (PUC Colombia), NIIF PyMEs, OWASP ASVS  

---

## 1. Definición del Problema
DagroBI necesita un sistema automatizado de contabilidad y facturación B2B desplegable directamente en **GitHub Pages**, con base de datos relacional funcional, autenticación segura con roles (RBAC), cálculo automático de rebajas multi-servicio (`S1–S5`), liquidación tributaria colombiana (IVA 19%, ReteFuente, ReteICA, NIT DIAN Módulo-11) y generación automática de asientos contables por partida doble.

### Stakeholders
| Rol | Interés | Influencia |
| :--- | :--- | :--- |
| Gerencia / Admin | Control financiero, facturación ágil, estados financieros en tiempo real | Alta |
| Contador Público | Cumplimiento PUC Decreto 2650, partida doble exacta, Libro Diario y Balances | Alta |
| Equipo Comercial / Facturador | Cotizar y facturar servicios `S1–S5` con rebajas progresivas automáticas | Media |
| Auditor | Trazabilidad inmutable, bitácora de auditoría y exportación segura | Media |

---

## 2. Requerimientos Funcionales

| ID | Descripción | Prioridad | Módulo |
| :--- | :--- | :--- | :--- |
| `RF-001` | Autenticación segura con registro inicial de administrador, hash `PBKDF2-SHA256` (200k iteraciones), gestión de usuarios y control de acceso RBAC (`ADMIN`, `CONTADOR`, `FACTURADOR`, `AUDITOR`). | Alta | Auth |
| `RF-002` | Base de datos relacional funcional SQLite 3 (WASM + persistencia IndexedDB) con respaldo/restauración `.sqlite`/`.json` y adaptador opcional Supabase PostgreSQL para uso multi-usuario en la nube. | Alta | Storage |
| `RF-003` | Catálogo maestro pre-cargado de servicios DagroBI (`S1–S5` en planes Express/Estándar/Corporativo + `Suite DagroBI SaaS` + `DataMaster-AI`) con motor automático de rebajas progresivas (`-12%`, `-20%`, `-28%`, `-35%`). | Alta | Pricing |
| `RF-004` | Gestión de terceros (clientes y proveedores) con cálculo y validación automática del Dígito de Verificación (DV) del NIT colombiano bajo algoritmo oficial DIAN Módulo-11. | Alta | Terceros |
| `RF-005` | Emisión de facturas electrónicas/comerciales numeradas (`FE-0001`), liquidación automática de IVA 19%, ReteFuente y ReteICA según régimen tributario, vista imprimible/PDF y contabilización automática en partida doble. | Alta | Facturación |
| `RF-006` | Registro de recaudos/pagos totales o parciales de facturas con asiento automático (`111005 Bancos / 110505 Caja` vs `130505 Clientes`) y actualización de saldo y estado (`EMITIDA → PARCIAL → PAGADA`). | Alta | Tesorería |
| `RF-007` | Registro de gastos y costos operativos (Cloud Run, Databricks, nómina, pauta, proveedores) con IVA descontable (`240802`), ReteFuente por pagar (`236540`) y asiento automático. | Alta | Gastos |
| `RF-008` | Libro Diario con asientos automáticos y creación de asientos manuales validados estrictamente por partida doble (`Σ Débitos == Σ Créditos`). | Alta | Contabilidad |
| `RF-009` | Estados financieros automáticos en tiempo real: Balance de Prueba, Estado de Resultados (P&G) y Balance General (Ecuación Patrimonial `Activo = Pasivo + Patrimonio + Utilidad`). | Alta | Reportes |
| `RF-010` | Exportación CSV segura (con neutralización Anti-CSV Injection OWASP) y exportación/importación de base de datos completa. | Media | Export |

---

## 3. Requerimientos No Funcionales

| ID | Tipo | Descripción | Métrica |
| :--- | :--- | :--- | :--- |
| `RNF-001` | Despliegue | Desplegable 100% en GitHub Pages vía GitHub Actions sin servidor backend obligatorio. | Zero-build static deploy |
| `RNF-002` | Precisión Financiera | Aritmética monetaria entera en centavos (sin errores de punto flotante IEEE 754). | Error `= 0.00 COP` |
| `RNF-003` | Seguridad | Cero contraseñas hardcodeadas; PBKDF2-SHA256 + salt único; escape XSS en renderizado DOM. | OWASP ASVS L2 |
| `RNF-004` | Calidad de Datos | Claves foráneas activas, validación de partida doble y bitácora de auditoría (`audit_log`). | ISO/IEC 25012 |

---

## 4. Diagrama Entidad-Relación (ER)

```mermaid
erDiagram
    USERS ||--o{ AUDIT_LOG : "registra"
    USERS ||--o{ JOURNAL_ENTRIES : "contabiliza"
    THIRD_PARTIES ||--o{ INVOICES : "recibe"
    THIRD_PARTIES ||--o{ EXPENSES : "provee"
    INVOICES ||--|{ INVOICE_ITEMS : "contiene"
    INVOICES ||--o{ PAYMENTS : "recauda"
    INVOICES ||--o| JOURNAL_ENTRIES : "genera"
    EXPENSES ||--o| JOURNAL_ENTRIES : "genera"
    JOURNAL_ENTRIES ||--|{ JOURNAL_LINES : "compone"
    PUC_ACCOUNTS ||--o{ JOURNAL_LINES : "imputa"
    SERVICE_CATALOG ||--o{ INVOICE_ITEMS : "referencia"
```
