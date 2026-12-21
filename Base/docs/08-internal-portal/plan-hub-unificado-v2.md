# Plan de Arquitectura — Hub Corporativo Unificado DagroBI & StatsFirmCo (v2.0)

**Entidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Referencia Visual:** `https://dagrobi-statsfirmco-hub.lovable.app` *(Botanical Canopy + Editorial Fraunces / IBM Plex Sans / JetBrains Mono + Tailwind OKLCH + `Ctrl+K` Command Palette)*  
**Fecha:** `2026-12-21`  
**Fase PDCO:** `PLAN` (`Skill 01 — Análisis de Requerimientos` + `Skill 02 — Arquitectura y Patrones`)  
**Estado:** Pendiente de aprobación para iniciar implementación  

---

## 1. Problema y Objetivo
Actualmente las herramientas de **DagroBI** y **StatsFirmCo** operan en pestañas separadas (GitHub Issues para CRM, Atlassian para Jira, GitHub Pages para Contabilidad y `portal/` para documentación). El objetivo es evolucionar `portal/` hacia un **Centro de Mando Único** con la estética de `dagrobi-statsfirmco-hub.lovable.app` desde donde el equipo pueda:
1. **Operar Jira Cloud (`CRM`)** directamente desde dentro del portal (ver tablero, crear tareas, cambiar estados, comentar).
2. **Operar el CRM B2B (GitHub Issues)** directamente desde dentro del portal (crear Cuentas/Leads/Actividades/Soporte, avanzar etapas, enviar a Jira).
3. **Operar la Suite Contable y de Facturación** directamente desde dentro del portal (embebida en el mismo origen `/accounting/`, con botón *"Facturar este Deal"* desde el CRM).
4. **Consultar Gobierno Corporativo** (Enlaces, Mi Rol, BPMN, Políticas, Agentes, Legal, Tarifario S1–S6, Gerencia Técnica y `Ctrl+K` global) sin salir del mismo lugar y **sin tocar `AgroStatsApp`**.

---

## 2. Restricción Técnica Crítica (Por qué se requiere un BFF)
- **Jira Cloud (`dagrobi.atlassian.net`) y GitHub (`github.com`) bloquean `<iframe>`** mediante `X-Frame-Options: DENY` / `CSP frame-ancestors`.
- **Seguridad (`POL-01`):** Nunca se pueden poner `JIRA_API_TOKEN` ni `GITHUB_TOKEN` en el código JavaScript del navegador.
- **Solución Arquitectónica (Patrón BFF — Backend-for-Frontend):** Incorporar un micro-backend **Python FastAPI (`portal/bff/`)** dentro del mismo contenedor Cloud Run (`dagrobi-admin`) que mantiene los tokens únicamente en **Google Secret Manager / variables de entorno del servidor**, expone `/admin-api/crm/*` y `/admin-api/jira/*` protegidos por JWT, y sirve en el mismo origen:
  - `/` → Frontend Hub Unificado (estética `dagrobi-statsfirmco-hub.lovable.app`)
  - `/accounting/` → Suite Contable PUC (`HR_FIN/accounting-suite/public/`)
  - `/Base/` → Visor de 58 Diagramas Mermaid

---

## 3. Arquitectura de Componentes (Skill 02 — Hexagonal + BFF)

```mermaid
graph TB
    subgraph Client["Navegador del Empleado (Estética Lovable Hub OKLCH + Ctrl+K)"]
        UI["Hub SPA: Enlaces, Roles, BPMN, Políticas, Agentes, Legal, Tarifario"]
        CRM_UI["Módulo CRM Nativo (Pipeline + Formularios)"]
        JIRA_UI["Módulo Jira Nativo (Kanban + Crear/Transicionar)"]
        ACC_UI["Suite Contable Embebida (Mismo Origen /accounting/)"]
    end

    subgraph BFF["Cloud Run Independiente: dagrobi-admin (portal/bff/ — FastAPI)"]
        AUTH["AuthMiddleware (JWT + RBAC)"]
        CRM_ADAPTER["GitHubCrmAdapter (REST v3)"]
        JIRA_ADAPTER["JiraCloudAdapter (REST v3 + ADF)"]
        STATIC["Static Server (/, /accounting/, /Base/)"]
    end

    subgraph External["Sistemas Conectados (Secretos en Secret Manager)"]
        GH[("GitHub API: dagrobi_bussiness Issues")]
        JIRA[("Jira Cloud: dagrobi.atlassian.net / CRM")]
        SQLITE[("SQLite 3 WASM / Supabase Cloud")]
        AUTH_API[("DagroBI Auth API (Cloud Run)")]
    end

    UI --> STATIC
    ACC_UI --> SQLITE
    CRM_UI -->|"JWT"| AUTH
    JIRA_UI -->|"JWT"| AUTH
    AUTH --> AUTH_API
    AUTH --> CRM_ADAPTER --> GH
    AUTH --> JIRA_ADAPTER --> JIRA
    CRM_UI -.->|"postMessage: Facturar Deal"| ACC_UI
```

---

## 4. Flujo Articulado End-to-End (Sin Salir del Portal)

```mermaid
sequenceDiagram
    actor Usuario as Empleado (DA / DO / HR-FIN)
    participant Hub as Portal Hub (Lovable UI)
    participant BFF as FastAPI BFF (/admin-api)
    participant GH as GitHub CRM
    participant Jira as Jira Cloud (CRM)
    participant Acc as Contabilidad (/accounting/)

    Usuario->>Hub: 1. Crea Lead [STATSFIRMCO] S6 en módulo CRM
    Hub->>BFF: POST /admin-api/crm/issues
    BFF->>GH: Crea Issue con labels crm:lead, stage:new
    GH-->>Hub: Issue #12 visible en Pipeline del Portal

    Usuario->>Hub: 2. Marca stage:won y clic en "Enviar a Jira"
    Hub->>BFF: POST /admin-api/jira/issues
    BFF->>Jira: Crea Tarea CRM-XX y enlaza [CRM-XX] en GitHub
    Jira-->>Hub: Tarjeta CRM-XX aparece en módulo Jira del Portal

    Usuario->>Hub: 3. Clic en "Facturar este Deal"
    Hub->>Acc: Abre /accounting/ con cliente y servicios S6 precargados
    Acc-->>Usuario: Emite FE-XXXX (NIT 1019606600-1) + Asiento PUC automático
```

---

## 5. Requerimientos Funcionales y Patrones SOLID

| ID | Requerimiento | Patrón / Estándar |
| :--- | :--- | :--- |
| `RF-HUB-01` | Replicar visualmente `dagrobi-statsfirmco-hub.lovable.app`: sidebar fija `288px` (`--canopy`), topbar `64px` con `Ctrl+K` Command Palette, tipografías `Fraunces` / `IBM Plex Sans` / `JetBrains Mono`, badges OKLCH (`[DAGROBI]`, `[STATSFIRMCO]`, `Ambas`). | Design Tokens OKLCH + WCAG 2.2 AA |
| `RF-HUB-02` | Módulo **CRM en Vivo**: listar, filtrar por etapa/unidad, crear Account/Deal/Activity/Support, cambiar etapa (`stage:*`) y comentar sin salir del portal. | GoF `Adapter` (`GitHubCrmAdapter`) + DIP |
| `RF-HUB-03` | Módulo **Jira en Vivo**: tablero Kanban/Lista del proyecto `CRM`, crear `Tarea`, cambiar estado (transiciones dinámicas de Jira) y comentar desde el portal. | GoF `Adapter` (`JiraCloudAdapter`) + `Facade` |
| `RF-HUB-04` | Módulo **Contabilidad Integrada**: embeber `HR_FIN/accounting-suite/public/` en `/accounting/` (mismo origen) con enlace directo desde Deals ganados (*"Facturar Deal"*). | Same-Origin Micro-Frontend + `postMessage` |
| `RF-HUB-05` | **Seguridad Zero-Secret-Frontend**: `GITHUB_TOKEN` y `JIRA_API_TOKEN` viven solo en variables de entorno / Secret Manager del BFF; acceso protegido por sesión. | OWASP ASVS + `POL-01` |
| `RF-HUB-06` | **Articulación entre módulos**: enlace rápido Deal CRM ↔ Ticket Jira `CRM-XX` ↔ Factura `FE-XXXX`. | Separation of Concerns |

---

## 6. Plan de Ejecución por Fases

| Fase | Alcance | Verificación |
| :--- | :--- | :--- |
| **Fase A — Frontend Lovable Hub + Contabilidad Embebida** | Rediseñar `portal/` con el diseño exacto de `dagrobi-statsfirmco-hub.lovable.app` (tokens OKLCH, sidebar `288px`, topbar + `Ctrl+K` Command Palette, 11 módulos incluyendo Contabilidad embebida en vivo y vistas preparadas para CRM y Jira). | Revisión visual en `http://localhost:8095/portal/` + `node --check`. |
| **Fase B — Backend BFF Python (`portal/bff/`)** | Crear API FastAPI limpia (PEP 8 + SOLID) con `GitHubCrmAdapter`, `JiraCloudAdapter` (reutilizando la lógica ADF ya probada), servidor estático unificado (`/`, `/accounting/`, `/Base/`) y pruebas unitarias `pytest`/`unittest`. | Pruebas unitarias con mocks (`100%` pass) + prueba real local con `.env` (ignorado en Git). |
| **Fase C — Conexión CRM + Jira en Vivo + Puente "Facturar Deal"** | Conectar los módulos CRM y Jira del frontend al BFF (crear/listar/mover tarjetas en vivo) y activar el botón *"Facturar este Deal"* hacia la Suite Contable embebida. | Prueba end-to-end local creando/listando registros reales y verificando cero errores en consola. |
| **Fase D — Contenedor Unificado Cloud Run (`dagrobi-admin`)** | Actualizar `portal/Dockerfile` (Python FastAPI + Uvicorn) y `portal/cloudbuild.admin.yaml` con Secret Manager (`JIRA_API_TOKEN`, `GITHUB_TOKEN`), commit/push a `dagrobi_bussiness` y despliegue listo para `dagrobi.com/admin/`. | Build Docker + Smoke Test `/admin-api/health` HTTP 200. |
