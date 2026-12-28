# Repositorio e Índice Maestro de Documentación Legal — DagroBI & StatsolBI

**Entidad / Unidades:** DagroBI & StatsolBI  
**NIT Oficial:** `1019606600-1`  
**Responsable de Custodia:** `HR-FIN` (Coordinación Legal y Financiera) y `DIR` (Dirección General)  
**Última actualización:** `2026-12-27`  

> **REGLA DE SEGURIDAD OBLIGATORIA (`POL-01` y `POL-02`):**  
> Los archivos PDF originales con firmas, cédulas, RUT completo, estados bancarios o datos personales **NO DEBEN** subirse a Git (ni siquiera a este repositorio privado). Deben guardarse en la carpeta cifrada del **Drive Corporativo Legal** y registrarse en la tabla de control inferior con su ubicación y fecha de vencimiento. En este repositorio solo se almacenan **índices, checklists y plantillas sin datos personales**.

---

## 1. Estructura de Carpetas Legales

| Carpeta | Qué se clasifica aquí |
| :--- | :--- |
| `constitucion/` | Registro mercantil, Cámara de Comercio, estatutos, poderes y actas societarias |
| `tributario/` | RUT (`NIT 1019606600-1`), resoluciones de facturación DIAN, declaraciones IVA/Renta/ICA |
| `contratos-clientes/` | Contratos marco de prestación de servicios (`[DAGROBI]` y `[STATSOLBI]`), órdenes de servicio, NDAs y actas de entrega |
| `contratos-laborales/` | Contratos laborales / prestación de servicios del equipo, acuerdos de confidencialidad y cesión de PI |
| `propiedad-intelectual/` | Registro de marcas (`DagroBI`, `StatsolBI`), derechos de autor de software (`AgroStatsApp`), licencias open-source |
| `proteccion-datos/` | Política pública de tratamiento de datos (Ley 1581), avisos de privacidad, autorizaciones y registro de PQRs ARCO |
| `licencias/` | Contratos y facturas de licencias SaaS/Cloud (Google Cloud, Databricks, dominios, correo corporativo, Atlassian) |
| `plantillas/` | Modelos base reutilizables (checklists de contratación, NDA base, acta de entrega) |
| `word/` | Suite oficial de 10 documentos legales y tributarios auditables en formato Word (`.docx`) con logo corporativo, QR Wompi y control ISO 9001/27001/42001 |
| `paquete-clientes/` | Paquete final de 7 documentos comerciales y legales en Word (`.docx`) listos para enviar directamente a clientes B2B (sin terminología interna) |

---

## 2. Registro Maestro de Vigencias y Renovaciones

| ID | Categoría | Documento | Unidad | Estado | Vigencia / Renovación | Responsable | Ubicación en Drive Privado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `LEG-001` | Tributario | [Ficha Tributaria RUT + Resolución DIAN + Wompi](tributario/ficha-tributaria-rut-y-resolucion-dian.md) | Ambas | Rellenable v3.1 | Revisión anual | `HR-FIN` | `Drive/Legal/Tributario/RUT_1019606600-1.pdf` |
| `LEG-002` | Tributario | Habilitación / Resolución Facturación Electrónica DIAN | Ambas | Pendiente rellenar | Según resolución DIAN | `HR-FIN` | `Drive/Legal/Tributario/Resolucion_DIAN.pdf` |
| `LEG-003` | Constitución | [Ficha Societaria y Registro Mercantil (Cámara Comercio)](constitucion/ficha-societaria-y-registro-mercantil.md) | Ambas | Rellenable v3.1 | Renovación anual (Marzo) | `DIR` | `Drive/Legal/Constitucion/Camara_Comercio.pdf` |
| `LEG-004` | Protección Datos | [Política de Privacidad Ley 1581](proteccion-datos/politica-privacidad-ley-1581.md) · [Formato Autorización](proteccion-datos/autorizacion-tratamiento-datos-ley-1581.md) | Ambas | Activo v3.1 | Revisión legal + anual | `DS` / `HR-FIN` | `Drive/Legal/Proteccion_Datos/` |
| `LEG-005` | Propiedad Intelectual | Registro de marcas `DagroBI` y `StatsolBI` (SIC) | Ambas | Planificado | 10 años desde concesión | `DIR` | `Drive/Legal/PI/` |
| `LEG-006` | Licencias | Dominio `dagrobi.com` y certificados TLS | Ambas | Activo | Renovación anual | `DO` | `Drive/Legal/Licencias/Dominio_dagrobi.pdf` |
| `LEG-007` | Licencias | Google Cloud Run / Cloud SQL / Databricks | Ambas | Activo | Facturación mensual | `DO` / `HR-FIN` | `Drive/Legal/Licencias/Cloud/` |
| `LEG-008` | Contratos B2B | [Contrato Marco B2B + SLA Wompi](contratos-clientes/contrato-marco-b2b-y-sla-mantenimiento.md) · [NDA](plantillas/acuerdo-confidencialidad-nda.md) · [Acta Entrega](plantillas/acta-entrega-y-aceptacion-b2b.md) | Ambas | Rellenable v3.1 | Revisión semestral | `HR-FIN` / `DA` | `Drive/Legal/Contratos/` |
| `LEG-009` | Gobierno IA & Talento | [T&C + Política IA ISO 42001](plantillas/terminos-condiciones-y-politica-ia-iso-42001.md) · [Contrato Equipo](contratos-laborales/contrato-prestacion-servicios-equipo.md) | Ambas | Rellenable v3.2 | Revisión anual | `DS` / `DIR` | `Drive/Legal/Gobierno_IA/` |
| `LEG-TRI-01` | Tributario & Contable | [Guía Tributaria Colombia 2026 (MD)](tributario/guia-tributaria-y-obligaciones-colombia-2026.md) · [Suite Word `.docx` (10 docs)](word/) | Ambas | Activo v1.0 / v3.2 | Revisión anual (UVT/DIAN) | `HR-FIN` / `DIR` | `Drive/Legal/Tributario/` |
| `LEG-CLI-01` | Paquete Clientes B2B | [Paquete Final para Clientes (7 docs Word `.docx`)](paquete-clientes/) | Ambas | Activo v1.0 | Revisión semestral | `DA` / `DIR` | `Drive/Legal/Contratos/` |

---

## 3. Reglas de Revisión Legal
1. `HR-FIN` **DEBE** revisar esta tabla el primer lunes de cada mes para detectar renovaciones a menos de 30 días.
2. Todo contrato B2B nuevo de **DagroBI** o **StatsolBI** **DEBE** pasar por el checklist de [plantillas/checklist-contrato-b2b.md](plantillas/checklist-contrato-b2b.md) antes de la firma de `DIR`.
3. Toda plantilla o texto legal redactado internamente tiene carácter de **borrador operativo** y **DEBE** ser revisado por un abogado antes de su suscripción con terceros.
