# Flujo BPMN Simplificado — Onboarding, Ingesta, Mapeo y Tablero (`bi-studio` → `bi-dash`)

```mermaid
flowchart TD
    START([Inicio: YAML Manifest CLI o Portal /login]) --> AUTH{¿Sesión / Cookie dagrobi_bi<br/>o CLI new_tenant.py?}
    AUTH -->|No| LOGIN[Portal /login → POST /api/v1/bi/session]
    LOGIN --> AUTH
    AUTH -->|Sí| SPEC[1. Crear / versionar ClientSpec desde YAML o Estudio Gradio]
    SPEC --> BRAND[2. Aplicar branding: color_principal + logo SVG validado + subdominio]
    BRAND --> SRC{3. Cargar datos}
    SRC -->|CSV / XLSX| SEC[Validar tamaño, ZIP, sin macros y neutralizar fórmulas]
    SRC -->|BD Solo Lectura| SQL[Cifrar DSN Fernet + SELECT READ ONLY con timeout]
    SEC --> MAP[4. Perfilado + ColumnMappingAgent<br/>confianza 0-1 y detección PII]
    SQL --> MAP
    MAP --> HUMAN[5. Confirmación humana si confianza < 0.75 o PII]
    HUMAN --> QUAL[6. Validación DAMA-BOK, fechas y cuadre contable]
    QUAL -->|blocked=true| SRC
    QUAL -->|ok/warning| STORE[7. Seudonimizar PII HMAC y guardar en bi.canonical_records RLS]
    STORE --> KPI[8. KPIEngine determinístico + Insights SciPy/Ridge + Privacidad n >= 5]
    KPI --> DASH[9. Generar DashboardSpec JSON y renderizar en bi-dash Streamlit]
    DASH --> PATCH[10. Personalización declarativa vía SpecPatch validado con Pydantic v2]
    PATCH --> END([Fin · Tenant Operativo])
```
