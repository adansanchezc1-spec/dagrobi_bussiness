# ADR-008: Multi-Tenancy, RBAC y Aislamiento con Row-Level Security (RLS) para BI Empresarial

- **Fecha**: 2026-12-11
- **Estado**: Aceptado
- **Fase PDCO**: `PLAN → DEVELOPMENT`
- **Estándares**: SWEBOK, DAMA-DMBOK 2, ISO/IEC 25010 (Seguridad / Confidencialidad), OWASP A01 (Broken Access Control), SOLID

---

## 1. Contexto

La auditoría técnica ([bi-empresarial-audit.md](../../analysis/bi-empresarial-audit.md)) identificó dos riesgos críticos para almacenar y analizar datos privados de clientes (Finanzas, Contabilidad y Talento Humano):

1. `identity.companies` acoplaba en una sola entidad la organización (*tenant*) y el usuario único, sin roles (`owner`, `analyst`, `viewer`) ni soporte multi-usuario.
2. `src/finance` es un módulo *single-tenant* de uso exclusivo del back-office de DagroBI (`ADMIN_EMAILS` hardcoded), sin `tenant_id` ni aislamiento en base de datos.
3. `SharedCache` (`src/api/cache.py`) no imponía segmentación obligatoria por `tenant_id` en su espacio de nombres.

## 2. Decisión

1. **Separación Usuario / Tenant / Membresía (Migración `0008`)**:
   - Se crean `identity.users` (`email`, `password_hash`, `email_verified`, `is_platform_admin`, `is_active`) e `identity.memberships` (`user_id`, `company_id`, `role` ∈ `{owner, analyst, viewer}`, `is_default`).
   - Se ejecuta un *backfill* idempotente de 1 `company` → 1 `user` + 1 `membership(owner)`, manteniendo `identity.companies` intacta para compatibilidad hacia atrás con `finance.clients` y rutas existentes.
   - El JWT (`src/api/security/jwt_handler.py`) incorpora de forma compatible los claims `tid` (tenant activo), `uid` (usuario), `roles` y `aud` (`dagrobi-api`), preservando `sub`, `email`, `iss`, `iat`, `exp`.

2. **RBAC sin literales en código (`src/api/security/rbac.py`)**:
   - Se elimina `ADMIN_EMAILS` hardcoded en routers; la condición `platform_admin` se resuelve desde `roles`, `identity.users.is_platform_admin` o la variable de entorno `PLATFORM_ADMIN_EMAILS`.

3. **Esquema `bi` aislado con PostgreSQL RLS y rol `bi_app` (Migración `0009`)**:
   - Todas las tablas del módulo BI Empresarial residen en el esquema `bi` con `tenant_id INTEGER NOT NULL REFERENCES identity.companies(id)`.
   - Se habilita y fuerza `ROW LEVEL SECURITY` (`ENABLE` + `FORCE`) con políticas basadas en `NULLIF(current_setting('app.tenant_id', true), '')::integer`.
   - Se crea el rol de aplicación `bi_app` (`NOINHERIT NOBYPASSRLS`) para las sesiones transaccionales de BI (`get_bi_tenant_session`), garantizando defensa en profundidad: incluso ante un olvido de filtro en ORM/SQL, PostgreSQL retorna 0 filas y rechaza escrituras cruzadas.
   - La interfaz de repositorio permite conectar en el futuro un adaptador de esquema/BD dedicada para clientes con requisito regulatorio estricto, sin cambiar la capa `domain` ni `kpi_engine`.

4. **No extender `src/finance` (AD-03)**:
   - Se reutilizan únicamente las reglas puras de dominio (`ledger_rules.py`, `tax_engine.py`) y el catálogo de referencia PUC (`seed_puc.py`), manteniendo `finance.*` aislado como back-office de DagroBI.

5. **Caché aislado por tenant (`TenantScopedCache`)**:
   - Todo acceso a `SharedCache` desde `bi_empresarial` pasa por `TenantScopedCache`, que obliga `tenant_id > 0` y prefija el namespace como `bi:t{tenant_id}:{sub_namespace}`.

## 3. Consecuencias

- **Positivas**: Aislamiento verificable en base de datos y caché; multi-usuario con RBAC desde la Fase 1; cero regresiones sobre el módulo de mercados ni sobre el back-office financiero.
- **Negativas / Trade-offs**: Requiere PostgreSQL real en pruebas de integración para validar las políticas RLS (SQLite no soporta `CREATE POLICY` ni `set_config`). El pool de conexiones debe usar siempre `set_config(..., true)` (local a la transacción) para evitar contaminación entre peticiones.
