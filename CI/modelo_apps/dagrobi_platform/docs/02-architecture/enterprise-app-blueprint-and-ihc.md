# Blueprint de Plataforma Modelo Empresarial e IHC (v4.5.0)

**Proyecto**: DagroBI · Plataforma Modelo Adaptable de BI, Ciencia de Datos e Ingeniería de Software  
**Fecha**: 2026-12-14  
**Fase PDCO**: `PLAN → DEVELOPMENT → CONTROL`  
**Skill activa**: `02-architecture` / `03-development`  
**Estándares**: SWEBOK, DAMA-DMBOK 2, ISO/IEC 25010, ISO 9241-110 (IHC), WCAG 2.1 AA, Heurísticas de Nielsen, SOLID

---

## 1. Propósito como Aplicación Modelo Empresarial

Esta plataforma está diseñada como **plantilla arquitectónica blanca (white-label)** para instanciar nuevas aplicaciones empresariales sin reescribir infraestructura, seguridad ni frontend:

1. **Nace como aplicación abstracta (`platform_stage="abstract"`)**: cada cliente define su propia marca (`app_title`, `tagline`, logo SVG/PNG sanitizado, paleta de colores, tema) y sus módulos propios (`custom_modules`).
2. **Evoluciona de forma progresiva**:
   - `abstract` → espacio limpio con identidad y módulos propios.
   - `bi` → activa áreas de negocio (`finanzas`, `contabilidad`, `talento_humano`), catálogo determinístico de KPIs, validación DAMA-BOK y reportes ejecutivos PDF/HTML.
   - `data_science` → activa el Laboratorio Abstracto de Ciencia de Datos (EDA + regresión, clasificación, clustering y pronóstico sobre cualquier CSV/XLSX).
   - `full` → suite unificada BI + Ciencia de Datos con promoción directa de modelos al tablero Streamlit.

---

## 2. Arquitectura de 3 Superficies Desacopladas (Hexagonal + Gateway)

```mermaid
graph TB
    subgraph "Superficies Front + IHC (Design System Unificado)"
        PORTAL["Portal Corporativo (HTML/CSS/JS)\nRegistro, Login y Lanzador"]
        STUDIO["Centro de Control (Gradio · /bi/studio/)\nSidebar SaaS 5 Pasos + Lab DS"]
        DASH["Tableros Ejecutivos (Streamlit · /bi/dash/)\nRender puro desde DashboardSpec"]
    end

    NGINX["Nginx Reverse Proxy\nauth_request + SSE + CSP"]

    subgraph "Backend API (FastAPI)"
        API_AUTH["Session & RBAC Gateway\nCookie HttpOnly + JWT"]
        API_ING["Ingestion & Branding Router\n/bi/branding · /bi/specs · /bi/sources"]
        API_BI["Analytics Router\n/bi/kpis · /bi/dashboard/spec · /bi/reports"]
        API_DS["Data Science Lab Router\n/bi/ds/eda · /bi/ds/experiment"]
    end

    subgraph "Núcleo Hexagonal Puro (src/bi_empresarial)"
        DOM["Domain & ClientSpec\nBrandingConfig · CustomModuleSpec · Reglas"]
        KPI["KPI Engine & Catalog\nCálculo determinista Decimal"]
        DSLAB["DataScienceLabService\nEDA + Sklearn/SciPy (cero datos ficticios)"]
        GEN["DashboardGenerator\nContrato DashboardSpec + SpecPatch"]
    end

    subgraph "Infraestructura Aislada por Tenant"
        PG[("PostgreSQL 16 + RLS\nFORCE ROW LEVEL SECURITY")]
        REDIS[("Redis + TenantScopedCache")]
    end

    PORTAL --> NGINX
    STUDIO --> NGINX
    DASH --> NGINX
    NGINX --> API_AUTH
    NGINX --> STUDIO
    NGINX --> DASH
    STUDIO -. HTTP API .-> API_ING
    STUDIO -. HTTP API .-> API_DS
    DASH -. HTTP API .-> API_BI
    API_ING --> DOM
    API_BI --> KPI
    API_BI --> GEN
    API_DS --> DSLAB
    API_ING --> PG
    API_BI --> REDIS
```

---

## 3. Estándar IHC (Interacción Humano-Computador) y Sistema de Diseño

Las tres superficies (`app/portal`, `src/bi_studio`, `src/bi_dash`) comparten un único sistema de diseño claro, limpio y accesible (**WCAG 2.1 AA**):

### Tokens Visuales Base
| Token | Valor | Uso |
|---|---|---|
| `--bg` | `#F8FAFC` | Fondo general suave (reduce fatiga visual) |
| `--surface` | `#FFFFFF` | Tarjetas, sidebar y canvas principal |
| `--text` | `#0F172A` | Texto primario (contraste > 15:1 sobre blanco) |
| `--muted` | `#475569` | Texto secundario y descripciones (contraste > 7:1) |
| `--border` | `#E2E8F0` | Separación sutil de tarjetas sin ruido visual |
| `--brand-primary` | `#0B6B4F` (dinámico por cliente) | Acción primaria, foco y acento de marca |

### Mapeo de las 10 Heurísticas de Jakob Nielsen e ISO 9241-110
| Heurística | Implementación concreta en la app |
|---|---|
| **1. Visibilidad del estado** | Barra de progreso (`Progreso guiado · X / 5`) en sidebar + badge de etapa (`App Abstracta`, `BI`, `DS`, `Suite`) + feedback inmediato al guardar. |
| **2. Relación con el mundo real** | Lenguaje de negocio claro (*"Identidad y Marca"*, *"Tu Negocio"*, *"Tus Datos"*) sin jerga interna expuesta. |
| **3. Control y libertad** | Navegación bidireccional en sidebar + botones `← Anterior` / `Siguiente →` + atajo para saltar directo al Laboratorio DS. |
| **4. Consistencia y estándares** | Misma paleta, tipografía, radios (`8px`–`14px`), botones primarios/secundarios y estructura de tarjeta en Portal, Gradio y Streamlit. |
| **5. Prevención de errores** | Validación Pydantic v2, sanitización anti-XSS en logos SVG, validación de tamaño y mensajes claros antes de ejecutar sin archivo. |
| **6. Reconocimiento antes que recuerdo** | Casillas visibles para KPIs y áreas; en Laboratorio DS, al ejecutar EDA se llenan automáticamente los desplegables de columnas reales del archivo. |
| **7. Flexibilidad y eficiencia** | Controles esenciales visibles de entrada; ajustes avanzados (colores extra, módulos propios, hiperparámetros ML, chat) en `gr.Accordion(..., open=False)`. |
| **8. Diseño estético y minimalista** | Layout SaaS de 2 columnas (sidebar + una sola vista enfocada), eliminando cajas grises anidadas y barras de pestañas saturadas. |
| **9. Recuperación de errores** | Mensajes accionables con causa y paso siguiente; en DS, `status="insufficient_data"` explica cuántos registros faltan sin fabricar cifras. |
| **10. Ayuda contextual** | Tarjeta verde de orientación en la barra lateral que cambia automáticamente según el paso activo. |

---

## 4. Validación SOLID del Módulo UI / Plataforma Modelo

- **S (Single Responsibility)**: `src/bi_studio/app.py` encapsula el controlador puro (`StudioController`) y formateadores; `src/bi_studio/ui_blocks.py` encapsula exclusivamente la composición visual Gradio; `src/bi_empresarial/insights/data_science_lab.py` encapsula EDA/ML puro.
- **O (Open/Closed)**: Nuevos clientes y módulos se configuran declarativamente vía `ClientSpec` / `manifest.yaml` / `CustomModuleSpec` sin modificar el motor.
- **L (Liskov Substitution)**: `InMemoryBiRepository` y `SqlAlchemyBiRepository` cumplen `BiRepositoryProtocol` de forma intercambiable.
- **I (Interface Segregation)**: `BiStudioApiClient` y `BiDashApiClient` exponen únicamente las operaciones HTTP de su rol.
- **D (Dependency Inversion)**: `bi-studio` y `bi-dash` nunca importan ORM ni acceden a PostgreSQL; consumen contratos REST JSON desde FastAPI.

---

## 5. Cómo instanciar una nueva aplicación empresarial desde este modelo

1. **Vía interfaz visual (sin código)**:
   - Inicia sesión en `/login` → entra a `/bi/studio/` → **Paso 1 (`Identidad y Marca`)** → configura nombre, logo, colores, etapa y módulos propios → guarda y abre `/bi/dash/`.
2. **Vía manifiesto declarativo (DevOps / Multi-cliente)**:
   - Copia `examples/comercializadora_xyz/manifest.yaml`, ajusta `tenant`, `empresa`, `branding`, `platform_stage` y `custom_modules`.
   - Ejecuta `python scripts/new_tenant.py --manifest <tu_archivo.yaml>` para aprovisionar el cliente y su configuración Nginx.
