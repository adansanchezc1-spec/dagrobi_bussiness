FROM python:3.12-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libreoffice-writer fonts-montserrat \
    && rm -rf /var/lib/apt/lists/*

COPY portal/bff/requirements.txt ./portal/bff/requirements.txt
RUN pip install --no-cache-dir -r portal/bff/requirements.txt

COPY portal ./portal
COPY scripts/legal_docx_engine.py ./scripts/legal_docx_engine.py
COPY scripts/corporate_document_catalog.py scripts/corporate_pdf.py ./scripts/
COPY HR_FIN/accounting-suite/public ./HR_FIN/accounting-suite/public
COPY Base/visor-diagramas-mermaid.html ./Base/visor-diagramas-mermaid.html
COPY Base/docs/08-processes ./Base/docs/08-processes
COPY Base/docs/10-legal ./Base/docs/10-legal
COPY Base/social_networks/brand_assets/statsolbi-symbol.png ./Base/social_networks/brand_assets/statsolbi-symbol.png
COPY Base/social_networks/brand_assets/wompi-qr-pago.png ./Base/social_networks/brand_assets/wompi-qr-pago.png
COPY Base/social_networks/brand_assets/statsolbi-kit-isotipo.png Base/social_networks/brand_assets/dagrobi-logo-official.png ./Base/social_networks/brand_assets/

EXPOSE 8080

CMD ["uvicorn", "portal.bff.main:app", "--host", "0.0.0.0", "--port", "8080"]
