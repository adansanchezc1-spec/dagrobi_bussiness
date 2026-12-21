FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

COPY portal/bff/requirements.txt ./portal/bff/requirements.txt
RUN pip install --no-cache-dir -r portal/bff/requirements.txt

COPY portal ./portal
COPY HR_FIN/accounting-suite/public ./HR_FIN/accounting-suite/public
COPY Base/visor-diagramas-mermaid.html ./Base/visor-diagramas-mermaid.html

EXPOSE 8080

CMD ["uvicorn", "portal.bff.main:app", "--host", "0.0.0.0", "--port", "8080"]
