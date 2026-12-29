"""
Exhaustive Legal & Corporate Standard Template Builder (v3.0) for StatsolBI & DagroBI.

Generates 16 lawyer-grade, publication-ready JSON editable templates in:
  Base/docs/10-legal/editable_templates/

Standards enforced across all 16 templates:
  - Colombian Commercial & Civil Law (Código de Comercio, Código Civil, CGP Art. 422)
  - Electronic Commerce & Digital Signatures (Ley 527 de 1999, Decreto 2364 de 2012)
  - Comprehensive Personal Data Protection / Habeas Data (Constitución Art. 15,
    Ley 1581 de 2012, Decreto 1377 de 2013, Decreto 1074 de 2015, RNBD SIC, ARCO)
  - Intellectual Property & Trade Secrets (Ley 23 de 1982, Ley 1450 de 2011 Art. 28,
    Decisiones Andinas 351 y 486 CAN, Ley 256 de 1996)
  - AML/CFT & Anti-Corruption (SARLAFT/SAGRILAFT, Ley 1474 de 2011, Ley 1778 de 2016)
  - AI Governance & Technical Quality (ISO/IEC 42001, ISO/IEC 27001, ISO/IEC 25010, PMBOK/PDCO)
  - Exact Fiscal Rule: Valor Neto Servicios + 10% Retención en la Fuente + 1% ReteICA
    (+11% impuestos adicionados en factura); No Responsable de IVA (0%) mientras el
    beneficio neto anual sin impuestos sea <= $54.000.000 COP (Art. 437 Par. 3 E.T.).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "Base" / "docs" / "10-legal" / "editable_templates"

FISCAL_CLAUSE = (
    "Régimen Tributario, Retenciones e Impuesto sobre las Ventas (IVA): En cumplimiento del Estatuto "
    "Tributario Colombiano, el precio de facturación se compone del Valor Base Neto de los Servicios "
    "más los impuestos de retención aplicables del once por ciento (+11%), discriminados así: diez por "
    "ciento (+10%) por concepto de Retención en la Fuente a título de renta por honorarios/servicios "
    "especializados y uno por ciento (+1%) por concepto de Retención de Industria y Comercio (ReteICA) "
    "en Bogotá D.C. Respecto al Impuesto sobre las Ventas (IVA), StatsolBI & DagroBI (NIT 1019606600-1) "
    "opera bajo la calidad legal de No Responsable de IVA (tarifa 0% — $0 COP) de conformidad con el "
    "Parágrafo 3 del Artículo 437 del Estatuto Tributario mientras su beneficio neto anual antes de "
    "impuestos no exceda los cincuenta y cuatro millones de pesos ($54.000.000 COP); únicamente en el "
    "evento en que durante el año gravable se supere dicho tope legal, se adicionará el IVA del "
    "diecinueve por ciento (19%) en las facturas posteriores conforme a la normativa DIAN vigente."
)

DATA_PROTECTION_CLAUSE_CONTRACTUAL = (
    "Cumplimiento Integral de Protección de Datos Personales (Habeas Data — Ley 1581 de 2012): Las "
    "Partes declaran conocer y cumplir estrictamente el artículo 15 de la Constitución Política de "
    "Colombia, la Ley Estatutaria 1581 de 2012, el Decreto Reglamentario 1377 de 2013 y el Capítulo 25 "
    "del Decreto Único 1074 de 2015. Respecto de los datos personales de representantes legales, "
    "trabajadores, enlaces técnicos y terceros de contacto intercambiados para la celebración, "
    "facturación, ejecución y auditoría de la relación comercial, cada Parte actuará como Responsable "
    "independiente conforme a su propia Política de Tratamiento. Cuando con ocasión de los servicios "
    "técnicos, analíticos, de inteligencia de negocios o software EL CONTRATISTA deba procesar bases de "
    "datos de titularidad de EL CLIENTE, EL CLIENTE conservará la calidad de RESPONSABLE DEL TRATAMIENTO "
    "y StatsolBI & DagroBI actuará exclusivamente como ENCARGADO DEL TRATAMIENTO sujeto a las "
    "instrucciones documentadas del Responsable y al Acuerdo de Transmisión de Datos (DPA) anexo. "
    "StatsolBI & DagroBI aplicará controles técnicos y criptográficos alineados con ISO/IEC 27001 "
    "(cifrado TLS 1.2+ en tránsito, AES-256 en reposo, control de acceso basado en roles de mínimo "
    "privilegio y segregación lógica por cliente), notificará cualquier incidente confirmado de "
    "seguridad dentro de las cuarenta y ocho (48) horas siguientes a su detección, y garantiza a los "
    "Titulares el ejercicio gratuito de sus derechos de Conocer, Actualizar, Rectificar, Suprimir y "
    "Revocar la autorización (Derechos ARCO) a través del canal oficial contacto@dagrobi.com dentro de "
    "los plazos perentorios de diez (10) días hábiles para consultas y quince (15) días hábiles para "
    "reclamos previstos en los artículos 14 y 15 de la Ley 1581 de 2012."
)

SARLAFT_CLAUSE = (
    "Prevención de Lavado de Activos, Financiación del Terrorismo y Anticorrupción (SARLAFT / SAGRILAFT): "
    "Las Partes declaran bajo la gravedad de juramento que sus recursos, patrimonio, ingresos y bienes "
    "provienen exclusivamente de actividades lícitas dentro del marco legal colombiano y no tienen "
    "relación alguna con delitos de lavado de activos, financiación del terrorismo, proliferación de "
    "armas de destrucción masiva, narcotráfico, enriquecimiento ilícito, soborno transnacional ni "
    "corrupción privada o pública (Ley 1474 de 2011, Ley 1778 de 2016 y Circular Básica Jurídica de la "
    "Superintendencia de Sociedades). Ninguna de las Partes ni sus representantes legales o beneficiarios "
    "finales figura en listas restrictivas vinculantes para Colombia (ONU, OFAC, UE). La inclusión "
    "sobreviniente y confirmada en dichas listas constituirá causal de terminación unilateral inmediata "
    "y justa causa sin lugar a indemnización alguna a favor de la Parte incumplida."
)

SIGNATURE_VALIDITY_CLAUSE = (
    "Validez Jurídica de Medios Electrónicos y Firma Electrónica (Ley 527 de 1999): De conformidad con "
    "la Ley 527 de 1999, el Decreto 2364 de 2012 (compilado en el Decreto 1074 de 2015) y el artículo "
    "244 del Código General del Proceso, las Partes reconocen plena equivalencia funcional, autenticidad, "
    "integridad, fuerza obligatoria, valor probatorio y mérito ejecutivo (artículo 422 del CGP) a la "
    "suscripción del presente instrumento mediante firma autógrafa digitalizada, firma electrónica "
    "certificada, aceptación con trazabilidad criptográfica SHA-256 o intercambio desde los correos "
    "corporativos oficiales declarados por las Partes."
)


def _common_lead_vars() -> dict[str, str]:
    return {
        "fecha_emision": "",
        "codigo_contable": "",
        "unidad_negocio": "",
        "cliente_razon_social": "",
        "cliente_nit": "",
        "cliente_ciudad": "",
        "cliente_direccion": "",
        "cliente_representante": "",
        "cliente_cargo": "",
        "cliente_documento_rep": "",
        "cliente_correo": "",
        "cliente_telefono": "",
        "proyecto_nombre": "",
        "servicios_codigos": "",
        "alcance_resumen": "",
        "plazo_semanas": "",
        "valor_servicios_cop": "",
        "descuento_porcentaje": "",
        "valor_neto_cop": "",
        "retefuente_10_cop": "",
        "reteica_1_cop": "",
        "impuestos_retenciones_11_cop": "",
        "iva_cop": "",
        "valor_total_cop": "",
        "entregable_1": "",
        "entregable_2": "",
        "entregable_3": "",
    }


def _financial_breakdown_table() -> dict[str, Any]:
    return {
        "headers": ["Concepto Económico y Tributario", "Base / Regla Aplicada", "Valor (COP)"],
        "rows": [
            ["Valor Base de los Servicios Profesionales", "{{servicios_codigos}}", "{{valor_servicios_cop}}"],
            ["Descuento Comercial / Multi-Servicio", "Porcentaje aplicado: {{descuento_porcentaje}}", "Incluido en subtotal"],
            ["Subtotal Base Neta de Servicios", "Base antes de impuestos y retenciones", "{{valor_neto_cop}}"],
            ["(+) Retención en la Fuente (10%)", "Honorarios / Servicios especializados (Art. 392 E.T.)", "{{retefuente_10_cop}}"],
            ["(+) Retención de Industria y Comercio — ReteICA (1%)", "Jurisdicción Bogotá D.C. (10‰ = 1,0%)", "{{reteica_1_cop}}"],
            ["(+) Impuesto sobre las Ventas — IVA", "No Responsable de IVA (0% mientras beneficio anual <= $54M)", "{{iva_cop}}"],
            ["TOTAL A FACTURAR Y PAGAR (COP)", "Servicios + Impuestos de Ley (+11% retenciones + IVA vigente)", "{{valor_total_cop}}"],
        ],
        "col_widths_cm": [6.4, 6.99, 3.8],
        "right_align_cols": [2],
    }


def build_carta_proyecto() -> dict[str, Any]:
    return {
        "id": "carta-proyecto",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-CHARTER-2026",
        "title": "Carta de Proyecto y Acta Formal de Constitución (Project Charter B2B)",
        "subtitle": "Autorización de Inicio, Alcance Técnico PDCO, Gobernanza RACI, Presupuesto, Riesgos y Protección de Datos",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Carta de Proyecto (Charter)",
        "standards": "ISO 21500 · PMBOK 7 · SWEBOK · Código de Comercio · Ley 1581 de 2012 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": True,
        "include_signatures": True,
        "payment_reference": "{{codigo_contable}}",
        "left_party": "DIRECCIÓN DE PROYECTO — STATSOLBI & DAGROBI",
        "right_party": "PATROCINADOR AUTORIZANTE — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "1. FICHA EJECUTIVA DE IDENTIFICACIÓN Y PATROCINIO DEL PROYECTO",
                "body": (
                    "Mediante la presente Carta de Proyecto (Project Charter), StatsolBI & DagroBI (NIT 1019606600-1) "
                    "y {{cliente_razon_social}} (NIT {{cliente_nit}}) formalizan la constitución oficial, el mandato "
                    "de inicio (Kick-Off), la línea base de alcance, el gobierno técnico y las reglas jurídicas y de "
                    "protección de datos que regirán la ejecución del proyecto {{proyecto_nombre}} bajo el expediente "
                    "{{codigo_contable}}."
                ),
                "bullets": [],
                "table": {
                    "headers": ["Atributo de Gobierno", "Detalle Oficial Registrado"],
                    "rows": [
                        ["Código de Expediente / Referencia", "{{codigo_contable}}"],
                        ["Nombre Oficial del Proyecto", "{{proyecto_nombre}}"],
                        ["Unidad Ejecutora Proveedor", "{{unidad_negocio}} — StatsolBI & DagroBI (NIT 1019606600-1)"],
                        ["Cliente / Entidad Patrocinadora", "{{cliente_razon_social}} (NIT {{cliente_nit}})"],
                        ["Patrocinador / Representante Legal", "{{cliente_representante}} · Cargo: {{cliente_cargo}}"],
                        ["Domicilio y Contacto Oficial", "{{cliente_ciudad}} · {{cliente_direccion}} · {{cliente_correo}} · {{cliente_telefono}}"],
                        ["Línea de Servicios Contratada", "{{servicios_codigos}}"],
                        ["Fecha de Constitución y Plazo", "{{fecha_emision}} · Duración estimada: {{plazo_semanas}}"],
                    ],
                    "col_widths_cm": [5.8, 11.39],
                },
            },
            {
                "heading": "2. JUSTIFICACIÓN DE NEGOCIO, PROPÓSITO Y PROBLEMA A RESOLVER",
                "body": (
                    "El presente proyecto nace como resultado del cierre comercial y levantamiento diagnóstico "
                    "aprobado con {{cliente_razon_social}}, orientado a resolver de forma estructurada, medible y "
                    "escalable la siguiente necesidad operativa, analítica y/o tecnológica:\n\n"
                    "Resumen Ejecutivo del Alcance y Caso de Negocio: {{alcance_resumen}}\n\n"
                    "La intervención técnica aplica estándares internacionales de ingeniería de software (SWEBOK, "
                    "principios SOLID y arquitectura limpia), gestión de datos (DAMA-DMBOK 2) y aseguramiento de "
                    "calidad (ISO/IEC 25010), asegurando trazabilidad documental desde el diseño hasta la puesta en "
                    "producción."
                ),
                "bullets": [],
            },
            {
                "heading": "3. OBJETIVOS MEDIBLES E INDICADORES CLAVE DE ÉXITO (KPIS)",
                "body": (
                    "El éxito del proyecto {{proyecto_nombre}} se evaluará objetivamente contra el cumplimiento de "
                    "los siguientes objetivos técnicos y de negocio verificables en las pruebas de aceptación:"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Dimensión", "Objetivo Específico del Proyecto", "Indicador Verificable (KPI / Criterio)"],
                    "rows": [
                        ["Funcional y Técnica", "Completar e integrar los servicios {{servicios_codigos}} conforme a requerimientos.", "100% de entregables del alcance aprobados en pruebas UAT."],
                        ["Calidad y Arquitectura", "Garantizar código, modelos o tableros modulares, mantenibles y documentados.", "Cero defectos críticos (P1) abiertos al cierre y documentación entregada."],
                        ["Cumplimiento y Plazo", "Ejecutar el cronograma acordado dentro de la ventana de {{plazo_semanas}}.", "Cumplimiento de hitos PDCO con entrega oportuna de insumos del Cliente."],
                        ["Seguridad y Privacidad", "Asegurar confidencialidad y protección de datos bajo Ley 1581 de 2012.", "100% de accesos bajo mínimo privilegio, cifrado TLS/AES-256 y cero brechas."],
                    ],
                    "col_widths_cm": [3.6, 7.39, 6.2],
                },
            },
            {
                "heading": "4. ALCANCE TÉCNICO DETALLADO (INCLUIDO Y EXCLUSIONES) Y MARCO PDCO",
                "body": (
                    "La ejecución técnica se estructura bajo el marco metodológico PDCO (Plan -> Development -> "
                    "Control -> Operations), delimitando con precisión las actividades incluidas y las exclusiones "
                    "para prevenir desviaciones de alcance (scope creep):"
                ),
                "bullets": [
                    "Fase PLAN (Análisis y Diseño): Levantamiento detallado de reglas de negocio, validación de fuentes de datos, especificación de requerimientos y diseño de arquitectura/procesos.",
                    "Fase DEVELOPMENT (Construcción e Integración): Desarrollo iterativo de componentes de software, pipelines de datos, modelos analíticos o tableros BI incluidos en {{servicios_codigos}}.",
                    "Fase CONTROL (Aseguramiento de Calidad y UAT): Pruebas unitarias, validación funcional conjunta con usuarios clave de {{cliente_razon_social}} y remediación de hallazgos.",
                    "Fase OPERATIONS (Despliegue y Transferencia): Paso a ambiente productivo/entrega final, manual técnico-operativo, sesión de transferencia de conocimiento y Acta de Entrega.",
                    "Exclusiones Expresas: No se incluyen licencias pagas de terceros no especificadas, captura manual o digitación de datos históricos físicos, modificaciones a sistemas legados sin API/acceso documentado, ni requerimientos nuevos fuera de esta línea base (los cuales se tramitarán vía Otrosí Modificatorio).",
                ],
            },
            {
                "heading": "5. CRONOGRAMA DE FASES, HITOS Y ENTREGABLES VERIFICABLES",
                "body": (
                    "Los entregables oficiales comprometidos para {{cliente_razon_social}} durante el plazo de "
                    "{{plazo_semanas}} son los siguientes:"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Fase PDCO", "Entregable Oficial / Hito de Control", "Evidencia de Aceptación"],
                    "rows": [
                        ["1. PLAN", "Kick-Off, Carta de Proyecto firmada, Arquitectura y Plan Técnico", "Documento de diseño y acta de inicio aprobados"],
                        ["2. DEVELOPMENT", "Entregable Principal 1: {{entregable_1}}", "Demostración funcional / revisión técnica aprobada"],
                        ["3. CONTROL", "Entregable Principal 2: {{entregable_2}}", "Validación de calidad (QA / UAT) sin errores críticos"],
                        ["4. OPERATIONS", "Entregable Principal 3: {{entregable_3}} + Transferencia y Cierre", "Suscripción del Acta de Entrega y Aceptación Final"],
                    ],
                    "col_widths_cm": [3.3, 8.29, 5.6],
                },
            },
            {
                "heading": "6. GOBERNANZA DEL PROYECTO, COMITÉS Y MATRIZ DE RESPONSABILIDADES (RACI)",
                "body": (
                    "Las Partes establecen comités semanales de seguimiento de treinta (30) minutos con acta de "
                    "avances, bloqueos y compromisos. La distribución de responsabilidades se rige por la siguiente "
                    "matriz RACI (R = Responsable de ejecutar, A = Aprobador final, C = Consultado, I = Informado):"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Actividad Clave del Proyecto", "StatsolBI & DagroBI", "Patrocinador Cliente", "Equipo Técnico Cliente"],
                    "rows": [
                        ["Constitución y aprobación de Carta de Proyecto / SOW", "R", "A", "I"],
                        ["Entrega oportuna de accesos, credenciales y datos fuente", "C", "A", "R"],
                        ["Diseño arquitectónico, implementación técnica y pruebas QA", "R / A", "I", "C"],
                        ["Ejecución de pruebas de aceptación de usuario (UAT)", "C", "A", "R"],
                        ["Aprobación de controles de cambio (Otrosí) y Acta Final", "R", "A", "C"],
                    ],
                    "col_widths_cm": [7.59, 3.2, 3.2, 3.2],
                },
            },
            {
                "heading": "7. PRESUPUESTO APROBADO, ESTRUCTURA FISCAL Y FORMA DE PAGO",
                "body": (
                    "El presupuesto oficial aprobado para la ejecución del proyecto {{proyecto_nombre}} y su "
                    "desglose tributario exacto bajo las leyes de la República de Colombia se detallan a continuación:\n\n"
                    + FISCAL_CLAUSE
                ),
                "bullets": [
                    "Hito de Pago 1 — Anticipo de Inicio (50%): Exigible a la firma de la presente Carta de Proyecto, Contrato y/u Orden de Servicio como requisito habilitante del Kick-Off técnico.",
                    "Hito de Pago 2 — Saldo contra Entrega (50%): Exigible dentro de los cinco (5) días hábiles siguientes a la entrega y aceptación formal (expresa o tácita) de los entregables pactados.",
                ],
                "table": _financial_breakdown_table(),
            },
            {
                "heading": "8. SUPUESTOS CRÍTICOS, DEPENDENCIAS Y MATRIZ DE RIESGOS INICIALES",
                "body": (
                    "El cumplimiento del cronograma de {{plazo_semanas}} depende de que {{cliente_razon_social}} "
                    "provea accesos técnicos, muestras de datos y retroalimentación dentro de un máximo de tres (3) "
                    "días hábiles por solicitud. Cualquier demora en insumos desplazará proporcionalmente las fechas "
                    "de entrega sin penalidad para StatsolBI & DagroBI."
                ),
                "bullets": [],
                "table": {
                    "headers": ["Riesgo Identificado", "Impacto", "Plan de Mitigación Acordado"],
                    "rows": [
                        ["Retraso en entrega de accesos, APIs o bases de datos por el Cliente", "Alto", "Checklist técnico en Kick-Off y escalamiento a las 48h al Patrocinador."],
                        ["Calidad deficiente o inconsistencias en datos históricos fuente", "Medio", "Perfilamiento temprano en Fase PLAN y reglas explícitas de saneamiento."],
                        ["Solicitudes de funcionalidades adicionales fuera de la línea base", "Medio", "Evaluación formal de impacto en costo/tiempo mediante Otrosí Modificatorio."],
                        ["Disponibilidad limitada de usuarios clave para validación UAT", "Medio", "Agenda fija semanal y ventana de aceptación tácita de cinco (5) días hábiles."],
                    ],
                    "col_widths_cm": [6.3, 2.2, 8.69],
                },
            },
            {
                "heading": "9. PROPIEDAD INTELECTUAL, CONFIDENCIALIDAD Y CONTROL DE CAMBIOS",
                "body": (
                    "De conformidad con la Ley 23 de 1982, el artículo 28 de la Ley 1450 de 2011 y las Decisiones "
                    "Andinas 351 y 486, una vez {{cliente_razon_social}} haya pagado el cien por ciento (100%) del "
                    "valor total facturado ({{valor_total_cop}}), StatsolBI & DagroBI transfiere los derechos "
                    "patrimoniales sobre los desarrollos, reportes o artefactos construidos específicamente a la "
                    "medida bajo este proyecto, conservando StatsolBI & DagroBI la titularidad exclusiva sobre su "
                    "propiedad intelectual previa (Background IP), motores genéricos, librerías, plantillas y "
                    "metodologías, sobre los cuales otorga licencia perpetua y no exclusiva de uso interno.\n\n"
                    "Toda información técnica, financiera, estratégica o comercial intercambiada tiene carácter de "
                    "Información Confidencial y Secreto Empresarial (Art. 260 Decisión 486 CAN), obligándose ambas "
                    "Partes a mantener estricta reserva durante el proyecto y cinco (5) años adicionales."
                ),
                "bullets": [],
            },
            {
                "heading": "10. TRATAMIENTO DE DATOS PERSONALES Y SEGURIDAD DE LA INFORMACIÓN (LEY 1581 DE 2012)",
                "body": DATA_PROTECTION_CLAUSE_CONTRACTUAL,
                "bullets": [
                    "Minimización y anonimización: Para ambientes de desarrollo y pruebas técnicas se priorizarán datos sintéticos, tokenizados o anonimizados.",
                    "Revocación y limpieza post-proyecto: Finalizada la garantía técnica, los accesos temporales otorgados por el Cliente serán revocados y las copias temporales de datos personales serán suprimidas en un plazo máximo de diez (10) días hábiles.",
                ],
                "callout": {
                    "title": "GARANTÍA HABEAS DATA Y SEGURIDAD (LEY 1581 DE 2012 · ISO/IEC 27001)",
                    "body": (
                        "Ninguna base de datos personal de EL CLIENTE será comercializada, compartida con terceros "
                        "no autorizados ni utilizada para entrenar modelos públicos externos de inteligencia artificial. "
                        "Canal oficial de Derechos ARCO: contacto@dagrobi.com."
                    ),
                    "kind": "info",
                },
            },
            {
                "heading": "11. AUTORIZACIÓN FORMAL DE INICIO, ACEPTACIÓN Y FIRMA ELECTRÓNICA",
                "body": (
                    "Con la firma del presente documento, el Patrocinador de {{cliente_razon_social}} autoriza "
                    "formalmente el inicio del proyecto {{proyecto_nombre}} bajo las condiciones técnicas, "
                    "económicas, tributarias y legales aquí establecidas. Entregado cada hito final, EL CLIENTE "
                    "dispondrá de cinco (5) días hábiles para formular observaciones objetivas basadas en el alcance; "
                    "vencido dicho término sin objeción escrita motivada, los entregables se entenderán aceptados a "
                    "entera satisfacción.\n\n"
                    + SARLAFT_CLAUSE
                    + "\n\n"
                    + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": _common_lead_vars(),
    }


def build_contrato_b2b() -> dict[str, Any]:
    return {
        "id": "contrato-b2b",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-CTR-B2B-2026",
        "title": "Contrato Marco de Prestación de Servicios Profesionales B2B",
        "subtitle": "Ingeniería de Software, Analítica BI, Ciencia de Datos, Automatización e Inteligencia Artificial",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Contrato Comercial B2B",
        "standards": "Código de Comercio · Código Civil · Ley 1581 de 2012 · Ley 23 de 1982 · Decisión 486 CAN · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": True,
        "include_signatures": True,
        "payment_reference": "{{codigo_contable}}",
        "left_party": "EL CONTRATISTA — STATSOLBI & DAGROBI",
        "right_party": "EL CONTRATANTE — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "COMPARECENCIA E IDENTIFICACIÓN DE LAS PARTES CONTRATANTES",
                "body": (
                    "Entre los suscritos, de una parte STATSOLBI & DAGROBI, establecimiento y marca tecnológica "
                    "identificada tributariamente en la República de Colombia con NIT 1019606600-1, con domicilio "
                    "principal en Bogotá D.C. y correo oficial de notificaciones contacto@dagrobi.com, quien en "
                    "adelante se denominará EL CONTRATISTA; y de otra parte {{cliente_razon_social}}, identificada "
                    "con NIT/Documento {{cliente_nit}}, con domicilio en {{cliente_ciudad}} ({{cliente_direccion}}), "
                    "representada legalmente por {{cliente_representante}}, identificado(a) con documento "
                    "{{cliente_documento_rep}} en calidad de {{cliente_cargo}}, correo electrónico de notificaciones "
                    "{{cliente_correo}}, quien en adelante se denominará EL CONTRATANTE; hemos acordado celebrar el "
                    "presente CONTRATO MARCO DE PRESTACIÓN DE SERVICIOS PROFESIONALES B2B (Expediente "
                    "{{codigo_contable}}), regido por los artículos 822 y siguientes del Código de Comercio, los "
                    "artículos 1495 y siguientes del Código Civil y las cláusulas siguientes:"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Parte Contractual", "Razón Social / Nombre", "NIT / Identificación", "Domicilio y Correo Oficial"],
                    "rows": [
                        ["EL CONTRATISTA", "StatsolBI & DagroBI ({{unidad_negocio}})", "NIT 1019606600-1", "Bogotá D.C. · contacto@dagrobi.com"],
                        ["EL CONTRATANTE", "{{cliente_razon_social}}", "{{cliente_nit}}", "{{cliente_ciudad}} · {{cliente_correo}}"],
                    ],
                    "col_widths_cm": [3.4, 5.2, 3.4, 5.19],
                },
            },
            {
                "heading": "CLÁUSULA PRIMERA — OBJETO CONTRACTUAL Y NATURALEZA MERCANTIL",
                "body": (
                    "EL CONTRATISTA se obliga para con EL CONTRATANTE a prestar, de manera autónoma, independiente, "
                    "con sus propios medios técnicos, metodológicos y sin subordinación laboral alguna, los servicios "
                    "profesionales especializados de {{servicios_codigos}} para el proyecto {{proyecto_nombre}}, "
                    "cuyo alcance específico, arquitectura y entregables se detallan en la Carta de Proyecto y/o en "
                    "la Orden de Servicio (SOW) suscrita bajo la referencia {{codigo_contable}}, documentos que "
                    "forman parte integral e indivisible del presente Contrato.\n\n"
                    "Parágrafo — Exclusión de Relación Laboral: El presente contrato es de naturaleza estrictamente "
                    "comercial y civil (Art. 34 del Código Sustantivo del Trabajo). En ningún caso generará vínculo "
                    "laboral, subordinación ni solidaridad prestacional respecto del personal o aliados técnicos "
                    "empleados por EL CONTRATISTA."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SEGUNDA — ALCANCE TÉCNICO Y ENTREGABLES PRINCIPALES",
                "body": (
                    "En ejecución del objeto contractual ({{alcance_resumen}}), EL CONTRATISTA desarrollará y "
                    "entregará a EL CONTRATANTE los artefactos técnicos pactados para {{proyecto_nombre}}, "
                    "incluyendo:"
                ),
                "bullets": [
                    "Entregable 1: {{entregable_1}}",
                    "Entregable 2: {{entregable_2}}",
                    "Entregable 3: {{entregable_3}}",
                ],
            },
            {
                "heading": "CLÁUSULA TERCERA — PLAZO DE EJECUCIÓN Y VIGENCIA",
                "body": (
                    "El plazo estimado de ejecución técnica de la Orden inicial es de {{plazo_semanas}}, contados a "
                    "partir del cumplimiento concurrente de dos requisitos: (i) el pago efectivo del anticipo "
                    "pactado y (ii) la entrega completa por parte de EL CONTRATANTE de los accesos, credenciales e "
                    "insumos de información requeridos en el Kick-Off. El presente Contrato Marco tendrá una "
                    "vigencia general de doce (12) meses a partir de {{fecha_emision}}, prorrogable mediante nuevas "
                    "Órdenes de Servicio u Otrosíes firmados por ambas Partes."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA CUARTA — VALOR, IMPUESTOS ADICIONADOS Y FORMA DE PAGO",
                "body": (
                    "Como contraprestación por los servicios objeto del presente Contrato, EL CONTRATANTE pagará a "
                    "EL CONTRATISTA la suma total facturada de {{valor_total_cop}}, calculada sobre el valor neto "
                    "de los servicios ({{valor_neto_cop}}) más los impuestos de retención de ley (+10% Retención en "
                    "la Fuente y +1% ReteICA) e IVA aplicable ({{iva_cop}}).\n\n" + FISCAL_CLAUSE
                ),
                "bullets": [
                    "Cincuenta por ciento (50%) a título de anticipo irrevocable de reserva de capacidad técnica a la suscripción del Contrato / Orden de Servicio.",
                    "Cincuenta por ciento (50%) restante dentro de los cinco (5) días hábiles siguientes a la entrega y aceptación final de los entregables pactados.",
                ],
                "table": _financial_breakdown_table(),
            },
            {
                "heading": "CLÁUSULA QUINTA — FACTURACIÓN ELECTRÓNICA DIAN, RECAUDO Y MORA COMERCIAL",
                "body": (
                    "Todo pago deberá realizarse únicamente a través de los canales corporativos oficiales de "
                    "StatsolBI & DagroBI (pasarela Wompi Bancolombia o cuenta bancaria certificada a nombre del "
                    "titular del NIT 1019606600-1), indicando la referencia {{codigo_contable}}. EL CONTRATISTA "
                    "expedirá la correspondiente Factura Electrónica de Venta con validación previa de la DIAN.\n\n"
                    "En caso de retardo en el pago de cualquier suma exigible, EL CONTRATANTE reconocerá intereses "
                    "moratorios comerciales a la tasa máxima legal certificada por la Superintendencia Financiera de "
                    "Colombia (Art. 884 del Código de Comercio), quedando facultado EL CONTRATISTA para suspender "
                    "entregas, despliegues o accesos tras diez (10) días calendario de mora previa notificación escrita."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SEXTA — OBLIGACIONES ESPECIALES DE EL CONTRATISTA",
                "body": "Son obligaciones de StatsolBI & DagroBI en desarrollo del presente Contrato:",
                "bullets": [
                    "Ejecutar los servicios con diligencia profesional, rigor técnico, código limpio y apego a buenas prácticas de arquitectura de datos y software.",
                    "Cumplir el cronograma de hitos acordado, informando oportunamente cualquier bloqueo imputable a fuentes externas o insumos pendientes.",
                    "Mantener la reserva absoluta de la información confidencial y cumplir rigurosamente las medidas técnicas de protección de datos personales (Ley 1581 de 2012).",
                    "Brindar garantía técnica de estabilización durante treinta (30) días calendario posteriores a la firma del Acta de Entrega para corregir sin costo defectos de codificación reproducibles sobre el alcance original aprobado.",
                ],
            },
            {
                "heading": "CLÁUSULA SÉPTIMA — OBLIGACIONES ESPECIALES DE EL CONTRATANTE",
                "body": "Son obligaciones de {{cliente_razon_social}} como Contratante:",
                "bullets": [
                    "Pagar oportunamente las sumas pactadas conforme a los hitos y estructura tributaria estipulada en la Cláusula Cuarta.",
                    "Designar un líder funcional/técnico interlocutor con facultad de decisión y suministrar credenciales, APIs, diccionarios de datos e insumos veraces dentro de los tres (3) días hábiles siguientes a su solicitud.",
                    "Garantizar que cuenta con la titularidad, licencias y autorizaciones previas de Ley 1581 de 2012 sobre todas las bases de datos y archivos entregados a EL CONTRATISTA para la ejecución del proyecto.",
                    "Participar en las sesiones de revisión y emitir aprobación u observaciones motivadas dentro de los plazos contractuales.",
                ],
            },
            {
                "heading": "CLÁUSULA OCTAVA — PROCEDIMIENTO DE ENTREGA Y ACEPTACIÓN (EXPRESA O TÁCITA)",
                "body": (
                    "Notificada por escrito la puesta a disposición de un entregable o del cierre del proyecto, EL "
                    "CONTRATANTE contará con un término de cinco (5) días hábiles para verificar su conformidad con "
                    "los criterios técnicos pactados y suscribir el Acta de Entrega, o presentar por escrito un "
                    "listado único y detallado de desviaciones objetivas respecto del alcance contratado (las cuales "
                    "EL CONTRATISTA subsanará en un plazo razonable acordado). Si transcurridos los cinco (5) días "
                    "hábiles EL CONTRATANTE no formula objeciones técnicas fundadas o inicia el uso productivo del "
                    "entregable, este se entenderá recibido y aceptado a plena satisfacción de manera tácita, "
                    "habilitando de pleno derecho la facturación y cobro del saldo correspondiente."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA NOVENA — PROPIEDAD INTELECTUAL, DERECHOS PATRIMONIALES Y BACKGROUND IP",
                "body": (
                    "De conformidad con el artículo 20 de la Ley 23 de 1982 (modificado por el artículo 28 de la Ley "
                    "1450 de 2011) y las Decisiones Andinas 351 y 486 de la Comunidad Andina (CAN), una vez "
                    "verificado el pago efectivo del cien por ciento (100%) del valor total del proyecto "
                    "({{valor_total_cop}}), EL CONTRATISTA cede y transfiere a favor de EL CONTRATANTE los derechos "
                    "patrimoniales sobre los desarrollos específicos, scripts a la medida, configuraciones y "
                    "documentación creados exclusivamente por encargo para {{proyecto_nombre}}.\n\n"
                    "Reserva de Background IP: Permanecen bajo titularidad exclusiva de StatsolBI & DagroBI todas "
                    "sus herramientas preexistentes, motores analíticos propios, plataformas SaaS (DagroBI / "
                    "PanchaAI), conectores genéricos, librerías reutilizables, metodologías y know-how general. "
                    "Cuando algún componente de Background IP sea incorporado en un entregable, EL CONTRATISTA "
                    "otorga a EL CONTRATANTE una licencia perpetua, mundial, no exclusiva, no sublicenciable y "
                    "gratuita para utilizarlo internamente junto con el entregable contratado."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA DÉCIMA — CONFIDENCIALIDAD Y PROTECCIÓN DE SECRETOS EMPRESARIALES",
                "body": (
                    "Ambas Partes se obligan recíprocamente a guardar estricta reserva y confidencialidad sobre toda "
                    "información técnica, código fuente, arquitectura, algoritmos, bases de datos, precios, modelos "
                    "financieros, estrategias comerciales y secretos empresariales (Art. 260 de la Decisión 486 CAN "
                    "y Ley 256 de 1996) a los que tengan acceso con ocasión del presente Contrato. La Parte "
                    "Receptora solo podrá revelar dicha información a los miembros de su equipo que estrictamente "
                    "necesiten conocerla bajo acuerdos escritos de confidencialidad equivalentes. Esta obligación "
                    "permanecerá vigente durante toda la ejecución contractual y por cinco (5) años adicionales "
                    "contados desde su terminación."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA DÉCIMA PRIMERA — PROTECCIÓN Y TRATAMIENTO DE DATOS PERSONALES (LEY 1581 DE 2012)",
                "body": DATA_PROTECTION_CLAUSE_CONTRACTUAL,
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA DÉCIMA SEGUNDA — LIMITACIÓN DE RESPONSABILIDAD E INDEMNIDAD",
                "body": (
                    "Salvo en eventos de dolo o culpa grave judicialmente declarados, la responsabilidad civil "
                    "contractual y extracontractual total y acumulada de EL CONTRATISTA por cualquier reclamación "
                    "derivada del presente Contrato estará limitada hasta el cien por ciento (100%) del valor neto "
                    "efectivamente pagado por EL CONTRATANTE bajo la Orden de Servicio específica que dio origen a "
                    "la reclamación. Ninguna de las Partes será responsable por lucro cesante, pérdida de "
                    "oportunidad comercial ni daños indirectos o consecuenciales. Las recomendaciones analíticas, "
                    "estadísticas o asistidas por IA constituyen insumos técnicos de apoyo; las decisiones "
                    "comerciales, financieras o regulatorias tomadas con base en ellas son responsabilidad exclusiva "
                    "de EL CONTRATANTE."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA DÉCIMA TERCERA — PREVENCIÓN LA/FT/FPADM (SARLAFT) Y ÉTICA ANTICORRUPCIÓN",
                "body": SARLAFT_CLAUSE,
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA DÉCIMA CUARTA — TERMINACIÓN, CLÁUSULA PENAL, FUERZA MAYOR Y MÉRITO EJECUTIVO",
                "body": (
                    "El presente Contrato terminará por cumplimiento del objeto, por mutuo acuerdo escrito o "
                    "unilateralmente por incumplimiento grave no subsanado dentro de los diez (10) días hábiles "
                    "siguientes al requerimiento escrito de la Parte cumplida. En caso de incumplimiento grave "
                    "imputable a cualquiera de las Partes, la Parte incumplida pagará a la Parte cumplida, a título "
                    "de cláusula penal pecuniaria parcial y apremio (Art. 1592 C.C. y Art. 867 C.Co.), una suma "
                    "equivalente al veinte por ciento (20%) del valor de la Orden de Servicio vigente, sin perjuicio "
                    "del cobro de los servicios ya ejecutados. El presente Contrato junto con sus Órdenes de "
                    "Servicio, Actas y Facturas presta pleno mérito ejecutivo conforme al artículo 422 del Código "
                    "General del Proceso."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA DÉCIMA QUINTA — SOLUCIÓN DE CONTROVERSIAS, LEY APLICABLE Y FIRMA ELECTRÓNICA",
                "body": (
                    "El presente Contrato se rige íntegramente por las leyes de la República de Colombia y fija como "
                    "domicilio contractual la ciudad de Bogotá D.C. Toda diferencia derivada de su celebración, "
                    "interpretación, ejecución o liquidación se intentará resolver inicialmente mediante arreglo "
                    "directo entre representantes de las Partes durante quince (15) días hábiles; de no lograrse "
                    "acuerdo, se acudirá a Conciliación Extrajudicial en Derecho ante el Centro de Arbitraje y "
                    "Conciliación de la Cámara de Comercio de Bogotá y, en su defecto, a la Jurisdicción Ordinaria "
                    "Colombiana.\n\n" + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": _common_lead_vars(),
    }


def build_orden_servicio_sow() -> dict[str, Any]:
    return {
        "id": "orden-servicio-sow",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-SOW-2026",
        "title": "Orden de Servicio Específica (Statement of Work — SOW B2B)",
        "subtitle": "Especificación Vinculante de Alcance, Entregables, Cronograma, Liquidación Tributaria y Criterios UAT",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Orden de Servicio (SOW)",
        "standards": "Código de Comercio · ISO 9001:2015 · Estatuto Tributario · Ley 1581 de 2012 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": True,
        "include_signatures": True,
        "payment_reference": "{{codigo_contable}}",
        "left_party": "POR STATSOLBI & DAGROBI",
        "right_party": "APROBACIÓN SOW — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "1. IDENTIFICACIÓN DE LA ORDEN DE SERVICIO Y VINCULACIÓN CONTRACTUAL",
                "body": (
                    "La presente Orden de Servicio (Statement of Work — SOW) con código {{codigo_contable}} se "
                    "suscribe el {{fecha_emision}} entre StatsolBI & DagroBI (NIT 1019606600-1) y "
                    "{{cliente_razon_social}} (NIT {{cliente_nit}}), representada por {{cliente_representante}} "
                    "({{cliente_cargo}}), como anexo técnico y comercial vinculante del Contrato Marco de "
                    "Prestación de Servicios Profesionales B2B para ejecutar el proyecto {{proyecto_nombre}}."
                ),
                "bullets": [],
                "table": {
                    "headers": ["Parámetro de la Orden", "Valor Oficial Acordado"],
                    "rows": [
                        ["Código de Orden / Expediente", "{{codigo_contable}}"],
                        ["Cliente y NIT", "{{cliente_razon_social}} · NIT {{cliente_nit}}"],
                        ["Contacto Oficial y Ciudad", "{{cliente_representante}} ({{cliente_correo}}) · {{cliente_ciudad}}"],
                        ["Unidad Ejecutora y Servicios", "{{unidad_negocio}} · {{servicios_codigos}}"],
                        ["Proyecto y Plazo Estimado", "{{proyecto_nombre}} · {{plazo_semanas}}"],
                    ],
                    "col_widths_cm": [5.6, 11.59],
                },
            },
            {
                "heading": "2. ESPECIFICACIÓN TÉCNICA DEL ALCANCE Y REQUERIMIENTOS CUBIERTOS",
                "body": (
                    "Alcance Técnico Aprobado: {{alcance_resumen}}\n\n"
                    "StatsolBI & DagroBI ejecutará las actividades de ingeniería, modelado, configuración, pruebas "
                    "unitarias/integrales y documentación técnica estrictamente circunscritas a los servicios "
                    "{{servicios_codigos}}. Todo requerimiento adicional posterior a la firma de este SOW se "
                    "tramitará mediante solicitud formal de Control de Cambios (Otrosí)."
                ),
                "bullets": [],
            },
            {
                "heading": "3. MATRIZ DE ENTREGABLES VERIFICABLES Y CRITERIOS DE ACEPTACIÓN (UAT)",
                "body": (
                    "Se establecen como entregables obligatorios y verificables de la presente Orden de Servicio:"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Ítem", "Entregable Comprometido", "Formato / Evidencia", "Criterio Objetivo de Aceptación"],
                    "rows": [
                        ["E-01", "{{entregable_1}}", "Software / Modelo / BPMN", "Ejecución funcional verificada en sesión de revisión técnica."],
                        ["E-02", "{{entregable_2}}", "Repositorio / Tablero / API", "Cumplimiento de requerimientos aprobados sin defectos P1."],
                        ["E-03", "{{entregable_3}}", "Manual + Sesión Transferencia", "Entrega documental completa y acta de capacitación/cierre."],
                    ],
                    "col_widths_cm": [1.4, 5.99, 4.0, 5.8],
                },
            },
            {
                "heading": "4. LIQUIDACIÓN ECONÓMICA EXACTA, IMPUESTOS Y RETENCIONES",
                "body": FISCAL_CLAUSE,
                "bullets": [],
                "table": _financial_breakdown_table(),
            },
            {
                "heading": "5. CRONOGRAMA DE FACTURACIÓN, DESEMBOLSOS Y CONDICIONES DE INICIO",
                "body": (
                    "Los pagos de la presente Orden de Servicio se efectuarán conforme a los siguientes hitos:"
                ),
                "bullets": [
                    "Desembolso 1 — 50% Anticipo a la firma del presente SOW para asignación del equipo de ingeniería y apertura del entorno técnico.",
                    "Desembolso 2 — 50% Saldo final a la entrega de los ítems E-01 a E-03 y suscripción del Acta de Entrega (o vencimiento de los 5 días hábiles de revisión UAT sin objeciones técnicas motivadas).",
                    "Garantía Técnica Post-Entrega: Treinta (30) días calendario de soporte correctivo sobre defectos reproducibles imputables a la implementación dentro del alcance contratado.",
                ],
            },
            {
                "heading": "6. SEGURIDAD DE ACCESOS, CONFIDENCIALIDAD Y PROTECCIÓN DE DATOS (LEY 1581 DE 2012)",
                "body": DATA_PROTECTION_CLAUSE_CONTRACTUAL,
                "bullets": [],
            },
            {
                "heading": "7. MÉRITO EJECUTIVO Y VALIDEZ DE FIRMA ELECTRÓNICA (LEY 527 DE 1999)",
                "body": SIGNATURE_VALIDITY_CLAUSE,
                "bullets": [],
            },
        ],
        "variables": _common_lead_vars(),
    }


def build_propuesta_comercial() -> dict[str, Any]:
    return {
        "id": "propuesta-comercial",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-PROP-2026",
        "title": "Propuesta Comercial Ejecutiva y Cotización Formal B2B",
        "subtitle": "StatsolBI & DagroBI · Datos, BI, Ciencia de Datos y Software que Resuelven",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Propuesta Comercial",
        "standards": "Código de Comercio Art. 845 ss. · Estatuto Tributario Colombia · Ley 1581 de 2012 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": True,
        "include_signatures": True,
        "payment_reference": "{{codigo_contable}}",
        "left_party": "OFERTA EMITIDA POR — STATSOLBI & DAGROBI",
        "right_party": "ACEPTACIÓN DE OFERTA — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "1. DESTINATARIO, REFERENCIA Y VALIDEZ JURÍDICA DE LA OFERTA MERCANTIL",
                "body": (
                    "StatsolBI & DagroBI (NIT 1019606600-1) presenta formalmente a {{cliente_razon_social}} "
                    "(NIT {{cliente_nit}}) la siguiente Propuesta Comercial y Oferta Mercantil (Art. 845 del Código "
                    "de Comercio) bajo referencia {{codigo_contable}}, con una vigencia de treinta (30) días "
                    "calendario contados a partir de {{fecha_emision}}."
                ),
                "bullets": [],
                "table": {
                    "headers": ["Campo Comercial", "Detalle de la Cotización"],
                    "rows": [
                        ["Cliente Destinatario", "{{cliente_razon_social}} · NIT {{cliente_nit}}"],
                        ["Ejecutivo / Representante Cliente", "{{cliente_representante}} ({{cliente_cargo}}) · {{cliente_correo}}"],
                        ["Ciudad y Teléfono", "{{cliente_ciudad}} · {{cliente_telefono}}"],
                        ["Proyecto Cotizado", "{{proyecto_nombre}} (Ref. {{codigo_contable}})"],
                        ["Servicios Incluidos y Plazo", "{{servicios_codigos}} · Plazo estimado: {{plazo_semanas}}"],
                    ],
                    "col_widths_cm": [5.5, 11.69],
                },
            },
            {
                "heading": "2. DIAGNÓSTICO, SOLUCIÓN PROPUESTA Y METODOLOGÍA DE INGENIERÍA (PDCO)",
                "body": (
                    "Objetivo y Solución Técnica Propuesta: {{alcance_resumen}}\n\n"
                    "Nuestra ejecución combina ingeniería de software bajo principios SOLID/SWEBOK, gobierno de "
                    "datos DAMA-DMBOK 2 y analítica avanzada sobre arquitectura moderna en la nube, estructurada "
                    "en cuatro etapas auditables: (1) PLAN — Levantamiento y arquitectura; (2) DEVELOPMENT — "
                    "Construcción iterativa con entregas tempranas; (3) CONTROL — Pruebas automatizadas y validación "
                    "UAT con su equipo; y (4) OPERATIONS — Puesta en marcha, documentación y capacitación."
                ),
                "bullets": [
                    "Entregable Clave 1: {{entregable_1}}",
                    "Entregable Clave 2: {{entregable_2}}",
                    "Entregable Clave 3: {{entregable_3}}",
                ],
            },
            {
                "heading": "3. OFERTA ECONÓMICA DETALLADA, IMPUESTOS Y RETENCIONES DE LEY",
                "body": FISCAL_CLAUSE,
                "bullets": [
                    "Descuentos oficiales por paquetes multi-servicio (S1 a S6 en una misma orden): 2 servicios (-12%), 3 servicios (-20%), 4 servicios (-28%) y 5 a 6 servicios (-35%).",
                    "Esquema de pago proyectos S1–S6: 50% de anticipo al aceptar la oferta y 50% contra Acta de Entrega.",
                    "Suscripciones SaaS / PanchaAI: Facturación mensual anticipada dentro de los primeros cinco (5) días calendario del periodo.",
                ],
                "table": _financial_breakdown_table(),
            },
            {
                "heading": "4. PROPIEDAD INTELECTUAL, GARANTÍA TÉCNICA Y CONFIDENCIALIDAD",
                "body": (
                    "Los entregables desarrollados específicamente a la medida pasarán a titularidad patrimonial de "
                    "{{cliente_razon_social}} una vez cancelado el 100% del valor facturado, conforme al artículo 28 "
                    "de la Ley 1450 de 2011. La oferta incluye treinta (30) días calendario de garantía técnica de "
                    "estabilización sin costo adicional. Toda información compartida durante la etapa precontractual "
                    "goza de reserva confidencial bajo el artículo 260 de la Decisión Andina 486."
                ),
                "bullets": [],
            },
            {
                "heading": "5. TRATAMIENTO DE DATOS PERSONALES (LEY 1581 DE 2012) Y ACEPTACIÓN",
                "body": (
                    DATA_PROTECTION_CLAUSE_CONTRACTUAL
                    + "\n\nLa firma o aceptación escrita de la presente Propuesta perfecciona el acuerdo comercial "
                    "y habilita la emisión automática de la Carta de Proyecto, el Contrato Marco B2B, la Orden de "
                    "Servicio (SOW) y la factura de anticipo.\n\n"
                    + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": _common_lead_vars(),
    }


def build_nda_mutuo() -> dict[str, Any]:
    return {
        "id": "nda-mutuo",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-NDA-2026",
        "title": "Acuerdo Mutuo de Confidencialidad, Secreto Empresarial y No Divulgación (NDA)",
        "subtitle": "Protección Recíproca de Información Técnica, Código Fuente, Estrategia Comercial y Bases de Datos",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Acuerdo Legal (NDA)",
        "standards": "Decisión Andina 486 Art. 260 · Ley 256 de 1996 · Código de Comercio · Ley 1581 de 2012 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": False,
        "include_signatures": True,
        "left_party": "PARTE A — STATSOLBI & DAGROBI",
        "right_party": "PARTE B — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "CLÁUSULA PRIMERA — PARTES Y PROPÓSITO AUTORIZADO",
                "body": (
                    "Entre StatsolBI & DagroBI (NIT 1019606600-1), domiciliada en Bogotá D.C., y "
                    "{{cliente_razon_social}} (NIT {{cliente_nit}}), domiciliada en {{cliente_ciudad}} y "
                    "representada por {{cliente_representante}} ({{cliente_cargo}}), se celebra el presente Acuerdo "
                    "Mutuo de Confidencialidad (Ref. {{codigo_contable}}) con el único propósito autorizado de "
                    "evaluar, estructurar, negociar y/o ejecutar el proyecto {{proyecto_nombre}} ({{servicios_codigos}}). "
                    "Cualquiera de las Partes podrá actuar simultáneamente como Parte Reveladora y Parte Receptora."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SEGUNDA — DEFINICIÓN DE INFORMACIÓN CONFIDENCIAL Y SECRETO EMPRESARIAL",
                "body": (
                    "Constituye Información Confidencial y Secreto Empresarial (Art. 260 de la Decisión 486 de la "
                    "Comunidad Andina) toda información técnica, algorítmica, arquitectónica, código fuente, scripts, "
                    "modelos estadísticos o de Machine Learning, prompts empresariales, bases de datos, esquemas "
                    "relacionales, estructuras de costos, tarifas, propuestas, listados de clientes o proveedores, "
                    "credenciales y documentos operativos revelados de forma escrita, oral, visual, electrónica o en "
                    "repositorios/entornos cloud, lleve o no rótulo expreso de confidencialidad."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA TERCERA — EXCLUSIONES LEGALES",
                "body": "No se considerará Información Confidencial aquella que la Parte Receptora demuestre documentalmente que:",
                "bullets": [
                    "Era de dominio público al momento de su entrega o pasó a serlo posteriormente sin incumplimiento de este Acuerdo.",
                    "Obraba legítimamente en su poder sin deber de reserva antes de ser recibida de la Parte Reveladora.",
                    "Fue recibida lícitamente de un tercero independiente sin violación de obligaciones de confidencialidad.",
                    "Fue desarrollada de manera completamente independiente sin acceso ni referencia a la Información Confidencial.",
                ],
            },
            {
                "heading": "CLÁUSULA CUARTA — OBLIGACIONES DE RESERVA, CUSTODIA Y SEGURIDAD CRIPTOGRÁFICA",
                "body": (
                    "La Parte Receptora se obliga a: (a) emplear la Información Confidencial exclusivamente para el "
                    "Propósito Autorizado; (b) abstenerse de copiarla, publicarla, cederla, hacer ingeniería inversa "
                    "o divulgarla a terceros sin autorización previa y escrita; (c) restringir el acceso interno "
                    "bajo el principio de necesidad de saber (need-to-know) a colaboradores sujetos a acuerdos "
                    "escritos de confidencialidad equivalentes; y (d) protegerla mediante cifrado en tránsito y "
                    "reposo, autenticación robusta y controles equivalentes a ISO/IEC 27001."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA QUINTA — REQUERIMIENTO DE AUTORIDAD JUDICIAL O ADMINISTRATIVA",
                "body": (
                    "Si la Parte Receptora es legalmente requerida por orden judicial o autoridad competente para "
                    "revelar Información Confidencial, notificará por escrito de inmediato a la Parte Reveladora "
                    "(salvo prohibición legal expresa) para que esta pueda interponer las medidas de reserva "
                    "procedentes, y limitará la entrega estrictamente al fragmento legalmente exigido."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SEXTA — PROTECCIÓN DE DATOS PERSONALES CONTENIDOS EN LA INFORMACIÓN (LEY 1581 DE 2012)",
                "body": (
                    "Cuando la Información Confidencial incluya datos personales sujetos a la Ley 1581 de 2012 y al "
                    "Decreto 1377 de 2013, la Parte Receptora se obliga a tratarlos exclusivamente como Encargado "
                    "temporal para el Propósito Autorizado, prohibiéndose su almacenamiento permanente no autorizado, "
                    "comercialización, perfilamiento externo o transferencia a terceros sin cobertura legal. Los "
                    "Titulares conservan en todo momento sus Derechos ARCO ante el Responsable y en contacto@dagrobi.com."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SÉPTIMA — AUSENCIA DE CESIÓN DE PROPIEDAD INTELECTUAL Y DEVOLUCIÓN / SUPRESIÓN",
                "body": (
                    "La entrega de Información Confidencial no concede licencia, cesión ni derecho de propiedad "
                    "intelectual o industrial alguno. A solicitud escrita de la Parte Reveladora o dentro de los "
                    "diez (10) días hábiles siguientes a la terminación del proyecto, la Parte Receptora devolverá o "
                    "destruirá/suprimirá de manera segura e irreversible todas las copias físicas o digitales en su "
                    "poder, emitiendo constancia escrita de cumplimiento."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA OCTAVA — VIGENCIA, SUPERVIVENCIA (5 AÑOS), SANCIÓN E INTEGRIDAD ELECTRÓNICA",
                "body": (
                    "El presente Acuerdo rige desde {{fecha_emision}} y las obligaciones de reserva sobrevivirán por "
                    "cinco (5) años posteriores a la finalización de la relación comercial (y de manera indefinida "
                    "para secretos empresariales mientras conserven su valor competitivo conforme a la Decisión 486 "
                    "CAN). Su violación dará lugar a las acciones por competencia desleal (Ley 256 de 1996, Art. 16), "
                    "medidas cautelares e indemnización integral de perjuicios.\n\n" + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "codigo_contable": "",
            "cliente_razon_social": "",
            "cliente_nit": "",
            "cliente_ciudad": "",
            "cliente_representante": "",
            "cliente_cargo": "",
            "cliente_documento_rep": "",
            "cliente_correo": "",
            "proyecto_nombre": "",
            "servicios_codigos": "",
        },
    }


def build_dpa_ley_1581() -> dict[str, Any]:
    return {
        "id": "dpa-ley-1581",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-DPA-1581",
        "title": "Contrato de Transmisión de Datos Personales y Acuerdo de Encargado (DPA)",
        "subtitle": "Cumplimiento Estricto de la Ley Estatutaria 1581 de 2012 y Artículo 25 del Decreto 1377 de 2013",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Protección de Datos (DPA)",
        "standards": "Constitución Art. 15 · Ley 1581 de 2012 · Decreto 1377 de 2013 Art. 25 · Decreto 1074 de 2015 · ISO/IEC 27001",
        "client_facing": True,
        "include_wompi": False,
        "include_signatures": True,
        "left_party": "EL ENCARGADO — STATSOLBI & DAGROBI",
        "right_party": "EL RESPONSABLE — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "CLÁUSULA PRIMERA — PARTES Y CALIDADES EN EL TRATAMIENTO DE DATOS",
                "body": (
                    "En cumplimiento del artículo 25 del Decreto 1377 de 2013 (compilado en el artículo 2.2.2.25.5.2 "
                    "del Decreto 1074 de 2015), {{cliente_razon_social}} (NIT {{cliente_nit}}), domiciliada en "
                    "{{cliente_ciudad}} y representada por {{cliente_representante}}, actúa en calidad de "
                    "RESPONSABLE DEL TRATAMIENTO, y StatsolBI & DagroBI (NIT 1019606600-1) actúa en calidad de "
                    "ENCARGADO DEL TRATAMIENTO respecto de las bases de datos personales transmitidas para la "
                    "ejecución del proyecto {{proyecto_nombre}} ({{servicios_codigos}}, Expediente {{codigo_contable}})."
                ),
                "bullets": [],
                "table": {
                    "headers": ["Rol Legal (Ley 1581/2012)", "Entidad", "NIT", "Canal Oficial Habeas Data"],
                    "rows": [
                        ["Responsable del Tratamiento", "{{cliente_razon_social}}", "{{cliente_nit}}", "{{cliente_correo}}"],
                        ["Encargado del Tratamiento", "StatsolBI & DagroBI", "1019606600-1", "contacto@dagrobi.com"],
                    ],
                    "col_widths_cm": [4.6, 5.2, 3.0, 4.39],
                },
            },
            {
                "heading": "CLÁUSULA SEGUNDA — OBJETO, ALCANCE Y FINALIDADES AUTORIZADAS DE LA TRANSMISIÓN",
                "body": (
                    "El presente Contrato de Transmisión regula las condiciones bajo las cuales EL ENCARGADO "
                    "realizará operaciones técnicas de recolección autorizada, estructuración, depuración, "
                    "almacenamiento cifrado, procesamiento analítico/algorítmico y visualización sobre datos "
                    "personales por cuenta exclusiva de EL RESPONSABLE. Queda estrictamente prohibido a EL ENCARGADO "
                    "tratar los datos para finalidades propias, comercializarlos, cruzarlos con bases de otros "
                    "clientes o emplearlos para entrenar modelos públicos de inteligencia artificial."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA TERCERA — CATEGORÍAS DE TITULARES, TIPOS DE DATOS Y DATOS SENSIBLES",
                "body": (
                    "Salvo pacto expreso y protocolo reforzado por escrito, la transmisión se limita a datos "
                    "corporativos, comerciales, transaccionales y de identificación/contacto de clientes, usuarios, "
                    "proveedores o colaboradores de EL RESPONSABLE. En caso excepcional de requerirse el tratamiento "
                    "de datos sensibles (Art. 5 y 6 Ley 1581 de 2012) o datos de niños, niñas y adolescentes (Art. 7 "
                    "Ley 1581 de 2012), EL RESPONSABLE deberá acreditar autorización expresa y reforzada previa, y "
                    "EL ENCARGADO aplicará seudonimización y cifrado de campo adicional."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA CUARTA — DECLARACIONES Y GARANTÍAS DE EL RESPONSABLE (ART. 17 LEY 1581)",
                "body": (
                    "EL RESPONSABLE declara y garantiza que: (a) ha obtenido y conserva prueba verificable de la "
                    "autorización previa, expresa e informada de los Titulares conforme al artículo 9 de la Ley 1581 "
                    "de 2012; (b) su Política de Tratamiento faculta la transmisión tecnológica a encargados "
                    "especializados; y (c) los datos entregados son veraces, completos, exactos y lícitamente "
                    "recolectados, manteniendo indemne a EL ENCARGADO frente a reclamaciones derivadas de la falta "
                    "de autorización de origen."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA QUINTA — DEBERES LEGALES DE EL ENCARGADO (ART. 18 LEY 1581 DE 2012)",
                "body": "StatsolBI & DagroBI se obliga estrictamente a cumplir los deberes del artículo 18 de la Ley 1581 de 2012:",
                "bullets": [
                    "Garantizar al Titular, en todo tiempo, el pleno y efectivo ejercicio del derecho constitucional de Habeas Data.",
                    "Conservar la información bajo condiciones de seguridad técnicas, humanas y administrativas que impidan su adulteración, pérdida, consulta, uso o acceso no autorizado o fraudulento.",
                    "Realizar oportunamente la actualización, rectificación o supresión de los datos dentro de los cinco (5) días hábiles siguientes al recibo de la instrucción del Responsable.",
                    "Actualizar la información reportada por el Responsable dentro de los cinco (5) días hábiles contados a partir de su recibo.",
                    "Registrar en la base de datos las leyendas 'reclamo en trámite' e 'información en discusión judicial' conforme a la ley.",
                    "Abstenerse de circular información que esté siendo controvertida por el Titular y cuyo bloqueo haya sido ordenado por la Superintendencia de Industria y Comercio (SIC).",
                ],
            },
            {
                "heading": "CLÁUSULA SEXTA — MEDIDAS TÉCNICAS Y CRIPTOGRÁFICAS DE SEGURIDAD (ISO/IEC 27001)",
                "body": (
                    "EL ENCARGADO implementa y mantiene los siguientes controles obligatorios de seguridad:"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Dominio de Control", "Medida Técnica Implementada por StatsolBI & DagroBI"],
                    "rows": [
                        ["Cifrado Criptográfico", "TLS 1.2 / 1.3 obligatorio en tránsito y cifrado AES-256 en almacenamiento en reposo."],
                        ["Control de Acceso (RBAC)", "Autenticación fuerte, principio de mínimo privilegio y revocación inmediata de credenciales."],
                        ["Segregación Multi-Cliente", "Aislamiento lógico estricto de esquemas, repositorios, contenedores y secretos por cliente."],
                        ["Gobierno de Secretos y Logs", "Prohibición absoluta de PII o credenciales en código fuente y registro auditable de accesos."],
                    ],
                    "col_widths_cm": [5.0, 12.19],
                },
            },
            {
                "heading": "CLÁUSULA SÉPTIMA — SUBENCARGADOS DE INFRAESTRUCTURA CLOUD Y TRANSMISIÓN INTERNACIONAL",
                "body": (
                    "EL RESPONSABLE autoriza el uso de infraestructura tecnológica de clase mundial certificada bajo "
                    "ISO/IEC 27001 y SOC 2 Tipo II (Google Cloud Platform, Databricks, GitHub Enterprise/Cloud, "
                    "Atlassian Cloud y Wompi Bancolombia para pagos PCI-DSS), conforme a las reglas de transmisión "
                    "internacional segura del artículo 26 de la Ley 1581 de 2012 y la Circular Única de la SIC. "
                    "EL ENCARGADO responderá frente a EL RESPONSABLE por el cumplimiento de seguridad de dichos "
                    "subencargados."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA OCTAVA — GESTIÓN Y NOTIFICACIÓN DE INCIDENTES DE SEGURIDAD (<= 48 HORAS)",
                "body": (
                    "Ante cualquier incidente confirmado de seguridad que comprometa la confidencialidad, integridad "
                    "o disponibilidad de datos personales transmitidos, EL ENCARGADO notificará por escrito a EL "
                    "RESPONSABLE en un plazo máximo de cuarenta y ocho (48) horas contadas desde su confirmación "
                    "técnica, informando naturaleza del evento, volumen estimado de registros afectados, medidas de "
                    "contención ejecutadas y recomendaciones para el reporte oportuno ante la Superintendencia de "
                    "Industria y Comercio (RNBD / SIC)."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA NOVENA — ASISTENCIA EN CONSULTAS Y RECLAMOS ARCO, AUDITORÍA Y SUPRESIÓN FINAL",
                "body": (
                    "Si un Titular radica directamente ante EL ENCARGADO una consulta o reclamo ARCO sobre bases de "
                    "EL RESPONSABLE, EL ENCARGADO la trasladará a {{cliente_correo}} en máximo dos (2) días hábiles "
                    "y prestará apoyo técnico para responder dentro de los términos legales (10 días hábiles "
                    "consultas / 15 días hábiles reclamos).\n\n"
                    "Terminado el contrato principal, EL ENCARGADO procederá dentro de los diez (10) días hábiles "
                    "siguientes, a elección escrita de EL RESPONSABLE, a la devolución íntegra en formato estándar "
                    "cifrado y/o a la supresión definitiva e irreversible de las bases de datos personales "
                    "transmitidas, emitiendo acta de destrucción lógica.\n\n" + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "codigo_contable": "",
            "cliente_razon_social": "",
            "cliente_nit": "",
            "cliente_ciudad": "",
            "cliente_representante": "",
            "cliente_cargo": "",
            "cliente_documento_rep": "",
            "cliente_correo": "",
            "proyecto_nombre": "",
            "servicios_codigos": "",
        },
    }


def build_politica_ley_1581() -> dict[str, Any]:
    return {
        "id": "politica-ley-1581",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-POL-1581",
        "title": "Política Integral de Tratamiento y Protección de Datos Personales",
        "subtitle": "Estatuto Corporativo de Habeas Data, Aviso de Privacidad y Procedimiento ARCO (Ley 1581 de 2012)",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Protección de Datos",
        "standards": "Constitución Art. 15 · Ley 1581 de 2012 · Decreto 1377 de 2013 · Decreto 1074 de 2015 Cap. 25 · Ley 1266 de 2008",
        "client_facing": True,
        "include_wompi": False,
        "include_signatures": False,
        "left_party": "RESPONSABLE DEL TRATAMIENTO — STATSOLBI & DAGROBI",
        "right_party": "DIRECCIÓN GENERAL",
        "sections": [
            {
                "heading": "1. IDENTIFICACIÓN OFICIAL DEL RESPONSABLE DEL TRATAMIENTO",
                "body": (
                    "En cumplimiento del artículo 15 de la Constitución Política de Colombia, la Ley Estatutaria "
                    "1581 de 2012 y el artículo 13 del Decreto 1377 de 2013, StatsolBI & DagroBI adopta y publica "
                    "su Política Integral de Tratamiento y Protección de Datos Personales, de obligatorio "
                    "cumplimiento en todas sus operaciones comerciales, contables, analíticas y plataformas cloud."
                ),
                "bullets": [],
                "table": {
                    "headers": ["Dato Legal del Responsable", "Información Oficial"],
                    "rows": [
                        ["Denominación Comercial / Marca", "StatsolBI & DagroBI (statsolbi.com · dagrobi.com)"],
                        ["NIT Oficial (Colombia)", "1019606600-1"],
                        ["Domicilio Principal", "Bogotá D.C., República de Colombia"],
                        ["Canal Oficial de Derechos ARCO", "contacto@dagrobi.com"],
                        ["Fecha de Entrada en Vigencia", "{{fecha_emision}} (Versión 3.0)"],
                    ],
                    "col_widths_cm": [5.8, 11.39],
                },
            },
            {
                "heading": "2. MARCO NORMATIVO Y DEFINICIONES LEGALES APLICABLES",
                "body": (
                    "Esta Política se rige por la Ley 1581 de 2012, el Decreto 1377 de 2013, el Capítulo 25 del "
                    "Decreto Único Reglamentario 1074 de 2015, la Ley 1266 de 2008 (en materia financiera y "
                    "comercial) y las instrucciones de la Superintendencia de Industria y Comercio (SIC). Para su "
                    "interpretación se aplican las definiciones legales de Autorización, Aviso de Privacidad, Base "
                    "de Datos, Dato Personal, Dato Público, Dato Semiprivado, Dato Privado, Dato Sensible, "
                    "Encargado del Tratamiento, Responsable del Tratamiento, Titular, Transferencia y Transmisión."
                ),
                "bullets": [],
            },
            {
                "heading": "3. PRINCIPIOS RECTORES DEL TRATAMIENTO (ART. 4 LEY 1581 DE 2012)",
                "body": "Todo tratamiento ejecutado por StatsolBI & DagroBI respeta armónicamente los siguientes principios:",
                "bullets": [
                    "Principio de Legalidad y Finalidad: El tratamiento obedece a una finalidad legítima, explícita e informada al Titular conforme a la Constitución y la Ley.",
                    "Principio de Libertad: El tratamiento solo puede ejercerse con el consentimiento previo, expreso e informado del Titular, salvo mandato legal o contractual aplicable.",
                    "Principio de Veracidad o Calidad: La información sujeta a tratamiento debe ser veraz, completa, exacta, actualizada, comprobable y comprensible.",
                    "Principio de Transparencia y Acceso y Circulación Restringida: Se garantiza al Titular información permanente sobre sus datos, restringiendo su acceso exclusivamente a personas autorizadas.",
                    "Principio de Seguridad y Confidencialidad: Se aplican medidas criptográficas y organizacionales para evitar adulteración, pérdida o acceso no autorizado, manteniendo reserva incluso después de finalizada la relación.",
                ],
            },
            {
                "heading": "4. FINALIDADES ESPECÍFICAS DEL TRATAMIENTO POR GRUPO DE INTERÉS",
                "body": "Los datos personales recolectados se tratan exclusivamente para las siguientes finalidades legítimas:",
                "bullets": [
                    "Clientes, Prospectos y Usuarios B2B: Estructuración de ofertas comerciales, celebración y ejecución de contratos y Cartas de Proyecto, provisión de accesos a plataformas SaaS (DagroBI, StatsolBI y PanchaAI), soporte técnico, encuestas de calidad y comunicaciones operativas.",
                    "Facturación Electrónica DIAN, Contabilidad y Recaudo: Emisión de facturas electrónicas, gestión de impuestos y retenciones, procesamiento seguro de pagos a través de Wompi Bancolombia, gestión de cartera y reportes tributarios exigidos por la DIAN y autoridades distritales.",
                    "Proveedores, Aliados y Contratistas: Evaluación técnica, debida diligencia SARLAFT/anticorrupción, emisión de documentos soporte electrónicos, pagos y verificación de aportes al Sistema de Seguridad Social.",
                    "Seguridad y Cumplimiento Legal: Auditoría de accesos informáticos, prevención de fraude, atención de requerimientos judiciales o administrativos y defensa jurídica.",
                ],
            },
            {
                "heading": "5. TRATAMIENTO ESPECIAL DE DATOS SENSIBLES Y DE MENORES DE EDAD",
                "body": (
                    "StatsolBI & DagroBI no recolecta de manera ordinaria datos sensibles (Art. 5 Ley 1581 de 2012) "
                    "ni datos de niños, niñas o adolescentes (Art. 7 Ley 1581 de 2012). En los casos excepcionales "
                    "autorizados por el artículo 6 de la Ley 1581 de 2012, se informará previamente al Titular que "
                    "no está obligado a autorizar su tratamiento y cuáles datos son sensibles, aplicando controles "
                    "criptográficos reforzados."
                ),
                "bullets": [],
            },
            {
                "heading": "6. DERECHOS CONSTITUCIONALES Y LEGALES DE LOS TITULARES (DERECHOS ARCO)",
                "body": "De conformidad con el artículo 8 de la Ley 1581 de 2012, todo Titular de datos personales tiene derecho a:",
                "bullets": [
                    "Conocer, actualizar y rectificar sus datos personales frente a StatsolBI & DagroBI respecto de datos parciales, inexactos, incompletos, fraccionados o que induzcan a error.",
                    "Solicitar prueba de la autorización otorgada, salvo cuando expresamente se exceptúe como requisito para el tratamiento (Art. 10 Ley 1581 de 2012).",
                    "Ser informado, previa solicitud, respecto del uso y finalidades que se le ha dado a sus datos personales.",
                    "Presentar ante la Superintendencia de Industria y Comercio (SIC) quejas por infracciones a la Ley 1581 de 2012, una vez agotado el trámite previo de consulta o reclamo ante el Responsable.",
                    "Revocar la autorización y/o solicitar la supresión del dato cuando no exista un deber legal o contractual que obligue a permanecer en la base de datos, y acceder en forma gratuita a sus datos personales.",
                ],
            },
            {
                "heading": "7. PROCEDIMIENTO Y TÉRMINOS LEGALES PARA CONSULTAS Y RECLAMOS (ARTS. 14 Y 15 LEY 1581)",
                "body": (
                    "El Titular o sus causahabientes/representantes acreditados podrán ejercer sus derechos enviando "
                    "comunicación escrita al correo oficial contacto@dagrobi.com con su nombre completo, número de "
                    "identificación, descripción precisa de la solicitud y dirección de respuesta:"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Mecanismo Legal", "Término Máximo de Respuesta", "Regla de Prórroga Legal (Ley 1581/2012)"],
                    "rows": [
                        ["Consultas (Art. 14)", "Diez (10) días hábiles desde recibo", "Hasta cinco (5) días hábiles adicionales informando motivos antes del vencimiento."],
                        ["Reclamos / Rectificación / Supresión (Art. 15)", "Quince (15) días hábiles desde recibo completo", "Si está incompleto se requiere en 5 días; prórroga máxima de ocho (8) días hábiles informando motivos."],
                    ],
                    "col_widths_cm": [5.2, 4.6, 7.39],
                },
            },
            {
                "heading": "8. SEGURIDAD DE LA INFORMACIÓN, TRANSMISIÓN CLOUD Y VIGENCIA DE LAS BASES DE DATOS",
                "body": (
                    "StatsolBI & DagroBI aplica controles de seguridad alineados con ISO/IEC 27001 (cifrado TLS y "
                    "AES-256, autenticación robusta, respaldo y registro de auditoría), apoya su operación en "
                    "proveedores cloud con estándares internacionales bajo contratos de transmisión segura (Art. 25 "
                    "Decreto 1377 de 2013) y reportará incidentes conforme a las directrices de la SIC.\n\n"
                    "Las bases de datos se conservarán únicamente durante el tiempo necesario para cumplir las "
                    "finalidades autorizadas y los plazos legales de conservación documental mercantil y tributaria "
                    "(Art. 28 Ley 962 de 2005 — diez años para soportes contables y contractuales), procediendo "
                    "posteriormente a su supresión o anonimización segura."
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "cliente_ciudad": "",
            "cliente_representante": "",
        },
    }


def build_autorizacion_datos() -> dict[str, Any]:
    return {
        "id": "autorizacion-datos",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-AUT-1581",
        "title": "Autorización Previa, Expresa e Informada de Tratamiento de Datos Personales",
        "subtitle": "Consentimiento Informado y Aviso de Privacidad conforme a la Ley 1581 de 2012 y Decreto 1377 de 2013",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Protección de Datos",
        "standards": "Constitución Art. 15 · Ley 1581 de 2012 Arts. 8, 9 y 12 · Decreto 1377 de 2013 Arts. 5, 7 y 14 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": False,
        "include_signatures": True,
        "left_party": "RESPONSABLE — STATSOLBI & DAGROBI",
        "right_party": "EL TITULAR AUTORIZANTE — {{titular_nombre}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{titular_nombre}}",
        "right_signer_doc": "{{titular_documento}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "1. IDENTIFICACIÓN DEL TITULAR Y DEL RESPONSABLE DEL TRATAMIENTO",
                "body": (
                    "En cumplimiento de los artículos 9 y 12 de la Ley Estatutaria 1581 de 2012 y los artículos 5, "
                    "7 y 14 del Decreto 1377 de 2013, se suscribe la presente Autorización Previa, Expresa e "
                    "Informada para el Tratamiento de Datos Personales vinculada al expediente {{codigo_contable}}:"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Campo de Identificación", "Información Registrada"],
                    "rows": [
                        ["Responsable del Tratamiento", "StatsolBI & DagroBI · NIT 1019606600-1 · Bogotá D.C."],
                        ["Canal Oficial Derechos ARCO", "contacto@dagrobi.com · Política vigente en portal oficial"],
                        ["Nombre Completo del Titular", "{{titular_nombre}}"],
                        ["Documento de Identidad del Titular", "{{titular_documento}}"],
                        ["Entidad / Empresa que Representa", "{{cliente_razon_social}} · NIT {{cliente_nit}} · Cargo: {{cliente_cargo}}"],
                        ["Correo, Teléfono y Ciudad", "{{cliente_correo}} · {{cliente_telefono}} · {{cliente_ciudad}}"],
                    ],
                    "col_widths_cm": [5.6, 11.59],
                },
            },
            {
                "heading": "2. DECLARACIÓN DE AUTORIZACIÓN PREVIA, EXPRESA E INFORMADA",
                "body": (
                    "Yo, {{titular_nombre}}, identificado(a) con documento {{titular_documento}}, obrando en nombre "
                    "propio y/o en representación autorizada de {{cliente_razon_social}} (NIT {{cliente_nit}}), "
                    "autorizo de manera libre, previa, expresa, voluntaria y debidamente informada a StatsolBI & "
                    "DagroBI (NIT 1019606600-1) para recolectar, almacenar, consultar, verificar, actualizar, usar, "
                    "circular de forma restringida y suprimir mis datos personales para las siguientes finalidades:"
                ),
                "bullets": [
                    "Gestión comercial, precontractual y contractual: Elaboración de propuestas, Cartas de Proyecto, contratos, órdenes de servicio, actas de entrega y seguimiento del proyecto {{proyecto_nombre}}.",
                    "Gestión tributaria, contable y de pagos: Facturación electrónica ante la DIAN, retenciones tributarias, validación de recaudos a través de Wompi Bancolombia y cumplimiento de normas contables y SARLAFT.",
                    "Operación tecnológica y soporte: Creación de credenciales de usuario autorizado en plataformas digitales (StatsolBI, DagroBI, PanchaAI), atención de tickets de soporte y notificaciones de seguridad.",
                    "Transmisión tecnológica segura: Alojamiento y procesamiento cifrado en infraestructura cloud certificada (Google Cloud, Databricks, GitHub, Atlassian, Wompi) bajo obligaciones estrictas de encargado.",
                ],
            },
            {
                "heading": "3. CARÁCTER FACULTATIVO SOBRE DATOS SENSIBLES Y DERECHOS ARCO DEL TITULAR",
                "body": (
                    "Declaro haber sido informado(a) de manera expresa por StatsolBI & DagroBI sobre:\n\n"
                    "1. El carácter estrictamente facultativo de responder preguntas que versen sobre datos "
                    "sensibles (Art. 6 Ley 1581 de 2012) o sobre datos de niños, niñas y adolescentes, sin que la "
                    "prestación del servicio pueda condicionarse al suministro de datos sensibles no indispensables.\n\n"
                    "2. Mis derechos constitucionales y legales como Titular (Art. 8 Ley 1581 de 2012) para conocer, "
                    "actualizar, rectificar y suprimir mis datos personales, solicitar prueba de esta autorización, "
                    "ser informado sobre su uso, revocar la autorización cuando no medie deber legal o contractual "
                    "vigente y acudir ante la Superintendencia de Industria y Comercio (SIC), ejerciendo tales "
                    "derechos gratuitamente mediante solicitud a contacto@dagrobi.com (atendida en máximo 10 días "
                    "hábiles para consultas y 15 días hábiles para reclamos).\n\n" + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "codigo_contable": "",
            "titular_nombre": "",
            "titular_documento": "",
            "cliente_razon_social": "",
            "cliente_nit": "",
            "cliente_cargo": "",
            "cliente_ciudad": "",
            "cliente_correo": "",
            "cliente_telefono": "",
            "proyecto_nombre": "",
        },
    }


def build_acta_entrega() -> dict[str, Any]:
    return {
        "id": "acta-entrega",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-ACTA-2026",
        "title": "Acta Formal de Entrega, Verificación Técnica y Aceptación Final",
        "subtitle": "Constancia de Cumplimiento de Entregables, Activación de Garantía, Cesión Patrimonial y Cierre Financiero",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Acta Formal B2B",
        "standards": "Código de Comercio · Ley 23 de 1982 · Ley 1581 de 2012 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": True,
        "include_signatures": True,
        "payment_reference": "{{codigo_contable}}",
        "left_party": "ENTREGA FORMALMENTE — STATSOLBI & DAGROBI",
        "right_party": "RECIBE A SATISFACCIÓN — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "1. IDENTIFICACIÓN DEL PROYECTO Y DE LAS PARTES",
                "body": (
                    "En la ciudad de {{cliente_ciudad}}, a los {{fecha_emision}}, se reúnen StatsolBI & DagroBI "
                    "(NIT 1019606600-1) y {{cliente_razon_social}} (NIT {{cliente_nit}}), representada por "
                    "{{cliente_representante}} ({{cliente_cargo}}), con el fin de formalizar la entrega técnica, "
                    "verificación funcional (UAT) y aceptación definitiva de los servicios {{servicios_codigos}} "
                    "ejecutados dentro del proyecto {{proyecto_nombre}} (Expediente {{codigo_contable}})."
                ),
                "bullets": [],
            },
            {
                "heading": "2. INVENTARIO DE ENTREGABLES VERIFICADOS Y APROBADOS",
                "body": (
                    "Las Partes dejan constancia expresa de que los siguientes entregables fueron puestos a "
                    "disposición, probados conjuntamente y cumplen con las especificaciones acordadas en la Carta "
                    "de Proyecto y la Orden de Servicio:"
                ),
                "bullets": [],
                "table": {
                    "headers": ["Código", "Descripción del Entregable Verificado", "Estado de Revisión UAT"],
                    "rows": [
                        ["ENT-01", "{{entregable_1}}", "Verificado y Aceptado a Satisfacción"],
                        ["ENT-02", "{{entregable_2}}", "Verificado y Aceptado a Satisfacción"],
                        ["ENT-03", "{{entregable_3}}", "Transferencia y Documentación Completada"],
                    ],
                    "col_widths_cm": [2.2, 10.39, 4.6],
                },
            },
            {
                "heading": "3. DECLARACIÓN DE RECIBO A ENTERA SATISFACCIÓN Y GARANTÍA DE ESTABILIZACIÓN",
                "body": (
                    "EL CLIENTE declara recibir a entera satisfacción los entregables relacionados en el numeral "
                    "anterior. A partir de {{fecha_emision}} inicia el periodo de garantía técnica de estabilización "
                    "de treinta (30) días calendario, durante el cual StatsolBI & DagroBI corregirá sin costo "
                    "cualquier defecto reproducible de programación o cálculo sobre el alcance originalmente "
                    "entregado (excluyendo modificaciones realizadas por terceros o nuevos requerimientos)."
                ),
                "bullets": [],
            },
            {
                "heading": "4. LIQUIDACIÓN DEL SALDO FINAL, IMPUESTOS Y TRANSFERENCIA DE PROPIEDAD INTELECTUAL",
                "body": (
                    "La suscripción de la presente Acta habilita de manera inmediata e irrevocable la facturación y "
                    "pago del saldo final pactado sobre el valor total del contrato ({{valor_total_cop}}). Una vez "
                    "acreditado el pago del cien por ciento (100%) de dicho valor total, opera de pleno derecho la "
                    "cesión de derechos patrimoniales sobre los desarrollos a la medida pactada en el Contrato Marco.\n\n"
                    + FISCAL_CLAUSE
                ),
                "bullets": [],
            },
            {
                "heading": "5. REVOCACIÓN DE ACCESOS TEMPORALES, HABEAS DATA (LEY 1581 DE 2012) Y FIRMA",
                "body": (
                    "Finalizada la ventana de garantía técnica, las credenciales temporales de implantación serán "
                    "revocadas y cualquier copia temporal de datos personales de {{cliente_razon_social}} empleada "
                    "durante las pruebas será suprimida de manera segura conforme a la Ley 1581 de 2012, "
                    "manteniéndose vigentes las obligaciones recíprocas de confidencialidad.\n\n"
                    + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": _common_lead_vars(),
    }


def build_sla_tecnico() -> dict[str, Any]:
    return {
        "id": "sla-tecnico",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-SLA-2026",
        "title": "Acuerdo de Nivel de Servicio (SLA), Soporte Técnico y Continuidad Operativa",
        "subtitle": "Disponibilidad Mensual (99,5%), Matriz de Incidentes P1–P4, Créditos de Servicio, DRP y Seguridad",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Anexo Técnico SLA",
        "standards": "ISO/IEC 20000-1 · ISO/IEC 27001 · ISO/IEC 25010 · Ley 1581 de 2012 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": False,
        "include_signatures": True,
        "left_party": "PROVEEDOR — STATSOLBI & DAGROBI",
        "right_party": "ACEPTACIÓN SLA — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "1. OBJETO, ALCANCE Y COMPROMISOS DE DISPONIBILIDAD (SLO)",
                "body": (
                    "El presente Acuerdo de Nivel de Servicio (SLA) regula los estándares de disponibilidad, "
                    "tiempos de respuesta, soporte técnico, recuperación ante desastres (DRP) y protección de datos "
                    "aplicables a los servicios {{servicios_codigos}} / plataformas provistas por StatsolBI & "
                    "DagroBI (NIT 1019606600-1) a {{cliente_razon_social}} (NIT {{cliente_nit}}) bajo el expediente "
                    "{{codigo_contable}}."
                ),
                "bullets": [],
                "table": {
                    "headers": ["Indicador de Nivel de Servicio", "Compromiso Garantizado", "Condición de Medición"],
                    "rows": [
                        ["Disponibilidad Mensual (Uptime)", ">= 99,5% mensual", "Excluye ventanas programadas notificadas con >= 24h."],
                        ["Horario Hábil de Mesa de Ayuda", "Lun–Vie 8:00 a.m. – 6:00 p.m. COT", "Incidentes críticos P1 con monitoreo continuo cloud."],
                        ["Desempeño API / Consultas BI", "API P95 < 450 ms · Tableros < 2,5 s", "Bajo volúmenes nominales contratados."],
                        ["Continuidad y Respaldo (DRP)", "RPO <= 15 min · RTO <= 60 min", "Respaldos cifrados AES-256 multizona."],
                    ],
                    "col_widths_cm": [5.2, 5.0, 6.99],
                },
            },
            {
                "heading": "2. CLASIFICACIÓN DE INCIDENTES (P1–P4) Y TIEMPOS DE RESPUESTA",
                "body": "Todo ticket reportado al canal oficial contacto@dagrobi.com se atenderá según su severidad objetiva:",
                "bullets": [],
                "table": {
                    "headers": ["Severidad", "Definición Operativa", "Primera Respuesta", "Mitigación / Workaround"],
                    "rows": [
                        ["P1 — Crítico", "Caída total del servicio productivo o riesgo activo de seguridad.", "<= 2 horas", "<= 6 horas"],
                        ["P2 — Alto", "Degradación severa de módulo principal sin alternativa temporal.", "<= 4 horas hábiles", "<= 12 horas hábiles"],
                        ["P3 — Medio", "Falla parcial o error no bloqueante con alternativa operativa.", "<= 8 horas hábiles", "<= 3 días hábiles"],
                        ["P4 — Bajo", "Consultas funcionales, ajustes cosméticos o mejoras menores.", "<= 16 horas hábiles", "Próxima ventana / release"],
                    ],
                    "col_widths_cm": [2.7, 7.69, 3.3, 3.5],
                },
            },
            {
                "heading": "3. CRÉDITOS DE SERVICIO Y EXCLUSIONES TÉCNICAS",
                "body": (
                    "En suscripciones recurrentes SaaS/Soporte, si la disponibilidad mensual verificada cae por "
                    "debajo del 99,5% por causas imputables a StatsolBI & DagroBI, EL CLIENTE tendrá derecho como "
                    "compensación única a créditos descontables en la siguiente factura mensual: 5% de descuento "
                    "(disponibilidad entre 99,0% y 99,49%), 10% (entre 98,0% y 98,99%) y 25% tope máximo (< 98,0%)."
                ),
                "bullets": [
                    "Exclusiones: Fuerza mayor, fallas de conectividad o hardware de EL CLIENTE, modificaciones no autorizadas por usuarios del Cliente, caídas globales de proveedores cloud primarios o indisponibilidad de fuentes gubernamentales externas (DANE-SIPSA, UPRA, ICA, IDEAM, DIAN).",
                ],
            },
            {
                "heading": "4. PROTECCIÓN DE DATOS EN SOPORTE TÉCNICO (LEY 1581 DE 2012) Y FIRMA",
                "body": (
                    "Durante las labores de diagnóstico y soporte técnico se prohíbe extraer datos personales a "
                    "dispositivos no corporativos; todo acceso de soporte queda registrado en bitácora auditable "
                    "conforme a la Ley 1581 de 2012 e ISO/IEC 27001.\n\n" + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "codigo_contable": "",
            "cliente_razon_social": "",
            "cliente_nit": "",
            "cliente_ciudad": "",
            "cliente_representante": "",
            "cliente_cargo": "",
            "cliente_documento_rep": "",
            "servicios_codigos": "",
        },
    }


def build_contrato_saas_ia() -> dict[str, Any]:
    vars_map = _common_lead_vars()
    vars_map["plan_contratado"] = ""
    return {
        "id": "contrato-saas-ia",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-SAAS-2026",
        "title": "Contrato de Suscripción SaaS (DagroBI / StatsolBI) y Asistente PanchaAI",
        "subtitle": "Licenciamiento en la Nube, Gobernanza de IA (ISO/IEC 42001), Protección de Datos y Portabilidad",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Contrato SaaS e IA",
        "standards": "Código de Comercio · Ley 23 de 1982 · Ley 1581 de 2012 · ISO/IEC 42001 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": True,
        "include_signatures": True,
        "payment_reference": "{{codigo_contable}}",
        "left_party": "EL LICENCIANTE — STATSOLBI & DAGROBI",
        "right_party": "EL SUSCRIPTOR — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "CLÁUSULA PRIMERA — OBJETO Y LICENCIA DE ACCESO SAAS",
                "body": (
                    "StatsolBI & DagroBI (NIT 1019606600-1) otorga a {{cliente_razon_social}} (NIT {{cliente_nit}}), "
                    "representada por {{cliente_representante}}, una licencia temporal, no exclusiva, intransferible "
                    "y no sublicenciable de acceso remoto en modalidad Software-as-a-Service (SaaS) al plan "
                    "{{plan_contratado}} ({{servicios_codigos}}, Ref. {{codigo_contable}}), exclusivamente para las "
                    "operaciones internas de negocio de EL SUSCRIPTOR."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SEGUNDA — CANON DE SUSCRIPCIÓN, IMPUESTOS Y RECAUDO ANTICIPADO",
                "body": (
                    "El canon del periodo contratado se factura de manera anticipada dentro de los primeros cinco "
                    "(5) días calendario de cada ciclo por un valor total facturado de {{valor_total_cop}}.\n\n"
                    + FISCAL_CLAUSE
                ),
                "bullets": [
                    "La mora superior a quince (15) días calendario faculta la suspensión temporal del acceso previo aviso escrito a {{cliente_correo}}, sin eliminación de datos durante los primeros treinta (30) días.",
                ],
                "table": _financial_breakdown_table(),
            },
            {
                "heading": "CLÁUSULA TERCERA — GOBERNANZA DE INTELIGENCIA ARTIFICIAL (ISO/IEC 42001) Y SUPERVISIÓN HUMANA",
                "body": (
                    "Cuando la suscripción incluya los asistentes PanchaAI o DataMaster-AI, las Partes acuerdan "
                    "bajo el estándar ISO/IEC 42001: (a) los resultados probabilísticos, resúmenes y proyecciones "
                    "constituyen herramientas de apoyo analítico y requieren validación humana (Human-in-the-Loop) "
                    "antes de ejecutar decisiones financieras, agronómicas, jurídicas o contables; (b) toda acción "
                    "automatizada crítica requiere aprobación explícita del usuario autorizado; y (c) los prompts y "
                    "archivos privados de EL SUSCRIPTOR están aislados lógicamente y jamás se utilizan para "
                    "entrenar modelos públicos de terceros."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA CUARTA — TITULARIDAD DE DATOS, PROPIEDAD INTELECTUAL Y USO ACEPTABLE",
                "body": (
                    "EL SUSCRIPTOR conserva el 100% de la titularidad sobre los datos propios que cargue en la "
                    "plataforma. StatsolBI & DagroBI conserva el 100% de los derechos morales y patrimoniales sobre "
                    "el código fuente, algoritmos, interfaz, marcas y arquitectura de la plataforma SaaS (Ley 23 de "
                    "1982 y Decisión 351 CAN). Queda prohibido compartir cuentas nominales entre múltiples "
                    "personas, realizar scraping masivo, pruebas de intrusión no autorizadas o ingeniería inversa."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA QUINTA — PROTECCIÓN DE DATOS PERSONALES (LEY 1581 DE 2012)",
                "body": DATA_PROTECTION_CLAUSE_CONTRACTUAL,
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SEXTA — VIGENCIA, RENOVACIÓN, PORTABILIDAD Y FIRMA ELECTRÓNICA",
                "body": (
                    "La suscripción inicia el {{fecha_emision}} y se renueva automáticamente por periodos iguales "
                    "salvo preaviso escrito de no renovación enviado con mínimo quince (15) días calendario de "
                    "antelación. Al finalizar la suscripción, EL SUSCRIPTOR dispondrá de treinta (30) días "
                    "calendario para exportar sus datos históricos en formato estándar (CSV/Parquet/JSON), tras lo "
                    "cual se procederá a su supresión certificada.\n\n"
                    + SARLAFT_CLAUSE
                    + "\n\n"
                    + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": vars_map,
    }


def build_terminos_ia() -> dict[str, Any]:
    return {
        "id": "terminos-ia",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-TC-IA-2026",
        "title": "Términos y Condiciones de Uso de Plataformas y Política de IA Responsable",
        "subtitle": "Reglas de Acceso Digital, Seguridad de Credenciales, Gobernanza PanchaAI (ISO/IEC 42001) y Habeas Data",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Términos y Condiciones",
        "standards": "Ley 527 de 1999 · Ley 1581 de 2012 · Ley 23 de 1982 · Ley 1273 de 2009 · ISO/IEC 42001",
        "client_facing": True,
        "include_wompi": False,
        "include_signatures": False,
        "left_party": "STATSOLBI & DAGROBI",
        "right_party": "USUARIO / SUSCRIPTOR — {{cliente_razon_social}}",
        "sections": [
            {
                "heading": "1. ÁMBITO DE APLICACIÓN Y ACEPTACIÓN ELECTRÓNICA VINCULANTE",
                "body": (
                    "Los presentes Términos y Condiciones regulan el acceso y uso de los portales web, tableros "
                    "analíticos, APIs y asistentes de inteligencia artificial operados por StatsolBI & DagroBI "
                    "(NIT 1019606600-1) por parte de {{cliente_razon_social}} (NIT {{cliente_nit}}) y sus usuarios "
                    "autorizados bajo el plan {{plan_contratado}}, vigentes desde {{fecha_emision}} conforme a la "
                    "Ley 527 de 1999."
                ),
                "bullets": [],
            },
            {
                "heading": "2. CUSTODIA DE CREDENCIALES, SEGURIDAD Y CONDUCTAS PROHIBIDAS (LEY 1273 DE 2009)",
                "body": (
                    "Cada usuario autorizado es responsable de mantener la confidencialidad de sus credenciales y "
                    "tokens de acceso, notificando de inmediato a contacto@dagrobi.com cualquier uso no autorizado. "
                    "Queda estrictamente prohibido vulnerar controles de acceso, extraer masivamente bases de datos "
                    "mediante bots no autorizados, inyectar código malicioso o infringir la Ley 1273 de 2009 sobre "
                    "protección de la información y los datos en Colombia."
                ),
                "bullets": [],
            },
            {
                "heading": "3. POLÍTICA DE USO RESPONSABLE DE PANCHAAI Y DATAMASTER-AI (ISO/IEC 42001)",
                "body": "El uso de los módulos de Inteligencia Artificial Generativa y Predictiva se rige por las siguientes garantías y deberes:",
                "bullets": [
                    "Transparencia y Supervisión Humana (HITL): El usuario es informado en todo momento cuando interactúa con un sistema de IA. Toda sugerencia analítica, borrador o proyección debe ser revisada por un profesional competente antes de su ejecución.",
                    "Aislamiento y Privacidad de Prompts: Las consultas empresariales del cliente no se comparten con otros clientes ni alimentan conjuntos públicos de entrenamiento.",
                    "Prohibición de Uso Ilícito o Sensible sin Autorización: El usuario se abstendrá de ingresar secretos de terceros sin permiso, contraseñas en texto plano o datos sensibles no autorizados.",
                ],
            },
            {
                "heading": "4. PROPIEDAD INTELECTUAL, FUENTES OFICIALES Y LIMITACIÓN DE RESPONSABILIDAD",
                "body": (
                    "Las marcas StatsolBI, DagroBI y PanchaAI, su software, modelos y diseños están protegidos por "
                    "la Ley 23 de 1982 y la Decisión 486 CAN. Cuando la plataforma consolide indicadores públicos "
                    "(como DANE-SIPSA, UPRA-EVA, ICA o IDEAM), su actualización depende de la disponibilidad y "
                    "exactitud de la entidad oficial emisora. La plataforma no presta asesoría jurídica, tributaria "
                    "ni financiera autónoma."
                ),
                "bullets": [],
            },
            {
                "heading": "5. PROTECCIÓN DE DATOS PERSONALES (LEY 1581 DE 2012) Y LEY APLICABLE",
                "body": (
                    "Todo tratamiento de datos personales de usuarios registrados se rige por la Política Integral "
                    "de Tratamiento de Datos Personales de StatsolBI & DagroBI y la Ley 1581 de 2012, pudiendo "
                    "ejercer Derechos ARCO en contacto@dagrobi.com. Estos Términos se rigen por las leyes de la "
                    "República de Colombia."
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "cliente_razon_social": "",
            "cliente_nit": "",
            "plan_contratado": "",
        },
    }


def build_otrosi_modificatorio() -> dict[str, Any]:
    vars_map = _common_lead_vars()
    vars_map["modificacion_objeto"] = ""
    return {
        "id": "otrosi-modificatorio",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-OTR-2026",
        "title": "Otrosí Modificatorio y Acta Formal de Control de Cambios B2B",
        "subtitle": "Modificación Bilateral de Alcance, Entregables, Plazo o Valor sin Novación Contractual",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Otrosí / Adenda",
        "standards": "Código de Comercio · Código Civil Arts. 1602 y 1693 · Ley 1581 de 2012 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": True,
        "include_signatures": True,
        "payment_reference": "{{codigo_contable}}",
        "left_party": "POR STATSOLBI & DAGROBI",
        "right_party": "POR EL CONTRATANTE — {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "CLÁUSULA PRIMERA — ANTECEDENTES E IDENTIFICACIÓN DEL CONTRATO PRINCIPAL",
                "body": (
                    "Entre StatsolBI & DagroBI (NIT 1019606600-1) y {{cliente_razon_social}} (NIT {{cliente_nit}}), "
                    "representada por {{cliente_representante}} ({{cliente_cargo}}), quienes tienen suscrito y "
                    "vigente el Contrato / Orden de Servicio bajo referencia {{codigo_contable}} correspondiente al "
                    "proyecto {{proyecto_nombre}}, se celebra el presente Otrosí Modificatorio en fecha {{fecha_emision}}."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SEGUNDA — MODIFICACIONES TÉCNICAS, DE ALCANCE Y CRONOGRAMA ACORDADAS",
                "body": (
                    "Por mutuo acuerdo, las Partes modifican el alcance, plazo y/o entregables del Contrato "
                    "Principal en los siguientes términos específicos:\n\n"
                    "Descripción del Cambio Aprobado: {{modificacion_objeto}}\n\n"
                    "Nuevos Servicios / Alcance Integrado: {{servicios_codigos}} ({{alcance_resumen}}) · Plazo "
                    "adicional o actualizado: {{plazo_semanas}}."
                ),
                "bullets": [
                    "Entregable Actualizado 1: {{entregable_1}}",
                    "Entregable Actualizado 2: {{entregable_2}}",
                ],
            },
            {
                "heading": "CLÁUSULA TERCERA — IMPACTO ECONÓMICO Y RÉGIMEN TRIBUTARIO APLICABLE",
                "body": (
                    "El valor adicional o actualizado acordado bajo el presente Otrosí se liquida conforme a la "
                    "siguiente tabla y estructura fiscal oficial:\n\n" + FISCAL_CLAUSE
                ),
                "bullets": [],
                "table": _financial_breakdown_table(),
            },
            {
                "heading": "CLÁUSULA CUARTA — AUSENCIA DE NOVACIÓN, HABEAS DATA (LEY 1581 DE 2012) Y VIGENCIA",
                "body": (
                    "De conformidad con el artículo 1693 del Código Civil, el presente Otrosí no constituye "
                    "novación de las obligaciones del Contrato Principal. Todas las demás cláusulas del Contrato "
                    "Marco, incluyendo propiedad intelectual, confidencialidad (NDA), limitación de responsabilidad "
                    "y cumplimiento integral de la Ley 1581 de 2012 y el Decreto 1377 de 2013 sobre protección de "
                    "datos personales, permanecen plenamente vigentes e inalteradas.\n\n" + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": vars_map,
    }


def build_paz_y_salvo() -> dict[str, Any]:
    return {
        "id": "paz-y-salvo",
        "group": "PAQUETE_CLIENTES",
        "code": "SB-PAZ-2026",
        "title": "Acuerdo de Terminación, Liquidación Definitiva y Paz y Salvo Mutuo",
        "subtitle": "Cierre Contractual B2B, Finiquito Financiero, Offboarding Técnico y Supresión Certificada Ley 1581",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Terminación y Paz y Salvo",
        "standards": "Código Civil Arts. 1602 y 1625 · Código de Comercio · Ley 1581 de 2012 · Ley 527 de 1999",
        "client_facing": True,
        "include_wompi": False,
        "include_signatures": True,
        "left_party": "POR STATSOLBI & DAGROBI",
        "right_party": "POR {{cliente_razon_social}}",
        "right_role": "{{cliente_cargo}}",
        "right_signer_name": "{{cliente_representante}}",
        "right_signer_doc": "{{cliente_documento_rep}}",
        "sign_city": "{{cliente_ciudad}}",
        "sections": [
            {
                "heading": "CLÁUSULA PRIMERA — IDENTIFICACIÓN Y TERMINACIÓN POR MUTUO ACUERDO",
                "body": (
                    "En {{cliente_ciudad}}, el día {{fecha_emision}}, StatsolBI & DagroBI (NIT 1019606600-1) y "
                    "{{cliente_razon_social}} (NIT {{cliente_nit}}), representada por {{cliente_representante}} "
                    "({{cliente_cargo}}), acuerdan en ejercicio del artículo 1602 del Código Civil dar por "
                    "terminada y liquidada definitivamente la relación contractual identificada con expediente "
                    "{{codigo_contable}} correspondiente al proyecto {{proyecto_nombre}} ({{servicios_codigos}})."
                ),
                "bullets": [],
                "table": {
                    "headers": ["Concepto de Liquidación Final", "Estado / Valor Verificado"],
                    "rows": [
                        ["Expediente / Contrato Liquidado", "{{codigo_contable}} — {{proyecto_nombre}}"],
                        ["Estado Técnico de Entregables", "100% Entregados y Recibidos a Satisfacción"],
                        ["Valor Total Ejecutado y Facturado", "{{valor_total_cop}}"],
                        ["Saldo Pendiente exigible entre las Partes", "$0 COP — Totalmente Cancelado"],
                    ],
                    "col_widths_cm": [6.5, 10.69],
                },
            },
            {
                "heading": "CLÁUSULA SEGUNDA — DECLARACIÓN RECÍPROCA DE PAZ Y SALVO INTEGRAL",
                "body": (
                    "Verificado el cumplimiento técnico y el pago íntegro de las facturas emitidas, las Partes se "
                    "otorgan recíproco, amplio, total e irrevocable PAZ Y SALVO por todo concepto comercial, civil, "
                    "técnico y financiero derivado de la ejecución y terminación del expediente {{codigo_contable}}, "
                    "renunciando a cualquier reclamación posterior por los hechos aquí liquidados."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA TERCERA — OFFBOARDING TÉCNICO Y SUPRESIÓN CERTIFICADA DE DATOS (LEY 1581 DE 2012)",
                "body": (
                    "Dentro de los diez (10) días hábiles siguientes a la firma del presente Acuerdo, StatsolBI & "
                    "DagroBI completará la revocación definitiva de tokens, VPNs o cuentas técnicas temporales y "
                    "ejecutará la supresión segura e irreversible de cualquier copia operativa de bases de datos "
                    "personales recibidas de {{cliente_razon_social}} en calidad de Encargado, en estricto "
                    "cumplimiento de la Ley 1581 de 2012 y el Decreto 1377 de 2013, conservando únicamente los "
                    "soportes contables y contractuales exigidos por el artículo 28 de la Ley 962 de 2005."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA CUARTA — SUPERVIVENCIA DE OBLIGACIONES POST-CONTRACTUALES Y FIRMA",
                "body": (
                    "Sobreviven expresamente a la presente liquidación las cláusulas de titularidad de Propiedad "
                    "Intelectual (cesión sobre desarrollos a la medida pagados y reserva de Background IP de "
                    "StatsolBI & DagroBI) y las obligaciones mutuas de Confidencialidad y Secreto Empresarial por "
                    "el término pactado.\n\n" + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "codigo_contable": "",
            "cliente_razon_social": "",
            "cliente_nit": "",
            "cliente_ciudad": "",
            "cliente_representante": "",
            "cliente_cargo": "",
            "cliente_documento_rep": "",
            "proyecto_nombre": "",
            "servicios_codigos": "",
            "valor_total_cop": "",
        },
    }


def build_cesion_pi() -> dict[str, Any]:
    return {
        "id": "cesion-pi",
        "group": "INTERNO_AUDITABLE",
        "code": "LEG-PI-01",
        "title": "Contrato Formal de Cesión de Derechos Patrimoniales de Propiedad Intelectual",
        "subtitle": "Transferencia Exclusiva de Software, Modelos ML, Arquitecturas y Documentación Creada por Encargo",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Propiedad Intelectual",
        "standards": "Ley 23 de 1982 Arts. 20 y 183 · Ley 1450 de 2011 Art. 28 · Decisiones 351 y 486 CAN · Ley 1581 de 2012",
        "client_facing": False,
        "include_wompi": False,
        "include_signatures": True,
        "left_party": "EL CESIONARIO — STATSOLBI & DAGROBI",
        "right_party": "EL CEDENTE — {{cedente_nombre}}",
        "right_role": "Autor / Desarrollador / Contratista por Encargo",
        "right_signer_name": "{{cedente_nombre}}",
        "right_signer_doc": "{{cedente_documento}}",
        "sections": [
            {
                "heading": "CLÁUSULA PRIMERA — PARTES Y OBRA CREADA POR ENCARGO",
                "body": (
                    "Entre {{cedente_nombre}}, identificado(a) con documento/NIT {{cedente_documento}}, en calidad "
                    "de EL CEDENTE, y StatsolBI & DagroBI (NIT 1019606600-1), en calidad de EL CESIONARIO, se "
                    "suscribe el presente Contrato de Cesión Total de Derechos Patrimoniales de Autor y Propiedad "
                    "Industrial conforme a los artículos 20 y 183 de la Ley 23 de 1982 (modificados por los "
                    "artículos 28 y 30 de la Ley 1450 de 2011) y las Decisiones Andinas 351 y 486 de la CAN."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA SEGUNDA — ALCANCE TOTAL, MUNDIAL E IRREVOCABLE DE LA CESIÓN PATRIMONIAL",
                "body": (
                    "EL CEDENTE transfiere de manera total, exclusiva, irrevocable, sin limitación territorial "
                    "(ámbito mundial) y por todo el término máximo de protección legal, la totalidad de los "
                    "derechos patrimoniales de reproducción, transformación, compilación, despliegue cloud, "
                    "distribución, comunicación pública, sublicenciamiento y cesión a clientes finales sobre el "
                    "código fuente, pipelines ETL, modelos de Machine Learning, prompts, interfaces UX/UI, "
                    "diagramas BPMN/UML y documentación técnica elaborados para el proyecto {{proyecto_nombre}} "
                    "(Ref. {{codigo_contable}}). Se respetan los derechos morales inalienables del artículo 30 de "
                    "la Ley 23 de 1982."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA TERCERA — ORIGINALIDAD, LICENCIAS OPEN SOURCE E INDEMNIDAD",
                "body": (
                    "EL CEDENTE declara bajo gravedad de juramento que los activos entregados son creación original "
                    "suya, no infringen secretos ni derechos de terceros y no incorporan librerías bajo licencias "
                    "copyleft contaminantes (como GPL/AGPL) sin aprobación escrita previa de arquitectura, "
                    "obligándose a mantener indemne a StatsolBI & DagroBI frente a cualquier reclamación de terceros."
                ),
                "bullets": [],
            },
            {
                "heading": "CLÁUSULA CUARTA — RESERVA INDUSTRIAL, PROTECCIÓN DE DATOS (LEY 1581 DE 2012) Y FIRMA",
                "body": (
                    "EL CEDENTE se obliga a entregar todos los repositorios y artefactos sin retener copias locales "
                    "de código ni bases de datos personales procesadas durante el encargo, guardando secreto "
                    "empresarial por cinco (5) años y autorizando el tratamiento de sus propios datos contractuales "
                    "y tributarios por StatsolBI & DagroBI conforme a la Ley 1581 de 2012 (canal ARCO: "
                    "contacto@dagrobi.com).\n\n" + SIGNATURE_VALIDITY_CLAUSE
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "codigo_contable": "",
            "cedente_nombre": "",
            "cedente_documento": "",
            "proyecto_nombre": "",
        },
    }


def build_guia_tributaria() -> dict[str, Any]:
    return {
        "id": "guia-tributaria",
        "group": "LEGAL_TRIBUTARIO",
        "code": "LEG-TRI-01",
        "title": "Manual Oficial de Política Tributaria, Contable y Facturación Colombia",
        "subtitle": "Cobro de Servicios + Impuestos (+10% ReteFuente + 1% ReteICA) · Umbral No Responsable de IVA ($54.000.000 COP)",
        "version": "3.0",
        "date": "{{fecha_emision}}",
        "unit": "STATSOLBI & DAGROBI",
        "category": "Manual Tributario",
        "standards": "Estatuto Tributario Art. 437 Par. 3 y Art. 392 · PUC Decreto 2650 · NIIF PyMEs · Ley 43 de 1990 · Ley 1581 de 2012",
        "client_facing": False,
        "include_wompi": False,
        "include_signatures": True,
        "left_party": "DIRECCIÓN GENERAL — STATSOLBI & DAGROBI",
        "right_party": "REVISIÓN CONTABLE — {{contador_nombre}}",
        "right_role": "Contador Público Titulado (Ley 43 de 1990)",
        "right_signer_name": "{{contador_nombre}}",
        "sections": [
            {
                "heading": "1. IDENTIFICACIÓN TRIBUTARIA Y VIGENCIA FISCAL",
                "body": (
                    "El presente Manual establece las reglas obligatorias de liquidación tributaria, facturación "
                    "electrónica, registro contable PUC y pasarela Wompi para las unidades StatsolBI y DagroBI "
                    "(NIT 1019606600-1) durante la vigencia fiscal {{vigencia_fiscal}} (revisado el {{fecha_emision}})."
                ),
                "bullets": [],
            },
            {
                "heading": "2. REGLA DE FACTURACIÓN: VALOR SERVICIOS + IMPUESTOS DE RETENCIÓN (+10% + 1%)",
                "body": (
                    "Al emitir cualquier cotización, Orden de Servicio o Factura de Venta B2B, el sistema contable "
                    "cobra el Valor Neto del Servicio y le SUMA el once por ciento (+11%) correspondiente a las "
                    "retenciones practicadas en Colombia: diez por ciento (+10%) de Retención en la Fuente (PUC "
                    "135515) y uno por ciento (+1%) de ReteICA Bogotá D.C. (PUC 135518)."
                ),
                "bullets": [
                    "Regla de confidencialidad contable: El cálculo interno del beneficio neto libre de impuestos ('lo que nos queda') se registra exclusivamente en el libro y tablero interno de finanzas y NUNCA se imprime en la factura ni en los documentos entregados al cliente.",
                ],
                "table": {
                    "headers": ["Concepto en Factura (Ejemplo Base $4.000.000)", "Fórmula Oficial", "Monto COP"],
                    "rows": [
                        ["Valor Base Neto del Servicio (S1–S6 / SaaS)", "Precio catálogo tras descuento", "$4.000.000"],
                        ["(+) Retención en la Fuente (10%)", "10% x Valor Base Servicio", "+$400.000"],
                        ["(+) ReteICA Bogotá D.C. (1%)", "1% x Valor Base Servicio", "+$40.000"],
                        ["(+) IVA (No Responsable si beneficio anual <= $54M)", "0% (o 19% solo si supera $54.000.000)", "$0"],
                        ["TOTAL FACTURA EMITIDA AL CLIENTE", "Base + 11% Retenciones (+ IVA si aplica)", "$4.440.000"],
                    ],
                    "col_widths_cm": [7.2, 6.19, 3.8],
                    "right_align_cols": [2],
                },
            },
            {
                "heading": "3. CONDICIÓN DE NO RESPONSABLE DE IVA Y CONTROL DEL UMBRAL DE $54.000.000 COP",
                "body": (
                    "StatsolBI & DagroBI actúa como No Responsable de IVA (0%) conforme al Parágrafo 3 del Artículo "
                    "437 del Estatuto Tributario mientras el beneficio neto anual acumulado sin impuestos no exceda "
                    "los cincuenta y cuatro millones de pesos ($54.000.000 COP). El motor contable "
                    "(ivaThresholdPolicy.js) evalúa automáticamente el acumulado anual: mientras sea <= $54.000.000 "
                    "COP aplica IVA 0%; en cuanto exceda $54.000.000 COP habilita automáticamente el cobro y "
                    "contabilización de IVA del 19% (PUC 240805) previa actualización del RUT ante la DIAN."
                ),
                "bullets": [],
            },
            {
                "heading": "4. DINÁMICA CONTABLE PUC (DECRETO 2650) Y CONCILIACIÓN WOMPI SHA-256",
                "body": (
                    "Cada factura se integra con Wompi Colombia generando firma criptográfica SHA-256 sobre "
                    "(referencia + monto_exacto_en_centavos + COP + secreto_integridad) para garantizar recaudo por "
                    "el centavo exacto facturado, y se contabiliza en partida doble bajo las cuentas PUC 4155 "
                    "(Ingresos operacionales), 130505 (Clientes nacionales), 135515 (Anticipo ReteFuente 10%), "
                    "135518 (Anticipo ReteICA 1%) y 111005 (Bancos / Recaudo Wompi)."
                ),
                "bullets": [],
            },
            {
                "heading": "5. RESERVA CONTABLE Y PROTECCIÓN DE DATOS FINANCIEROS (LEY 1581 DE 2012)",
                "body": (
                    "Los libros, comprobantes, RUTs de terceros y soportes contables gozan de reserva legal "
                    "conforme al artículo 61 del Código de Comercio y la Ley 1581 de 2012, custodiándose bajo "
                    "acceso restringido a los roles ADMIN, DIR y HR-FIN por el término legal de diez (10) años "
                    "(Art. 28 Ley 962 de 2005)."
                ),
                "bullets": [],
            },
        ],
        "variables": {
            "fecha_emision": "",
            "contador_nombre": "",
            "vigencia_fiscal": "",
        },
    }


ALL_BUILDERS = [
    build_carta_proyecto,
    build_contrato_b2b,
    build_orden_servicio_sow,
    build_propuesta_comercial,
    build_nda_mutuo,
    build_dpa_ley_1581,
    build_politica_ley_1581,
    build_autorizacion_datos,
    build_acta_entrega,
    build_sla_tecnico,
    build_contrato_saas_ia,
    build_terminos_ia,
    build_otrosi_modificatorio,
    build_paz_y_salvo,
    build_cesion_pi,
    build_guia_tributaria,
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for builder in ALL_BUILDERS:
        spec = builder()
        target = OUT_DIR / f"{spec['id']}.json"
        target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] {target.name:28s} | v{spec['version']} | {len(spec['sections']):2d} secciones | {spec['code']}")
    print(f"\nTotal plantillas estándar v3.0 generadas: {len(ALL_BUILDERS)} en {OUT_DIR}")


if __name__ == "__main__":
    main()
