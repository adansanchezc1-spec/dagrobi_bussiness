# Arquitectura de Software · `mi_app`

## Capas y Regla de Dependencia

```mermaid
flowchart LR
    API["api/ (FastAPI Routes + Pydantic Schemas)"] --> SVC["services/ (Casos de uso)"]
    SVC --> DOM["domain/ (Entidades + Reglas + Puertos Protocol)"]
    REPO["repositories/ (SQLAlchemy / InMemory)"] --> DOM
    REPO --> INFRA["infrastructure/ (PostgreSQL Engine + ORM)"]
```

- **`domain/`**: núcleo puro en Python (`dataclasses`, `Protocol`, excepciones de negocio). **Prohibido** importar `fastapi`, `sqlalchemy` o `pydantic`.
- **`services/`**: orquesta casos de uso usando exclusivamente abstracciones del dominio.
- **`repositories/` & `infrastructure/`**: implementan persistencia PostgreSQL con SQLAlchemy 2.0 y clientes externos sin filtrar detalles ORM hacia el dominio.
- **`api/`**: expone endpoints FastAPI, valida entrada/salida con Pydantic v2 e inyecta dependencias (`dependencies.py`).
