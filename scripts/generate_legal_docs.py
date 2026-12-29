"""
Master Generator for the Complete Auditable Legal & Tax Word (.docx) Suite
of DagroBI (dagrobi.com) & StatsolBI (statsolbi.com).

Generates 10 publication-grade Word documents in Base/docs/10-legal/word/
following Colombian commercial, tax, civil, IP, data protection, and ISO standards.
"""

from __future__ import annotations

from pathlib import Path

from legal_docx_engine import BrandAssets, CorporateDocBuilder, DocumentMeta

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "Base" / "docs" / "10-legal" / "word"
ASSETS = BrandAssets(
    logo_official=ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
    isotipo=ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
    wompi_qr=ROOT / "Base" / "social_networks" / "brand_assets" / "wompi-qr-pago.png",
)
TODAY = "2026-12-28"


def build_01_guia_tributaria() -> Path:
    meta = DocumentMeta(
        code="LEG-TRI-01",
        title="Guía Tributaria, Contable y de Cumplimiento Fiscal en Colombia (2026)",
        subtitle="Manual Oficial de Tributación, PUC, IVA, Retefuente, ICA Bogotá y Obligaciones DIAN para StatsolBI & DagroBI",
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Manual Tributario y Contable",
        bpmn_process="P-MIS-04 · P-APO-02",
        standards="Estatuto Tributario · Ley 2277/2022 · Res. DIAN 000238/2025 · Acuerdo 1084/2026 · NIIF PyMEs",
        custodian="HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_callout(
        "AVISO LEGAL Y CONTABLE (LEY 43 DE 1990)",
        "Este manual constituye una guía técnica de planeación y cumplimiento tributario elaborada conforme a la normativa vigente en Colombia para 2026 (UVT = $52.374 COP). Toda declaración oficial ante la DIAN o la Secretaría Distrital de Hacienda debe ser validada y suscrita por un Contador Público titulado.",
        kind="warning",
    )

    b.add_section("1. IDENTIDAD CORPORATIVA Y PARÁMETROS TRIBUTARIOS 2026")
    b.add_paragraph(
        "DagroBI (https://dagrobi.com) y su unidad de ingeniería y consultoría StatsolBI (https://statsolbi.com), identificadas bajo el NIT Oficial 1019606600-1 con domicilio en Bogotá D.C., prestan servicios B2B de analítica agroindustrial, computación en la nube (SaaS), licenciamiento de agentes de IA (DataMaster-AI / Pancha AI), ingeniería de procesos BPMN 2.0 (S1), ciencia de datos ML/Simplex (S2), analítica BI (S3), curaduría DAMA-DMBOK 2 (S4), FinOps (S5) e ingeniería de software a la medida (S6)."
    )
    b.add_table(
        headers=("Parámetro Fiscal Colombia 2026", "Valor / Regla Vigente", "Norma Aplicable"),
        rows=[
            ("Valor de la UVT 2026", "$52.374 COP (+5,17% IPC)", "Resolución DIAN 000238 del 15/12/2025"),
            ("Sanción Mínima DIAN (10 UVT)", "$523.740 COP", "Art. 639 Estatuto Tributario (ET)"),
            ("Tope Responsable IVA (Persona Natural)", "3.500 UVT ($183.309.000 COP)", "Art. 437 Par. 3 ET (S.A.S. es responsable desde $0)"),
            ("Tarifa General de IVA", "19% sobre base gravable", "Art. 468 ET"),
            ("Exclusión IVA Cloud Computing / Hosting", "0% Excluido (si cumple 5 criterios DIAN)", "Art. 476 Num. 21 ET · Concepto DIAN 017056"),
            ("Tarifa Renta Personas Jurídicas (Ordinario)", "35% sobre renta líquida gravable", "Art. 240 ET"),
            ("Base Mínima Retefuente Servicios Generales", "2 UVT ($104.748 COP)", "Decreto 572 de 2025 / ET"),
            ("Base Mínima Honorarios y Licenciamiento SW", "$0 COP (aplica desde el primer peso)", "Art. 392 ET / Decreto 1625 de 2016"),
        ],
        col_widths_cm=(5.8, 5.4, 5.99),
    )

    b.add_section("2. CÓDIGOS CIIU OBLIGATORIOS EN EL RUT Y TARIFAS ICA BOGOTÁ 2026")
    b.add_paragraph(
        "Para evitar glosas tributarias o rechazos de retenciones por parte de clientes corporativos, el RUT (Casillas 46–50) y el RIT en Bogotá deben incluir exactamente las actividades económicas que respaldan el catálogo S1–S6, DagroBI SaaS y DataMaster-AI:"
    )
    b.add_table(
        headers=("Orden RUT", "CIIU", "Descripción Oficial DANE", "Servicios Cubiertos", "ICA Bogotá 2026"),
        rows=[
            ("Principal", "6201", "Desarrollo de sistemas informáticos (análisis, diseño, programación, pruebas)", "S6 Software, S2 ML/Simplex, AgroStatsApp", "10 × 1.000 (1,0%)"),
            ("Secundaria 1", "6311", "Procesamiento de datos, alojamiento (hosting) y actividades relacionadas", "DagroBI SaaS, DataMaster-AI, S4 Curaduría DAMA", "10 × 1.000 (1,0%)"),
            ("Secundaria 2", "7020", "Actividades de consultoría de gestión", "S1 BPMN 2.0, S5 FinOps, S3 Analítica BI", "8 × 1.000 (0,8%)"),
            ("Secundaria 3", "6202", "Consultoría informática y administración de instalaciones informáticas", "Mantenimiento mensual apps, soporte SLA, Cloud", "10 × 1.000 (1,0%)"),
        ],
        col_widths_cm=(2.1, 1.4, 5.5, 5.2, 2.99),
    )

    b.add_section("3. MATRIZ TRIBUTARIA Y PUC POR CADA SERVICIO DEL CATÁLOGO")
    b.add_table(
        headers=("Servicio / Unidad", "Tarifas Vigentes (COP)", "CIIU", "IVA 2026", "Retefuente Renta", "ReteICA", "PUC"),
        rows=[
            ("[STATSOLBI] S1 · Procesos BPMN 2.0", "$1.054.500 – $4.939.500", "7020", "19%", "11% Honorarios (PJ) / 10% (PN)", "8×1000", "415505"),
            ("[STATSOLBI] S2 · Ciencia de Datos ML", "$1.609.500 – $6.937.500", "6201", "19%", "11% Consultoría / 3,5% Licenc. SW", "10×1000", "415505"),
            ("[DAGROBI] S3 · Analítica y BI Nacional", "$950.000 – $4.250.000", "7020", "19%", "11% Consultoría / 4% Serv. Técnico", "8×1000", "415505"),
            ("[STATSOLBI] S4 · Curaduría DAMA 2", "$1.221.000 – $5.272.500", "6311", "19%", "4% Serv. Técnico / 11% Gobierno", "10×1000", "415505"),
            ("[STATSOLBI] S5 · FinOps Operativo", "$1.332.000 – $5.494.500", "7020", "19%", "11% Honorarios / Consultoría", "8×1000", "415505"),
            ("[STATSOLBI] S6 · Ingeniería Software", "$2.220.000 – $11.100.000", "6201", "19%", "3,5% Lic./Des. SW (desde $0)", "10×1000", "415505"),
            ("[DAGROBI] Suite DagroBI SaaS (Mes)", "$600.000 – $1.400.000", "6311", "0% Excl.* / 19%", "3,5% SW / 4% Cloud", "10×1000", "413505"),
            ("[DAGROBI] Agente DataMaster-AI (Mes)", "$475.000 / mes", "6311", "0% Excl.* / 19%", "3,5% Licenciamiento SW", "10×1000", "415510"),
            ("Mantenimiento Apps & Soporte SLA", "Según contrato mensual", "6202", "19%", "4% Servicios (base ≥ 2 UVT)", "10×1000", "415505"),
            ("Exportación de Servicios (Exterior)", "Tarifa USD / COP", "6201", "0% Exento", "0% (Art. 481 lit. c ET)", "0%", "415505"),
        ],
        col_widths_cm=(3.9, 3.1, 1.2, 1.8, 3.8, 1.69, 1.7),
    )
    b.add_callout(
        "CRITERIO DIAN PARA EXCLUSIÓN DE IVA EN SAAS (ART. 476 NUM. 21 ET)",
        "La exclusión de IVA (0%) en DagroBI SaaS y DataMaster-AI únicamente procede cuando se acredita la prestación directa de computación en la nube cumpliendo las 5 características del Concepto Unificado DIAN 017056 (autoservicio bajo demanda, acceso amplio a red, asignación común de recursos, rápida elasticidad y servicio medible). En caso contrario, o si se factura licencia tradicional, debe liquidarse IVA del 19%. Adicionalmente, las reformas recientes proyectan una transición gradual a IVA 5% desde 2028, lo cual deberá monitorearse anualmente.",
        kind="info",
    )

    b.add_section("4. SIMULACIÓN DE FACTURACIÓN Y ASIENTO EN PARTIDA DOBLE (PUC)")
    b.add_paragraph(
        "Ejemplo real auditable: Venta del servicio [STATSOLBI] S6 · Ingeniería de Software (Plan Estándar) por $4.440.000 COP a un cliente Persona Jurídica agente retenedor en Bogotá D.C., aplicando IVA 19%, Retefuente 3,5% (desarrollo/licenciamiento software) y ReteICA 10×1000:"
    )
    b.add_table(
        headers=("Cuenta PUC", "Descripción de la Cuenta (Decreto 2650 / NIIF PyMEs)", "Débito (COP)", "Crédito (COP)"),
        rows=[
            ("130505", "Clientes Nacionales B2B (Neto a recaudar vía Wompi / Banco)", "$5.083.800", "$0"),
            ("135515", "Anticipo Retención en la Fuente (3,5% s/ $4.440.000)", "$155.400", "$0"),
            ("135518", "Anticipo Impuesto Industria y Comercio — ReteICA (10×1000)", "$44.400", "$0"),
            ("415505", "Ingresos Consultoría, Ciencia de Datos e Ingeniería Software", "$0", "$4.440.000"),
            ("240801", "IVA Generado por Ventas (19% s/ $4.440.000)", "$0", "$843.600"),
            ("TOTAL", "VERIFICACIÓN PARTIDA DOBLE (Σ Débitos = Σ Créditos)", "$5.283.600", "$5.283.600"),
        ],
        col_widths_cm=(2.3, 9.29, 2.8, 2.8),
        right_align_cols={2, 3},
    )
    b.add_wompi_payment_box()

    b.add_section("5. OBLIGACIONES FORMALES ANTE DIAN, SDH BOGOTÁ, CÁMARA DE COMERCIO Y UGPP")
    b.add_bullets([
        ("Facturación Electrónica de Venta (FEV) y RADIAN: ", "Expedir factura electrónica con validación previa DIAN (XML + CUFE) por cada servicio o suscripción. En ventas a crédito, emitir y verificar los eventos de acuse de recibo y aceptación en RADIAN para validez del título valor."),
        ("Documento Soporte Electrónico (DSE): ", "Obligatorio emitir DSE ante la DIAN cada vez que se paguen honorarios a contratistas independientes no obligados a facturar (LEG-LAB-01), requisito indispensable para la deducibilidad en Renta."),
        ("Declaración de IVA (Formulario 300): ", "Bimestral para empresas nuevas durante su primer año fiscal o con ingresos ≥ 92.000 UVT; cuatrimestral si los ingresos del año anterior fueron inferiores a 92.000 UVT."),
        ("Retención en la Fuente (Formulario 350): ", "Declaración y pago mensual obligatorio si la entidad es agente retenedor (todas las Personas Jurídicas / S.A.S. lo son por mandato legal)."),
        ("Impuesto sobre la Renta o Régimen Simple (RST): ", "Declaración anual (F. 110 PJ / F. 210 PN). Se recomienda evaluar anualmente el Régimen Simple de Tributación (RST, Arts. 903–916 ET), pues integra Renta + ICA en un solo pago bimestral (F. 2593) y exime a la empresa de sufrir retenciones en la fuente y ReteICA."),
        ("ICA y ReteICA Bogotá (SDH): ", "Inscripción en RIT Bogotá; declaración bimestral si el impuesto a cargo del año anterior superó 391 UVT, o anual si fue inferior; más 15% de Impuesto de Avisos y Tableros si se exhiben avisos físicos."),
        ("Información Exógena (Nacional y Distrital): ", "Reporte anual de terceros, ingresos, pagos, IVA y retenciones conforme a las resoluciones vigentes de la DIAN y la SDH."),
        ("Renovación Matrícula Mercantil: ", "Obligatoria cada año antes del 31 de marzo ante la Cámara de Comercio de Bogotá."),
        ("Control UGPP y Seguridad Social de Contratistas: ", "Exigir planilla PILA pagada sobre el 40% del valor mensual del contrato (IBC mínimo 1 SMMLV) antes de autorizar cualquier pago igual o superior a 1 SMMLV."),
    ])

    b.add_section("6. COMPARATIVO SOCIETARIO: PERSONA NATURAL VS. S.A.S.")
    b.add_table(
        headers=("Criterio Estratégico", "Persona Natural Comerciante", "Sociedad por Acciones Simplificada (S.A.S.)"),
        rows=[
            ("Responsabilidad Patrimonial", "Ilimitada (compromete patrimonio personal)", "Limitada al monto de los aportes (protección patrimonial)"),
            ("Responsabilidad de IVA", "No responsable si ingresos < 3.500 UVT ($183,3M)", "Responsable de IVA desde el primer peso gravado"),
            ("Tarifa Impuesto de Renta", "Progresiva 0% a 39% (Art. 241 ET)", "Tarifa fija 35% (Régimen Ordinario) o tarifas RST"),
            ("Contratación B2B Corporativa", "Restringida en gremios y grandes empresas", "Estándar preferido para contratos S1–S6 y licitaciones"),
            ("Recomendación Contable-Legal", "Viable solo en fase temprana (< $180M/año)", "Altamente recomendada para escalar StatsolBI & DagroBI"),
        ],
        col_widths_cm=(4.2, 6.2, 6.79),
    )

    b.add_audit_and_signature_block(
        left_party="POR STATSOLBI & DAGROBI (DIRECCIÓN GENERAL)",
        right_party="REVISIÓN CONTABLE / CONTADOR PÚBLICO EXTERNO",
        left_role="Director General (DIR) — NIT 1019606600-1",
        right_role="Contador Público — T.P. N° [COMPLETAR]",
    )
    return b.save(OUT_DIR / "01_Guia_Tributaria_y_Contable_Colombia_2026_DagroBI_StatsolBI.docx")


def build_02_contrato_marco_b2b() -> Path:
    meta = DocumentMeta(
        code="LEG-008-MSA",
        title="Contrato Marco de Prestación de Servicios B2B, Licenciamiento SaaS y SLA",
        subtitle="Instrumento Jurídico Comercial para Servicios [DAGROBI] y [STATSOLBI] (S1–S6, SaaS y DataMaster-AI)",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Contrato Comercial B2B",
        bpmn_process="P-MIS-01 · P-MIS-02 · P-MIS-03 · P-MIS-04 · P-APO-03",
        standards="Código de Comercio · Ley 527/1999 · Ley 23/1982 · Ley 1581/2012 · ISO 9001 · ISO/IEC 42001",
        custodian="HR-FIN / DA",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_callout(
        "REGLA DE CUSTODIA Y REVISIÓN LEGAL (POL-01 / POL-02)",
        "Los ejemplares suscritos con firmas, cédulas y anexos del Cliente deben archivarse exclusivamente en el Drive Corporativo Cifrado (Drive/Legal/Contratos/) y registrarse en Base/docs/10-legal/INDEX.md. Prohibido subir copias firmadas con PII a repositorios Git.",
        kind="warning",
    )

    b.add_section("1. IDENTIFICACIÓN DE LAS PARTES CONTRATANTES")
    b.add_table(
        headers=("Campo", "EL CONTRATISTA (StatsolBI & DagroBI)", "EL CLIENTE (Empresa B2B)"),
        rows=[
            ("Razón Social / Marca", "StatsolBI & DagroBI — [COMPLETAR Razón Social]", "[COMPLETAR: Razón Social Exacta]"),
            ("NIT (DIAN Mód-11)", "1019606600-1", "[COMPLETAR: NIT con Dígito de Verificación]"),
            ("Representante Legal", "[COMPLETAR: Nombre Completo]", "[COMPLETAR: Nombre Completo]"),
            ("Documento de Identidad", "[COMPLETAR — Custodiar en Drive Privado]", "[COMPLETAR — Custodiar en Drive Privado]"),
            ("Domicilio Principal", "Bogotá D.C., Colombia — [COMPLETAR Dirección]", "[COMPLETAR: Dirección y Ciudad]"),
            ("Régimen Tributario", "[COMPLETAR: Responsable IVA / Ordinario / RST]", "[COMPLETAR: Gran Contribuyente / Común / RST]"),
            ("Correo Notificaciones", "contacto@dagrobi.com", "[COMPLETAR: correo@cliente.com]"),
        ],
        col_widths_cm=(3.5, 6.85, 6.84),
    )

    b.add_section("2. CLÁUSULAS CONTRACTUALES")
    clauses = [
        ("PRIMERA — OBJETO Y UNIDADES DE NEGOCIO: ",
         "EL CONTRATISTA se obliga para con EL CLIENTE, de manera autónoma e independiente, a prestar los servicios tecnológicos, analíticos y/o de consultoría empresarial especificados en la Orden de Servicio (SOW — Anexo 1), clasificados según la unidad operativa: (a) [DAGROBI]: licenciamiento SaaS de la plataforma AgroStats/DagroBI, analítica de mercado nacional (S3) y agente DataMaster-AI; y (b) [STATSOLBI]: ingeniería de procesos BPMN 2.0 (S1), ciencia de datos ML/Simplex (S2), curaduría DAMA-DMBOK 2 (S4), FinOps (S5) e ingeniería de software a la medida (S6)."),
        ("SEGUNDA — DIFERENCIACIÓN DE MODALIDADES DE COBRO: ",
         "Las partes acuerdan expresamente la separación entre: (1) Servicios de Desarrollo y Consultoría (S1–S6) bajo modalidad de PAGO ÚNICO (One-Time) por entregables verificables conforme al marco PDCO y Puertas de Calidad (QG-1 a QG-5); y (2) Suscripciones SaaS, Agente IA y Mantenimiento de Aplicaciones Desplegadas bajo modalidad MENSUAL RECURRENTE, que cubren infraestructura Cloud, dominio/SSL, consumo de APIs/LLM, monitoreo y soporte técnico."),
        ("TERCERA — PRECIO, DESCUENTOS MULTI-SERVICIO E IMPUESTOS: ",
         "El valor total será el estipulado en el Anexo 1, alineado al tarifario oficial vigente. Los paquetes multi-servicio aplican descuentos automáticos no acumulables del 12% (2 servicios), 20% (3 servicios), 28% (4 servicios) y 35% tope máximo (5 o 6 servicios). A los valores netos se adicionará el IVA del 19% cuando corresponda conforme al Estatuto Tributario (o exclusión Art. 476 num. 21 ET si se pacta servicio Cloud puro), y EL CLIENTE practicará las retenciones de ley (Retefuente y ReteICA) entregando los certificados tributarios oportunamente."),
        ("CUARTA — FORMA DE PAGO, CÓDIGO CONTABLE Y FACTURACIÓN DIAN (P-MIS-04): ",
         "Para proyectos S1–S6 se pacta por defecto 50% de anticipo contra firma y 50% contra Acta de Entrega y Aceptación (LEG-ACTA-B2B). La aprobación del alcance genera un Código Contable único (CONT-YYYY-XXXX) y Pre-Factura con enlace oficial Wompi Bancolombia. Se admiten abonos parciales registrados en contabilidad PUC; la Factura Electrónica de Venta DIAN oficial se emitirá una vez verificado el recaudo del 100% del saldo pactado, salvo acuerdo escrito de facturación a crédito aprobado por DIR."),
        ("QUINTA — ACUERDO DE NIVEL DE SERVICIO (SLA) Y SOPORTE (P-APO-03): ",
         "Para servicios SaaS y mantenimiento recurrente vigentes, EL CONTRATISTA garantiza una disponibilidad objetivo del 99,5% mensual (excluyendo ventanas de mantenimiento programado notificadas con 24h de antelación y fallas atribuibles a proveedores externos de nube o internet del Cliente). Los tiempos máximos de primera respuesta en horario hábil (lunes a viernes 8:00 a.m. – 6:00 p.m. COT) son: Incidente Crítico < 4 horas; Prioridad Alta < 8 horas; Prioridad Normal < 24 horas."),
        ("SEXTA — PROPIEDAD INTELECTUAL (LEY 23 DE 1982 Y DECISIÓN 486 CAN): ",
         "1. Propiedad Preexistente (Background IP): EL CONTRATISTA conserva la titularidad exclusiva e inalienable sobre la plataforma DagroBI, AgroStatsApp, motores de IA (DataMaster-AI / Pancha AI), librerías reutilizables, metodologías PDCO, plantillas BPMN y know-how previo. 2. Entregables del Proyecto (Foreground IP): Previo pago íntegro del 100% del precio pactado, EL CLIENTE adquiere los derechos de uso o propiedad patrimonial sobre los entregables específicos desarrollados a su medida en el Anexo 1, manteniendo siempre la propiedad exclusiva de sus datos de negocio."),
        ("SÉPTIMA — CONFIDENCIALIDAD Y SECRETO EMPRESARIAL: ",
         "Las partes se obligan a guardar absoluta reserva sobre toda información técnica, comercial, financiera, bases de datos, tarifas, código fuente y estrategias intercambiadas, durante la vigencia del contrato y por cinco (5) años adicionales a su terminación, en concordancia con la Decisión 486 de la CAN y la Ley 256 de 1996."),
        ("OCTAVA — PROTECCIÓN DE DATOS PERSONALES (LEY 1581 DE 2012): ",
         "Cada parte garantiza el cumplimiento de la Ley Estatutaria 1581 de 2012 y el Decreto 1377 de 2013. Cuando EL CONTRATISTA procese datos personales suministrados por EL CLIENTE actuará como Encargado del Tratamiento siguiendo sus instrucciones documentadas y controles ISO/IEC 27001. EL CLIENTE declara contar con la autorización previa, expresa e informada de los titulares."),
        ("NOVENA — GOBIERNO DE IA Y DESCARGO ANALÍTICO (ISO/IEC 42001): ",
         "EL CLIENTE reconoce expresamente que los modelos estadísticos, pronósticos de precios agrícolas, algoritmos de Machine Learning, optimización Simplex y respuestas asistidas por IA constituyen herramientas cuantitativas de soporte a la toma de decisiones basadas en datos históricos y fuentes oficiales (DANE-SIPSA, UPRA-EVA, ICA, IDEAM). No constituyen garantía absoluta de resultados financieros, rendimientos comerciales ni precios futuros de mercado."),
        ("DÉCIMA — LIMITACIÓN DE RESPONSABILIDAD: ",
         "La responsabilidad acumulada máxima de EL CONTRATISTA por cualquier reclamación directa derivada de este contrato no excederá el cien por ciento (100%) de los honorarios efectivamente pagados por EL CLIENTE durante los últimos seis (6) meses por el servicio específico objeto del reclamo. En ningún caso habrá responsabilidad por lucro cesante, pérdida de oportunidad comercial o daños indirectos."),
        ("DÉCIMA PRIMERA — TERMINACIÓN ANTICIPADA Y SUSPENSIÓN POR MORA: ",
         "El incumplimiento de pago superior a quince (15) días calendario faculta a EL CONTRATISTA para suspender temporalmente el acceso a plataformas SaaS, APIs y entregables sin lugar a indemnización. Cualquiera de las partes podrá dar por terminado el contrato por incumplimiento grave no subsanado dentro de los quince (15) días hábiles siguientes al requerimiento escrito."),
        ("DÉCIMA SEGUNDA — CLÁUSULA PENAL Y MÉRITO EJECUTIVO: ",
         "El incumplimiento grave e injustificado de las obligaciones esenciales causará a cargo de la parte incumplida una pena pecuniaria equivalente al diez por ciento (10%) del valor total de la Orden de Servicio vigente, exigible sin necesidad de requerimiento judicial (Art. 1592 Código Civil). Este contrato junto con las facturas electrónicas aceptadas presta mérito ejecutivo."),
        ("DÉCIMA TERCERA — NO EXCLUSIVIDAD, INDEPENDENCIA Y NO SOLICITACIÓN: ",
         "Este contrato es de naturaleza estrictamente comercial y no genera relación laboral, sociedad de hecho ni mandato entre las partes. Durante su vigencia y por doce (12) meses posteriores, ninguna parte podrá contratar directa o indirectamente al personal técnico asignado por la otra sin autorización previa y escrita."),
        ("DÉCIMA CUARTA — SOLUCIÓN DE CONTROVERSIAS, LEY APLICABLE Y FIRMA ELECTRÓNICA: ",
         "El contrato se rige por las leyes de la República de Colombia. Cualquier diferencia se resolverá inicialmente por arreglo directo (15 días hábiles); de persistir, se acudirá a conciliación ante el Centro de Arbitraje y Conciliación de la Cámara de Comercio de Bogotá y, en su defecto, a la jurisdicción ordinaria de Bogotá D.C. Las partes aceptan la plena validez jurídica de la firma electrónica o digital conforme a la Ley 527 de 1999 y el Decreto 2364 de 2012."),
    ]
    for prefix, text in clauses:
        b.add_paragraph(text, bold_prefix=prefix)

    b.add_wompi_payment_box()

    b.add_section("3. ANEXO 1 — ORDEN DE SERVICIO (SOW) RELLENABLE")
    b.add_table(
        headers=("Código Servicio", "Unidad", "Descripción del Entregable / Plan", "Modalidad", "Valor Neto (COP)"),
        rows=[
            ("[COMPLETAR: ej. SF-S6-STD]", "[STATSOLBI]", "[COMPLETAR: Alcance exacto y criterios QG-1..QG-5]", "Pago Único", "$[COMPLETAR]"),
            ("[COMPLETAR: ej. DG-SAAS-PRO]", "[DAGROBI]", "[COMPLETAR: Suscripción mensual plataforma]", "Mensual", "$[COMPLETAR]"),
            ("DESCUENTO MULTI-SERVICIO", "Ambas", "[COMPLETAR: 0% / -12% / -20% / -28% / -35%]", "Según tabla", "-$[COMPLETAR]"),
            ("IMPUESTOS (IVA 19% / 0%)", "DIAN", "[COMPLETAR: Liquidación IVA y retenciones]", "Ley Colombia", "$[COMPLETAR]"),
            ("TOTAL A PAGAR", "CONT-2026-XXXX", "Plazo estimado: [COMPLETAR semanas] · Inicio: [YYYY-MM-DD]", "50% / 50%", "$[COMPLETAR]"),
        ],
        col_widths_cm=(3.3, 2.3, 6.29, 2.3, 3.0),
        right_align_cols={4},
    )

    b.add_audit_and_signature_block(
        left_party="EL CONTRATISTA — STATSOLBI & DAGROBI",
        right_party="EL CLIENTE — [COMPLETAR RAZÓN SOCIAL]",
    )
    return b.save(OUT_DIR / "02_Contrato_Marco_Prestacion_Servicios_B2B_y_SLA_DagroBI_StatsolBI.docx")


def build_03_nda() -> Path:
    meta = DocumentMeta(
        code="LEG-NDA-B2B",
        title="Acuerdo Mutuo de Confidencialidad y No Divulgación (NDA)",
        subtitle="Protección de Secretos Empresariales, Código Fuente, Datos de Mercado y Modelos Analíticos",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Acuerdo de Confidencialidad",
        bpmn_process="P-MIS-01 · P-APO-04",
        standards="Decisión 486 CAN · Ley 256/1996 · Ley 1581/2012 · ISO/IEC 27001 · Ley 527/1999",
        custodian="HR-FIN / DA",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. PARTES INTERVINIENTES")
    b.add_table(
        headers=("Datos de Identificación", "PARTE 1 (StatsolBI & DagroBI)", "PARTE 2 (Cliente / Aliado / Proveedor)"),
        rows=[
            ("Razón Social / Nombre", "StatsolBI & DagroBI — [COMPLETAR]", "[COMPLETAR: Razón Social]"),
            ("NIT (DIAN Mód-11)", "1019606600-1", "[COMPLETAR: NIT-DV]"),
            ("Representante Legal", "[COMPLETAR: Nombre Completo]", "[COMPLETAR: Nombre Completo]"),
            ("Domicilio y Correo", "Bogotá D.C. · contacto@dagrobi.com", "[COMPLETAR: Dirección y correo]"),
            ("Proyecto / Propósito", "[COMPLETAR: Nombre del Proyecto / Unidad DAGROBI o STATSOLBI]", "Evaluación comercial / Ejecución técnica"),
        ],
        col_widths_cm=(3.5, 6.85, 6.84),
    )

    b.add_section("2. CLÁUSULAS DEL ACUERDO DE CONFIDENCIALIDAD")
    clauses = [
        ("PRIMERA — DEFINICIÓN DE INFORMACIÓN CONFIDENCIAL: ",
         "Se entiende por Información Confidencial toda información técnica, científica, comercial, financiera, jurídica o estratégica revelada por una parte (Parte Reveladora) a la otra (Parte Receptora) en forma escrita, verbal, electrónica o visual, incluyendo sin limitación: bases de datos empresariales, datasets curados, algoritmos, código fuente, modelos de Machine Learning y Simplex, arquitecturas Cloud, prompts y configuraciones de IA, matrices de precios S1–S6, listas de clientes, planes de negocio y datos personales protegidos por la Ley 1581 de 2012."),
        ("SEGUNDA — OBLIGACIONES DE RESERVA Y SEGURIDAD (ISO/IEC 27001): ",
         "La Parte Receptora se obliga a: (a) utilizar la Información Confidencial exclusivamente para el propósito autorizado; (b) protegerla con medidas técnicas y organizativas equivalentes a ISO/IEC 27001 (control de acceso RBAC, cifrado, autenticación 2FA y prohibición de carga en herramientas públicas de IA no autorizadas); (c) restringir el acceso únicamente a colaboradores o asesores que necesiten conocerla (principio need-to-know) y estén vinculados por deber de reserva equivalente."),
        ("TERCERA — EXCLUSIONES DE CONFIDENCIALIDAD: ",
         "No se considerará confidencial la información que: (i) sea o pase a ser de dominio público sin incumplimiento de este Acuerdo (incluidos datos públicos oficiales abiertos del DANE, UPRA, ICA o IDEAM); (ii) ya estuviera legítimamente en poder de la Parte Receptora antes de su revelación; (iii) sea desarrollada de manera independiente sin uso de la Información Confidencial; o (iv) deba revelarse por orden de autoridad judicial o administrativa competente, previo aviso inmediato a la Parte Reveladora."),
        ("CUARTA — NO CONCESIÓN DE LICENCIAS NI PROPIEDAD INTELECTUAL: ",
         "La revelación de Información Confidencial no confiere a la Parte Receptora derecho, licencia ni propiedad intelectual alguna sobre marcas, patentes, software, metodologías o secretos empresariales de la Parte Reveladora (Decisión 486 CAN)."),
        ("QUINTA — DEVOLUCIÓN O DESTRUCCIÓN CERTIFICADA: ",
         "A solicitud escrita de la Parte Reveladora o al finalizar la relación comercial, la Parte Receptora deberá devolver o destruir de forma segura e irreversible todas las copias físicas y digitales en un plazo máximo de diez (10) días hábiles, emitiendo certificación escrita de cumplimiento."),
        ("SEXTA — VIGENCIA Y SUPERVIVENCIA: ",
         "El presente Acuerdo entra en vigor desde la fecha de su firma y la obligación de reserva permanecerá vigente durante toda la relación comercial y por un término adicional de cinco (5) años contados a partir de su terminación, o de forma indefinida respecto de secretos empresariales mientras conserven tal carácter."),
        ("SÉPTIMA — CLÁUSULA PENAL Y JURISDICCIÓN: ",
         "El incumplimiento doloso o culposo de este Acuerdo dará lugar a las acciones civiles, comerciales (Ley 256 de 1996 sobre competencia desleal) y penales aplicables en Colombia, así como a una cláusula penal equivalente a cincuenta (50) SMMLV o el daño efectivamente probado, lo que resulte mayor. Se somete a las leyes de la República de Colombia y jurisdicción de Bogotá D.C."),
    ]
    for prefix, text in clauses:
        b.add_paragraph(text, bold_prefix=prefix)

    b.add_audit_and_signature_block(
        left_party="PARTE 1 — STATSOLBI & DAGROBI",
        right_party="PARTE 2 — [COMPLETAR RAZÓN SOCIAL]",
    )
    return b.save(OUT_DIR / "03_Acuerdo_Confidencialidad_Mutuo_NDA_DagroBI_StatsolBI.docx")


def build_04_acta_entrega() -> Path:
    meta = DocumentMeta(
        code="LEG-ACTA-B2B",
        title="Acta de Entrega y Aceptación Formal de Entregables B2B",
        subtitle="Soporte Auditable de Cierre de Hitos PDCO, Puertas de Calidad (QG-1..QG-5) y Habilitación de Facturación",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Acta de Entrega B2B",
        bpmn_process="P-MIS-02 · P-MIS-03 · P-MIS-04",
        standards="ISO 9001:2015 · ISO/IEC 25010 · Código de Comercio · Política POL-04",
        custodian="HR-FIN / DA",
    )
    b = CorporateDocBuilder(meta, ASSETS)

    b.add_section("1. DATOS GENERALES DEL PROYECTO Y TRAZABILIDAD CONTABLE")
    b.add_table(
        headers=("Campo de Auditoría", "Información del Proyecto"),
        rows=[
            ("Unidad Ejecutora", "[COMPLETAR: DAGROBI / STATSOLBI / AMBAS] · NIT 1019606600-1"),
            ("Cliente B2B y NIT", "[COMPLETAR: Razón Social Cliente] · NIT: [COMPLETAR: NIT-DV]"),
            ("Contrato Marco / SOW", "[COMPLETAR: N° de Contrato o Fecha de Orden de Servicio]"),
            ("Código Contable (PUC)", "[COMPLETAR: CONT-2026-XXXX]"),
            ("Ticket Jira / CRM", "[COMPLETAR: DAG-XX / CRM-XX / GitHub Issue #XX]"),
            ("Fecha de Entrega Formal", "[COMPLETAR: YYYY-MM-DD] · Ciudad: Bogotá D.C., Colombia"),
        ],
        col_widths_cm=(5.2, 11.99),
    )

    b.add_section("2. RELACIÓN DE ENTREGABLES VERIFICADOS")
    b.add_table(
        headers=("#", "Código Servicio", "Descripción Exacta del Entregable", "Evidencia / URL / Repo", "Estado"),
        rows=[
            ("1", "[COMPLETAR: SF-S6-STD]", "[COMPLETAR: Entregable principal y documentación]", "[COMPLETAR: Enlace/Tag]", "[ ] Aceptado"),
            ("2", "[COMPLETAR]", "[COMPLETAR: Manuales / Diagramas / Capacitación]", "[COMPLETAR: Enlace]", "[ ] Aceptado"),
            ("3", "[COMPLETAR]", "[COMPLETAR: Pruebas / Evidencia QA]", "[COMPLETAR: Enlace]", "[ ] Aceptado"),
        ],
        col_widths_cm=(0.9, 3.0, 6.29, 4.5, 2.5),
    )

    b.add_section("3. VERIFICACIÓN DE PUERTAS DE CALIDAD (QUALITY GATES QG-1..QG-5)")
    b.add_table(
        headers=("Gate", "Criterio de Calidad Auditable", "Verificado"),
        rows=[
            ("QG-1", "Alcance y requerimientos verificados contra la Orden de Servicio (SOW)", "[ ] Sí   [ ] N/A"),
            ("QG-2", "Arquitectura, modelos y documentación técnica entregados sin hallazgos críticos", "[ ] Sí   [ ] N/A"),
            ("QG-3", "Pruebas funcionales/unitarias y validación de datos sin datos ficticios (ISO 25012)", "[ ] Sí   [ ] N/A"),
            ("QG-4", "Seguridad de la información, credenciales y cumplimiento Ley 1581 verificados", "[ ] Sí   [ ] N/A"),
            ("QG-5", "Transferencia de conocimiento / capacitación ejecutada al equipo del Cliente", "[ ] Sí   [ ] N/A"),
        ],
        col_widths_cm=(1.8, 12.39, 3.0),
    )

    b.add_section("4. DECLARACIÓN DE ACEPTACIÓN Y LIQUIDACIÓN DE SALDO")
    b.add_paragraph(
        "Con la suscripción de la presente Acta, EL CLIENTE declara haber recibido, revisado y aprobado a entera satisfacción los entregables relacionados en la Sección 2, dando por cumplido el hito contractual correspondiente. En consecuencia, autoriza la liquidación inmediata del saldo pendiente (Código Contable CONT-2026-XXXX) mediante la pasarela oficial Wompi Bancolombia o transferencia bancaria, habilitando la emisión de la Factura Electrónica de Venta DIAN oficial una vez verificado el 100% del recaudo."
    )
    b.add_paragraph(
        "Observaciones o notas de cierre: [COMPLETAR: Sin observaciones / Detallar ajustes menores pactados].",
        bold_prefix="OBSERVACIONES: ",
    )
    b.add_wompi_payment_box()

    b.add_audit_and_signature_block(
        left_party="ENTREGA — STATSOLBI & DAGROBI",
        right_party="RECIBE A SATISFACCIÓN — EL CLIENTE",
        left_role="Director General (DIR) / Líder de Proyecto",
        right_role="Patrocinador / Validador Autorizado",
    )
    return b.save(OUT_DIR / "04_Acta_Entrega_y_Aceptacion_Formal_B2B_DagroBI_StatsolBI.docx")


def build_05_contrato_equipo() -> Path:
    meta = DocumentMeta(
        code="LEG-LAB-01",
        title="Contrato de Prestación de Servicios Profesionales Independientes (Equipo)",
        subtitle="Vinculación Civil/Comercial Autónoma, Cesión de PI, Confidencialidad, Seguridad 2FA y Control UGPP",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Contratación de Talento Independiente",
        bpmn_process="P-APO-01 · P-APO-02",
        standards="Código Civil Art. 1495 · Ley 23/1982 Art. 20 · Ley 1450/2011 · Ley 100/1993 · ISO 27001 · ISO 42001",
        custodian="HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_callout(
        "NATURALEZA CIVIL/COMERCIAL Y CONTROL UGPP",
        "Este contrato es de prestación de servicios profesionales independientes SIN subordinación laboral. Para prevenir riesgos de contrato realidad y sanciones UGPP, el Contratista define sus horarios y métodos con autonomía técnica y DEBE presentar planilla PILA pagada (IBC 40%) antes de cada pago ≥ 1 SMMLV.",
        kind="warning",
    )

    b.add_section("1. IDENTIFICACIÓN DE LAS PARTES Y ROL BPMN")
    b.add_table(
        headers=("Campo", "EL CONTRATANTE", "EL CONTRATISTA (PROFESIONAL INDEPENDIENTE)"),
        rows=[
            ("Nombre / Razón Social", "StatsolBI & DagroBI — NIT 1019606600-1", "[COMPLETAR: Nombre Completo del Profesional]"),
            ("Identificación / RUT", "Representado por [COMPLETAR: Rep. Legal]", "C.C. [COMPLETAR en Drive Privado] · RUT Activo"),
            ("Rol BPMN / Especialidad", "Dirección General (DIR) / Coordinación HR-FIN", "Rol: [COMPLETAR: DA / PF / DS / DO / CI / BI / HR-FIN]"),
            ("Correo Corporativo", "contacto@dagrobi.com", "[COMPLETAR: usuario@dagrobi.com]"),
            ("Vigencia y Honorarios", "Inicio: [YYYY-MM-DD] · Fin: [YYYY-MM-DD]", "$[COMPLETAR] COP [Por entregable / Mensual]"),
        ],
        col_widths_cm=(3.5, 6.85, 6.84),
    )

    b.add_section("2. CLÁUSULAS DEL CONTRATO DE PRESTACIÓN DE SERVICIOS")
    clauses = [
        ("PRIMERA — OBJETO Y AUTONOMÍA TÉCNICA: ",
         "EL CONTRATISTA se obliga a prestar de manera autónoma, independiente y por su propia cuenta y riesgo los servicios profesionales especializados correspondientes al rol BPMN asignado en proyectos de [DAGROBI] y [STATSOLBI], cumpliendo los entregables verificables registrados en Jira (proyectos DAG/CRM) y GitHub."),
        ("SEGUNDA — INEXISTENCIA DE RELACIÓN LABORAL (ART. 34 CST CONTRARIO SENSU): ",
         "Las partes declaran expresamente que el presente contrato es de naturaleza civil y comercial, por lo cual no existe subordinación jurídica, cumplimiento obligatorio de horario fijo ni relación laboral. EL CONTRATISTA no tendrá derecho a prestaciones sociales, vacaciones ni indemnizaciones laborales."),
        ("TERCERA — HONORARIOS, DOCUMENTO SOPORTE DIAN (DSE) Y PILA (UGPP): ",
         "EL CONTRATANTE pagará los honorarios pactados previa presentación de: (a) cuenta de cobro o factura electrónica de venta; (b) evidencia de aceptación de entregables en Jira/GitHub; (c) RUT actualizado; y (d) planilla PILA pagada de aportes a Salud, Pensión y ARL sobre el 40% del valor mensualizado del contrato (IBC mínimo 1 SMMLV). Si EL CONTRATISTA no es obligado a facturar, EL CONTRATANTE emitirá el Documento Soporte Electrónico (DSE) ante la DIAN y aplicará la retención en la fuente que corresponda (Art. 383 ET o tarifa general)."),
        ("CUARTA — CESIÓN INTEGRAL DE PROPIEDAD INTELECTUAL (LEY 23 DE 1982 Y LEY 1450 DE 2011): ",
         "En virtud del artículo 20 de la Ley 23 de 1982 (modificado por el artículo 28 de la Ley 1450 de 2011), se presume y pacta expresamente la transferencia total y exclusiva a favor de StatsolBI & DagroBI de todos los derechos patrimoniales de autor y propiedad industrial sobre todo código fuente, scripts, algoritmos, modelos de Machine Learning, diagramas BPMN, prototipos IHC, bases de datos y documentación creados durante la ejecución del contrato, sin limitación territorial ni temporal, respetando los derechos morales de autor."),
        ("QUINTA — CONFIDENCIALIDAD, SEGURIDAD DE LA INFORMACIÓN (POL-01) Y OFFBOARDING: ",
         "EL CONTRATISTA se obliga a: (1) mantener reserva estricta por 5 años sobre toda información de la empresa y sus clientes; (2) habilitar autenticación de doble factor (2FA) en todas las cuentas corporativas; (3) NO subir contraseñas, API keys, RUTs, cédulas ni datos personales (Ley 1581) a repositorios Git; (4) cumplir la Política de IA Responsable (POL-07 / ISO 42001), prohibiendo ingresar datos confidenciales o PII en modelos LLM externos no autorizados; y (5) devolver activos y aceptar la revocación total de accesos en menos de 4 horas al finalizar el contrato (P-APO-01)."),
        ("SEXTA — TERMINACIÓN Y JURISDICCIÓN: ",
         "El contrato terminará por vencimiento del plazo, mutuo acuerdo, cumplimiento anticipado del objeto o incumplimiento grave de cualquiera de las partes (incluyendo violaciones a POL-01, POL-02 o POL-07). Se rige por las leyes de la República de Colombia, domicilio Bogotá D.C."),
    ]
    for prefix, text in clauses:
        b.add_paragraph(text, bold_prefix=prefix)

    b.add_audit_and_signature_block(
        left_party="EL CONTRATANTE — STATSOLBI & DAGROBI",
        right_party="EL CONTRATISTA — PROFESIONAL INDEPENDIENTE",
        left_role="Director General (DIR) — NIT 1019606600-1",
        right_role="Contratista Independiente — Rol [COMPLETAR]",
    )
    return b.save(OUT_DIR / "05_Contrato_Prestacion_Servicios_Profesionales_Equipo_DagroBI_StatsolBI.docx")


def build_06_politica_ley_1581() -> Path:
    meta = DocumentMeta(
        code="LEG-004-POL",
        title="Política de Tratamiento de Datos Personales y Privacidad Web (Ley 1581)",
        subtitle="Marco Obligatorio de Habeas Data para dagrobi.com, statsolbi.com, AgroStatsApp y Hub Corporativo",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Protección de Datos Personales",
        bpmn_process="P-APO-04",
        standards="Constitución Art. 15 · Ley 1581/2012 · Decreto 1377/2013 · Decreto 1074/2015 · ISO/IEC 27001 · ISO 25012",
        custodian="DS / HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)

    b.add_section("1. IDENTIFICACIÓN DEL RESPONSABLE DEL TRATAMIENTO")
    b.add_table(
        headers=("Atributo del Responsable", "Información Oficial Pública"),
        rows=[
            ("Responsable del Tratamiento", "StatsolBI & DagroBI — NIT 1019606600-1"),
            ("Domicilio Principal", "Bogotá D.C., República de Colombia"),
            ("Portales Web Cubiertos", "https://dagrobi.com · https://statsolbi.com · https://dagrobi.com/agrostats"),
            ("Canal Oficial de Derechos ARCO", "contacto@dagrobi.com (Asunto: 'Ejercicio Derechos ARCO — Ley 1581')"),
            ("Área Encargada de PQR Datos", "Oficial de Datos (DS) y Coordinación Legal (HR-FIN)"),
        ],
        col_widths_cm=(5.2, 11.99),
    )

    b.add_section("2. OBJETO, ÁMBITO Y PRINCIPIOS RECTORES")
    b.add_paragraph(
        "La presente Política da cumplimiento al artículo 15 de la Constitución Política de Colombia, la Ley Estatutaria 1581 de 2012, el Decreto 1377 de 2013 y el Decreto Único Reglamentario 1074 de 2015. Regula la recolección, almacenamiento, uso, circulación, transmisión, transferencia y supresión de los datos personales de clientes B2B, prospectos comerciales, usuarios de AgroStatsApp/DagroBI, proveedores, contratistas y visitantes web."
    )
    b.add_bullets([
        ("Legalidad, Finalidad y Libertad: ", "Todo tratamiento obedece a finalidades legítimas informadas previamente y cuenta con autorización previa, expresa e informada del Titular."),
        ("Veracidad y Calidad (ISO/IEC 25012): ", "La información tratada debe ser veraz, completa, exacta, actualizada y comprobable; se prohíbe el tratamiento de datos parciales o que induzcan a error."),
        ("Transparencia y Acceso Restringido: ", "El Titular puede conocer en cualquier momento la existencia de sus datos; el acceso está restringido mediante control basado en roles (RBAC)."),
        ("Seguridad y Confidencialidad (ISO/IEC 27001 / POL-01): ", "Cifrado en tránsito (TLS), contraseñas protegidas con PBKDF2-SHA256 (200.000 iteraciones), tokens HMAC-SHA256 y prohibición absoluta de alojar PII o cédulas en repositorios Git."),
    ])

    b.add_section("3. FINALIDADES DEL TRATAMIENTO POR CATEGORÍA DE TITULAR")
    b.add_table(
        headers=("Categoría de Titular", "Finalidades Autorizadas del Tratamiento"),
        rows=[
            ("Clientes B2B y Prospectos", "Gestión comercial en CRM, elaboración de cotizaciones S1–S6, suscripción de contratos, facturación electrónica DIAN, gestión de recaudo vía Wompi, soporte técnico SLA y control de calidad ISO 9001."),
            ("Usuarios SaaS / AgroStatsApp", "Autenticación segura, provisión de analítica agroindustrial, trazabilidad de uso, prevención de fraude y auditoría de acciones asistidas por IA (ISO/IEC 42001)."),
            ("Contratistas y Proveedores", "Vinculación contractual, verificación de RUT y planilla PILA (UGPP), emisión de Documento Soporte Electrónico (DSE), pagos y reportes exógenos DIAN."),
            ("Visitantes Web / Boletines", "Atención de solicitudes de contacto y, únicamente previa casilla opt-in marcada, envío de boletines técnicos y novedades de mercado agroindustrial."),
        ],
        col_widths_cm=(4.2, 12.99),
    )

    b.add_section("4. DATOS SENSIBLES Y TRANSFERENCIA INTERNACIONAL DE DATOS")
    b.add_paragraph(
        "StatsolBI & DagroBI no solicita ni trata datos sensibles (salud, orientación política, biometría) ni datos de menores de edad, salvo estricta obligación legal laboral o de seguridad social. Para la operación tecnológica Cloud, los datos pueden transmitirse de manera cifrada a encargados de infraestructura con estándares internacionales de seguridad (Google Cloud Platform, Databricks, GitHub, Atlassian y Wompi Bancolombia), aplicando minimización estricta y prohibiendo el envío de PII en prompts de modelos LLM externos."
    )

    b.add_section("5. DERECHOS DE LOS TITULARES (ARCO) Y PROCEDIMIENTO DE CONSULTAS Y RECLAMOS")
    b.add_paragraph(
        "Los Titulares tienen derecho a Conocer, Actualizar, Rectificar y Suprimir sus datos personales, así como a revocar la autorización y presentar quejas ante la Superintendencia de Industria y Comercio (SIC) tras agotar el requisito de procedibilidad ante el Responsable:"
    )
    b.add_table(
        headers=("Tipo de Solicitud", "Canal Oficial", "Plazo Legal de Respuesta", "Prórroga Máxima (Art. 14–15 Ley 1581)"),
        rows=[
            ("Consultas (Acceso / Prueba de autorización)", "contacto@dagrobi.com", "Máximo 10 días hábiles", "Hasta 5 días hábiles adicionales (previo aviso)"),
            ("Reclamos (Rectificación / Supresión / Revocatoria)", "contacto@dagrobi.com", "Máximo 15 días hábiles", "Hasta 8 días hábiles adicionales (previo aviso)"),
        ],
        col_widths_cm=(4.8, 3.6, 4.0, 4.79),
    )

    b.add_section("6. VIGENCIA Y ACTUALIZACIÓN")
    b.add_paragraph(
        "Esta Política rige a partir de su publicación oficial en https://dagrobi.com y https://statsolbi.com. Las bases de datos permanecerán vigentes durante el término necesario para cumplir las finalidades contractuales, contables y tributarias (mínimo 5 a 10 años conforme al Art. 632 ET y Art. 28 Ley 962 de 2005). Cualquier cambio sustancial será notificado oportunamente a los Titulares."
    )

    b.add_audit_and_signature_block(
        left_party="APROBACIÓN — DIRECCIÓN GENERAL (DIR)",
        right_party="OFICIAL DE PROTECCIÓN DE DATOS (DS / HR-FIN)",
        left_role="Representante Legal — NIT 1019606600-1",
        right_role="Responsable Cumplimiento Ley 1581",
    )
    return b.save(OUT_DIR / "06_Politica_Tratamiento_Datos_Personales_Ley_1581_DagroBI_StatsolBI.docx")


def build_07_autorizacion_1581() -> Path:
    meta = DocumentMeta(
        code="LEG-1581-AUT",
        title="Formato de Autorización Previa, Expresa e Informada de Tratamiento de Datos",
        subtitle="Cumplimiento Ley Estatutaria 1581 de 2012 y Decreto 1377 de 2013 — Clientes, Usuarios y Contratistas",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Consentimiento Habeas Data",
        bpmn_process="P-APO-04 · P-MIS-01",
        standards="Ley 1581/2012 Art. 9 · Decreto 1377/2013 Art. 7 · Ley 527/1999",
        custodian="DS / HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)

    b.add_section("1. DECLARACIÓN DE AUTORIZACIÓN DEL TITULAR")
    b.add_paragraph(
        "Yo, [COMPLETAR: Nombre completo del titular o representante legal], identificado(a) con [COMPLETAR: C.C. / C.E. / Pasaporte N° — custodiar copia firmada SOLO en Drive Privado], actuando en nombre propio o en representación legal de [COMPLETAR: Razón Social y NIT], manifiesto que he sido informado(a) de manera clara y previa, y AUTORIZO de forma expresa, voluntaria e inequívoca a StatsolBI & DagroBI (NIT 1019606600-1), en calidad de Responsable del Tratamiento, para recolectar, almacenar, usar, circular, transmitir y suprimir mis datos personales conforme a la Política de Tratamiento de Datos Personales (LEG-004-POL) publicada en https://dagrobi.com."
    )

    b.add_section("2. FINALIDADES ESPECÍFICAS AUTORIZADAS (MARCAR CON X)")
    b.add_table(
        headers=("Selección", "Finalidad del Tratamiento de Datos Personales", "Carácter"),
        rows=[
            ("[ X ]", "Gestión comercial (CRM), elaboración de propuestas S1–S6, suscripción y ejecución de contratos B2B o de prestación de servicios.", "Obligatoria para contratar"),
            ("[ X ]", "Emisión de Facturación Electrónica de Venta DIAN, Documento Soporte Electrónico (DSE), gestión de cartera, abonos y recaudo vía Wompi Bancolombia.", "Obligatoria tributaria"),
            ("[ X ]", "Provisión de accesos a AgroStatsApp / DagroBI SaaS, soporte técnico SLA, encuestas de satisfacción y auditorías de calidad ISO 9001.", "Obligatoria operativa"),
            ("[   ]", "Envío de boletines técnicos del sector agroindustrial, informes de mercado y promociones comerciales de StatsolBI & DagroBI.", "Opcional (Opt-in)"),
        ],
        col_widths_cm=(2.0, 11.69, 3.5),
    )

    b.add_section("3. CONOCIMIENTO DE DERECHOS ARCO Y CANAL DE ATENCIÓN")
    b.add_paragraph(
        "Declaro conocer que como Titular me asisten los derechos previstos en el artículo 8 de la Ley 1581 de 2012 (conocer, actualizar, rectificar y suprimir mis datos, solicitar prueba de esta autorización y revocarla), los cuales podré ejercer en cualquier momento enviando comunicación al correo electrónico oficial contacto@dagrobi.com (respuesta en 10 días hábiles para consultas y 15 días hábiles para reclamos). Asimismo, conozco el carácter facultativo de las respuestas sobre datos sensibles."
    )

    b.add_audit_and_signature_block(
        left_party="CONSTANCIA DE RECEPCIÓN — STATSOLBI & DAGROBI",
        right_party="FIRMA / ACEPTACIÓN EXPRESA DEL TITULAR",
        left_role="Custodia Drive Privado Legal (HR-FIN / DS)",
        right_role="Titular / Representante Legal Autorizado",
    )
    return b.save(OUT_DIR / "07_Formato_Autorizacion_Tratamiento_Datos_Ley_1581_DagroBI_StatsolBI.docx")


def build_08_terminos_y_politica_ia() -> Path:
    meta = DocumentMeta(
        code="LEG-009-TC-IA",
        title="Términos y Condiciones de Uso y Política de Gobierno de IA (ISO/IEC 42001)",
        subtitle="Condiciones Legales de Acceso a dagrobi.com, statsolbi.com, AgroStatsApp, DataMaster-AI y Pancha AI",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Términos Web y Gobierno de IA",
        bpmn_process="P-MIS-03 · P-APO-04",
        standards="ISO/IEC 42001 · ISO/IEC 27001 · Ley 527/1999 · Ley 1480/2011 · Ley 23/1982",
        custodian="DS / DIR",
    )
    b = CorporateDocBuilder(meta, ASSETS)

    b.add_section("1. ACEPTACIÓN Y ÁMBITO DE APLICACIÓN")
    b.add_paragraph(
        "El acceso, navegación o uso de los sitios web https://dagrobi.com y https://statsolbi.com, la plataforma analítica AgroStatsApp, el agente DataMaster-AI, el asistente interno Pancha AI Business y el Portal Corporativo (/admin/), operados por StatsolBI & DagroBI (NIT 1019606600-1), implica la aceptación plena e incondicional de los presentes Términos y Condiciones."
    )

    b.add_section("2. CONDICIONES DE USO, SEGURIDAD Y RESTRICCIONES")
    b.add_bullets([
        ("Cuentas Personales y RBAC: ", "Las credenciales son estrictamente personales e intransferibles. En el Hub Corporativo (/admin/) los permisos están segregados por rol BPMN (DIR, DA, PF, DS, DO, CI, BI, HR-FIN) bajo principio de mínimo privilegio."),
        ("Usos Prohibidos: ", "Se prohíbe realizar ingeniería inversa, scraping masivo no autorizado, pruebas de intrusión sin autorización escrita, compartir licencias SaaS con terceros no contratados o evadir controles de segregación de funciones (SoD)."),
        ("Fuentes Oficiales Integradas: ", "DagroBI procesa y estructura datos provenientes de fuentes públicas oficiales colombianas (DANE-SIPSA, UPRA-EVA, ICA, IDEAM). DagroBI garantiza la trazabilidad y curaduría técnica del dato (ISO/IEC 25012), pero no responde por retrasos, interrupciones o correcciones retroactivas publicadas por dichas entidades estatales."),
    ])

    b.add_section("3. POLÍTICA DE INTELIGENCIA ARTIFICIAL RESPONSABLE (ISO/IEC 42001)")
    b.add_table(
        headers=("Principio ISO/IEC 42001", "Control Técnico y Legal Obligatorio en StatsolBI & DagroBI"),
        rows=[
            ("1. Supervisión Humana (Human-in-the-Loop)", "Los agentes de IA (Pancha AI Business / DataMaster-AI) NUNCA ejecutan acciones de escritura críticas (emisión de facturas, modificación de asientos contables, envío de correos o creación de contratos) sin aprobación explícita de un humano autenticado."),
            ("2. Cero Alucinación Financiera y Tributaria", "Todo cálculo de precios, IVA, Retefuente, ReteICA, NIT Módulo-11 y partida doble PUC es ejecutado exclusivamente por motores deterministas auditados y probados, jamás por inferencia probabilística de un LLM."),
            ("3. Minimización de Datos y Privacidad", "Está estrictamente prohibido enviar contraseñas, tokens, secretos o datos personales sensibles (Ley 1581) en prompts dirigidos a proveedores LLM externos."),
            ("4. Trazabilidad y Auditoría de Decisiones IA", "Toda propuesta, aprobación o rechazo de acción asistida por IA queda registrada con marca de tiempo, usuario responsable y resultado en la bitácora auditable (/admin-api/pancha/audit)."),
            ("5. Descargo de Responsabilidad Analítica", "Las proyecciones de precios, simulaciones Simplex y recomendaciones generadas por modelos de ML/IA son insumos técnicos de soporte gerencial y no sustituyen el criterio profesional ni garantizan resultados económicos futuros."),
        ],
        col_widths_cm=(4.6, 12.59),
    )

    b.add_section("4. PROPIEDAD INTELECTUAL Y LEY APLICABLE")
    b.add_paragraph(
        "Todos los signos distintivos (DagroBI, StatsolBI, AgroStatsApp, DataMaster-AI), diseños, interfaces, código fuente, tableros y documentos técnicos están protegidos por la Ley 23 de 1982 y la Decisión 486 de la CAN. Cualquier controversia derivada del uso de las plataformas se regirá por las leyes de la República de Colombia ante los jueces competentes de Bogotá D.C."
    )

    b.add_audit_and_signature_block(
        left_party="APROBACIÓN — DIRECCIÓN GENERAL (DIR)",
        right_party="GOBIERNO DE DATOS E IA (DS / DO)",
        left_role="Representante Legal — NIT 1019606600-1",
        right_role="Líder Gobierno de Datos e IA ISO 42001",
    )
    return b.save(OUT_DIR / "08_Terminos_Condiciones_y_Politica_IA_ISO_42001_DagroBI_StatsolBI.docx")


def build_09_fichas_societaria_y_tributaria() -> Path:
    meta = DocumentMeta(
        code="LEG-001-002-003",
        title="Dossier Maestro Societario, Registro Mercantil, RUT y Resolución DIAN",
        subtitle="Expediente Consolidado Auditable de Constitución, Habilitación Electrónica DIAN y Recaudo Wompi",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Expediente Societario y Tributario",
        bpmn_process="P-APO-02 · P-MIS-04",
        standards="Código de Comercio · Estatuto Tributario · Resolución DIAN FEV · Política POL-01 / POL-04",
        custodian="HR-FIN / DIR",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_callout(
        "SEGURIDAD DOCUMENTAL (POL-01)",
        "Los PDFs oficiales completos del Certificado de Existencia y Representación Legal, RUT sin censura, Resolución DIAN y Certificación Bancaria deben almacenarse exclusivamente en Drive Corporativo Cifrado (Drive/Legal/Constitucion/ y Drive/Legal/Tributario/).",
        kind="warning",
    )

    b.add_section("1. FICHA SOCIETARIA Y REGISTRO MERCANTIL (LEG-003)")
    b.add_table(
        headers=("Campo Societario", "Valor Oficial / Dato a Completar"),
        rows=[
            ("Razón Social / Nombre Comercial", "StatsolBI & DagroBI — [COMPLETAR: Razón Social Cámara de Comercio]"),
            ("NIT Oficial (DIAN Módulo-11)", "1019606600-1"),
            ("Naturaleza Jurídica", "[COMPLETAR: Persona Natural Comerciante / S.A.S.]"),
            ("Matrícula Mercantil N°", "[COMPLETAR: Número de Matrícula]"),
            ("Cámara de Comercio", "Cámara de Comercio de Bogotá [o completar jurisdicción]"),
            ("Fecha de Constitución / Inscripción", "[COMPLETAR: YYYY-MM-DD]"),
            ("Última y Próxima Renovación", "Última: [YYYY-MM-DD] · Próxima obligatoria: Antes del 31 de Marzo [AÑO]"),
            ("Representante Legal Principal", "[COMPLETAR: Nombre Completo — C.C. en Drive Privado]"),
            ("Domicilio Principal y Notificaciones", "[COMPLETAR: Dirección Comercial], Bogotá D.C., Colombia · contacto@dagrobi.com"),
            ("Códigos CIIU Recomendados", "Principal: 6201 · Secundarias: 6311, 7020, 6202"),
            ("Ruta en Drive Privado Cifrado", "Drive/Legal/Constitucion/Camara_Comercio_1019606600-1.pdf"),
        ],
        col_widths_cm=(5.8, 11.39),
    )

    b.add_section("2. FICHA TRIBUTARIA RUT, FACTURACIÓN ELECTRÓNICA DIAN Y RECAUDO (LEG-001 / LEG-002)")
    b.add_table(
        headers=("Campo Tributario y Financiero", "Valor Oficial / Dato a Completar"),
        rows=[
            ("NIT Oficial", "1019606600-1"),
            ("Régimen Tributario Vigente", "[COMPLETAR: Responsable IVA / No Responsable · Régimen Ordinario / RST]"),
            ("Responsabilidades RUT (Casilla 53)", "[COMPLETAR: ej. 05 Renta, 48 IVA, 52 Facturador Electrónico, 14 Exógena]"),
            ("Resolución Facturación Electrónica DIAN", "Resolución N° [COMPLETAR] · Prefijo: [FE / DG] · Rango: [1 al XXXX]"),
            ("Vigencia Resolución Facturación", "Desde [COMPLETAR: YYYY-MM-DD] hasta [COMPLETAR: YYYY-MM-DD]"),
            ("Resolución Documento Soporte (DSE)", "Resolución N° [COMPLETAR] · Prefijo: [DSE] · Vigencia: [YYYY-MM-DD]"),
            ("Proveedor Tecnológico DIAN", "[COMPLETAR: Facturación Gratuita DIAN / Alegra / Siigo / Otro]"),
            ("Registro RIT Bogotá (SDH)", "Estado: [COMPLETAR: Activo] · Periodicidad ICA: [Bimestral / Anual]"),
            ("Cuenta Bancaria Empresarial (PUC 111005)", "[COMPLETAR: Banco y Tipo de Cuenta — Número solo en Drive Privado]"),
            ("Pasarela Oficial de Recaudo", "Wompi Bancolombia — https://checkout.wompi.co/l/VPOS_RzGW6s"),
            ("Política de Emisión Oficial (P-MIS-04)", "Código CONT-YYYY-XXXX → Abonos parciales PUC → Factura DIAN al verificar 100% pago."),
        ],
        col_widths_cm=(5.8, 11.39),
    )
    b.add_wompi_payment_box()

    b.add_section("3. REGISTRO DE AUDITORÍA DE RENOVACIONES ANUALES")
    b.add_table(
        headers=("Obligación", "Frecuencia", "Fecha Límite Legal", "Responsable", "Estado Actual"),
        rows=[
            ("Renovación Matrícula Mercantil", "Anual", "31 de Marzo", "DIR / HR-FIN", "[ ] Al día"),
            ("Actualización RUT y RIT", "Según cambios / Anual", "Dentro de 1 mes del cambio", "HR-FIN", "[ ] Al día"),
            ("Vigencia Resolución FEV y DSE DIAN", "Semestral / Anual", "30 días antes de vencimiento", "HR-FIN", "[ ] Al día"),
            ("Declaraciones IVA, Retefuente, Renta/RST, ICA", "Mensual / Bim. / Anual", "Calendario DIAN / SDH 2026", "Contador / HR-FIN", "[ ] Al día"),
            ("Renovación Dominio dagrobi.com y SSL", "Anual", "Según registrador", "DO", "[ ] Al día"),
        ],
        col_widths_cm=(4.8, 2.5, 4.0, 3.1, 2.79),
    )

    b.add_audit_and_signature_block(
        left_party="DIRECCIÓN GENERAL (DIR)",
        right_party="COORDINACIÓN FINANCIERA Y LEGAL (HR-FIN)",
        left_role="Representante Legal — NIT 1019606600-1",
        right_role="Custodio de Vigencias Legales y Tributarias",
    )
    return b.save(OUT_DIR / "09_Ficha_Societaria_y_Ficha_Tributaria_RUT_DIAN_DagroBI_StatsolBI.docx")


def build_10_checklist_auditoria_b2b() -> Path:
    meta = DocumentMeta(
        code="LEG-CHK-B2B",
        title="Checklist de Auditoría Pre-Firma de Contratación B2B y Control Tributario",
        subtitle="Lista de Verificación Obligatoria para Contratos [DAGROBI] y [STATSOLBI] antes de Firma de DIR",
        version="3.2",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Control Interno y Auditoría Legal",
        bpmn_process="P-MIS-01 · P-MIS-04 · P-APO-02",
        standards="ISO 9001:2015 · POL-01 · POL-02 · POL-04 · POL-06 · Estatuto Tributario",
        custodian="HR-FIN / DA",
    )
    b = CorporateDocBuilder(meta, ASSETS)

    b.add_section("1. IDENTIFICACIÓN DE LA OPERACIÓN COMERCIAL AUDITADA")
    b.add_table(
        headers=("Campo", "Dato del Negocio B2B"),
        rows=[
            ("Cliente B2B y NIT (Módulo-11)", "[COMPLETAR: Razón Social] · NIT: [COMPLETAR] · DV Validado: [ ] Sí"),
            ("Unidad / Servicios Contratados", "[ ] DAGROBI   [ ] STATSOLBI · Códigos: [COMPLETAR: S1–S6 / SaaS / AI]"),
            ("Código Contable y Deal CRM", "CONT-2026-[XXXX] · GitHub CRM Issue #[XX] · Jira [CRM-XX]"),
            ("Valor Neto / IVA / Total", "Subtotal: $[COMPLETAR] · IVA: $[COMPLETAR] · Total: $[COMPLETAR]"),
        ],
        col_widths_cm=(5.2, 11.99),
    )

    b.add_section("2. LISTA DE VERIFICACIÓN LEGAL, TRIBUTARIA Y DE SEGURIDAD (12 CONTROLES)")
    b.add_table(
        headers=("#", "Dimensión", "Control Obligatorio Auditable", "Cumple", "Evidencia / Observación"),
        rows=[
            ("01", "Comercial", "Unidad [DAGROBI] o [STATSOLBI] y NIT 1019606600-1 declarados explícitamente.", "[ ] Sí", "Contrato / SOW"),
            ("02", "Fiscal", "RUT del Cliente recibido, NIT validado DIAN Módulo-11 y régimen tributario verificado.", "[ ] Sí", "RUT en Drive Privado"),
            ("03", "Fiscal", "IVA (19% o exclusión Cloud Art. 476-21 ET) y tarifas Retefuente / ReteICA confirmadas.", "[ ] Sí", "Matriz LEG-TRI-01"),
            ("04", "Tarifas", "Precios alineados a Base/prices/README.md y descuento multi-servicio (≤35%) documentado.", "[ ] Sí", "Propuesta aprobada"),
            ("05", "Alcance", "Entregables, exclusiones, cronograma PDCO y criterios QG-1..QG-5 cerrados sin ambigüedad.", "[ ] Sí", "Anexo 1 SOW"),
            ("06", "Cobro", "Esquema de pago (50%/50% o mensual), Código CONT-YYYY-XXXX y enlace Wompi incluidos.", "[ ] Sí", "Pre-Factura Suite PUC"),
            ("07", "PI", "Separación explícita entre Background IP (DagroBI/StatsolBI) y entregables del Cliente.", "[ ] Sí", "Cláusula 6ª MSA"),
            ("08", "Reserva", "Acuerdo NDA (LEG-NDA-B2B) o cláusula de confidencialidad por 5 años incorporada.", "[ ] Sí", "NDA firmado"),
            ("09", "Datos", "Cláusula Ley 1581 de 2012 y Formato de Autorización (LEG-1581-AUT) gestionados.", "[ ] Sí", "Drive/Proteccion_Datos"),
            ("10", "IA / SLA", "SLA (99,5%, <4h/<8h/<24h) y descargo analítico ISO 42001 (modelos son soporte) incluidos.", "[ ] Sí", "Cláusulas 5ª y 9ª MSA"),
            ("11", "Seguridad", "Verificado que ningún PDF con firmas, cédulas o RUT será subido a repositorios Git (POL-02).", "[ ] Sí", "Custodia Drive Cifrado"),
            ("12", "Gobierno", "Segregación de funciones (POL-06) cumplida y fila preparada para Base/docs/10-legal/INDEX.md.", "[ ] Sí", "Revisión HR-FIN + DIR"),
        ],
        col_widths_cm=(0.9, 2.1, 8.29, 1.8, 4.1),
    )

    b.add_audit_and_signature_block(
        left_party="REVISIÓN PREVIA — COMERCIAL / FINANZAS (DA / HR-FIN)",
        right_party="AUTORIZACIÓN DE FIRMA — DIRECCIÓN GENERAL (DIR)",
        left_role="Coordinación Legal y Financiera (HR-FIN)",
        right_role="Director General (DIR) — Aprobación Final",
    )
    return b.save(OUT_DIR / "10_Checklist_Auditoria_Contratacion_B2B_y_Control_Legal_DagroBI_StatsolBI.docx")


def build_11_acuerdo_nivel_servicio_sla() -> Path:
    meta = DocumentMeta(
        code="LEG-SLA-01",
        title="Acuerdo de Nivel de Servicio (SLA) Independiente y Continuidad DRP",
        subtitle="Compromisos de Disponibilidad (99,5%), Severidades P1–P4, Créditos de Servicio y RPO/RTO",
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Anexo Técnico SLA",
        bpmn_process="P-MIS-03 · P-APO-04",
        standards="ISO/IEC 20000-1 · ISO/IEC 27001 · Operations Runbook DagroBI",
        custodian="DO / HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. OBJETIVOS DE NIVEL DE SERVICIO (SLO) Y DISPONIBILIDAD")
    b.add_table(
        headers=("Componente / Indicador", "Objetivo Comprometido (SLO)", "Mecanismo de Medición"),
        rows=([
            ("Disponibilidad Plataforma DagroBI SaaS", "≥ 99,5% mensual (downtime ≤ 3,65 h/mes)", "Monitoreo Cloud Run / Uptime Checks"),
            ("Latencia API Caché Caliente (L1 + Redis L2)", "P50 < 60 ms · Tableros D1–D8 < 300 ms", "Telemetría APM / Locust (400 usuarios)"),
            ("Latencia Databricks SQL (Cache Miss)", "P95 < 2,5 s (warm) / < 15 s (cold)", "Databricks Query History"),
            ("GCP Cloud SQL PostgreSQL 16 (DRP)", "RPO < 5 min (PITR) · RTO < 10 min", "Snapshots automáticos + prueba semestral"),
            ("Databricks Delta Lake (DRP)", "RPO = 0 bytes · RTO = Instantáneo", "Delta Time Travel / RESTORE TABLE"),
            ("Ventana de Mantenimiento Programado", "Notificación ≥ 24 horas previas", "Correo contacto@dagrobi.com / Portal"),
        ]),
        col_widths_cm=(5.8, 5.8, 5.59),
    )
    b.add_section("2. MATRIZ DE SEVERIDADES, TIEMPOS DE ATENCIÓN Y CRÉDITOS")
    b.add_table(
        headers=("Nivel", "Descripción", "1ª Respuesta", "Resolución Obj.", "Escalamiento"),
        rows=([
            ("P1 Crítico", "Caída total productiva sin workaround", "< 4 h hábiles", "< 8 h hábiles", "DO → DIR"),
            ("P2 Alto", "Módulo crítico degradado con workaround", "< 8 h hábiles", "< 24 h hábiles", "DO / DE"),
            ("P3 Normal", "Defecto menor o ajuste funcional", "< 24 h hábiles", "< 72 h hábiles", "Soporte / Jira"),
            ("P4 Bajo", "Consultas, mejoras o capacitación", "< 48 h hábiles", "Próximo sprint", "Soporte / DA"),
        ]),
        col_widths_cm=(2.3, 5.79, 2.9, 3.1, 3.1),
    )
    b.add_table(
        headers=("Disponibilidad Mensual Real", "Crédito sobre Mensualidad", "Tope y Regla de Aplicación"),
        rows=([
            ("99,00% – 99,49%", "5%", "Aplicable en factura del mes siguiente (no canjeable en efectivo)"),
            ("98,00% – 98,99%", "10%", "Previa solicitud escrita dentro de 10 días hábiles"),
            ("< 98,00%", "25% (Tope máximo)", "Sujeto a exclusiones de fuerza mayor y terceros Cloud/DANE"),
        ]),
        col_widths_cm=(4.8, 3.8, 8.59),
    )
    b.add_audit_and_signature_block("STATSOLBI & DAGROBI (DO / DIR)", "EL CLIENTE B2B")
    return b.save(OUT_DIR / "11_Acuerdo_Nivel_Servicio_SLA_DagroBI_StatsolBI.docx")


def build_12_dpa_ley_1581() -> Path:
    meta = DocumentMeta(
        code="LEG-DPA-01",
        title="Contrato de Transmisión y Acuerdo de Encargado de Tratamiento de Datos (DPA)",
        subtitle="Clausulado de Cumplimiento Ley 1581 de 2012, Decreto 1377 de 2013 y Subencargados Cloud",
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Protección de Datos (DPA)",
        bpmn_process="P-APO-01 · P-MIS-02",
        standards="Ley 1581 de 2012 · Art. 25 Decreto 1377/2013 · ISO/IEC 27001",
        custodian="DS / HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. OBJETO, ROLES Y ALCANCE DE LA TRANSMISIÓN")
    b.add_paragraph(
        "En virtud del artículo 25 del Decreto 1377 de 2013, EL CLIENTE (Responsable) transmite a StatsolBI & DagroBI (Encargado, NIT 1019606600-1) datos personales estrictamente necesarios para la ejecución de servicios S1–S6, DagroBI SaaS o DataMaster-AI. El Encargado queda prohibido de usar dichos datos para fines propios o entrenamiento de modelos públicos."
    )
    b.add_section("2. REGISTRO DE SUBENCARGADOS Y CONTROLES DE SEGURIDAD")
    b.add_table(
        headers=("Subencargado", "Función", "Ubicación / Estándar", "Control Contractual"),
        rows=([
            ("Google Cloud Platform (GCP)", "Alojamiento Cloud Run y Cloud SQL", "EE.UU. / ISO 27001 / SOC 2", "DPA GCP vigente"),
            ("Databricks", "Lakehouse Delta Lake y analítica", "EE.UU. / ISO 27001 / SOC 2", "DPA Databricks vigente"),
            ("GitHub / Atlassian Jira", "Control de código y gestión de tickets", "EE.UU. / SOC 2 Type II", "Sin PII real (POL-02)"),
            ("Wompi Bancolombia", "Pasarela de pagos electrónicos", "Colombia / PCI-DSS", "Términos Bancolombia"),
        ]),
        col_widths_cm=(4.2, 5.19, 4.2, 3.6),
    )
    b.add_bullets([
        ("Notificación de brechas: ", "Reporte documentado al Responsable en < 48 horas desde confirmación del incidente para trámite SIC / RNBD."),
        ("Retención y destrucción: ", "Devolución o eliminación segura certificada dentro de diez (10) días hábiles tras la terminación contractual."),
    ])
    b.add_audit_and_signature_block("ENCARGADO — STATSOLBI & DAGROBI", "RESPONSABLE — EL CLIENTE B2B")
    return b.save(OUT_DIR / "12_Acuerdo_Encargado_Datos_DPA_Ley_1581_DagroBI_StatsolBI.docx")


def build_13_orden_servicio_sow() -> Path:
    meta = DocumentMeta(
        code="LEG-SOW-01",
        title="Orden de Servicio Independiente (Statement of Work — SOW)",
        subtitle="Anexo Operativo de Alcance S1–S6 / SaaS / DataMaster-AI, Hitos PDCO, Quality Gates y Tarifas",
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Orden de Servicio B2B",
        bpmn_process="P-MIS-01 · P-MIS-02 · P-MIS-04",
        standards="Código de Comercio · ISO 9001:2015 · Estatuto Tributario",
        custodian="DA / HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. DATOS DE CONTROL Y REFERENCIA CONTABLE")
    b.add_table(
        headers=("Campo", "Valor"),
        rows=([
            ("Código SOW / Contable / CRM", "SOW-2026-[XXXX] · CONT-2026-[XXXX] · Jira [CRM-XX]"),
            ("Cliente B2B y NIT (Módulo-11)", "[COMPLETAR] · NIT: [COMPLETAR]"),
            ("Servicios Contratados", "[ ] S1 [ ] S2 [ ] S3 [ ] S4 [ ] S5 [ ] S6 [ ] SaaS [ ] DataMaster-AI"),
            ("Descuento Multi-Servicio", "2 serv (-12%) · 3 serv (-20%) · 4 serv (-28%) · 5-6 serv (-35% máx.)"),
        ]),
        col_widths_cm=(5.6, 11.59),
    )
    b.add_section("2. HITOS PDCO, QUALITY GATES (QG-1..QG-5) Y LIQUIDACIÓN")
    b.add_table(
        headers=("Fase PDCO", "Entregables Clave", "Quality Gate", "Pago Asociado"),
        rows=([
            ("P — Planeación", "Acta de inicio, arquitectura y backlog", "QG-1 / QG-2", "50% Anticipo"),
            ("D — Desarrollo", "Implementación, modelos, pruebas y QA", "QG-3 / QG-4", "En ejecución"),
            ("C/O — Cierre y Operación", "Despliegue, capacitación y Acta de Entrega", "QG-5", "50% Contra Acta"),
        ]),
        col_widths_cm=(3.5, 7.29, 3.0, 3.4),
    )
    b.add_wompi_payment_box()
    b.add_audit_and_signature_block("STATSOLBI & DAGROBI (DIR / DA)", "EL CLIENTE B2B")
    return b.save(OUT_DIR / "13_Orden_de_Servicio_SOW_DagroBI_StatsolBI.docx")


def build_14_contrato_saas_datamaster() -> Path:
    meta = DocumentMeta(
        code="LEG-SAAS-01",
        title="Contrato de Licenciamiento SaaS (DagroBI) y Suscripción DataMaster-AI",
        subtitle="Términos de Suscripción Recurrente, Cupos API, Gobierno IA ISO 42001 y Continuidad",
        version="1.0",
        date=TODAY,
        unit="DAGROBI",
        category="Contrato SaaS e IA",
        bpmn_process="P-MIS-01 · P-MIS-03 · P-MIS-04",
        standards="Código de Comercio · Ley 23/1982 · ISO/IEC 42001 · Art. 476-21 ET",
        custodian="DS / HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. PLANES Y TARIFAS OFICIALES DE SUSCRIPCIÓN")
    b.add_table(
        headers=("Producto", "Plan", "Tarifa Mensual (COP)", "PUC / CIIU"),
        rows=([
            ("Suite Analítica DagroBI SaaS", "Express / Corporativo", "$600.000 / $1.400.000", "413505 / 6311"),
            ("Agente DataMaster-AI", "Corporativo", "$475.000 / mes", "415510 / 6311"),
        ]),
        col_widths_cm=(5.8, 4.2, 4.19, 3.0),
    )
    b.add_section("2. CLÁUSULAS DE LICENCIAMIENTO, IA Y PORTABILIDAD")
    b.add_bullets([
        ("Uso justo y prohibiciones: ", "Licencia no exclusiva e intransferible por número de usuarios contratados. Prohibido scraping masivo, ingeniería inversa o sublicenciamiento."),
        ("Fuentes públicas y descargo IA: ", "DANE-SIPSA, UPRA-EVA, ICA e IDEAM se integran como referencia oficial; las salidas de DataMaster-AI son herramientas de apoyo analítico (ISO 42001)."),
        ("Mora y portabilidad: ", "Suspensión tras > 15 días calendario de mora; ventana de exportación de datos del Cliente de 30 días calendario al cierre."),
    ])
    b.add_wompi_payment_box()
    b.add_audit_and_signature_block("EL LICENCIANTE — STATSOLBI & DAGROBI", "EL SUSCRIPTOR — CLIENTE B2B")
    return b.save(OUT_DIR / "14_Contrato_Licenciamiento_SaaS_DataMaster_AI_DagroBI_StatsolBI.docx")


def build_15_otrosi_modificatorio() -> Path:
    meta = DocumentMeta(
        code="LEG-OTR-01",
        title="Otrosí / Adenda Modificatoria y Control Formal de Cambios",
        subtitle="Instrumento Jurídico para Modificación de Alcance, Tarifas, Plazos o Anexos B2B",
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Control de Cambios Contractual",
        bpmn_process="P-MIS-01 · P-MIS-02",
        standards="Código de Comercio · Código Civil · Ley 527/1999",
        custodian="HR-FIN / DIR",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. TRAZABILIDAD DEL CAMBIO CONTRACTUAL")
    b.add_table(
        headers=("Atributo", "Especificación"),
        rows=([
            ("Identificador de Otrosí", "OTR-2026-[XXXX] · Contrato Base: [COMPLETAR]"),
            ("Motivo del Cambio", "[ ] Adición de Alcance  [ ] Prórroga  [ ] Ajuste Tarifario  [ ] Cambio SLA"),
            ("Impacto Contable / Jira", "Nuevo valor: $[COMPLETAR] · Código CONT-2026-[XXXX] · Ticket [CRM-XX]"),
        ]),
        col_widths_cm=(5.2, 11.99),
    )
    b.add_paragraph(
        "Las estipulaciones del contrato principal no modificadas expresamente en este Otrosí conservan plena vigencia y obligatoriedad jurídica entre las partes."
    )
    b.add_audit_and_signature_block("STATSOLBI & DAGROBI (DIR)", "EL CLIENTE B2B")
    return b.save(OUT_DIR / "15_Otrosi_Modificatorio_y_Control_Cambios_DagroBI_StatsolBI.docx")


def build_16_cesion_propiedad_intelectual() -> Path:
    meta = DocumentMeta(
        code="LEG-PI-01",
        title="Contrato de Cesión de Derechos Patrimoniales de Propiedad Intelectual",
        subtitle="Transferencia de Software, Modelos, Código y Activos Creados por Colaboradores o Proveedores",
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Propiedad Intelectual",
        bpmn_process="P-APO-01 · P-EST-02",
        standards="Ley 23 de 1982 Art. 20 · Ley 1450/2011 Art. 28 · Decisión 486 CAN · Decisión 351 CAN",
        custodian="DIR / HR-FIN",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. OBJETO Y TRANSFERENCIA DE DERECHOS PATRIMONIALES")
    b.add_paragraph(
        "Conforme al artículo 20 de la Ley 23 de 1982 (modificado por el artículo 28 de la Ley 1450 de 2011) y las Decisiones 351 y 486 de la Comunidad Andina, EL CEDENTE transfiere de manera total, exclusiva, irrevocable y a nivel mundial a favor de StatsolBI & DagroBI (NIT 1019606600-1) la totalidad de los derechos patrimoniales de autor y propiedad industrial sobre el código fuente, modelos estadísticos, pipelines, arquitecturas, diseños, prompts y documentación desarrollados por encargo."
    )
    b.add_section("2. DISTINCIÓN BACKGROUND IP VS. FOREGROUND IP Y REGISTRO DNDA")
    b.add_bullets([
        ("Foreground IP (Obra por Encargo): ", "Pertenece 100% a StatsolBI & DagroBI desde su creación, incluyendo facultades de reproducción, modificación, distribución, comunicación pública y explotación comercial."),
        ("Derechos Morales: ", "Se respetan los derechos morales irrenunciables del autor conforme al artículo 30 de la Ley 23 de 1982."),
        ("Software Libre / Terceros: ", "EL CEDENTE garantiza originalidad y prohíbe incorporar código con licencias copyleft restrictivas (GPL/AGPL) sin aprobación escrita de DIR."),
        ("Registro DNDA / SIC: ", "EL CEDENTE suscribirá los formularios necesarios para el registro ante la Dirección Nacional de Derecho de Autor (DNDA) o la SIC."),
    ])
    b.add_audit_and_signature_block("EL CESIONARIO — STATSOLBI & DAGROBI (DIR)", "EL CEDENTE (COLABORADOR / PROVEEDOR)")
    return b.save(OUT_DIR / "16_Contrato_Cesion_Propiedad_Intelectual_DagroBI_StatsolBI.docx")


def build_17_terminacion_paz_y_salvo() -> Path:
    meta = DocumentMeta(
        code="LEG-PAZ-01",
        title="Acuerdo de Terminación por Mutuo Acuerdo, Liquidación y Paz y Salvo",
        subtitle="Cierre Jurídico, Financiero, Contable y de Destrucción de Datos de Contratos B2B o Equipo",
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Terminación y Liquidación",
        bpmn_process="P-APO-01 · P-MIS-04 · P-APO-04",
        standards="Código Civil Art. 1602 · Código de Comercio · Ley 1581/2012 · POL-02",
        custodian="HR-FIN / DIR",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. LIQUIDACIÓN FINANCIERA Y CONTABLE")
    b.add_table(
        headers=("Concepto", "Detalle Verificado"),
        rows=([
            ("Contrato / SOW Terminado", "[COMPLETAR] · Código Contable: CONT-2026-[XXXX]"),
            ("Contraparte y NIT / C.C.", "[COMPLETAR]"),
            ("Facturación Total / Recaudado", "Facturado: $[COMPLETAR] · Recaudado: $[COMPLETAR] · Saldo: $0"),
            ("Certificados de Retención Entregados", "[ ] Retefuente  [ ] ReteICA  [ ] N/A"),
        ]),
        col_widths_cm=(6.2, 10.99),
    )
    b.add_section("2. PAZ Y SALVO, REVOCACIÓN DE ACCESOS Y DESTRUCCIÓN DE DATOS")
    b.add_bullets([
        ("Paz y salvo recíproco: ", "Las partes dan por terminado el vínculo por mutuo acuerdo y se declaran a paz y salvo por todo concepto comercial, civil o laboral."),
        ("Offboarding técnico: ", "Revocación de credenciales IAM/GitHub/Jira/SaaS y supresión o devolución certificada de datos en máximo 10 días hábiles."),
        ("Supervivencia: ", "Subsisten los deberes de confidencialidad (NDA) y propiedad intelectual."),
    ])
    b.add_audit_and_signature_block("STATSOLBI & DAGROBI (DIR / HR-FIN)", "CONTRAPARTE")
    return b.save(OUT_DIR / "17_Acuerdo_Terminacion_y_Paz_y_Salvo_DagroBI_StatsolBI.docx")


def build_18_plan_automatizacion_legal() -> Path:
    meta = DocumentMeta(
        code="LEG-AUTO-01",
        title="Plan Maestro de Automatización Documental Legal (CLM)",
        subtitle="Arquitectura End-to-End para Generación, Numeración, Firma Ley 527, Custodia Cifrada y Sincronización Contable",
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category="Arquitectura y Automatización Legal",
        bpmn_process="P-MIS-01 · P-MIS-04 · P-APO-02",
        standards="Ley 527/1999 · Decreto 2364/2012 · ISO 9001 · ISO 27001 · POL-01/POL-02",
        custodian="DO / HR-FIN / DIR",
    )
    b = CorporateDocBuilder(meta, ASSETS)
    b.add_section("1. OBJETIVO Y ARQUITECTURA DE AUTOMATIZACIÓN DOCUMENTAL")
    b.add_paragraph(
        "Este plan establece la arquitectura operativa y tecnológica para automatizar el 100% del ciclo de vida (Contract Lifecycle Management — CLM) de los 18 documentos legales internos y 13 documentos comerciales para clientes de StatsolBI & DagroBI, eliminando edición manual repetitiva, garantizando identidad visual corporativa (logo + identificador único + hash SHA-256) y asegurando cumplimiento de POL-02 (cero PII en Git)."
    )
    b.add_table(
        headers=("Capa", "Componente Tecnológico", "Responsabilidad Automatizada"),
        rows=([
            ("1. Disparadores", "Portal Admin (dagrobi.com/admin), Jira CRM, Wompi Webhook", "Detectar cambio de estado de oportunidad, pago o ingreso de talento."),
            ("2. Motor Documental", "scripts/legal_automation_engine.py + legal_docx_engine.py", "Inyectar variables JSON, asignar ID único, generar .docx con logo y QR Wompi."),
            ("3. Integridad y Firma", "SHA-256 Manifest + Firma Electrónica Ley 527/1999", "Sellar hash criptográfico, enviar a firma (Autentic/ZapSign/DocuSign) y validar IP/timestamp."),
            ("4. Custodia Segura", "Google Drive Corporativo Cifrado (drive_legal/)", "Archivar PDFs firmados y RUT fuera de Git; actualizar INDEX.md con metadatos."),
            ("5. Sync Financiero", "Suite Contable PUC + DIAN FEV + Alertas Mensuales", "Crear código CONT-YYYY-XXXX, registrar asiento PUC y alertar vencimientos a 30 días."),
        ]),
        col_widths_cm=(3.2, 6.29, 7.7),
    )
    b.add_section("2. MATRIZ DE DISPARADORES AUTOMÁTICOS POR DOCUMENTO")
    b.add_table(
        headers=("Evento de Negocio", "Documentos Generados Automáticamente", "ID Autogenerado"),
        rows=([
            ("Lead calificado (CRM)", "Propuesta Comercial (CLI-PROP) + NDA (CLI-NDA)", "COT-YYYY-NNNN"),
            ("Propuesta aprobada", "Contrato Marco (CLI-MSA) + SOW (CLI-SOW) + Checklist (LEG-CHK)", "CONT-YYYY-XXXX"),
            ("Suscripción SaaS / IA", "Contrato SaaS/IA (CLI-SAAS) + SLA (CLI-SLA) + DPA (CLI-DPA)", "SAAS-YYYY-NNNN"),
            ("Onboarding Cliente", "Política 1581 + Autorización Datos + T&C IA", "DAT-YYYY-NNNN"),
            ("Solicitud de Cambio", "Otrosí Modificatorio (CLI-OTR / LEG-OTR)", "OTR-YYYY-NNNN"),
            ("Hito / Cierre Proyecto", "Acta de Entrega (CLI-ACTA) + Paz y Salvo (CLI-PAZ)", "ACTA-YYYY-NNNN"),
            ("Ingreso de Colaborador", "Contrato Equipo (LEG-OPS) + NDA + Cesión PI (LEG-PI-01)", "TAL-YYYY-NNNN"),
        ]),
        col_widths_cm=(4.2, 9.29, 3.7),
    )
    b.add_section("3. HOJA DE RUTA DE IMPLEMENTACIÓN (4 FASES)")
    b.add_table(
        headers=("Fase", "Plazo", "Entregables Técnicos", "KPI de Éxito"),
        rows=([
            ("Fase 1: Motor + Plantillas", "Semana 1–2", "Motor CLI JSON→DOCX, 18+13 plantillas con logo/ID, manifest SHA-256.", "100% docs generados en <10s"),
            ("Fase 2: Portal BFF + CRM", "Semana 3–4", "Formularios web en dagrobi.com/admin conectados a DocumentEditorAdapter.", "0 edición manual en Word"),
            ("Fase 3: Firma + Drive", "Semana 5–6", "Webhook firma Ley 527 + archivo automático en Drive Cifrado + alertas 30d.", "Firma en <24h, 0 PII en Git"),
            ("Fase 4: Wompi + Contable", "Semana 7–8", "Webhook Wompi → CONT-YYYY-XXXX → asiento PUC → gatillo DIAN FEV.", "Conciliación 100% trazable"),
        ]),
        col_widths_cm=(3.8, 2.3, 7.39, 3.7),
    )
    b.add_audit_and_signature_block("DIRECCIÓN GENERAL (DIR)", "INGENIERÍA Y FINANZAS (DO / HR-FIN)")
    return b.save(OUT_DIR / "18_Plan_Maestro_Automatizacion_Legal_DagroBI_StatsolBI.docx")


def main() -> None:
    builders = [
        build_01_guia_tributaria,
        build_02_contrato_marco_b2b,
        build_03_nda,
        build_04_acta_entrega,
        build_05_contrato_equipo,
        build_06_politica_ley_1581,
        build_07_autorizacion_1581,
        build_08_terminos_y_politica_ia,
        build_09_fichas_societaria_y_tributaria,
        build_10_checklist_auditoria_b2b,
        build_11_acuerdo_nivel_servicio_sla,
        build_12_dpa_ley_1581,
        build_13_orden_servicio_sow,
        build_14_contrato_saas_datamaster,
        build_15_otrosi_modificatorio,
        build_16_cesion_propiedad_intelectual,
        build_17_terminacion_paz_y_salvo,
        build_18_plan_automatizacion_legal,
    ]
    generated = []
    for fn in builders:
        path = fn()
        size_kb = path.stat().st_size / 1024
        generated.append((path.name, size_kb))
        print(f"[OK] {path.name} ({size_kb:.1f} KB)")
    print(f"\nTotal documentos Word (.docx) generados: {len(generated)} en {OUT_DIR}")


if __name__ == "__main__":
    main()
