# mi_app

Plantilla profesional de **Ingeniería de Software** con arquitectura por capas desacoplada (**FastAPI**, **Pydantic v2**, **SQLAlchemy 2.0**, **Alembic**, **PostgreSQL**, **pytest**, **Ruff**, **mypy**, **uv** y **Docker**).

## Regla de dependencia (Clean Architecture)

```
api (FastAPI + Pydantic) ──▶ services (Casos de uso) ──▶ domain (Entidades y Puertos puros)
                                       ▲                             ▲
repositories (SQLAlchemy / Memoria) ───┴─────────────────────────────┘
infrastructure (BD PostgreSQL, clientes externos) ───────────────────┘
```

- **`src/mi_app/domain/` NO importa ni depende de FastAPI ni de SQLAlchemy**.
- **`services/`** orquesta reglas de negocio usando únicamente puertos (`Protocol`) y entidades del dominio.
- **`repositories/` e `infrastructure/`** implementan los adaptadores concretos hacia PostgreSQL u otros servicios.

## Inicio rápido con `uv` y Docker

```bash
# 1. Instalar dependencias localmente con uv
uv sync --extra dev

# 2. Calidad estática y pruebas
uv run ruff check src tests
uv run mypy src
uv run pytest

# 3. Levantar API + PostgreSQL con Docker Compose
docker compose up --build
```
