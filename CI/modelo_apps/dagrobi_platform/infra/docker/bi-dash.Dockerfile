FROM python:3.11-slim AS builder
WORKDIR /build
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir ".[bi-dash]"

FROM python:3.11-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PORT=8501 \
    DAGROBI_API_INTERNAL_URL=http://api:8000/api/v1
WORKDIR /app
COPY --from=builder /usr/local /usr/local
COPY .streamlit ./.streamlit
COPY src/__init__.py ./src/__init__.py
COPY src/bi_dash ./src/bi_dash
RUN useradd --create-home --uid 10003 dagrobi && chown -R dagrobi:dagrobi /app
USER dagrobi
EXPOSE 8501
CMD ["streamlit", "run", "src/bi_dash/app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.baseUrlPath=/bi/dash", "--server.enableXsrfProtection=true", "--server.enableCORS=false", "--browser.gatherUsageStats=false"]
