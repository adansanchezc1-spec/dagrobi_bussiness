"""
Client-Facing Final Legal & Commercial Word (.docx) Package Generator
for DagroBI (dagrobi.com) & StatsolBI (statsolbi.com).

Generates 7 clean, executive, ready-to-send Word documents in:
Base/docs/10-legal/paquete-clientes/

Zero internal jargon (no Git/Drive/POL/BPMN/HR-FIN internal references).
"""

from __future__ import annotations

from pathlib import Path

from legal_docx_engine import BrandAssets, CorporateDocBuilder, DocumentMeta

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "Base" / "docs" / "10-legal" / "paquete-clientes"
ASSETS = BrandAssets(
    logo_official=ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
    isotipo=ROOT / "Base" / "social_networks" / "brand_assets" / "statsolbi-symbol.png",
    wompi_qr=ROOT / "Base" / "social_networks" / "brand_assets" / "wompi-qr-pago.png",
)
TODAY = "2026-12-27"


def _meta(code: str, title: str, subtitle: str, category: str, standards: str) -> DocumentMeta:
    return DocumentMeta(
        code=code,
        title=title,
        subtitle=subtitle,
        version="1.0",
        date=TODAY,
        unit="STATSOLBI & DAGROBI",
        category=category,
        bpmn_process="",
        standards=standards,
        custodian="StatsolBI & DagroBI",
        client_facing=True,
    )


def build_01_propuesta_comercial() -> Path:
    b = CorporateDocBuilder(
        _meta(
            code="CLI-PROP-2026",
            title="Propuesta Comercial y Cotización Formal de Servicios B2B",
            subtitle="Soluciones de Inteligencia Agroempresarial (DagroBI), Ciencia de Datos, Procesos y Software (StatsolBI)",
            category="Propuesta Comercial B2B",
            standards="Código de Comercio · Estatuto Tributario Colombia · ISO 9001",
        ),
        ASSETS,
    )

    b.add_section("1. DATOS DEL CLIENTE Y REFERENCIA DE COTIZACIÓN")
    b.add_table(
        headers=("Campo", "Información del Cliente / Cotización"),
        rows=[
            ("Razón Social del Cliente", "____________________________________________________________"),
            ("NIT (con Dígito de Verificación)", "______________________________   Régimen: ____________________"),
            ("Contacto Principal y Cargo", "____________________________________________________________"),
            ("Correo y Teléfono", "____________________________________________________________"),
            ("Fecha de Emisión / Validez", f"{TODAY}  ·  Validez de la oferta: 30 días calendario"),
            ("Referencia de Cotización", "COT-2026-________"),
        ],
        col_widths_cm=(5.2, 11.99),
    )

    b.add_section("2. PROPUESTA DE VALOR — STATSOLBI & DAGROBI")
    b.add_paragraph(
        "DagroBI (https://dagrobi.com) y StatsolBI (https://statsolbi.com) acompañan a empresas agroindustriales, comercializadoras, gremios y organizaciones B2B en Colombia a transformar sus datos en decisiones rentables mediante analítica de mercado nacional (DANE-SIPSA, UPRA-EVA, ICA, IDEAM), ingeniería de procesos BPMN 2.0, modelos predictivos de Machine Learning y desarrollo de software corporativo a la medida."
    )

    b.add_section("3. PORTAFOLIO Y TARIFARIO OFICIAL VIGENTE (COP — NO RESPONSABLE DE IVA — BASE NETA)")
    b.add_table(
        headers=("Código", "Unidad", "Servicio Profesional / Licencia", "Plan Express", "Plan Estándar", "Plan Corporativo"),
        rows=[
            ("S1", "StatsolBI", "Ingeniería de Procesos (BPMN 2.0) — Pago Único", "$1.054.500", "$2.497.500", "$4.939.500"),
            ("S2", "StatsolBI", "Ciencia de Datos (Machine Learning & Simplex) — Pago Único", "$1.609.500", "$3.274.500", "$6.937.500"),
            ("S3", "DagroBI", "Analítica y BI de Mercado Nacional — Pago Único", "$950.000", "$2.100.000", "$4.250.000"),
            ("S4", "StatsolBI", "Curaduría y Calidad de Datos DAMA-DMBOK 2 — Pago Único", "$1.221.000", "$2.664.000", "$5.272.500"),
            ("S5", "StatsolBI", "FinOps y Eficiencia Operativa — Pago Único", "$1.332.000", "$2.886.000", "$5.494.500"),
            ("S6", "StatsolBI", "Ingeniería de Software a la Medida — Pago Único", "$2.220.000", "$4.440.000", "$11.100.000"),
            ("SAAS", "DagroBI", "Suite Analítica DagroBI SaaS — Suscripción Mensual", "$600.000 / mes", "—", "$1.400.000 / mes"),
            ("AI", "DagroBI", "Licenciamiento Agente DataMaster-AI — Mensual", "$475.000 / mes", "—", "—"),
        ],
        col_widths_cm=(1.5, 2.2, 6.29, 2.4, 2.4, 2.4),
        right_align_cols={3, 4, 5},
    )
    b.add_callout(
        "BENEFICIO POR PAQUETES MULTI-SERVICIO (S1–S6)",
        "Al contratar 2 o más servicios en una misma Orden de Servicio se aplican descuentos progresivos automáticos sobre el valor neto: 2 servicios (-12%), 3 servicios (-20%), 4 servicios (-28%), y 5 o 6 servicios (-35% tope máximo).",
        kind="info",
    )

    b.add_section("4. RESUMEN DE LA COTIZACIÓN SELECCIONADA")
    b.add_table(
        headers=("Ítem", "Servicio y Plan Seleccionado", "Modalidad", "Cant.", "Valor Neto (COP)"),
        rows=[
            ("1", "__________________________________________________", "Único / Mensual", "1", "$________________"),
            ("2", "__________________________________________________", "Único / Mensual", "1", "$________________"),
            ("3", "Descuento Multi-Servicio Aplicado (____%)", "Beneficio", "—", "-$_______________"),
            ("4", "IVA (0% — No Responsable de IVA mientras beneficio anual sin impuestos ≤ .000.000 COP)", "Impuesto Ley", "—", "$________________"),
            ("TOTAL", "VALOR TOTAL COTIZACIÓN (COP)", "50% / 50%", "—", "$________________"),
        ],
        col_widths_cm=(1.5, 8.09, 2.6, 1.5, 3.5),
        right_align_cols={4},
    )

    b.add_section("5. CONDICIONES COMERCIALES Y FORMA DE PAGO")
    b.add_bullets([
        ("Esquema de pago (Servicios S1–S6): ", "50% de anticipo al aprobar esta propuesta y suscribir la Orden de Servicio, y 50% contra firma del Acta de Entrega y Aceptación Final."),
        ("Suscripciones SaaS / DataMaster-AI: ", "Facturación mensual anticipada dentro de los primeros cinco (5) días calendario de cada periodo."),
        ("Impuestos y Retenciones: ", "Actualmente StatsolBI & DagroBI opera como No Responsable de IVA (0%) mientras el beneficio neto anual sin impuestos no exceda .000.000 COP; únicamente si se supera dicho umbral se aplicará IVA del 19% conforme a la ley. Sobre el valor facturado (que incorpora el +11% correspondiente a retenciones) aplican retenciones estándar del 11%: 10% Retención en la Fuente y 1% ReteICA."),
        ("Facturación Electrónica DIAN: ", "Emitida formalmente con validación previa DIAN una vez confirmada la orden y/o el pago acordado."),
    ])
    b.add_client_wompi_box()
    b.add_client_signature_block(
        left_party="POR STATSOLBI & DAGROBI",
        right_party="ACEPTACIÓN DE PROPUESTA — EL CLIENTE",
    )
    return b.save(OUT_DIR / "01_Propuesta_Comercial_y_Cotizacion_Formal_DagroBI_StatsolBI.docx")


def build_02_contrato_marco_cliente() -> Path:
    b = CorporateDocBuilder(
        _meta(
            code="CLI-MSA-2026",
            title="Contrato Marco de Prestación de Servicios B2B, Licenciamiento SaaS y SLA",
            subtitle="Acuerdo Comercial para Consultoría, Ingeniería de Datos/Software y Plataforma Analítica",
            category="Contrato Comercial B2B",
            standards="Código de Comercio · Ley 527/1999 · Ley 23/1982 · Ley 1581/2012",
        ),
        ASSETS,
    )

    b.add_section("1. IDENTIFICACIÓN DE LAS PARTES")
    b.add_table(
        headers=("Datos de las Partes", "EL CONTRATISTA (StatsolBI & DagroBI)", "EL CLIENTE"),
        rows=[
            ("Razón Social", "StatsolBI & DagroBI — ________________________", "____________________________________________"),
            ("NIT", "1019606600-1", "____________________________________________"),
            ("Representante Legal", "____________________________________________", "____________________________________________"),
            ("Documento de Identidad", "C.C. ________________________________________", "C.C. ________________________________________"),
            ("Domicilio Principal", "Bogotá D.C., Colombia", "____________________________________________"),
            ("Correo Notificaciones", "contacto@dagrobi.com", "____________________________________________"),
        ],
        col_widths_cm=(3.6, 6.8, 6.79),
    )

    b.add_section("2. CLÁUSULAS CONTRACTUALES")
    clauses = [
        ("PRIMERA — OBJETO: ",
         "EL CONTRATISTA se obliga para con EL CLIENTE, de manera autónoma e independiente, a prestar los servicios profesionales de consultoría, ciencia de datos, ingeniería de procesos, desarrollo de software y/o licenciamiento SaaS descritos en la Orden de Servicio (Anexo 1), ejecutados a través de las unidades operativas DagroBI y/o StatsolBI."),
        ("SEGUNDA — MODALIDADES DE SERVICIO: ",
         "Las partes distinguen expresamente entre: (a) Servicios de Consultoría y Desarrollo (S1–S6) bajo modalidad de Pago Único por entregables verificables; y (b) Suscripciones a la plataforma DagroBI SaaS, agente DataMaster-AI y planes de mantenimiento/soporte bajo modalidad Mensual Recurrente."),
        ("TERCERA — PRECIO, IMPUESTOS Y FORMA DE PAGO: ",
         "El valor y cronograma de pagos son los acordados en el Anexo 1. Salvo pacto expreso diferente, los proyectos de pago único se cancelarán 50% como anticipo al inicio y 50% contra la firma del Acta de Entrega y Aceptación. A los valores netos se aplicarán el IVA y las retenciones tributarias vigentes en Colombia. EL CLIENTE se obliga a entregar los certificados de retención en la fuente y ReteICA dentro de los plazos legales."),
        ("CUARTA — FACTURACIÓN ELECTRÓNICA Y MEDIOS DE PAGO: ",
         "EL CONTRATISTA expedirá Factura Electrónica de Venta validada ante la DIAN conforme a la normativa colombiana. Los pagos podrán realizarse mediante transferencia bancaria o a través de la pasarela oficial Wompi Bancolombia (PSE, tarjeta de crédito/débito, Nequi o Botón Bancolombia)."),
        ("QUINTA — ACUERDO DE NIVEL DE SERVICIO (SLA) Y SOPORTE: ",
         "Para suscripciones SaaS y planes de mantenimiento activos, EL CONTRATISTA garantiza una disponibilidad objetivo del 99,5% mensual (excluyendo ventanas de mantenimiento programado notificadas con mínimo 24 horas de anticipación y causas de fuerza mayor o fallas de terceros). Los tiempos máximos de respuesta en horario hábil (lunes a viernes, 8:00 a.m. a 6:00 p.m. hora Colombia) serán: Incidente Crítico < 4 horas; Prioridad Alta < 8 horas; Prioridad Normal < 24 horas."),
        ("SEXTA — PROPIEDAD INTELECTUAL: ",
         "1. Tecnología Preexistente: EL CONTRATISTA conserva todos los derechos de propiedad intelectual sobre la plataforma DagroBI, AgroStatsApp, DataMaster-AI, metodologías, librerías y herramientas preexistentes. 2. Entregables a la Medida: Una vez verificado el pago del 100% del valor pactado, EL CLIENTE adquiere los derechos patrimoniales o de uso acordados sobre los entregables específicos desarrollados a su medida en el Anexo 1. 3. Datos del Cliente: EL CLIENTE conserva en todo momento la propiedad exclusiva sobre sus datos e información de negocio."),
        ("SÉPTIMA — CONFIDENCIALIDAD: ",
         "Ambas partes se comprometen a mantener estricta reserva sobre la información técnica, comercial, financiera, bases de datos y secretos empresariales revelados con ocasión de este contrato durante su vigencia y por cinco (5) años adicionales a su terminación (Decisión 486 CAN y Ley 256 de 1996)."),
        ("OCTAVA — PROTECCIÓN DE DATOS PERSONALES (LEY 1581 DE 2012): ",
         "Las partes cumplirán íntegramente la Ley 1581 de 2012 y el Decreto 1377 de 2013. Cuando EL CONTRATISTA procese datos personales provistos por EL CLIENTE actuará como Encargado del Tratamiento aplicando medidas técnicas de seguridad y confidencialidad; EL CLIENTE garantiza contar con la autorización previa, expresa e informada de los titulares."),
        ("NOVENA — TRANSPARENCIA ANALÍTICA Y USO DE INTELIGENCIA ARTIFICIAL: ",
         "EL CLIENTE entiende y acepta que los modelos estadísticos, proyecciones de precios, simulaciones de optimización y asistentes de inteligencia artificial constituyen herramientas técnicas de apoyo a la toma de decisiones basadas en datos históricos y fuentes oficiales (DANE-SIPSA, UPRA-EVA, ICA, IDEAM), sin que constituyan garantía de resultados financieros futuros."),
        ("DÉCIMA — LIMITACIÓN DE RESPONSABILIDAD: ",
         "La responsabilidad máxima acumulada de EL CONTRATISTA por daños directos comprobados derivados del presente contrato se limita al cien por ciento (100%) de los valores efectivamente pagados por EL CLIENTE durante los últimos seis (6) meses por el servicio específico objeto de reclamación. Ninguna parte será responsable por lucro cesante o daños indirectos."),
        ("DÉCIMA PRIMERA — VIGENCIA, SUSPENSIÓN Y TERMINACIÓN: ",
         "El contrato regirá por el plazo indicado en el Anexo 1. La mora en el pago superior a quince (15) días calendario faculta a EL CONTRATISTA para suspender temporalmente el acceso a servicios SaaS o entregas hasta ponerse al día. Cualquiera de las partes podrá terminar anticipadamente el contrato por incumplimiento grave no subsanado dentro de los quince (15) días hábiles siguientes al requerimiento escrito."),
        ("DÉCIMA SEGUNDA — CLÁUSULA PENAL Y MÉRITO EJECUTIVO: ",
         "El incumplimiento grave e injustificado de las obligaciones esenciales causará a cargo de la parte incumplida una pena pecuniaria equivalente al diez por ciento (10%) del valor de la Orden de Servicio vigente. Este documento junto con las facturas electrónicas aceptadas presta mérito ejecutivo."),
        ("DÉCIMA TERCERA — INDEPENDENCIA Y NO SOLICITACIÓN: ",
         "Las partes actúan como contratistas independientes; este acuerdo no crea relación laboral, sociedad ni mandato. Durante su vigencia y por doce (12) meses posteriores, las partes se abstendrán de vincular directa o indirectamente al personal técnico asignado por la otra parte sin consentimiento escrito."),
        ("DÉCIMA CUARTA — SOLUCIÓN DE CONTROVERSIAS Y LEY APLICABLE: ",
         "Este contrato se rige por las leyes de la República de Colombia. Cualquier controversia se procurará resolver mediante arreglo directo en quince (15) días hábiles; de no lograrse acuerdo, se acudirá a conciliación ante el Centro de Arbitraje y Conciliación de la Cámara de Comercio de Bogotá y, en su defecto, a la jurisdicción ordinaria de Bogotá D.C."),
    ]
    for prefix, text in clauses:
        b.add_paragraph(text, bold_prefix=prefix)

    b.add_client_wompi_box()

    b.add_section("3. ANEXO 1 — ORDEN DE SERVICIO (SOW)")
    b.add_table(
        headers=("Código", "Servicio / Entregable Acordado", "Modalidad", "Plazo", "Valor Neto (COP)"),
        rows=[
            ("________", "__________________________________________________", "Único / Mensual", "____ sem.", "$_______________"),
            ("________", "__________________________________________________", "Único / Mensual", "____ sem.", "$_______________"),
            ("IVA", "Liquidación de IVA según normativa tributaria aplicable", "DIAN", "—", "$_______________"),
            ("TOTAL", "VALOR TOTAL DE LA ORDEN DE SERVICIO", "50% / 50%", "Inicio: ____", "$_______________"),
        ],
        col_widths_cm=(2.0, 7.69, 2.5, 2.0, 3.0),
        right_align_cols={4},
    )

    b.add_client_signature_block()
    return b.save(OUT_DIR / "02_Contrato_Prestacion_Servicios_B2B_y_SLA_Cliente_DagroBI_StatsolBI.docx")


def build_03_nda_cliente() -> Path:
    b = CorporateDocBuilder(
        _meta(
            code="CLI-NDA-2026",
            title="Acuerdo Mutuo de Confidencialidad y No Divulgación (NDA)",
            subtitle="Protección Recíproca de Información Empresarial, Técnica, Financiera y Datos",
            category="Acuerdo de Confidencialidad",
            standards="Decisión 486 CAN · Ley 256/1996 · Ley 1581/2012 · Ley 527/1999",
        ),
        ASSETS,
    )

    b.add_section("1. PARTES DEL ACUERDO")
    b.add_table(
        headers=("Identificación", "PARTE 1 (StatsolBI & DagroBI)", "PARTE 2 (EL CLIENTE / ALIADO)"),
        rows=[
            ("Razón Social", "StatsolBI & DagroBI — ________________________", "____________________________________________"),
            ("NIT", "1019606600-1", "____________________________________________"),
            ("Representante Legal", "____________________________________________", "____________________________________________"),
            ("Domicilio y Correo", "Bogotá D.C. · contacto@dagrobi.com", "____________________________________________"),
            ("Propósito Autorizado", "Evaluación comercial y/o ejecución de proyectos", "Proyecto: ___________________________________"),
        ],
        col_widths_cm=(3.6, 6.8, 6.79),
    )

    b.add_section("2. ESTIPULACIONES DE CONFIDENCIALIDAD")
    clauses = [
        ("PRIMERA — INFORMACIÓN CONFIDENCIAL: ",
         "Comprende toda información técnica, comercial, financiera, jurídica, bases de datos, precios, modelos analíticos, código fuente, arquitecturas, estrategias y datos personales que una parte revele a la otra de manera escrita, digital, verbal o visual para el Propósito Autorizado."),
        ("SEGUNDA — DEBER DE RESERVA Y PROTECCIÓN: ",
         "Cada Parte Receptora se obliga a: (a) usar la Información Confidencial exclusivamente para el Propósito Autorizado; (b) custodiarla con estándares rigurosos de seguridad de la información (cifrado, control de acceso y prohibición de carga en herramientas públicas no autorizadas); y (c) limitar su acceso únicamente a los colaboradores o asesores que requieran conocerla bajo idéntica obligación de reserva."),
        ("TERCERA — EXCLUSIONES: ",
         "No es confidencial la información que: (i) sea de dominio público sin incumplimiento de este Acuerdo (incluidas estadísticas públicas abiertas de entidades estatales); (ii) estuviera legítimamente en poder de la Parte Receptora antes de su divulgación; (iii) sea desarrollada independientemente; o (iv) sea requerida por orden judicial o autoridad competente, dando aviso oportuno a la Parte Reveladora."),
        ("CUARTA — PROPIEDAD INTELECTUAL: ",
         "Nada en este Acuerdo otorga licencias, cesiones ni derechos de propiedad intelectual sobre marcas, software, metodologías o secretos empresariales de ninguna de las partes."),
        ("QUINTA — DEVOLUCIÓN O DESTRUCCIÓN: ",
         "A requerimiento escrito de la Parte Reveladora, la Parte Receptora devolverá o destruirá de forma segura toda copia física o digital dentro de los diez (10) días hábiles siguientes, entregando constancia escrita."),
        ("SEXTA — VIGENCIA: ",
         "Las obligaciones de confidencialidad regirán durante toda la relación entre las partes y se mantendrán vigentes por cinco (5) años adicionales a su terminación, o de manera indefinida respecto de secretos empresariales mientras conserven tal naturaleza."),
        ("SÉPTIMA — INCUMPLIMIENTO Y JURISDICCIÓN: ",
         "El incumplimiento facultará a la parte afectada a exigir la cesación inmediata, la indemnización integral de perjuicios y una cláusula penal equivalente a cincuenta (50) SMMLV, además de las acciones previstas en la Ley 256 de 1996. Se rige por las leyes de la República de Colombia, domicilio Bogotá D.C."),
    ]
    for prefix, text in clauses:
        b.add_paragraph(text, bold_prefix=prefix)

    b.add_client_signature_block(
        left_party="PARTE 1 — STATSOLBI & DAGROBI",
        right_party="PARTE 2 — EL CLIENTE / ALIADO",
    )
    return b.save(OUT_DIR / "03_Acuerdo_Confidencialidad_Mutuo_NDA_Cliente_DagroBI_StatsolBI.docx")


def build_04_politica_privacidad_publica() -> Path:
    b = CorporateDocBuilder(
        _meta(
            code="CLI-POL-1581",
            title="Política de Tratamiento de Datos Personales y Privacidad",
            subtitle="Cumplimiento Ley Estatutaria 1581 de 2012 y Decreto 1377 de 2013 — StatsolBI & DagroBI",
            category="Política Pública de Privacidad",
            standards="Constitución Art. 15 · Ley 1581/2012 · Decreto 1377/2013 · Decreto 1074/2015",
        ),
        ASSETS,
    )

    b.add_section("1. RESPONSABLE DEL TRATAMIENTO")
    b.add_table(
        headers=("Dato del Responsable", "Información Oficial"),
        rows=[
            ("Razón Social / Marca", "StatsolBI & DagroBI"),
            ("NIT", "1019606600-1"),
            ("Domicilio", "Bogotá D.C., República de Colombia"),
            ("Sitios Web Oficiales", "https://dagrobi.com · https://statsolbi.com"),
            ("Correo Oficial para Derechos ARCO", "contacto@dagrobi.com"),
        ],
        col_widths_cm=(5.5, 11.69),
    )

    b.add_section("2. OBJETO Y ALCANCE")
    b.add_paragraph(
        "StatsolBI & DagroBI adopta la presente Política de Tratamiento de Datos Personales para garantizar el derecho constitucional de Habeas Data de clientes, usuarios de sus plataformas digitales, proveedores, aliados y visitantes de sus sitios web, en estricto cumplimiento de la Ley 1581 de 2012 y sus decretos reglamentarios."
    )

    b.add_section("3. FINALIDADES DEL TRATAMIENTO")
    b.add_bullets([
        ("Relación Comercial y Contractual: ", "Atender solicitudes de información, elaborar propuestas comerciales, suscribir y ejecutar contratos de consultoría, desarrollo de software y licenciamiento SaaS."),
        ("Facturación y Cumplimiento Fiscal: ", "Emitir Facturación Electrónica de Venta ante la DIAN, gestionar pagos a través de pasarelas seguras (Wompi Bancolombia) y cumplir obligaciones contables y tributarias."),
        ("Operación Tecnológica y Soporte: ", "Administrar credenciales de acceso a DagroBI / AgroStatsApp, prestar soporte técnico, mejorar la calidad del servicio y prevenir incidentes de seguridad."),
        ("Comunicaciones Informativas (Opcional): ", "Enviar boletines técnicos del sector agroindustrial y novedades de producto únicamente cuando el Titular haya otorgado su consentimiento previo."),
    ])

    b.add_section("4. SEGURIDAD Y TRANSFERENCIA DE DATOS")
    b.add_paragraph(
        "Implementamos medidas técnicas, administrativas y organizativas de alta seguridad (cifrado en tránsito TLS, autenticación robusta, control de accesos por rol y minimización de datos) para proteger los datos personales contra pérdida, adulteración o acceso no autorizado. Para la prestación de servicios en la nube, los datos pueden ser transmitidos de forma cifrada a proveedores tecnológicos internacionales con estándares equivalentes o superiores de protección de datos."
    )

    b.add_section("5. DERECHOS DE LOS TITULARES (ARCO) Y PROCEDIMIENTO")
    b.add_paragraph(
        "Todo Titular puede conocer, actualizar, rectificar y suprimir sus datos personales, solicitar prueba de la autorización otorgada, ser informado del uso dado a sus datos y revocar la autorización cuando no exista un deber legal o contractual que impida su supresión."
    )
    b.add_table(
        headers=("Tipo de Petición", "Canal de Atención", "Plazo Legal de Respuesta", "Prórroga Máxima Legal"),
        rows=[
            ("Consultas (Acceso / Certificación)", "contacto@dagrobi.com", "10 días hábiles", "5 días hábiles adicionales"),
            ("Reclamos (Rectificación / Supresión / Revocatoria)", "contacto@dagrobi.com", "15 días hábiles", "8 días hábiles adicionales"),
        ],
        col_widths_cm=(5.2, 3.8, 4.0, 4.19),
    )

    b.add_section("6. VIGENCIA")
    b.add_paragraph(
        "La presente Política entra en vigencia a partir de su publicación en https://dagrobi.com y https://statsolbi.com. Los datos personales serán conservados durante el término necesario para cumplir las finalidades autorizadas y las obligaciones legales, contables y fiscales aplicables en Colombia."
    )
    return b.save(OUT_DIR / "04_Politica_Tratamiento_Datos_Personales_Ley_1581_DagroBI_StatsolBI.docx")


def build_05_autorizacion_cliente() -> Path:
    b = CorporateDocBuilder(
        _meta(
            code="CLI-AUT-1581",
            title="Autorización de Tratamiento de Datos Personales (Ley 1581 de 2012)",
            subtitle="Consentimiento Previo, Expreso e Informado — Clientes B2B y Usuarios de Plataforma",
            category="Consentimiento Habeas Data",
            standards="Ley 1581/2012 Art. 9 · Decreto 1377/2013 · Ley 527/1999",
        ),
        ASSETS,
    )

    b.add_section("1. DECLARACIÓN DEL TITULAR")
    b.add_paragraph(
        "Yo, ____________________________________________________, identificado(a) con documento N° ________________________, actuando en nombre propio o en representación legal de ____________________________________________________ (NIT ________________________), autorizo de manera previa, expresa, libre e informada a StatsolBI & DagroBI (NIT 1019606600-1) para recolectar, almacenar, usar, transmitir y suprimir mis datos personales conforme a la Política de Tratamiento de Datos Personales disponible en https://dagrobi.com."
    )

    b.add_section("2. FINALIDADES AUTORIZADAS")
    b.add_table(
        headers=("Marcar", "Finalidad del Tratamiento"),
        rows=[
            ("[ X ]", "Gestión comercial, elaboración de propuestas, suscripción y ejecución de contratos de servicios y licencias."),
            ("[ X ]", "Facturación Electrónica DIAN, gestión de cartera, recaudo vía Wompi Bancolombia y cumplimiento tributario."),
            ("[ X ]", "Habilitación de accesos a plataformas digitales, soporte técnico SLA y control de calidad del servicio."),
            ("[   ]", "Envío de boletines técnicos del sector agroindustrial, informes de mercado y novedades comerciales (opcional)."),
        ],
        col_widths_cm=(2.0, 15.19),
    )

    b.add_section("3. DERECHOS DEL TITULAR")
    b.add_paragraph(
        "Declaro conocer que puedo ejercer en cualquier momento mis derechos de acceso, actualización, rectificación, supresión y revocatoria a través del correo contacto@dagrobi.com, y que el suministro de respuestas sobre datos sensibles tiene carácter facultativo."
    )

    b.add_client_signature_block(
        left_party="CONSTANCIA — STATSOLBI & DAGROBI",
        right_party="FIRMA DEL TITULAR / REPRESENTANTE LEGAL",
        left_role="Responsable del Tratamiento — NIT 1019606600-1",
        right_role="Titular / Representante Autorizado",
    )
    return b.save(OUT_DIR / "05_Autorizacion_Tratamiento_Datos_Personales_Cliente_DagroBI_StatsolBI.docx")


def build_06_terminos_y_ia_publica() -> Path:
    b = CorporateDocBuilder(
        _meta(
            code="CLI-TC-IA-2026",
            title="Términos y Condiciones de Uso y Transparencia en Inteligencia Artificial",
            subtitle="Condiciones de Acceso a dagrobi.com, statsolbi.com, AgroStatsApp y DataMaster-AI",
            category="Términos y Condiciones Web / SaaS",
            standards="Ley 527/1999 · Ley 1480/2011 · Ley 23/1982 · ISO/IEC 42001",
        ),
        ASSETS,
    )

    b.add_section("1. ACEPTACIÓN DE LOS TÉRMINOS")
    b.add_paragraph(
        "Al acceder o utilizar los sitios web https://dagrobi.com y https://statsolbi.com, la plataforma analítica AgroStatsApp o el asistente DataMaster-AI, operados por StatsolBI & DagroBI (NIT 1019606600-1), el usuario acepta plenamente estos Términos y Condiciones."
    )

    b.add_section("2. USO ADECUADO DE LAS PLATAFORMAS Y CUENTAS")
    b.add_bullets([
        ("Credenciales personales: ", "El acceso a entornos autenticados es personal e intransferible. El usuario es responsable de custodiar su contraseña y reportar de inmediato cualquier uso no autorizado a contacto@dagrobi.com."),
        ("Restricciones: ", "Está prohibida la ingeniería inversa, la extracción automatizada masiva (scraping), la redistribución no autorizada de licencias SaaS y cualquier intento de vulnerar la seguridad de la infraestructura."),
        ("Fuentes Oficiales: ", "DagroBI integra y procesa información de fuentes públicas oficiales de Colombia (DANE-SIPSA, UPRA-EVA, ICA e IDEAM). Aunque aplicamos controles rigurosos de calidad y trazabilidad del dato, no respondemos por retrasos o ajustes publicados directamente por dichas entidades."),
    ])

    b.add_section("3. COMPROMISO DE INTELIGENCIA ARTIFICIAL RESPONSABLE (ISO/IEC 42001)")
    b.add_bullets([
        ("Supervisión Humana: ", "Las recomendaciones y consultas generadas por DataMaster-AI están diseñadas para asistir al usuario bajo supervisión humana; ninguna operación crítica se ejecuta sin confirmación explícita."),
        ("Rigor Cuantitativo: ", "Los cálculos numéricos, financieros y estadísticos se ejecutan sobre motores deterministas y bases de datos verificadas para minimizar alucinaciones numéricas."),
        ("Privacidad de los Datos: ", "Los datos confidenciales del Cliente no se utilizan para entrenar modelos públicos de terceros ni se exponen fuera de los acuerdos de confidencialidad vigentes."),
        ("Alcance Analítico: ", "Los pronósticos de precios, indicadores de abastecimiento y modelos predictivos constituyen soporte cuantitativo para la gestión empresarial y no sustituyen el criterio gerencial ni garantizan resultados futuros de mercado."),
    ])

    b.add_section("4. PROPIEDAD INTELECTUAL Y LEY APLICABLE")
    b.add_paragraph(
        "Todos los contenidos, marcas (DagroBI, StatsolBI, AgroStatsApp, DataMaster-AI), software, gráficos y tableros son propiedad exclusiva de StatsolBI & DagroBI y están protegidos por las normas colombianas e internacionales de propiedad intelectual. Estos Términos se rigen por las leyes de la República de Colombia, con jurisdicción en Bogotá D.C."
    )
    return b.save(OUT_DIR / "06_Terminos_y_Condiciones_Uso_Plataforma_y_IA_DagroBI_StatsolBI.docx")


def build_07_acta_entrega_cliente() -> Path:
    b = CorporateDocBuilder(
        _meta(
            code="CLI-ACTA-2026",
            title="Acta de Entrega y Recibo a Satisfacción de Entregables B2B",
            subtitle="Constancia Formal de Cumplimiento de Hitos, Validación de Calidad y Cierre de Proyecto",
            category="Acta de Entrega y Aceptación",
            standards="Código de Comercio · ISO 9001:2015 · Ley 527/1999",
        ),
        ASSETS,
    )

    b.add_section("1. INFORMACIÓN DEL PROYECTO")
    b.add_table(
        headers=("Campo", "Detalle del Proyecto"),
        rows=[
            ("Proveedor", "StatsolBI & DagroBI · NIT 1019606600-1"),
            ("Cliente B2B y NIT", "____________________________________________ · NIT: ________________"),
            ("Contrato / Orden de Servicio", "____________________________________________"),
            ("Referencia de Facturación", "CONT-2026-________"),
            ("Fecha y Ciudad de Entrega", "____ / ____ / 202__  ·  Bogotá D.C., Colombia"),
        ],
        col_widths_cm=(5.2, 11.99),
    )

    b.add_section("2. ENTREGABLES VERIFICADOS Y ACEPTADOS")
    b.add_table(
        headers=("#", "Código / Servicio", "Descripción del Entregable", "Evidencia / Enlace", "Aceptado"),
        rows=[
            ("1", "____________", "______________________________________________", "_____________________", "[ ] Sí"),
            ("2", "____________", "______________________________________________", "_____________________", "[ ] Sí"),
            ("3", "____________", "______________________________________________", "_____________________", "[ ] Sí"),
            ("4", "____________", "Documentación técnica / Transferencia de conocimiento", "_____________________", "[ ] Sí"),
        ],
        col_widths_cm=(0.9, 2.8, 7.19, 4.3, 2.0),
    )

    b.add_section("3. DECLARACIÓN DE RECIBO A SATISFACCIÓN")
    b.add_paragraph(
        "EL CLIENTE declara que ha recibido, verificado y aprobado a entera satisfacción los entregables relacionados en la Sección 2, dando por cumplido el alcance pactado para este hito. Con la firma de esta Acta se habilita el trámite de liquidación y pago del saldo pendiente conforme a la Orden de Servicio."
    )
    b.add_paragraph(
        "________________________________________________________________________________________________________",
        bold_prefix="Observaciones: ",
    )

    b.add_client_wompi_box()
    b.add_client_signature_block(
        left_party="ENTREGA — STATSOLBI & DAGROBI",
        right_party="RECIBE A SATISFACCIÓN — EL CLIENTE",
        left_role="Representante Legal / Líder de Entrega",
        right_role="Patrocinador / Validador Autorizado",
    )
    return b.save(OUT_DIR / "07_Acta_Entrega_y_Aceptacion_Final_Cliente_DagroBI_StatsolBI.docx")


def main() -> None:
    builders = [
        build_01_propuesta_comercial,
        build_02_contrato_marco_cliente,
        build_03_nda_cliente,
        build_04_politica_privacidad_publica,
        build_05_autorizacion_cliente,
        build_06_terminos_y_ia_publica,
        build_07_acta_entrega_cliente,
    ]
    for fn in builders:
        path = fn()
        size_kb = path.stat().st_size / 1024
        print(f"[OK] {path.name} ({size_kb:.1f} KB)")
    print(f"\nTotal documentos finales para clientes generados: {len(builders)} en {OUT_DIR}")


if __name__ == "__main__":
    main()
