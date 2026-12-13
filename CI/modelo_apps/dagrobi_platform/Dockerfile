# Cloud Run source deployment uses the repository-root Dockerfile for the API.
FROM python:3.11-slim AS builder
WORKDIR /build
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir .

FROM python:3.11-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 RUN_MIGRATIONS_ON_STARTUP=false
WORKDIR /app
COPY --from=builder /usr/local /usr/local
COPY src ./src
COPY migrations ./migrations
COPY alembic.ini ./alembic.ini
RUN useradd --create-home --uid 10001 dagrobi && chown -R dagrobi:dagrobi /app
USER dagrobi
EXPOSE 8080
CMD ["sh", "-c", "if [ \"${RUN_MIGRATIONS_ON_STARTUP:-false}\" = \"true\" ]; then alembic upgrade head; fi && uvicorn src.api.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers ${UVICORN_WORKERS:-1} --backlog 2048 --timeout-keep-alive 30"]
