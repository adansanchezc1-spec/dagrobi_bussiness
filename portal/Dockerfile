FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

COPY portal/bff/requirements.txt ./portal/bff/requirements.txt
RUN pip install --no-cache-dir -r portal/bff/requirements.txt

COPY portal ./portal
COPY scripts/legal_docx_engine.py ./scripts/legal_docx_engine.py
COPY HR_FIN/accounting-suite/public ./HR_FIN/accounting-suite/public
COPY Base/visor-diagramas-mermaid.html ./Base/visor-diagramas-mermaid.html
COPY Base/docs/10-legal ./Base/docs/10-legal
COPY Base/social_networks/brand_assets/statsolbi-symbol.png ./Base/social_networks/brand_assets/statsolbi-symbol.png
COPY Base/social_networks/brand_assets/wompi-qr-pago.png ./Base/social_networks/brand_assets/wompi-qr-pago.png

EXPOSE 8080

CMD ["uvicorn", "portal.bff.main:app", "--host", "0.0.0.0", "--port", "8080"]
