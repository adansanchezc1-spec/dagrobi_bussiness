# Repositorio e Índice Maestro de Documentación Legal — DagroBI & StatsFirmCo

**Entidad / Unidades:** DagroBI & StatsFirmCo  
**NIT Oficial:** `1019606600-1`  
**Responsable de Custodia:** `HR-FIN` (Coordinación Legal y Financiera) y `DIR` (Dirección General)  
**Última actualización:** `2026-12-19`  

> **REGLA DE SEGURIDAD OBLIGATORIA (`POL-01` y `POL-02`):**  
> Los archivos PDF originales con firmas, cédulas, RUT completo, estados bancarios o datos personales **NO DEBEN** subirse a Git (ni siquiera a este repositorio privado). Deben guardarse en la carpeta cifrada del **Drive Corporativo Legal** y registrarse en la tabla de control inferior con su ubicación y fecha de vencimiento. En este repositorio solo se almacenan **índices, checklists y plantillas sin datos personales**.

---

## 1. Estructura de Carpetas Legales

| Carpeta | Qué se clasifica aquí |
| :--- | :--- |
| `constitucion/` | Registro mercantil, Cámara de Comercio, estatutos, poderes y actas societarias |
| `tributario/` | RUT (`NIT 1019606600-1`), resoluciones de facturación DIAN, declaraciones IVA/Renta/ICA |
| `contratos-clientes/` | Contratos marco de prestación de servicios (`[DAGROBI]` y `[STATSFIRMCO]`), órdenes de servicio, NDAs y actas de entrega |
| `contratos-laborales/` | Contratos laborales / prestación de servicios del equipo, acuerdos de confidencialidad y cesión de PI |
| `propiedad-intelectual/` | Registro de marcas (`DagroBI`, `StatsFirmCo`), derechos de autor de software (`AgroStatsApp`), licencias open-source |
| `proteccion-datos/` | Política pública de tratamiento de datos (Ley 1581), avisos de privacidad, autorizaciones y registro de PQRs ARCO |
| `licencias/` | Contratos y facturas de licencias SaaS/Cloud (Google Cloud, Databricks, dominios, correo corporativo, Atlassian) |
| `plantillas/` | Modelos base reutilizables (checklists de contratación, NDA base, acta de entrega) |

---

## 2. Registro Maestro de Vigencias y Renovaciones

| ID | Categoría | Documento | Unidad | Estado | Vigencia / Renovación | Responsable | Ubicación en Drive Privado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `LEG-001` | Tributario | RUT Oficial (`NIT 1019606600-1`) | Ambas | Activo | Revisión anual | `HR-FIN` | `Drive/Legal/Tributario/RUT_1019606600-1.pdf` |
| `LEG-002` | Tributario | Habilitación / Resolución Facturación Electrónica DIAN | Ambas | Pendiente | Según resolución DIAN | `HR-FIN` | `Drive/Legal/Tributario/Resolucion_DIAN.pdf` |
| `LEG-003` | Constitución | Certificado Cámara de Comercio / Registro Mercantil | Ambas | Activo | Renovación anual (Marzo) | `DIR` | `Drive/Legal/Constitucion/Camara_Comercio.pdf` |
| `LEG-004` | Protección Datos | Política de Privacidad Web (`dagrobi.com` y `/statsfirmco`) | Ambas | Borrador | Revisión legal + anual | `DS` / `HR-FIN` | `Drive/Legal/Proteccion_Datos/` |
| `LEG-005` | Propiedad Intelectual | Registro de marcas `DagroBI` y `StatsFirmCo` (SIC) | Ambas | Planificado | 10 años desde concesión | `DIR` | `Drive/Legal/PI/` |
| `LEG-006` | Licencias | Dominio `dagrobi.com` y certificados TLS | Ambas | Activo | Renovación anual | `DO` | `Drive/Legal/Licencias/Dominio_dagrobi.pdf` |
| `LEG-007` | Licencias | Google Cloud Run / Cloud SQL / Databricks | Ambas | Activo | Facturación mensual | `DO` / `HR-FIN` | `Drive/Legal/Licencias/Cloud/` |

---

## 3. Reglas de Revisión Legal
1. `HR-FIN` **DEBE** revisar esta tabla el primer lunes de cada mes para detectar renovaciones a menos de 30 días.
2. Todo contrato B2B nuevo de **DagroBI** o **StatsFirmCo** **DEBE** pasar por el checklist de [plantillas/checklist-contrato-b2b.md](plantillas/checklist-contrato-b2b.md) antes de la firma de `DIR`.
3. Toda plantilla o texto legal redactado internamente tiene carácter de **borrador operativo** y **DEBE** ser revisado por un abogado antes de su suscripción con terceros.
