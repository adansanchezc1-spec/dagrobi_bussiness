# ADR-001: Arquitectura por Capas Desacoplada, `uv` y Dominio Puro

**Fecha**: 2026-12-21  
**Estado**: Aceptado

## Contexto
Se requiere una plantilla de backend Python escalable, tipada y fácil de probar sin acoplar reglas de negocio a FastAPI ni al ORM SQLAlchemy.

## Decisión
1. Mantener `src/mi_app/domain/` 100 % libre de frameworks (`FastAPI`, `SQLAlchemy`, `Pydantic`), definiendo entidades y contratos (`Protocol`).
2. Gestionar entorno, compilación Docker y CI mediante `uv`, junto con `Ruff`, `mypy` y `pytest` (pirámide `unit` / `integration` / `e2e`).
3. Versionar esquema relacional PostgreSQL mediante Alembic (`migrations/`) y migraciones reversibles.

## Consecuencias
- **Positivas**: Pruebas unitarias y E2E en milisegundos sin requerir PostgreSQL levantado; intercambio directo entre `InMemoryItemRepository` y `SqlAlchemyItemRepository`.
- **Trade-offs**: Requiere mantener mapeo explícito entre `OrmItem` (infraestructura) e `Item` (entidad de dominio).
