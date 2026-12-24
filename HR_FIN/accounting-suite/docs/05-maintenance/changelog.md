# Changelog — DagroBI Accounting & Invoicing Suite

## [1.3.0] - 2026-12-24
**Fase PDCO:** `OPERATIONS → CONTROL` (`Skill 05 — Mantenimiento y Refactorización`)

### Cambios
- **Aumento del +11% en todas las tarifas `[STATSFIRMCO]` (`serviceCatalog.js`, `portal/portal.js`, `Base/prices/README.md`):** se incrementaron en exactamente 11% los 15 SKUs de `[STATSFIRMCO]` (`SF-S1`, `SF-S2`, `SF-S4`, `SF-S5`, `SF-S6` en planes Express, Estándar y Corporativo).
- **Tarifas `[DAGROBI]` sin cambios:** `DG-S3` (Express/Estándar/Corporativo), `DG-SAAS-PRO`, `DG-SAAS-ENT` y `DG-AI-DM` mantienen sus precios vigentes intactos.
- **Pruebas unitarias (`tests/domain.test.mjs`):** actualizadas para verificar los nuevos totales de `S1–S5` Estándar (`\$13.422.000` bruto → `\$8.724.300` neto con `-35%`) y `S1–S6` Estándar (`\$17.862.000` bruto → `\$11.610.300` neto con `-35%`), además de asegurar que los precios de `[DAGROBI]` permanecen sin cambios.

## [1.2.0] - 2026-12-19
**Fase PDCO:** `DEVELOPMENT → CONTROL`

### Cambios
- **Nuevo servicio S6 · Ingeniería de Software** en `serviceCatalog.js`: Express \$2.000.000, Estándar \$4.000.000, Corporativo \$10.000.000 (precios nuevos, sin el -50%).
- **Rebajas por combinar servicios:** S6 cuenta como una familia más (`pricingEngine.js` ahora acepta `S1–S6`). Con 6 servicios el descuento se mantiene en el tope de -35%.
- **NIT corporativo actualizado a `1019606600-1`** en el catálogo, la interfaz y la documentación. Dígito de verificación comprobado con el algoritmo DIAN Módulo-11.
- **Pruebas:** 8/8 aprobadas (2 nuevas: S6 y NIT).

## [1.1.0] - 2026-12-16
**Fase PDCO:** `OPERATIONS → CONTROL` (`Skill 05 — Mantenimiento y Refactorización`)

### Cambios
- **Reducción global del 50% en el tarifario de facturación (`serviceCatalog.js`):** todos los 18 SKUs (`S1-EXP..S5-CRP`, `SAAS-PRO`, `SAAS-ENT`, `AI-DM`) fueron reducidos exactamente al 50% de su precio COP anterior manteniendo intacta la matriz de rebajas progresivas multi-servicio (`-12%`, `-20%`, `-28%`, `-35%`).
- **Refactorización DRY (`accountingFacade.js`):** `seedSampleBusinessData()` ahora consume los precios directamente desde `findServiceByCode()` en lugar de literales duplicados (eliminando el antipatrón *Magic Numbers / Hard Coding*).
- **Pruebas unitarias (`tests/domain.test.mjs`):** actualizadas para validar los nuevos totales exactos de los 5 servicios `S1–S5` Estándar (`\$12.300.000` bruto → `\$7.995.000` neto con `-35%`).

## [1.0.0] - 2026-12-09
- Lanzamiento inicial con SQLite 3 WASM + IndexedDB, autenticación PBKDF2-SHA256 + RBAC, PUC Decreto 2650, DIAN Módulo-11, facturación S1–S5 y despliegue en GitHub Pages (`dagrobi-accounting`).
