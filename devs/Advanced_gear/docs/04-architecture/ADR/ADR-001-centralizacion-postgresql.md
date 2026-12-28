# ADR-001: PostgreSQL como Núcleo Relacional y Matriz de Fuentes Oficiales

- **Fecha:** 2026-12-24
- **Estado:** Propuesto (Actualizado v2.0 con auditoría BPMN)
- **Fase PDCO:** `PLAN → DEVELOPMENT`

## Contexto
Los 12 procesos de negocio y 5 subprocesos transversales de Advanced Gear requieren integridad referencial entre clientes (`COM-F-02`), órdenes operativas (`OP-F-05/15/16/42`), compras y auditorías de proveedores (`CP-F-01/03/06/07/08/11`), expedientes RRHH (`ADM-F-01/03`), finanzas (`ADM-F-21/22/30/32`), hallazgos QHSE (`QHSE-F-11/15/84`), indicadores (`QHSE-F-21/71`) y listado maestro documental (`QHSE-F-00`), además de persistencia transaccional para `SP-04` (`outbox_events`) y `pgvector` para RAG.

## Decisión
1. Adoptar **PostgreSQL 16+** como núcleo relacional de los dominios propios, auditoría append-only, tabla `outbox_events` y extensión `pgvector`.
2. Mantener **Odoo** como sistema oficial de contabilidad, facturación (`ADM-F-32`), saldos de inventario y activos, sincronizando vía `SP-04`.
3. Mantener **SharePoint / OneDrive** como repositorio binario documental (`P09` / `QHSE-P-01`), centralizando metadatos, versiones (`QHSE-F-00`) y ACL en PostgreSQL.
4. Evaluar **Supabase** como PostgreSQL gestionado sin permitir escritura directa desde el frontend. Descartar **Firebase/Firestore** como base central.

## Consecuencias
- **Positivas:** ACID nativo, `SP-04` Outbox garantizado en la misma transacción, analítica SQL para `P05` y búsqueda vectorial con pre-filtro ACL sin bases separadas.
- **Trade-offs:** Requiere cerrar la matriz de autoridad y validar el sistema maestro de RRHH (`P-02`: Buk vs. Odoo vs. Plataforma) en Sprint 0.
