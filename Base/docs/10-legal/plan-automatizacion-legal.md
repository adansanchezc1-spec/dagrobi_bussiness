# Plan Maestro de Automatización Documental Legal (CLM) — StatsolBI & DagroBI

**Código Documental:** `LEG-AUTO-01`  
**Versión:** `1.0` · **Fecha:** `2026-12-28`  
**Entidad:** StatsolBI & DagroBI · **NIT Oficial:** `1019606600-1`  
**Custodios:** `DO` (Ingeniería Cloud/DevOps), `HR-FIN` (Legal y Contable), `DIR` (Dirección General)  
**Estándares:** Ley 527 de 1999 · Decreto 2364 de 2012 · Ley 1581 de 2012 · ISO 9001:2015 · ISO/IEC 27001 · `POL-01` / `POL-02`

---

## 1. Objetivo Estratégico

Automatizar el **100% del ciclo de vida documental (Contract Lifecycle Management — CLM)** de los **18 documentos internos/auditables** (`Base/docs/10-legal/word/`) y los **13 documentos comerciales para clientes B2B** (`Base/docs/10-legal/paquete-clientes/`), garantizando:

1. **Identidad visual unificada**: Logo corporativo StatsolBI/DagroBI, tipografía Montserrat, paleta Carbón (`#1C1F26`) / Pizarra (`#565D6B`) / Niebla (`#D9DBDE`), código QR Wompi y encabezados/pies controlados.
2. **Identificador único e irrepetible** en cada emisión (`COT-YYYY-NNNN`, `CONT-YYYY-XXXX`, `SLA-YYYY-NNNN`, `DPA-YYYY-NNNN`, `OTR-YYYY-NNNN`, `ACTA-YYYY-NNNN`, `TAL-YYYY-NNNN`).
3. **Integridad criptográfica**: Hash `SHA-256` registrado automáticamente en `manifest_legal_sha256.json`.
4. **Cero PII en Git (`POL-02`)**: Plantillas sin datos personales en Git; PDFs firmados, cédulas y RUT archivados automáticamente en Google Drive Corporativo cifrado.

---

## 2. Arquitectura End-to-End de Automatización

```mermaid
flowchart LR
    A["Evento de Negocio<br/>(Portal Admin / Jira CRM / Wompi)"] --> B["Orquestador BFF / Webhook<br/>(Cloud Run dagrobi-admin)"]
    B --> C["Motor Documental Python<br/>(legal_automation_engine.py)"]
    C --> D["Plantillas JSON + Assets<br/>(Logo + QR Wompi + ID Único)"]
    D --> E["Salida .docx / PDF +<br/>Hash SHA-256"]
    E --> F["Firma Electrónica<br/>(Ley 527/1999 · Autentic / ZapSign)"]
    F --> G["Custodia Cifrada<br/>(Google Drive Legal — Cero Git)"]
    F --> H["Sync Financiero & Vigencias<br/>(Suite PUC + DIAN FEV + Alerta 30d)"]
```

---

## 3. Matriz de Automatización por Evento y Documento

| # | Evento Disparador (Trigger) | Documentos Generados Automáticamente | Plantilla JSON / Builder | Consecutivo | Destino Final |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Oportunidad creada en Jira CRM / Portal | Propuesta Comercial (`CLI-PROP`) + NDA (`CLI-NDA`) | `propuesta-comercial.json` + `nda.json` | `COT-YYYY-NNNN` | Envío cliente + Drive/Cotizaciones |
| 2 | Propuesta aprobada por Cliente | Contrato Marco (`CLI-MSA`) + Orden SOW (`CLI-SOW`) + Checklist Pre-Firma (`LEG-CHK-B2B`) | `contrato-b2b.json` + `orden-servicio-sow.json` | `CONT-YYYY-XXXX` | Firma Ley 527 + Drive/Contratos |
| 3 | Activación DagroBI SaaS o DataMaster-AI | Contrato SaaS/IA (`CLI-SAAS`) + Anexo SLA (`CLI-SLA`) + DPA (`CLI-DPA`) | `contrato-saas-ia.json` + `sla-tecnico.json` + `dpa-ley-1581.json` | `SAAS-YYYY-NNNN` | Firma Ley 527 + Provisioning Tenant |
| 4 | Onboarding de Cliente B2B | Política Ley 1581 (`CLI-PRIV`) + Autorización Datos (`CLI-AUT-1581`) + T&C IA (`CLI-IA`) | `politica-1581.json` + `autorizacion-1581.json` | `DAT-YYYY-NNNN` | Drive/Proteccion_Datos |
| 5 | Solicitud de cambio de alcance/precio/plazo | Otrosí Modificatorio (`CLI-OTR` / `LEG-OTR-01`) | `otrosi-modificatorio.json` | `OTR-YYYY-NNNN` | Firma Ley 527 + Actualización SOW |
| 6 | Cierre de hito QG-5 en Jira | Acta de Entrega (`CLI-ACTA` / `LEG-ACTA`) | `acta-entrega.json` | `ACTA-YYYY-NNNN` | Dispara cobro 50% saldo + DIAN FEV |
| 7 | Terminación de contrato | Terminación y Paz y Salvo (`CLI-PAZ` / `LEG-PAZ-01`) | `paz-y-salvo.json` | `PAZ-YYYY-NNNN` | Offboarding IAM + Supresión datos 10d |
| 8 | Vinculación de colaborador / freelancer | Contrato Equipo (`LEG-OPS`) + NDA + Cesión PI (`LEG-PI-01`) | `cesion-pi.json` + builders internos | `TAL-YYYY-NNNN` | Firma Ley 527 + Drive/Contratos_Equipo |
| 9 | Cierre anual / Cambio UVT DIAN (Diciembre) | Guía Tributaria (`LEG-TRI-01`) + Ficha Societaria/RUT (`LEG-FICHA-01`) | `generate_legal_docs.py` (CI anual) | `TRI-YYYY-0001` | Revisión Contador + `HR-FIN` |

---

## 4. Esquema Estándar de Variables JSON (Contrato de Datos)

Todos los documentos aceptan el mismo payload JSON normalizado desde el Portal Admin (`dagrobi.com/admin`) o vía CLI:

```json
{
  "documento_id": "CONT-2026-0001",
  "fecha_emision": "2026-12-28",
  "cliente_razon_social": "Agroindustria Ejemplo S.A.S.",
  "cliente_nit": "900.123.456-7",
  "cliente_representante": "Nombre Representante Legal",
  "cliente_correo": "gerencia@cliente.com",
  "servicios_codigos": "S3, SAAS, AI",
  "valor_neto_cop": "$3.175.000",
  "descuento_porcentaje": "12%",
  "iva_cop": "$0 (No Responsable ≤ $54.000.000 COP)",
  "valor_total_cop": "$3.175.000",
  "plazo_semanas": "4 semanas"
}
```

---

## 5. Flujo de Firma Electrónica (Ley 527 de 1999) y Custodia Cifrada

1. **Generación inmutable**: `legal_automation_engine.py` genera el `.docx` y calcula su `SHA-256`.
2. **Conversión a PDF/A**: Conversión headless (`LibreOffice`) en Cloud Run antes de envío a firma.
3. **Firma electrónica certificada (Colombia)**: Integración vía API REST con proveedor compatible con Ley 527/1999 y Decreto 2364/2012 (recomendados para PyME Colombia: **Autentic**, **ZapSign** o **DocuSign**), registrando OTP/correo, IP, estampa cronológica y hash.
4. **Archivado automático (Drive Cifrado)**: Al recibir webhook `document.signed`, Cloud Run guarda el PDF firmado + certificado de auditoría en `Drive/Legal/<Categoria>/<YYYY>/<ID>_<Cliente>_FIRMADO.pdf` y registra únicamente el metadato (ID, fecha, vigencia, enlace Drive) en `Base/docs/10-legal/INDEX.md`.
5. **Conciliación Wompi + Contabilidad**: El webhook de pago Wompi cruza `CONT-YYYY-XXXX`, registra el abono en la Suite Contable PUC y habilita la emisión de la Factura Electrónica DIAN al confirmar el 100%.

---

## 6. Hoja de Ruta de Implementación (4 Fases — 8 Semanas)

| Fase | Semanas | Entregables Concretos | Responsable | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **Fase 1: Motor + Suite Completa** | Sem 1–2 | Motor CLI `legal_automation_engine.py`, 18 docs internos + 13 docs clientes con logo/ID, 7 nuevas plantillas JSON y manifiesto SHA-256. | `DO` / `HR-FIN` | **Completado** |
| **Fase 2: Portal BFF + CRM** | Sem 3–4 | Exponer todas las plantillas en `portal/bff/adapters/document_editor_adapter.py` con formulario guiado y precarga desde Jira CRM. | `DO` / `DA` | Planificado |
| **Fase 3: Firma Ley 527 + Drive** | Sem 5–6 | Conectar webhook de firma electrónica, carga automática a Google Drive cifrado y cron mensual (1er lunes) de alertas de vencimiento a 30 días. | `DO` / `HR-FIN` | Planificado |
| **Fase 4: Wompi + Suite PUC + DIAN** | Sem 7–8 | Vincular webhook Wompi (`CONT-YYYY-XXXX`) con asientos PUC automáticos y gatillo de facturación electrónica DIAN. | `HR-FIN` / `DIR` | Planificado |

---

## 7. Comandos Operativos de Ejecución Local

```powershell
# 1. Regenerar TODA la suite (18 internos + 13 clientes) con logo, QR Wompi y hash SHA-256:
python scripts/legal_automation_engine.py --generate-all

# 2. Listar todas las plantillas JSON editables disponibles:
python scripts/legal_automation_engine.py --list-templates

# 3. Generar un documento personalizado con ID automático para un cliente específico:
python scripts/legal_automation_engine.py --render-template sla-tecnico --vars deal.json --auto-id SLA --out output/SLA_Cliente.docx
```
