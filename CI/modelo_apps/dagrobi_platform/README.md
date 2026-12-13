# DagroBI · Inteligencia de Mercado Agroempresarial · 3.2.0

Portal B2B, onboarding empresarial, suite Plotly (`D1–D8` + matriz `OLAP`), Agente Analítico Autónomo (`DataMaster-AI`) y contabilidad por partida doble operados por **DagroBI**. La API puede consultar Databricks SQL (`agro_lakehouse.gold_star`) cuando hay token configurado y no existe una importación analítica local; también admite datos de referencia importados a PostgreSQL. PostgreSQL guarda además identidad, CRM y finanzas. La caché usa memoria local y Redis compartido cuando Redis está disponible.

## Ejecutar con Docker Compose

1. Copia `.env.example` a `.env` y reemplaza `POSTGRES_PASSWORD` y `JWT_SECRET_KEY` (mínimo 32 bytes). El Compose local configura Mailpit para correo de desarrollo. Configura `DATABRICKS_TOKEN` si vas a leer la capa Gold de Databricks; es opcional si usarás datos de referencia ya importados en PostgreSQL.
2. Con Docker Desktop iniciado, ejecuta:
   ```bash
   docker compose up -d --build --remove-orphans
   ```
3. Abre `http://localhost:8080` (portal), `http://localhost:8025` (Mailpit local) y verifica `http://localhost:8080/api/v1/health/ready`. La readiness comprueba PostgreSQL y reporta el estado del caché.

En desarrollo local, instala `pip install -e ".[dev]"`, configura PostgreSQL y aplica `alembic upgrade head`. Para pruebas unitarias y de carga:

```bash
python -m pytest tests/ -v
python -m locust -f locustfile.py --host=http://localhost:8080
```

## Componentes (`v3.2.0`)

- `app/landing/`: portal comercial, servicios, registro, verificación y login.
- `app/dash/`: suite autenticada `D1–D8`, matriz `OLAP` con Plotly y panel del Agente `DataMaster-AI`.
- `src/api/`: API REST FastAPI (4 workers Uvicorn), autenticación JWT + `PBKDF2`, routers y caché compartido `L1 + Redis L2` (`cache.py`).
- `src/dataops/`: cliente Databricks SQL (conector Python con fallback REST), repositorio analítico PostgreSQL/Databricks, pronósticos ML (`scikit-learn`) y sesiones SQLAlchemy.
- `src/chatbot_agent/`: motor cognitivo ReAct, pruebas estadísticas y optimización lineal Simplex HiGHS.
- `src/finance/`: contabilidad por partida doble (PUC Colombia), impuestos y reportes administrativos.
- `infra/`: Nginx (`keepalive 128`), Dockerfiles y override opcional para Google Cloud SQL (`infra/docker-compose.gcp.yml`).

Los tableros son contratos y vistas con disponibilidad dependiente de las fuentes configuradas. La presencia de un renderer o de un nombre de tabla no certifica cobertura ni vigencia de datos. Consulta el [estado de preparación de datos](docs/analysis/data_readiness.md) antes de interpretar resultados.

La ingesta de fuentes oficiales no se ejecuta en este repositorio; `docker-compose.yml` levanta PostgreSQL, Redis, Mailpit, API y frontend. La configuración local de Databricks permite consultar la capa Gold, y PostgreSQL admite una importación de referencia, pero este checkout no incluye un worker de ingesta.

## Documentación normativa

- [Índice técnico](docs/README.md)
- [Arquitectura C4](docs/02-architecture/master-reengineering-plan.md) y [ADRs](docs/02-architecture/adr/)
- [Contratos de dashboards](docs/02-architecture/dashboard-data-contracts.md)
- [Conexión Databricks SQL](docs/03-development/databricks-connection.md)
- [Pruebas de carga Locust y sizing Cloud](docs/04-testing/test-results-locust.md)
- [Log de refactorización y limpieza v3.2](docs/05-maintenance/refactoring-log.md)
- [BPMN normativo](docs/03-bpmn/agrostats-operating-model-v4.bpmn) y [Operación](docs/07-operations/runbook.md)
