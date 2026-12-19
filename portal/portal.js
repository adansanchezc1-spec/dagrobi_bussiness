/* ==========================================================================
   DagroBI & StatsFirmCo — Unified Internal Portal Controller
   ========================================================================== */

mermaid.initialize({ startOnLoad: false, theme: "base", themeVariables: {
  primaryColor: "#E2F4EA",
  primaryTextColor: "#071910",
  primaryBorderColor: "#126B38",
  lineColor: "#0D7A71",
  secondaryColor: "#FDF6E3",
  tertiaryColor: "#EDF3EF"
}});

const LINKS_DATA = [
  { title: "Sitio Web DagroBI", unit: "DAGROBI", access: "Público", url: "https://dagrobi.com", desc: "Portal corporativo, propuesta de valor agroindustrial y captura de leads B2B." },
  { title: "Sitio Web StatsFirmCo", unit: "STATSFIRMCO", access: "Público", url: "https://dagrobi.com/statsfirmco", desc: "Subempresa de consultoría en procesos BPMN, ciencia de datos, FinOps e ingeniería de software." },
  { title: "Plataforma AgroStats", unit: "DAGROBI", access: "Según cuenta", url: "https://dagrobi.com/agrostats", desc: "Suite analítica nacional de precios mayoristas, abastecimiento, clima e insumos." },
  { title: "CRM Comercial (GitHub Issues)", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues", desc: "Gestión de Cuentas B2B, Leads/Deals, Actividades y Soporte Postventa." },
  { title: "Crear Registro en CRM", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues/new/choose", desc: "Acceso directo a los 4 formularios estructurados (Account, Deal, Activity, Support)." },
  { title: "Jira Cloud (Proyecto CRM)", unit: "BOTH", access: "Privado Atlassian", url: "https://dagrobi.atlassian.net", desc: "Gestión de entregas técnicas, sprints S1–S6 y soporte sincronizado con GitHub." },
  { title: "Suite Contable y Facturación", unit: "BOTH", access: "Login PBKDF2", url: "https://adansanchezc1-spec.github.io/dagrobi-accounting/", desc: "Facturación [DAGROBI] y [STATSFIRMCO] (S1–S6 + servicios propios), PUC Decreto 2650 y Estados Financieros." },
  { title: "Visor de 58 Diagramas Mermaid", unit: "BOTH", access: "Interno Repo", url: "../Base/visor-diagramas-mermaid.html", desc: "Atlas arquitectónico completo de DagroBI v3.2.0 (C4, UML, ER, BPMN)." },
  { title: "Repo Privado Corporativo", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness", desc: "Fuente única de políticas, procesos BPMN, agentes, precios y documentación legal." }
];

const ROLES_DATA = [
  {
    code: "DIR", name: "Director General (CEO)", units: "DagroBI + StatsFirmCo",
    processes: ["P-EST-01 Planeación y Presupuesto", "P-EST-02 Riesgos y Legal", "Aprobación gastos > $1M y descuentos especiales"],
    policies: ["POL-01 Seguridad", "POL-04 Facturación y Gastos", "POL-06 SoD y Ética", "POL-08 SLAs"],
    file: "Base/docs/08-processes/roles/DIR-director-general.md",
    agentFile: "agents/01-DIR-director-general.md",
    mermaid: `flowchart LR
      S(("Ciclo Mensual / Escalamiento")) --> A["Revisar P&G [DAGROBI] vs [STATSFIRMCO] y Caja"]
      A --> B["Revisar Pipeline CRM y Jira"]
      B --> C{"¿Aprobación pendiente?"}
      C -->|"Gasto >$1M / Descuento"| D["Validar margen + SoD -> Aprobar por escrito"]
      C -->|"Riesgo Legal / Seguridad"| E["Activar plan correctivo con DO / HR-FIN"]
      D & E --> F(("Fin: Decisión Trazada"))`
  },
  {
    code: "DA", name: "Director Comercial (Account Owner)", units: "DagroBI + StatsFirmCo",
    processes: ["P-MIS-01 Captación, Calificación BANT y Cierre CRM", "Apoyo a P-MIS-04 Cobro y Postventa"],
    policies: ["POL-02 Ley 1581", "POL-03 Herramientas", "POL-04 Tarifas", "POL-08 SLA <4h"],
    file: "Base/docs/08-processes/roles/DA-director-comercial.md",
    agentFile: "agents/02-DA-director-comercial.md",
    mermaid: `flowchart LR
      S(("Nuevo Lead")) --> A["Crear [DEAL] en GitHub CRM (<4h)"]
      A --> B["Calificar BANT + Demo + Cotizar S1–S6"]
      B --> C{"¿Ganado?"}
      C -->|"No"| D["Etiquetar stage:lost + motivo"]
      C -->|"Sí"| E["Checklist Legal + stage:won + sync:jira -> HR-FIN Factura"]`
  },
  {
    code: "PF", name: "Consultor Senior Procesos BPMN y FinOps", units: "[STATSFIRMCO] S1 y S5",
    processes: ["P-MIS-02 Entrega S1 BPMN y S5 FinOps", "P-MIS-03 Fase PLAN S6"],
    policies: ["POL-05 Calidad y Cero Datos Ficticios", "POL-08 SLAs"],
    file: "Base/docs/08-processes/roles/PF-procesos-y-finops.md",
    agentFile: "agents/03-PF-procesos-y-finops.md",
    mermaid: `flowchart LR
      S(("Ticket Jira CRM-XX")) --> A["Levantar AS-IS y costos reales"]
      A --> B["Modelar TO-BE BPMN 2.0 + RACI + FinOps"]
      B --> C{"¿Validado ISO 9001?"}
      C -->|"No"| B
      C -->|"Sí"| D["Entregar roadmap y cerrar Jira"]`
  },
  {
    code: "DS", name: "Product Owner de Datos / Chief Data Steward", units: "DagroBI + [STATSFIRMCO] S4",
    processes: ["P-MIS-02 Curaduría DAMA S4", "P-APO-04 Ley 1581 (ARCO)"],
    policies: ["POL-02 Ley 1581", "POL-05 Calidad ISO 25012", "POL-07 Uso de IA"],
    file: "Base/docs/08-processes/roles/DS-product-owner-datos.md",
    agentFile: "agents/04-DS-product-owner-datos.md",
    mermaid: `flowchart LR
      S(("Dataset / S4 / ARCO")) --> A["Auditar fuente oficial y nulos (DAMA)"]
      A --> B{"¿PII o baja calidad?"}
      B -->|"Sí"| C["Anonimizar (Ley 1581) / Curar con DO"]
      B -->|"No"| D["Certificar Capa Gold (Cero datos ficticios)"]
      C --> D`
  },
  {
    code: "DO", name: "Ingeniero Líder DataOps y Plataforma", units: "DagroBI + [STATSFIRMCO] S6",
    processes: ["P-MIS-03 Ingeniería S6", "P-APO-01 Accesos (<4h)", "P-APO-03 Soporte/Despliegues"],
    policies: ["POL-01 Seguridad", "POL-03 Accesos", "POL-05 CI/CD", "POL-08 SLA P1 <2h"],
    file: "Base/docs/08-processes/roles/DO-dataops-y-plataforma.md",
    agentFile: "agents/05-DO-dataops-y-plataforma.md",
    mermaid: `flowchart LR
      S(("Ticket Jira / Incidente")) --> A["Rama feature/CRM-XX + SOLID + Tests"]
      A --> B["PR + CI/CD (Lint + Tests + SAST)"]
      B --> C{"¿Verde?"}
      C -->|"No"| A
      C -->|"Sí"| D["Deploy Cloud Run / Pages + Smoke Test HTTP 200"]`
  },
  {
    code: "CI", name: "Científico de Datos Senior e Inv. Operaciones", units: "[STATSFIRMCO] S2/S6 + DataMaster-AI",
    processes: ["P-MIS-02 Ciencia de Datos S2", "P-MIS-03 Algoritmos S6"],
    policies: ["POL-05 Calidad y Reproducibilidad", "POL-07 Gobierno IA"],
    file: "Base/docs/08-processes/roles/CI-cientifico-datos-y-software.md",
    agentFile: "agents/06-CI-cientifico-datos-y-software.md",
    mermaid: `flowchart LR
      S(("Dataset Certificado DS")) --> A["EDA + Baseline CRISP-DM"]
      A --> B["Torneo ML / Simplex SciPy HiGHS"]
      B --> C{"¿Supera baseline sin leakage?"}
      C -->|"No"| B
      C -->|"Sí"| D["Empaquetar PEP 8 + Tests -> Entregar a DO/BI"]`
  },
  {
    code: "BI", name: "Especialista Senior Analítica BI y UX", units: "[DAGROBI] S3 + /statsfirmco UI",
    processes: ["P-MIS-02 Analítica BI S3", "P-MIS-03 UI/UX S6"],
    policies: ["POL-05 Cifras Verificadas", "POL-08 Entregables"],
    file: "Base/docs/08-processes/roles/BI-analitica-bi-ux.md",
    agentFile: "agents/07-BI-analitica-bi-ux.md",
    mermaid: `flowchart LR
      S(("Ticket S3 / UI")) --> A["Definir KPIs con cliente y DS"]
      A --> B["Conectar a vistas Gold + Design Tokens DagroBI/StatsFirmCo"]
      B --> C{"¿Cifras cuadradas + WCAG 2.2 AA?"}
      C -->|"No"| B
      C -->|"Sí"| D["Entregar tablero + guía ejecutiva"]`
  },
  {
    code: "HR-FIN", name: "Coordinador Talento, Finanzas y Legal", units: "DagroBI + StatsFirmCo",
    processes: ["P-MIS-04 Facturación y Cobro PUC", "P-APO-01 Talento", "P-APO-02 Gastos", "P-APO-04 Legal"],
    policies: ["POL-01 Backups .sqlite", "POL-02 Ley 1581", "POL-04 Facturación", "POL-06 SoD"],
    file: "Base/docs/08-processes/roles/HR-FIN-talento-finanzas-legal.md",
    agentFile: "agents/08-HR-FIN-talento-finanzas-legal.md",
    mermaid: `flowchart LR
      S(("Deal Ganado / Gasto / Legal")) --> A["Validar NIT DIAN Mód-11 + Prefijo [DAGROBI]/[STATSFIRMCO]"]
      A --> B["Emitir FE-XXXX / EG-XXXX en Suite Contable (Partida Doble)"]
      B --> C["Archivar PDFs en Drive Legal Privado + Actualizar INDEX.md"]
      C --> D["Backup .sqlite semanal"]`
  }
];

const PROCESSES_BY_TYPE = {
  ESTRATEGICO: [
    {
      code: "P-EST-01", title: "Planeación Estratégica y Presupuesto Anual", owner: "DIR + HR-FIN + DA",
      desc: "Metas separadas para [DAGROBI] y [STATSFIRMCO], presupuesto Cloud/Equipo y seguimiento mensual contra P&G.",
      mermaid: `flowchart LR
        A(("Q4 / Mensual")) --> B["DIR: Metas [DAGROBI] y [STATSFIRMCO]"]
        B --> C["HR-FIN: P&G y Caja desde Suite Contable"]
        C --> D["DA + DO: Pipeline CRM y Costos Cloud"]
        D --> E{"¿Caja positiva?"}
        E -->|"No"| B
        E -->|"Sí"| F["DIR: Aprobar y registrar en Legal/INDEX.md"]`
    },
    {
      code: "P-EST-02", title: "Gobierno de Riesgos, Legal y Cumplimiento", owner: "HR-FIN + DO + DIR",
      desc: "Control mensual de vencimientos legales (DIAN, Cámara, Dominios), auditoría 2FA y backups .sqlite.",
      mermaid: `flowchart LR
        A(("1er Lunes Mes")) --> B["HR-FIN: Revisar 10-legal/INDEX.md (<30 días)"]
        B --> C["DO: Auditar 2FA, accesos y backups .sqlite"]
        C --> D{"¿Hallazgo?"}
        D -->|"Sí"| E["Ticket P1/P2 en Jira -> Remediar <24h"]
        D -->|"No"| F(("Cumplimiento OK"))`
    }
  ],
  MISIONAL: [
    {
      code: "P-MIS-01 -> 04", title: "Cadena Completa: CRM -> Jira -> Entrega S1–S6 -> Facturación PUC", owner: "DA -> Equipo Técnico -> HR-FIN",
      desc: "Flujo unificado de negocio (también disponible en BPMN 2.0 XML para Camunda/bpmn.io).",
      mermaid: `flowchart LR
        L(("Lead B2B")) --> C1["DA: GitHub CRM [DEAL] (<4h)"]
        C1 --> C2["Cotizar [DAGROBI]/[STATSFIRMCO] (-12%..-35%)"]
        C2 --> G1{"¿Ganado?"}
        G1 -->|"Sí"| J1["stage:won + sync:jira -> Jira CRM-XX"]
        J1 --> E1["Ejecución S1–S6 (PDCO / SOLID / DAMA)"]
        E1 --> F1["HR-FIN: Factura FE-XXXX (NIT 1019606600-1) + Asiento PUC"]
        F1 --> P1["Recaudo Bancario + Backup .sqlite"]`
    }
  ],
  APOYO: [
    {
      code: "P-APO-01 / 02 / 03 / 04", title: "Accesos, Compras/Gastos (SoD), Soporte SLA y Ley 1581", owner: "HR-FIN + DO + DS",
      desc: "Onboarding/Offboarding (<4h revocación), aprobación de gastos >$1M, soporte Jira y PQRs ARCO.",
      mermaid: `flowchart TD
        A["P-APO-01: Alta/Baja -> HR-FIN Contrato Drive Legal -> DO Accesos mínimo privilegio / Revocación <4h"]
        B["P-APO-02: Gasto -> ¿>$1M? DIR Aprueba -> HR-FIN Egreso EG-XXXX (<5 días)"]
        C["P-APO-03: Soporte [SUPPORT] + sync:jira -> DO SLA (P1 <2h, P2 <8h, P3 <24h)"]
        D["P-APO-04: Ley 1581 -> DS/DO Ubicar o suprimir PII -> HR-FIN Responder en 10–15 días hábiles"]`
    }
  ]
};

const POLICIES_DATA = [
  { code: "POL-01", title: "Seguridad de la Información", owner: "DO / DIR", rules: ["2FA obligatorio en todas las plataformas.", "Cero contraseñas o tokens en Git; rotar en <24h si se exponen.", "Backup semanal .sqlite a Drive privado; reportar incidentes en <2h."] },
  { code: "POL-02", title: "Protección de Datos (Ley 1581)", owner: "DS / HR-FIN", rules: ["Autorización expresa del titular antes de recolectar datos.", "NO subir cédulas, contratos firmados ni PII a Git.", "Responder consultas en 10 días hábiles y reclamos en 15 días."] },
  { code: "POL-03", title: "Herramientas y Accesos", owner: "DO / HR-FIN", rules: ["dagrobi_bussiness siempre PRIVADO; cuentas individuales sin compartir.", "Propuestas y facturas solo desde correo @dagrobi.com.", "Revocación de accesos en salida de personal en <4 horas."] },
  { code: "POL-04", title: "Facturación, Cobro y Gastos", owner: "HR-FIN / DA", rules: ["Todo ítem lleva prefijo [DAGROBI] o [STATSFIRMCO] y NIT 1019606600-1.", "No borrar facturas emitidas: anular solo con contra-asiento inverso.", "Gastos > $1.000.000 COP requieren aprobación previa de DIR."] },
  { code: "POL-05", title: "Calidad de Datos y Código", owner: "DS / DO / CI", rules: ["Política cero datos ficticios en análisis y dashboards.", "Python PEP 8, SOLID, pruebas automatizadas y CI/CD en verde.", "Verificar HTTP 200 tras cada despliegue a producción."] },
  { code: "POL-06", title: "Segregación de Funciones y Ética", owner: "DIR / HR-FIN", rules: ["Quien aprueba un gasto no ejecuta el pago sin control SoD.", "AUDITOR solo lectura; FACTURADOR no anula ni crea asientos manuales.", "Cero reutilización de código o datos confidenciales entre clientes."] },
  { code: "POL-07", title: "Uso de IA y Agentes Markdown", owner: "CI / DS", rules: ["Usar los 10 agentes estandarizados de agents/.", "PROHIBIDO pegar secretos, tokens o PII en LLMs externos.", "Revisión humana obligatoria antes de entregar al cliente."] },
  { code: "POL-08", title: "Trabajo Remoto y SLAs", owner: "DIR / PF", rules: ["Lo que no está en GitHub CRM o Jira no está comprometido.", "Lead comercial <4h hábiles; seguimiento máximo cada 7 días.", "Soporte P1 <2h, P2 <8h, P3 <24h, P4 <48h."] }
];

const AGENTS_DATA = [
  { file: "01-DIR-director-general.md", role: "DIR", unit: "BOTH", prompt: "Actúa como Agente DIR (Director General de DagroBI & StatsFirmCo, NIT 1019606600-1). Separa siempre impacto [DAGROBI] vs [STATSFIRMCO], verifica margen/caja real de la Suite Contable, respeta POL-04 y POL-06 (SoD) y entrega un memo ejecutivo con decisión (Aprobar/Condicionar/Rechazar) y máximo 5 acciones prioritarias." },
  { file: "02-DA-director-comercial.md", role: "DA", unit: "BOTH", prompt: "Actúa como Agente DA (Director Comercial de DagroBI & StatsFirmCo). Clasifica la oportunidad como [DAGROBI] o [STATSFIRMCO], aplica BANT, cotiza exactamente con Base/prices/README.md (S1-S5 al 50% + S6 $2M/$4M/$10M + rebajas -12%..-35% + IVA 19%) y genera el Issue [DEAL] para GitHub CRM y el correo desde @dagrobi.com." },
  { file: "03-PF-procesos-y-finops.md", role: "PF", unit: "STATSFIRMCO", prompt: "Actúa como Agente PF ([STATSFIRMCO] Procesos BPMN y FinOps). Modela AS-IS y TO-BE en BPMN 2.0 Mermaid, entrega matriz RACI y cuantifica ahorros FinOps únicamente con datos reales provistos (POL-05 cero datos ficticios)." },
  { file: "04-DS-product-owner-datos.md", role: "DS", unit: "BOTH", prompt: "Actúa como Agente DS (Chief Data Steward de DagroBI & StatsFirmCo). Audita calidad ISO/IEC 25012, detecta columnas PII para cumplimiento Ley 1581 (POL-02), documenta linaje oficial y bloquea cualquier dato ficticio." },
  { file: "05-DO-dataops-y-plataforma.md", role: "DO", unit: "BOTH", prompt: "Actúa como Agente DO (Ingeniero Líder DataOps y Plataforma). Aplica SWEBOK, SOLID, PEP 8, pruebas automatizadas, cero secretos en Git (POL-01) y trazabilidad Jira CRM-XX para despliegues en Cloud Run, Databricks y Cloudflare Pages." },
  { file: "06-CI-cientifico-datos-y-software.md", role: "CI", unit: "STATSFIRMCO", prompt: "Actúa como Agente CI ([STATSFIRMCO] Científico de Datos Senior). Ejecuta CRISP-DM con baseline verificable, torneo ML o Simplex SciPy HiGHS, métricas out-of-sample honestas y código reproducible PEP 8 sin PII (POL-05/POL-07)." },
  { file: "07-BI-analitica-bi-ux.md", role: "BI", unit: "DAGROBI", prompt: "Actúa como Agente BI ([DAGROBI] Analítica BI y UX). Diseña tableros conectados a fuentes certificadas respetando los Design Tokens de dagrobi.com (Obsidian & Bio-Emerald) y statsfirmco (Editorial OKLCH) con contraste WCAG 2.2 AA." },
  { file: "08-HR-FIN-talento-finanzas-legal.md", role: "HR-FIN", unit: "BOTH", prompt: "Actúa como Agente HR-FIN (Talento, Finanzas y Legal de DagroBI & StatsFirmCo, NIT 1019606600-1). Verifica NIT DIAN Módulo-11, partida doble PUC, aprobación DIR si gasto >$1M, control de 10-legal/INDEX.md y custodia privada en Drive (POL-02/POL-04)." },
  { file: "09-TRANSVERSAL-facturador-puc.md", role: "FACTURADOR", unit: "BOTH", prompt: "Actúa como Agente Facturador PUC (DagroBI & StatsFirmCo, NIT 1019606600-1). Liquida ítems con prefijo [DAGROBI]/[STATSFIRMCO], rebajas multi-servicio (-12%..-35%), IVA 19%, ReteFuente, ReteICA y muestra el asiento contable cuadrado antes de emitir en dagrobi-accounting." },
  { file: "10-TRANSVERSAL-gestor-crm-jira.md", role: "CRM-JIRA", unit: "BOTH", prompt: "Actúa como Agente Gestor GitHub CRM <-> Jira (DagroBI & StatsFirmCo). Convierte notas de cliente en Issues estructurados ([ACCOUNT]/[DEAL]/[ACT]/[SUPPORT]), asigna unidad [DAGROBI]/[STATSFIRMCO], etiquetas exactas y activa sync:jira o stage:won cuando corresponda." }
];

const LEGAL_ROWS = [
  { id: "LEG-001", cat: "Tributario", doc: "RUT Oficial (NIT 1019606600-1)", unit: "Ambas", status: "Activo", renew: "Revisión anual", owner: "HR-FIN", loc: "Drive/Legal/Tributario/" },
  { id: "LEG-002", cat: "Tributario", doc: "Resolución Facturación Electrónica DIAN", unit: "Ambas", status: "Pendiente", renew: "Según resolución", owner: "HR-FIN", loc: "Drive/Legal/Tributario/" },
  { id: "LEG-003", cat: "Constitución", doc: "Certificado Cámara de Comercio", unit: "Ambas", status: "Activo", renew: "Anual (Marzo)", owner: "DIR", loc: "Drive/Legal/Constitucion/" },
  { id: "LEG-004", cat: "Ley 1581", doc: "Política Privacidad dagrobi.com y /statsfirmco", unit: "Ambas", status: "Borrador", renew: "Revisión abogado + anual", owner: "DS / HR-FIN", loc: "Drive/Legal/Proteccion_Datos/" },
  { id: "LEG-005", cat: "Prop. Intelectual", doc: "Registro marcas DagroBI y StatsFirmCo (SIC)", unit: "Ambas", status: "Planificado", renew: "10 años", owner: "DIR", loc: "Drive/Legal/PI/" },
  { id: "LEG-006", cat: "Licencias", doc: "Dominio dagrobi.com y certificados TLS", unit: "Ambas", status: "Activo", renew: "Anual", owner: "DO", loc: "Drive/Legal/Licencias/" },
  { id: "LEG-007", cat: "Licencias", doc: "Google Cloud Run / Cloud SQL / Databricks", unit: "Ambas", status: "Activo", renew: "Mensual", owner: "DO / HR-FIN", loc: "Drive/Legal/Licencias/" }
];

const PRICING_ROWS = [
  { code: "SF-S1", unit: "STATSFIRMCO", name: "S1 · Ingeniería de Procesos BPMN 2.0", exp: "$950.000", std: "$2.250.000", crp: "$4.450.000", puc: "415505" },
  { code: "SF-S2", unit: "STATSFIRMCO", name: "S2 · Ciencia de Datos ML & Simplex", exp: "$1.450.000", std: "$2.950.000", crp: "$6.250.000", puc: "415505" },
  { code: "DG-S3", unit: "DAGROBI", name: "S3 · Analítica y BI Mercado Nacional", exp: "$950.000", std: "$2.100.000", crp: "$4.250.000", puc: "415505" },
  { code: "SF-S4", unit: "STATSFIRMCO", name: "S4 · Curaduría y Calidad DAMA-DMBOK 2", exp: "$1.100.000", std: "$2.400.000", crp: "$4.750.000", puc: "415505" },
  { code: "SF-S5", unit: "STATSFIRMCO", name: "S5 · FinOps y Eficiencia Operativa", exp: "$1.200.000", std: "$2.600.000", crp: "$4.950.000", puc: "415505" },
  { code: "SF-S6", unit: "STATSFIRMCO", name: "S6 · Ingeniería de Software (NUEVO)", exp: "$2.000.000", std: "$4.000.000", crp: "$10.000.000", puc: "415505" },
  { code: "DG-SAAS", unit: "DAGROBI", name: "Suite Analítica DagroBI SaaS (Mensual)", exp: "$600.000", std: "—", crp: "$1.400.000", puc: "413505" },
  { code: "DG-AI", unit: "DAGROBI", name: "Agente DataMaster-AI (Mensual)", exp: "$475.000", std: "—", crp: "—", puc: "415510" }
];

let activeUnitFilter = "ALL";
let activeRoleCode = "DIR";
let activeProcessType = "ESTRATEGICO";
let searchQuery = "";

function showToast(msg) {
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = msg;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 2600);
}

function unitTag(unit) {
  if (unit === "DAGROBI") return `<span class="tag tag-dagrobi">[DAGROBI]</span>`;
  if (unit === "STATSFIRMCO") return `<span class="tag tag-sf">[STATSFIRMCO]</span>`;
  return `<span class="tag tag-both">[DAGROBI + STATSFIRMCO]</span>`;
}

function matchesSearch(text) {
  if (!searchQuery) return true;
  return text.toLowerCase().includes(searchQuery.toLowerCase());
}

function renderLinks() {
  const grid = document.getElementById("links-grid");
  const filtered = LINKS_DATA.filter((item) => {
    const unitOk = activeUnitFilter === "ALL" || item.unit === activeUnitFilter;
    const textOk = matchesSearch(`${item.title} ${item.desc} ${item.url} ${item.unit}`);
    return unitOk && textOk;
  });

  grid.innerHTML = filtered.map((l) => `
    <article class="link-card ${l.unit === "STATSFIRMCO" ? "is-sf" : ""}">
      <div>
        <div style="display:flex;justify-content:space-between;gap:0.5rem;align-items:center">
          ${unitTag(l.unit)}
          <span class="tag tag-priv">${l.access}</span>
        </div>
        <h3 class="link-card-title">${l.title}</h3>
        <p class="link-card-desc">${l.desc}</p>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem">
        <span class="small mono muted" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:62%">${l.url}</span>
        <a class="btn btn-primary btn-sm" href="${l.url}" target="_blank" rel="noopener">Abrir →</a>
      </div>
    </article>
  `).join("") || `<p class="muted">No se encontraron enlaces para ese filtro.</p>`;
}

async function renderMermaidIn(container) {
  const nodes = container.querySelectorAll(".mermaid");
  if (nodes.length && typeof mermaid !== "undefined") {
    try { await mermaid.run({ nodes }); } catch (e) { console.error(e); }
  }
}

async function renderRoleDetail() {
  const role = ROLES_DATA.find((r) => r.code === activeRoleCode) || ROLES_DATA[0];
  const panel = document.getElementById("role-detail-panel");
  const agent = AGENTS_DATA.find((a) => a.role === role.code);
  panel.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.75rem">
        <div>
          <span class="tag tag-both">${role.code}</span>
          <span class="tag tag-priv">${role.units}</span>
          <h3 style="margin-top:0.4rem;font-size:1.2rem">${role.name}</h3>
        </div>
        <button class="btn btn-primary btn-sm" id="copy-role-agent-btn">Copiar Agente de ${role.code}</button>
      </div>
      <div class="grid-2" style="margin-top:0.85rem">
        <div>
          <strong>Procesos que ejecuta:</strong>
          <ul class="small">${role.processes.map((p) => `<li>${p}</li>`).join("")}</ul>
        </div>
        <div>
          <strong>Políticas obligatorias:</strong>
          <ul class="small">${role.policies.map((p) => `<li>${p}</li>`).join("")}</ul>
          <div class="small muted">Archivo BPMN: <code>${role.file}</code> · Agente: <code>${role.agentFile}</code></div>
        </div>
      </div>
      <div class="mermaid-wrap"><div class="mermaid">${role.mermaid}</div></div>
    </div>
  `;
  document.getElementById("copy-role-agent-btn").addEventListener("click", () => {
    if (agent) {
      navigator.clipboard.writeText(agent.prompt);
      showToast(`Prompt del agente ${role.code} copiado al portapapeles.`);
    }
  });
  await renderMermaidIn(panel);
}

async function renderProcesses() {
  const list = PROCESSES_BY_TYPE[activeProcessType] || [];
  const container = document.getElementById("processes-container");
  container.innerHTML = list.map((p) => `
    <div class="card">
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem">
        <div>
          <span class="tag tag-dagrobi">${p.code}</span>
          <h3 style="margin-top:0.35rem">${p.title}</h3>
        </div>
        <span class="tag tag-priv">Responsables: ${p.owner}</span>
      </div>
      <p class="small muted">${p.desc}</p>
      <div class="mermaid-wrap"><div class="mermaid">${p.mermaid}</div></div>
    </div>
  `).join("");
  await renderMermaidIn(container);
}

function renderPolicies() {
  const grid = document.getElementById("policies-grid");
  const filtered = POLICIES_DATA.filter((p) => matchesSearch(`${p.code} ${p.title} ${p.rules.join(" ")}`));
  grid.innerHTML = filtered.map((p) => `
    <article class="card">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span class="tag tag-dagrobi">${p.code}</span>
        <span class="small muted">Responsable: <strong>${p.owner}</strong></span>
      </div>
      <h3 style="margin-top:0.45rem">${p.title}</h3>
      <ul class="small">${p.rules.map((r) => `<li>${r}</li>`).join("")}</ul>
    </article>
  `).join("");
}

function renderAgents() {
  const grid = document.getElementById("agents-grid");
  const filtered = AGENTS_DATA.filter((a) => matchesSearch(`${a.role} ${a.file} ${a.prompt}`));
  grid.innerHTML = filtered.map((a, idx) => `
    <article class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem">
        <div>${unitTag(a.unit)} <span class="tag tag-priv">${a.role}</span></div>
        <button class="btn btn-primary btn-sm" data-copy-agent="${idx}">Copiar Prompt</button>
      </div>
      <div class="small mono muted" style="margin-bottom:0.5rem">agents/${a.file}</div>
      <div class="prompt-box">${a.prompt}</div>
    </article>
  `).join("");

  grid.querySelectorAll("[data-copy-agent]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const a = filtered[Number(btn.dataset.copyAgent)];
      navigator.clipboard.writeText(a.prompt);
      showToast(`Agente ${a.role} copiado. Recuerda POL-07: sin contraseñas ni PII.`);
    });
  });
}

function renderLegal() {
  document.getElementById("legal-table-wrap").innerHTML = `
    <table>
      <thead><tr><th>ID</th><th>Categoría</th><th>Documento</th><th>Estado</th><th>Vigencia / Renovación</th><th>Resp.</th><th>Ubicación Drive Privado</th></tr></thead>
      <tbody>${LEGAL_ROWS.map((r) => `
        <tr>
          <td class="mono"><strong>${r.id}</strong></td>
          <td>${r.cat}</td>
          <td>${r.doc}</td>
          <td><span class="tag ${r.status === "Activo" ? "tag-ok" : "tag-warn"}">${r.status}</span></td>
          <td>${r.renew}</td>
          <td><strong>${r.owner}</strong></td>
          <td class="mono small">${r.loc}</td>
        </tr>`).join("")}
      </tbody>
    </table>`;
}

function renderPricing() {
  document.getElementById("pricing-table-wrap").innerHTML = `
    <table>
      <thead><tr><th>Código</th><th>Unidad</th><th>Servicio</th><th class="text-right">Express</th><th class="text-right">Estándar</th><th class="text-right">Corporativo</th><th>PUC</th></tr></thead>
      <tbody>${PRICING_ROWS.map((p) => `
        <tr>
          <td class="mono"><strong>${p.code}</strong></td>
          <td>${unitTag(p.unit)}</td>
          <td>${p.name}</td>
          <td class="text-right">${p.exp}</td>
          <td class="text-right"><strong>${p.std}</strong></td>
          <td class="text-right">${p.crp}</td>
          <td class="mono">${p.puc}</td>
        </tr>`).join("")}
      </tbody>
    </table>`;
}

function renderTech() {
  document.getElementById("tech-panel").innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h3>Repositorios y Visibilidad</h3>
        <table>
          <thead><tr><th>Repositorio</th><th>Rol</th><th>Visibilidad</th></tr></thead>
          <tbody>
            <tr><td class="mono">dagrobi_bussiness</td><td>CRM, Políticas, BPMN, Agentes, Portal</td><td><span class="tag tag-ok">PRIVADO</span></td></tr>
            <tr><td class="mono">dagrobi-accounting</td><td>App estática GitHub Pages (sin datos)</td><td><span class="tag tag-priv">PÚBLICO</span></td></tr>
            <tr><td class="mono">AgroStatsApp</td><td>FastAPI, Cloud Run, Databricks, Landing</td><td><span class="tag tag-ok">PRIVADO</span></td></tr>
          </tbody>
        </table>
      </div>
      <div class="card">
        <h3>Pipelines CI/CD y Controles Activos</h3>
        <ul class="small">
          <li><strong>CRM ↔ Jira Cloud:</strong> <code>crm-jira-sync.yml</code> (proyecto <code>CRM</code>, tipo <code>Tarea</code>).</li>
          <li><strong>Alertas SLA Leads (>7 días):</strong> <code>crm-stale-followup.yml</code> (L-V 8:00 AM COT).</li>
          <li><strong>Quality Gate Contabilidad:</strong> <code>deploy-accounting-pages.yml</code> (9 pruebas unitarias + NIT DIAN Mód-11).</li>
          <li><strong>Portal Interno:</strong> Despliegue privado vía Cloudflare Pages + Cloudflare Access (Fase 6).</li>
        </ul>
      </div>
    </div>`;
}

function switchView(viewName) {
  document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
  document.getElementById(`view-${viewName}`).classList.remove("hidden");
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.view === viewName));
  if (viewName === "home") renderLinks();
  else if (viewName === "roles") renderRoleDetail();
  else if (viewName === "processes") renderProcesses();
  else if (viewName === "policies") renderPolicies();
  else if (viewName === "agents") renderAgents();
  else if (viewName === "legal") renderLegal();
  else if (viewName === "pricing") renderPricing();
  else if (viewName === "tech") renderTech();
}

function init() {
  // Build Role Tabs
  const roleTabs = document.getElementById("role-tabs");
  roleTabs.innerHTML = ROLES_DATA.map((r, i) => `<button class="tab-btn ${i === 0 ? "active" : ""}" data-role="${r.code}">${r.code} · ${r.name.split(" ")[0]}</button>`).join("");
  roleTabs.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-role]");
    if (!btn) return;
    activeRoleCode = btn.dataset.role;
    roleTabs.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b === btn));
    renderRoleDetail();
  });

  // Navigation
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });

  // Link unit filter
  document.getElementById("link-unit-filter").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-unit]");
    if (!btn) return;
    activeUnitFilter = btn.dataset.unit;
    document.querySelectorAll("#link-unit-filter .tab-btn").forEach((b) => b.classList.toggle("active", b === btn));
    renderLinks();
  });

  // Process type tabs
  document.getElementById("process-type-tabs").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-ptype]");
    if (!btn) return;
    activeProcessType = btn.dataset.ptype;
    document.querySelectorAll("#process-type-tabs .tab-btn").forEach((b) => b.classList.toggle("active", b === btn));
    renderProcesses();
  });

  // Global search
  document.getElementById("global-search").addEventListener("input", (e) => {
    searchQuery = e.target.value.trim();
    renderLinks();
    renderPolicies();
    renderAgents();
  });

  renderLinks();
}

const ADMIN_TOKEN_KEY = "dagrobi_admin_jwt";

function requiresCloudAuth() {
  const host = window.location.hostname || "";
  return host === "dagrobi.com" || host.endsWith(".dagrobi.com") || host.endsWith(".run.app");
}

async function verifyJwtSession(token) {
  const res = await fetch("/api/v1/auth/me", {
    headers: { Authorization: `Bearer ${token}` }
  });
  return res.ok;
}

async function bootWithAuth() {
  const gate = document.getElementById("admin-auth-gate");
  const shell = document.getElementById("portal-shell");
  const logoutBtn = document.getElementById("admin-logout-btn");

  if (!requiresCloudAuth()) {
    init();
    return;
  }

  const saved = sessionStorage.getItem(ADMIN_TOKEN_KEY);
  if (saved && await verifyJwtSession(saved)) {
    logoutBtn.classList.remove("hidden");
    logoutBtn.addEventListener("click", () => {
      sessionStorage.removeItem(ADMIN_TOKEN_KEY);
      window.location.reload();
    });
    init();
    return;
  }

  shell.classList.add("hidden");
  gate.classList.remove("hidden");

  document.getElementById("admin-login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const errEl = document.getElementById("admin-login-error");
    errEl.textContent = "";
    try {
      const res = await fetch("/api/v1/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          corporate_email: document.getElementById("admin-login-email").value.trim(),
          password: document.getElementById("admin-login-pass").value
        })
      });
      const data = await res.json();
      if (!res.ok) {
        errEl.textContent = data.detail || "Credenciales inválidas.";
        return;
      }
      sessionStorage.setItem(ADMIN_TOKEN_KEY, data.access_token);
      gate.classList.add("hidden");
      shell.classList.remove("hidden");
      logoutBtn.classList.remove("hidden");
      logoutBtn.addEventListener("click", () => {
        sessionStorage.removeItem(ADMIN_TOKEN_KEY);
        window.location.reload();
      });
      init();
    } catch {
      errEl.textContent = "No se pudo conectar con /api/v1/auth/login.";
    }
  });
}

bootWithAuth();
