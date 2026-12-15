FROM python:3.11-slim AS builder
WORKDIR /build
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir ".[bi-studio]"

FROM python:3.11-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app PORT=7860 BI_STUDIO_ROOT_PATH=/bi/studio
WORKDIR /app
COPY --from=builder /usr/local /usr/local
COPY src/__init__.py ./src/__init__.py
COPY src/bi_studio ./src/bi_studio
RUN useradd --create-home --uid 10002 dagrobi && chown -R dagrobi:dagrobi /app
USER dagrobi
EXPOSE 7860
CMD ["python", "-m", "src.bi_studio.app"]
