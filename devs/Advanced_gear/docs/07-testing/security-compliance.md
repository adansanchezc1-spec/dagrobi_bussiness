# Seguridad Transversal, Privacidad y Cumplimiento (v2.0) — Advanced Gear

| Campo | Valor |
|---|---|
| **Proyecto** | Plataforma Empresarial Integrada — Advanced Gear OFS S.A.S. |
| **Versión** | 2.0 (Alineada a `ADM-PO-03`, `CP-PO-01`, `QHSE-P-01` y herramientas conectadas) |
| **Fecha** | 2026-12-24 |
| **Referencias** | OWASP ASVS / Top 10 / API Security · Ley 1581 de 2012 (Colombia) · `ADM-PO-03` · `CP-PO-01` · `QHSE-P-01` |

> [!NOTE]
> Los marcos SGI (`ISO 9001`, `ISO 14001`, `ISO 45001`, `RUC`, `NORSOK S-006`) y las normas de privacidad son referencias de ingeniería. La conformidad legal o certificación formal requiere evaluación jurídica y auditoría independiente.

---

## 1. Controles de Seguridad por Dominio y Herramienta Conectada

| Capa / Herramienta | Controles Obligatorios |
|---|---|
| **Identidad y Acceso (`IAM`)** | OIDC/OAuth2 centralizado; **MFA obligatorio** para TI, Gerencia, Director Ejecutivo (`P03`), Finanzas (`P07`) y Talento Humano (`P04`). |
| **Autorización y Segregación (`SP-01`)** | RBAC por rol + ABAC por área, proceso, cliente y clasificación (`ADM-PO-03`). **Bloqueo técnico de auto-aprobación** en `SP-01`. |
| **Portal Externo de Proveedores (`P03B`)** | Acceso aislado únicamente a sus propios documentos (`CP-F-03/07/08`), validación MIME, límite de tamaño y escaneo antivirus en cada carga. |
| **Conectores (`Odoo`, `M365`, `WhatsApp`, `RRSS`, `RRHH`)** | Credenciales y tokens OAuth en Secret Manager con rotación periódica; scopes mínimos por conector; firma verificada en webhooks entrantes (WhatsApp/RRSS). |
| **Protección de Datos y Auditoría** | TLS 1.3 en tránsito, AES-256 en reposo (PostgreSQL, backups, SharePoint/S3); tabla `audit_events` *append-only* con `correlationId`. |
| **Control Documental (`P09` / `QHSE-P-01`)** | Los permisos ACL de `QHSE-F-00` se replican al índice `pgvector` para que el motor RAG aplique pre-filtrado estricto. |

---

## 2. Privacidad y Cumplimiento Ley 1581 de 2012 + `CP-PO-01`

1. **Captación y Chatbot Comercial (`P01`):** Ningún lead proveniente de redes sociales, web o WhatsApp puede incorporarse a comunicaciones comerciales en `COM-F-02` sin consentimiento verificable (`CP-PO-01`).
2. **Envíos Masivos (`P01B`):** Regla de negocio obligatoria antes de cada despacho por Outlook o WhatsApp: exclusión automática de contactos sin autorización vigente o con `optOut = true`, con bitácora auditable y procesamiento inmediato de solicitudes de baja.
3. **Datos Sensibles (`P04` Talento Humano):** Salud ocupacional, biometría, exámenes médicos y nómina quedan segregados, con acceso restringido y **exclusión absoluta del chatbot y del índice RAG**.
4. **Minimización hacia LLM:** Enmascaramiento de PII antes de invocar al proveedor LLM externo y validación contractual de no entrenamiento con datos de Advanced Gear.
