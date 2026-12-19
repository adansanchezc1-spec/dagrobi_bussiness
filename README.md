# DagroBI & StatsFirmCo — Gobierno, Enlaces Oficiales y Operación

**NIT Oficial:** `1019606600-1`  
Punto único de acceso, operación y documentación de **DagroBI** y su subempresa **StatsFirmCo**.

---

## Enlaces principales

| Herramienta | Unidad | Enlace | Para qué sirve | Acceso |
| :--- | :--- | :--- | :--- | :--- |
| **Sitio web DagroBI** | `[DAGROBI]` | https://dagrobi.com | Página corporativa y captura de solicitudes B2B | Público |
| **Sitio web StatsFirmCo** | `[STATSFIRMCO]` | https://dagrobi.com/statsfirmco | Subempresa de consultoría, procesos, ciencia de datos y software | Público |
| **AgroStats** | `[DAGROBI]` | https://dagrobi.com/agrostats | Plataforma analítica AgroStats | Según cuenta |
| **Portal interno de trabajo** | Ambas | https://dagrobi.com/admin/ *(servicio independiente `portal/` en Cloud Run)* | Enlaces, BPMN por rol, políticas, agentes Markdown y documentación legal | Privado (login JWT DagroBI) |
| **CRM** | Ambas | https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues | Cuentas, leads, actividades y soporte (GitHub Issues) | Privado (GitHub) |
| **Nuevo registro CRM** | Ambas | https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues/new/choose | Formularios estructurados (Account, Deal, Activity, Support) | Privado (GitHub) |
| **Jira** | Ambas | https://dagrobi.atlassian.net | Tickets técnicos y de onboarding (proyecto `CRM`) | Privado (Atlassian) |
| **Contabilidad y facturación** | Ambas | https://adansanchezc1-spec.github.io/dagrobi-accounting/ | Facturación `[DAGROBI]` y `[STATSFIRMCO]` (S1–S6 + servicios propios), PUC y Estados Financieros | Login PBKDF2 |

---

## Contenido del repositorio

| Ruta | Propósito |
| :--- | :--- |
| `portal/` | Portal interno de trabajo unificado (`/admin/`), `Dockerfile`, `nginx.conf` y `cloudbuild.admin.yaml` para Google Cloud Run |
| `agents/` | 10 agentes estandarizados en Markdown para los 8 roles y operaciones transversales |
| `Base/docs/08-processes/` | Diagramas BPMN 2.0 por tipo de proceso (Estratégicos, Misionales, Apoyo), por rol y archivo `.bpmn` XML |
| `Base/docs/09-policies/` | Políticas corporativas obligatorias (`POL-01` a `POL-08`) en Markdown |
| `Base/docs/10-legal/` | Índice maestro de vigencias legales (`INDEX.md`) y plantillas de contratación B2B |
| `Base/prices/` | Tarifario vigente (`S1–S5` al 50% + `S6` Ingeniería de Software) |
| `HR_FIN/accounting-suite/` | Suite contable PUC y facturación B2B con SQLite 3 WASM + IndexedDB |
| `.github/` | Formularios del CRM, workflows de sincronización Jira y Quality Gates CI |
| `CI/modelo_apps/dagrobi_platform/` | Plataforma tecnológica de analítica, BI, identidad y soluciones empresariales |
| `scripts/` y `tests/` | Adaptador Jira Cloud (`jira_sync.py`), setup del Project v2 y pruebas unitarias |

---

## Repositorios oficiales

| Repositorio | Enlace | Visibilidad |
| :--- | :--- | :--- |
| Documentación corporativa, CRM, portal y scripts | https://github.com/adansanchezc1-spec/dagrobi_bussiness | Privado |
| Código estático de contabilidad (GitHub Pages) | https://github.com/adansanchezc1-spec/dagrobi-accounting | Público *(sin datos privados)* |
| Aplicación AgroStats | https://github.com/adansanchezc1-spec/AgroStatsApp | Privado |

---

## Pruebas y despliegues rápidos

```powershell
# Pruebas del adaptador Jira
python -m unittest discover -s tests -v

# Pruebas de la suite contable (NIT 1019606600-1, S1-S6, partida doble, PBKDF2)
node --test HR_FIN/accounting-suite/tests/domain.test.mjs

# Desplegar Portal Interno independiente en Google Cloud Run (servicio dagrobi-admin)
gcloud builds submit --config portal/cloudbuild.admin.yaml --project dagrobi
```

## Seguridad
- No guardar contraseñas, API tokens ni PDFs con datos personales (Ley 1581) en archivos versionados en Git.
- Mantener los secretos únicamente en Google Secret Manager o GitHub Actions Secrets.
