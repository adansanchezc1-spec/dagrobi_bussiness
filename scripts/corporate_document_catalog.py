"""Corporate document types, brands and business phase requirements."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND_DIR = ROOT / "Base" / "social_networks" / "brand_assets"
BRANDS = {
    "STATSOLBI": ("StatsolBI", "statsolbi-kit-isotipo.png"),
    "DAGROBI": ("DagroBI", "dagrobi-logo-official.png"),
}


def brand_keys(value: str) -> tuple[str, ...]:
    normalized = str(value).upper().replace(" ", "")
    keys = tuple(key for key in BRANDS if key in normalized)
    if not keys:
        raise ValueError("Seleccione DagroBI, StatsolBI o ambas unidades.")
    return keys


def brand_label(value: str) -> str:
    return " & ".join(BRANDS[key][0] for key in brand_keys(value))


def brand_logos(value: str) -> tuple[Path, ...]:
    paths = tuple(BRAND_DIR / BRANDS[key][1] for key in brand_keys(value))
    for path in paths:
        if not path.is_file():
            raise ValueError(f"Falta el activo de marca {path.name}.")
    return paths


DOCUMENTS = {
    "RRHH & Intern Hub": [
        "Contrato de personal", "Manual de funciones", "Evaluación de trabajo",
        "Trazabilidad y recomendaciones", "Acta de problemas", "Acta de inicio de funciones",
    ],
    "Área Técnica": [
        "Project Charter", "SLA", "Ficha de calidad del servicio", "Planificación de sprint",
        "Ficha de requerimientos", "Control de desarrollo", "Pruebas", "Ficha de resolución",
    ],
    "Área Financiera": [
        "Factura", "P&G", "Prestación de servicios", "Acta de mantenimiento",
        "Soportes", "Acta de compromisos", "Orden de facturación",
    ],
    "Cliente": [
        "Acta de reunión", "Acta de proceso", "Tratamiento de datos", "Desarrollo",
        "Ficha estética", "Remisión de cliente", "Acta de aceptación",
    ],
}

PHASE_REQUIREMENTS = {
    "captacion": ("registro_cliente",),
    "remision": ("ficha_estetica", "remision_cliente"),
    "contratacion": ("contrato_servicio", "orden_servicio"),
    "planeacion": ("project_charter", "requerimientos", "plan_desarrollo"),
    "desarrollo": ("plan_sprint", "control_desarrollo"),
    "entrega": ("pruebas", "ficha_calidad", "acta_aceptacion"),
    "operacion": ("sla", "registro_soporte"),
}

# Each field is a prompt for the document owner, never an invented fact.
DOCUMENT_FIELDS = {
    "registro_cliente": ("Cliente", "Necesidad", "Contacto responsable"),
    "ficha_estetica": ("Identidad visual", "Referencias aprobadas", "Criterios de presentación"),
    "remision_cliente": ("Necesidad del cliente", "Servicio remitido", "Responsables"),
    "contrato_servicio": ("Objeto contractual", "Alcance acordado", "Condiciones económicas", "Terceros"),
    "orden_servicio": ("Objeto", "Entregables", "Criterios de aceptación"),
    "project_charter": ("Propósito", "Alcance y exclusiones", "Objetivos", "Gobierno", "Riesgos"),
    "requerimientos": ("Necesidades", "Requisitos funcionales", "Criterios de aceptación"),
    "plan_desarrollo": ("Fases", "Entregables", "Responsables y fechas"),
    "plan_servicio": ("Objetivos", "Actividades", "Entregables", "Responsables y fechas"),
    "control_servicio": ("Avance", "Evidencias", "Observaciones", "Próximos pasos"),
    "plan_sprint": ("Objetivo del sprint", "Trabajo previsto", "Criterios de aceptación"),
    "control_desarrollo": ("Avance", "Evidencias", "Bloqueos y próximos pasos"),
    "pruebas": ("Casos de prueba", "Resultados", "Evidencias"),
    "ficha_calidad": ("Criterios de calidad", "Resultados", "Observaciones"),
    "acta_aceptacion": ("Entregables", "Observaciones", "Decisión del cliente"),
    "sla": ("Servicios cubiertos", "Niveles de servicio", "Condiciones económicas", "Terceros"),
    "registro_soporte": ("Solicitud", "Prioridad", "Responsable"),
    "soporte": ("Solicitud", "Diagnóstico", "Resolución", "Confirmación comercial"),
    "personal": ("Funciones", "Unidad", "Responsable", "Vigencia"),
    "producto": ("Producto", "Responsable", "Versión", "Calidad de soporte"),
    "asignacion": ("Persona", "Funciones", "Periodo", "Aprobación"),
    "evaluacion": ("Criterios", "Resultados", "Recomendaciones"),
    "acta_reunion": ("Participantes", "Temas", "Acuerdos", "Compromisos"),
    "acta_proceso": ("Proceso", "Alcance", "Responsables", "Acuerdos"),
    "tratamiento_datos": ("Finalidad", "Responsable del tratamiento", "Alcance", "Revisión jurídica"),
    "contrato_personal": ("Partes", "Objeto", "Funciones", "Vigencia", "Revisión jurídica"),
    "manual_funciones": ("Cargo", "Funciones", "Dependencia", "Criterios de desempeño"),
    "acta_inicio": ("Persona", "Funciones", "Fecha de inicio", "Responsable"),
    "acta_problemas": ("Situación", "Acciones", "Responsables", "Seguimiento"),
    "trazabilidad": ("Actividad", "Evidencias", "Recomendaciones"),
    "acta_mantenimiento": ("Servicio", "Intervención", "Resultado", "Aceptación"),
    "acta_compromisos": ("Compromisos", "Responsables", "Fechas"),
    "prestacion_servicios": ("Objeto", "Periodo", "Entregables", "Conformidad"),
    "pg": ("Periodo", "Ingresos", "Costos y gastos", "Resultado validado"),
    "registro_factura": ("Referencia de factura emitida", "Emisor", "Periodo", "Estado contable"),
}

DOCUMENT_GROUPS = {
    "RRHH & Intern Hub": ("personal", "contrato_personal", "manual_funciones", "acta_inicio",
                         "evaluacion", "trazabilidad", "acta_problemas", "asignacion"),
    "Área Técnica": ("project_charter", "sla", "ficha_calidad", "plan_sprint", "requerimientos",
                     "plan_desarrollo", "control_desarrollo", "plan_servicio", "control_servicio",
                     "pruebas", "soporte", "producto", "registro_soporte"),
    "Área Financiera": ("registro_factura", "pg", "prestacion_servicios", "acta_mantenimiento", "acta_compromisos"),
    "Cliente": ("registro_cliente", "acta_reunion", "acta_proceso", "tratamiento_datos", "acta_aceptacion",
                "ficha_estetica", "remision_cliente", "contrato_servicio", "orden_servicio"),
}

DOCUMENT_TITLES = {
    "project_charter": "Project Charter", "sla": "Acuerdo de nivel de servicio (SLA)",
    "ficha_calidad": "Ficha de calidad del servicio", "plan_sprint": "Planificación de sprint",
    "requerimientos": "Ficha técnica de requerimientos", "control_desarrollo": "Control de desarrollo",
    "plan_desarrollo": "Plan de desarrollo", "plan_servicio": "Plan de servicio",
    "control_servicio": "Control del servicio", "contrato_servicio": "Contrato por servicio",
    "orden_servicio": "Orden de servicio", "contrato_personal": "Contrato de personal",
    "manual_funciones": "Manual de funciones", "acta_inicio": "Acta de inicio de funciones",
    "acta_problemas": "Acta de problemas", "trazabilidad": "Trazabilidad y recomendaciones",
    "acta_proceso": "Acta de proceso", "acta_reunion": "Acta de reunión",
    "tratamiento_datos": "Tratamiento de datos", "acta_aceptacion": "Acta de aceptación",
    "ficha_estetica": "Ficha estética", "remision_cliente": "Remisión de cliente",
    "acta_mantenimiento": "Acta de mantenimiento", "acta_compromisos": "Acta de compromisos",
    "prestacion_servicios": "Prestación de servicios", "pg": "Pérdidas y ganancias",
    "registro_factura": "Registro de factura emitida", "registro_soporte": "Registro de soporte",
}


def document_group(kind):
    return next((group for group, kinds in DOCUMENT_GROUPS.items() if kind in kinds), "Cliente")


def phase_requirements(service_type):
    if service_type != "empresarial":
        return PHASE_REQUIREMENTS
    return {**PHASE_REQUIREMENTS,
            "planeacion": ("acta_proceso", "requerimientos", "plan_servicio"),
            "desarrollo": ("plan_servicio", "control_servicio"),
            "entrega": ("ficha_calidad", "acta_aceptacion")}
