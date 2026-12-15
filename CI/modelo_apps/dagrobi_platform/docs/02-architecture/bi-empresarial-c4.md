# Arquitectura C4 — Plataforma DagroBI Adaptable

**Fase PDCO**: `OPERATIONS` · **ADRs**: `ADR-008` a `ADR-013` · **Versión**: `4.3.0`

## Nivel 1 — Diagrama de Contexto

```mermaid
flowchart LR
    U(["Usuario Empresa<br/>(owner / rrhh / analyst / viewer)"])
    OPS(["Operador SaaS<br/>(scripts/new_tenant.py + YAML)"])
    EXT_DB[("BD Cliente Solo Lectura<br/>PostgreSQL / MySQL")]
    GEM["Gemini API<br/>(solo metadatos sanitizados)"]

    SYS["DagroBI · Plataforma Adaptable de BI y Ciencia de Datos<br/>(Portal, Estudio Gradio, Tablero Streamlit, API FastAPI)"]

    U -->|HTTPS: /login, /bi/studio/, /bi/dash/| SYS
    OPS -->|CLI un comando: Manifiesto YAML + Branding| SYS
    SYS -->|SELECT READ ONLY + timeout| EXT_DB
    SYS -->|Solo nombres de columna y tipos| GEM
```

## Nivel 2 — Diagrama de Contenedores

```mermaid
flowchart TB
    WEB["web (Nginx 1.27 · app/portal/)<br/>/_bi_auth · CSP · HSTS/Headers · límites 25 MB"]
    STUDIO["bi-studio (Gradio · puerto interno 7860)<br/>Ficha, Ingesta, Mapeo y Calidad"]
    DASH["bi-dash (Streamlit · puerto interno 8501)<br/>Render declarativo de DashboardSpec"]
    API["api (FastAPI · src/api + src/bi_empresarial)<br/>Auth JWT/Cookie · Ingesta · KPIEngine · Insights · HR RBAC"]
    PG[("PostgreSQL 16<br/>identity.* + bi.* con FORCE RLS y rol bi_app")]
    RD[("Redis 7<br/>Sesiones dagrobi_bi + TenantScopedCache")]

    WEB -->|auth_request /_bi_auth| API
    WEB -->|HTTP/WS + X-BI-*| STUDIO
    WEB -->|HTTP/WS + X-BI-*| DASH
    STUDIO -->|HTTP + cookie dagrobi_bi| API
    DASH -->|HTTP + cookie dagrobi_bi| API
    API -->|SET LOCAL app.tenant_id| PG
    API --> RD
```

## Capas Hexagonales de `src/bi_empresarial/`

| Capa | Paquete | Responsabilidad |
|---|---|---|
| **Domain** | `domain/` | Contratos Pydantic v2 (`ClientSpec`, `TenantManifest`, `MappingSpec`, `DataQualityReport`), puertos, esquema canónico e invariantes contables y k-anonimato (`n >= 5`). |
| **Catalog** | `catalog/` | Catálogo YAML versionado (`kpis_v1.yaml`) con 31 KPIs por dominio y perfil. |
| **Ingestion** | `ingestion/` | Conectores CSV/XLSX/SQL seguros, defensa OWASP, perfilado DAMA-BOK y agente híbrido de mapeo. |
| **KPI Engine** | `kpi_engine/` | Cálculos determinísticos puros (`finanzas.py`, `contabilidad.py`, `talento_humano.py`) + `KPIEngine`. |
| **Insights** | `insights/` | Contrastes estadísticos (`SciPy`), anomalías (`IQR/MAD/IsolationForest`), proyecciones (`Ridge`) y modelo opcional de rotación calibrado por grupo (`turnover_model.py`). |
| **Dashboards** | `dashboards/` | `DashboardSpec`, `SpecPatch` declarativo y `DashboardGenerator`. |
| **Agents** | `agents/` | `DashboardCustomizationAgent` (parches declarativos desde lenguaje natural sin código ejecutable y con confirmación humana). |
| **Reporting** | `reporting/` | `ExecutiveReportRenderer` (reportes ejecutivos HTML/PDF con Matplotlib, Seaborn y trazabilidad). |
| **Adapters** | `adapters/` | Repositorios PostgreSQL RLS/InMemory, caché por tenant, cifrado Fernet y proveedor Gemini. |
