"""Perfiles de stack por rol y relación declarativa con recetas reutilizables."""

from __future__ import annotations

from src.solutions.core.contracts import RoleCode, RoleStackProfile

FRONTEND_DESIGN_TOOLS: tuple[str, ...] = ("Figma", "ChatGPT")

_ROLE_PROFILES: tuple[RoleStackProfile, ...] = (
    RoleStackProfile(
        role_code="DIR",
        title="Director General / Managing Partner",
        purpose="Gobierno ejecutivo, seguimiento de indicadores y aprobación de portafolio.",
        frontend=("Figma", "ChatGPT", "Portal ejecutivo web"),
        backend=("CRM y gestión de cuentas", "Flujos de aprobación"),
        data_and_analytics=("Power BI", "Excel", "KPIs corporativos"),
        business_tools=("Gestión de portafolio", "Gobierno PDCO", "QG-1 a QG-5"),
        service_lines=("analytics_bi", "software_engineering"),
        recipe_ids=("instant_executive_bi", "corporate_bi_suite", "project_delivery_hub"),
    ),
    RoleStackProfile(
        role_code="DA",
        title="Director Comercial y Responsable de Cuenta",
        purpose="Calificación de oportunidades, diseño de propuestas y aceptación de servicios.",
        frontend=("Figma", "ChatGPT", "Portal B2B", "WhatsApp Business"),
        backend=("CRM", "Gestión de oportunidades y propuestas"),
        data_and_analytics=("Power BI", "Excel", "SQL de consulta"),
        business_tools=("Ventas consultivas B2B", "Gestión de cuentas", "QG-5"),
        service_lines=("analytics_bi", "data_science", "software_engineering"),
        recipe_ids=(
            "instant_executive_bi",
            "corporate_bi_suite",
            "business_forecast",
            "smart_segmentation",
            "project_delivery_hub",
        ),
    ),
    RoleStackProfile(
        role_code="PF",
        title="Consultor Senior de Procesos BPMN y FinOps",
        purpose="Modelado de procesos, análisis de costos y verificación de eficiencia.",
        frontend=("Figma", "ChatGPT", "Bizagi Modeler", "Camunda Modeler"),
        backend=("SQL", "BPMN 2.0.2", "XML BPMN-DI"),
        data_and_analytics=("Excel", "Power BI", "ABC", "FinOps"),
        business_tools=("ISO 9001", "Matrices RACI", "BPMN"),
        service_lines=(
            "data_engineering",
            "analytics_bi",
            "data_science",
            "software_engineering",
        ),
        recipe_ids=(
            "data_health_cleaner",
            "instant_executive_bi",
            "business_forecast",
            "key_drivers",
            "requirements_studio",
            "project_delivery_hub",
        ),
    ),
    RoleStackProfile(
        role_code="DS",
        title="Product Owner de Datos / Chief Data Steward",
        purpose="Gobierno, calidad, trazabilidad, autorización y privacidad de datos.",
        frontend=("Figma", "ChatGPT", "Catálogo de datos"),
        backend=("Python", "SQL", "SHA-256"),
        data_and_analytics=(
            "pandas",
            "SciPy",
            "scikit-learn",
            "PostgreSQL",
            "Databricks Unity Catalog",
        ),
        business_tools=("DAMA-DMBOK 2", "DANE DIVIPOLA", "ISO/IEC 25012", "Ley 1581"),
        service_lines=("data_engineering",),
        recipe_ids=("data_health_cleaner", "data_dictionary"),
    ),
    RoleStackProfile(
        role_code="DO",
        title="Ingeniero Líder DataOps, Lakehouse y Plataforma",
        purpose="Construcción y operación segura de API, plataforma y Lakehouse.",
        frontend=("Figma", "ChatGPT", "HTML5", "CSS3", "JavaScript ES6+"),
        backend=("Python 3.11+", "FastAPI", "SQLAlchemy", "Alembic", "PostgreSQL 16"),
        data_and_analytics=("Databricks SQL", "Unity Catalog", "Delta Lake"),
        business_tools=("Docker Compose", "Nginx", "Git", "CI/CD", "OWASP ASVS"),
        service_lines=("data_engineering", "software_engineering"),
        recipe_ids=(
            "data_health_cleaner",
            "data_dictionary",
            "requirements_studio",
            "project_delivery_hub",
        ),
    ),
    RoleStackProfile(
        role_code="CI",
        title="Científico de Datos Senior e Investigador de Operaciones",
        purpose="Modelado estadístico, aprendizaje automático y optimización auditable.",
        frontend=("Figma", "ChatGPT", "Jupyter"),
        backend=("Python 3.11+", "SQL analítico", "Agente ReAct / NLU"),
        data_and_analytics=(
            "NumPy",
            "pandas",
            "SciPy",
            "scikit-learn",
            "statsmodels",
            "HiGHS",
        ),
        business_tools=("CRISP-DM", "Series de tiempo", "Backtesting"),
        service_lines=("data_science",),
        recipe_ids=("business_forecast", "smart_segmentation", "key_drivers"),
    ),
    RoleStackProfile(
        role_code="BI",
        title="Especialista Senior en Analítica BI y UX",
        purpose="Diseño accesible de interfaces, tableros y visualizaciones de negocio.",
        frontend=("Figma", "ChatGPT", "HTML5", "CSS3 OKLCH", "JavaScript ES6+", "Plotly.js"),
        backend=("Contratos REST JSON", "Streamlit", "Gradio"),
        data_and_analytics=("Power BI", "DAX", "GeoJSON DIVIPOLA"),
        business_tools=("WCAG 2.2 AA", "ISO 9241-210", "IBCS"),
        service_lines=("analytics_bi", "software_engineering"),
        recipe_ids=("instant_executive_bi", "corporate_bi_suite", "requirements_studio"),
    ),
    RoleStackProfile(
        role_code="HR-FIN",
        title="Coordinador de Talento Humano, Finanzas, Legal y SG-SST",
        purpose="Operación de talento humano, nómina, finanzas y cumplimiento corporativo.",
        frontend=("Figma", "ChatGPT", "Portal interno de gestión"),
        backend=("Suite contable y nómina", "Flujos documentales y de aprobación"),
        data_and_analytics=("Excel", "Power BI", "Indicadores agregados"),
        business_tools=("DIAN", "PILA", "SG-SST", "Ley 1581", "ISO/IEC 27001"),
        service_lines=("analytics_bi",),
        recipe_ids=("corporate_bi_suite",),
    ),
)

_ROLE_PROFILE_BY_CODE = {profile.role_code: profile for profile in _ROLE_PROFILES}


def list_role_stacks() -> list[RoleStackProfile]:
    """Devuelve perfiles en el orden oficial del MOF."""
    return list(_ROLE_PROFILES)


def get_role_stack(role_code: RoleCode) -> RoleStackProfile:
    """Obtiene el perfil tecnológico de un rol oficial."""
    return _ROLE_PROFILE_BY_CODE[role_code]


def recipes_for_role(role_code: RoleCode) -> tuple[str, ...]:
    """Retorna los módulos reutilizables compatibles con un rol."""
    return get_role_stack(role_code).recipe_ids
