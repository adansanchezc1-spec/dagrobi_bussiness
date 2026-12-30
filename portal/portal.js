/* ==========================================================================
   DagroBI & StatsolBI — Unified Hub Controller (Lovable UI + Live BFF)
   Connects: Accounting (Same-Origin), GitHub CRM (/admin-api/crm),
   Jira Cloud (/admin-api/jira), Governance, BPMN, Policies, Agents & Ctrl+K
   ========================================================================== */

if (typeof mermaid !== "undefined") {
  mermaid.initialize({
    startOnLoad: false,
    theme: "base",
    themeVariables: {
      primaryColor: "#F6F7F8",
      primaryTextColor: "#1C1F26",
      primaryBorderColor: "#1C1F26",
      lineColor: "#565D6B",
      secondaryColor: "#EFEFF1",
      tertiaryColor: "#FFFFFF"
    }
  });
}

const LINKS_DATA = [
  { title: "Sitio Web DagroBI", unit: "DAGROBI", access: "Público", url: "https://dagrobi.com", desc: "Portal corporativo, propuesta agroindustrial y captura de leads B2B." },
  { title: "Sitio Web StatsolBI", unit: "STATSOLBI", access: "Público", url: "https://statsolbi.com", desc: "Subempresa de consultoría en procesos BPMN, ciencia de datos, FinOps y software." },
  { title: "Plataforma AgroStats", unit: "DAGROBI", access: "Según cuenta", url: "https://dagrobi.com/agrostats", desc: "Suite analítica nacional de precios mayoristas, abastecimiento, clima e insumos." },
  { title: "CRM Comercial (GitHub Issues)", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues", desc: "Fuente del módulo CRM en Vivo: Cuentas B2B, Deals, Actividades y Soporte." },
  { title: "Crear Registro en CRM (GitHub)", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues/new/choose", desc: "Formularios YAML estructurados (también operables desde CRM en Vivo)." },
  { title: "Jira Cloud (Proyecto CRM)", unit: "BOTH", access: "Privado Atlassian", url: "https://dagrobi.atlassian.net", desc: "Entregas técnicas, sprints S1–S6 y soporte (también operable desde Jira en Vivo)." },
  { title: "Suite Contable y Facturación", unit: "BOTH", access: "Login PBKDF2", url: "https://adansanchezc1-spec.github.io/dagrobi-accounting/", desc: "Facturación [DAGROBI]/[STATSOLBI], S1–S6 y PUC (embebida también en este portal)." },
  { title: "Visor de 58 Diagramas Mermaid", unit: "BOTH", access: "Interno Repo", url: "../Base/visor-diagramas-mermaid.html", desc: "Atlas arquitectónico completo de DagroBI v3.2.0 (C4, UML, ER, BPMN)." },
  { title: "Repo Privado Corporativo", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness", desc: "Fuente única de políticas, BPMN, agentes, precios y documentación legal." }
];

const ROLES_DATA = [
  { code: "DIR", name: "Director General (CEO)", units: "DagroBI + StatsolBI", processes: ["P-EST-01 Planeación y Presupuesto", "P-EST-02 Riesgos y Legal", "Aprobación gastos > $1M y descuentos"], policies: ["POL-01", "POL-04", "POL-06", "POL-08"], file: "Base/docs/08-processes/roles/DIR-director-general.md", agentFile: "agents/01-DIR-director-general.md", mermaid: `flowchart LR\n  S(("Mensual / Escalamiento")) --> A["Revisar P&G [DAGROBI] vs [STATSOLBI]"]\n  A --> B["Revisar CRM y Jira"]\n  B --> C{"¿Aprobación?"}\n  C -->|"Gasto >$1M / Descuento"| D["Validar margen + SoD -> Aprobar"]\n  C -->|"Riesgo Legal"| E["Plan correctivo DO / HR-FIN"]` },
  { code: "DA", name: "Director Comercial (Account Owner)", units: "DagroBI + StatsolBI", processes: ["P-MIS-01 Captación, BANT y Cierre CRM", "Apoyo a Cobro y Postventa"], policies: ["POL-02", "POL-03", "POL-04", "POL-08"], file: "Base/docs/08-processes/roles/DA-director-comercial.md", agentFile: "agents/02-DA-director-comercial.md", mermaid: `flowchart LR\n  S(("Lead B2B")) --> A["Crear [DEAL] CRM (<4h)"]\n  A --> B["BANT + Demo + Cotizar S1–S6"]\n  B --> C{"¿Ganado?"}\n  C -->|"No"| D["stage:lost + motivo"]\n  C -->|"Sí"| E["Checklist Legal + sync:jira -> HR-FIN Factura"]` },
  { code: "PF", name: "Consultor Senior Procesos BPMN y FinOps", units: "[STATSOLBI] S1 y S5", processes: ["P-MIS-02 S1 BPMN y S5 FinOps", "P-MIS-03 Fase PLAN S6"], policies: ["POL-05", "POL-08"], file: "Base/docs/08-processes/roles/PF-procesos-y-finops.md", agentFile: "agents/03-PF-procesos-y-finops.md", mermaid: `flowchart LR\n  S(("Jira CRM-XX")) --> A["Levantar AS-IS y costos reales"]\n  A --> B["Modelar TO-BE BPMN 2.0 + RACI"]\n  B --> C{"¿ISO 9001 OK?"}\n  C -->|"No"| B\n  C -->|"Sí"| D["Entregar roadmap y cerrar Jira"]` },
  { code: "DS", name: "Product Owner de Datos / Chief Data Steward", units: "DagroBI + [STATSOLBI] S4", processes: ["P-MIS-02 Curaduría DAMA S4", "P-APO-04 Ley 1581 (ARCO)"], policies: ["POL-02", "POL-05", "POL-07"], file: "Base/docs/08-processes/roles/DS-product-owner-datos.md", agentFile: "agents/04-DS-product-owner-datos.md", mermaid: `flowchart LR\n  S(("Dataset / ARCO")) --> A["Auditar fuente y nulos (DAMA)"]\n  A --> B{"¿PII o baja calidad?"}\n  B -->|"Sí"| C["Anonimizar (Ley 1581) / Curar"]\n  B -->|"No"| D["Certificar Capa Gold"]\n  C --> D` },
  { code: "DO", name: "Ingeniero Líder DataOps y Plataforma", units: "DagroBI + [STATSOLBI] S6", processes: ["P-MIS-03 Ingeniería S6", "P-APO-01 Accesos (<4h)", "P-APO-03 Soporte/Despliegues"], policies: ["POL-01", "POL-03", "POL-05", "POL-08"], file: "Base/docs/08-processes/roles/DO-dataops-y-plataforma.md", agentFile: "agents/05-DO-dataops-y-plataforma.md", mermaid: `flowchart LR\n  S(("Jira / Incidente")) --> A["Rama feature/CRM-XX + SOLID + Tests"]\n  A --> B["PR + CI/CD (Lint + Tests)"]\n  B --> C{"¿Verde?"}\n  C -->|"No"| A\n  C -->|"Sí"| D["Deploy Cloud Run + HTTP 200"]` },
  { code: "CI", name: "Científico de Datos Senior e Inv. Operaciones", units: "[STATSOLBI] S2/S6 + DataMaster-AI", processes: ["P-MIS-02 Ciencia de Datos S2", "P-MIS-03 Algoritmos S6"], policies: ["POL-05", "POL-07"], file: "Base/docs/08-processes/roles/CI-cientifico-datos-y-software.md", agentFile: "agents/06-CI-cientifico-datos-y-software.md", mermaid: `flowchart LR\n  S(("Dataset Gold")) --> A["EDA + Baseline CRISP-DM"]\n  A --> B["Torneo ML / Simplex SciPy"]\n  B --> C{"¿Sin leakage?"}\n  C -->|"No"| B\n  C -->|"Sí"| D["PEP 8 + Tests -> DO/BI"]` },
  { code: "BI", name: "Especialista Senior Analítica BI y UX", units: "[DAGROBI] S3 + /statsolbi UI", processes: ["P-MIS-02 Analítica BI S3", "P-MIS-03 UI/UX S6"], policies: ["POL-05", "POL-08"], file: "Base/docs/08-processes/roles/BI-analitica-bi-ux.md", agentFile: "agents/07-BI-analitica-bi-ux.md", mermaid: `flowchart LR\n  S(("Ticket S3 / UI")) --> A["KPIs con cliente y DS"]\n  A --> B["Vistas Gold + Design Tokens OKLCH"]\n  B --> C{"¿WCAG 2.2 AA?"}\n  C -->|"No"| B\n  C -->|"Sí"| D["Entregar tablero + guía"]` },
  { code: "HR-FIN", name: "Coordinador Talento, Finanzas y Legal", units: "DagroBI + StatsolBI", processes: ["P-MIS-04 Facturación PUC", "P-APO-01 Talento", "P-APO-02 Gastos", "P-APO-04 Legal"], policies: ["POL-01", "POL-02", "POL-04", "POL-06"], file: "Base/docs/08-processes/roles/HR-FIN-talento-finanzas-legal.md", agentFile: "agents/08-HR-FIN-talento-finanzas-legal.md", mermaid: `flowchart LR\n  S(("Deal / Gasto / Legal")) --> A["NIT DIAN Mód-11 + [DAGROBI]/[STATSOLBI]"]\n  A --> B["FE-XXXX / EG-XXXX (Partida Doble)"]\n  B --> C["Drive Legal Privado + INDEX.md + Backup .sqlite"]` }
];

const PROCESSES_BY_TYPE = {
  ESTRATEGICO: [
    { code: "P-EST-01", title: "Planeación Estratégica y Presupuesto Anual", owner: "DIR + HR-FIN + DA", desc: "Metas separadas [DAGROBI] vs [STATSOLBI], presupuesto Cloud/Equipo y seguimiento mensual contra P&G.", mermaid: `flowchart LR\n  A(("Q4 / Mensual")) --> B["DIR: Metas [DAGROBI] y [STATSOLBI]"]\n  B --> C["HR-FIN: P&G y Caja"]\n  C --> D["DA + DO: Pipeline CRM y Costos Cloud"]\n  D --> E{"¿Caja positiva?"}\n  E -->|"Sí"| F["Aprobar y registrar en Legal"]` },
    { code: "P-EST-02", title: "Gobierno de Riesgos, Legal y Cumplimiento", owner: "HR-FIN + DO + DIR", desc: "Control mensual de vigencias legales, auditoría 2FA y backups .sqlite.", mermaid: `flowchart LR\n  A(("1er Lunes")) --> B["HR-FIN: Revisar 10-legal/INDEX.md"]\n  B --> C["DO: Auditar 2FA y backups .sqlite"]\n  C --> D{"¿Hallazgo?"}\n  D -->|"Sí"| E["Ticket Jira P1/P2 -> Remediar <24h"]\n  D -->|"No"| F(("Cumplimiento OK"))` }
  ],
  MISIONAL: [
    { code: "P-MIS-01 -> 04", title: "Cadena Completa: CRM -> Jira -> Entrega S1–S6 -> Facturación PUC", owner: "DA -> Equipo Técnico -> HR-FIN", desc: "Flujo unificado ejecutable 100% desde los módulos en vivo de este Hub.", mermaid: `flowchart LR\n  L(("Lead B2B")) --> C1["CRM en Vivo: [DEAL] (<4h)"]\n  C1 --> C2["Cotizar [DAGROBI]/[STATSOLBI] (-12%..-35%)"]\n  C2 --> J1["stage:won + sync:jira -> Jira CRM-XX"]\n  J1 --> E1["Ejecución S1–S6 (PDCO / SOLID)"]\n  E1 --> F1["Contabilidad: FE-XXXX (NIT 1019606600-1) + PUC"]` }
  ],
  APOYO: [
    { code: "P-APO-01..04", title: "Accesos, Compras/Gastos (SoD), Soporte SLA y Ley 1581", owner: "HR-FIN + DO + DS", desc: "Onboarding/Offboarding (<4h revocación), gastos >$1M aprobados por DIR, soporte Jira y PQRs ARCO.", mermaid: `flowchart TD\n  A["P-APO-01: Alta/Baja -> Drive Legal -> DO Accesos / Revocación <4h"]\n  B["P-APO-02: Gasto -> ¿>$1M? DIR Aprueba -> Egreso EG-XXXX (<5 días)"]\n  C["P-APO-03: Soporte [SUPPORT] -> Jira CRM -> SLA P1 <2h / P2 <8h"]\n  D["P-APO-04: Ley 1581 -> DS/DO Suprimir PII -> Respuesta 10–15 días"]` }
  ]
};

const POLICIES_DATA = [
  { code: "POL-01", title: "Seguridad de la Información", owner: "DO / DIR", rules: ["2FA obligatorio en todas las plataformas.", "Cero contraseñas o tokens en Git; rotar en <24h si se exponen.", "Backup semanal .sqlite a Drive privado; reportar incidentes en <2h."] },
  { code: "POL-02", title: "Protección de Datos (Ley 1581)", owner: "DS / HR-FIN", rules: ["Autorización expresa del titular antes de recolectar datos.", "NO subir cédulas, contratos firmados ni PII a Git.", "Responder consultas en 10 días hábiles y reclamos en 15 días."] },
  { code: "POL-03", title: "Herramientas y Accesos", owner: "DO / HR-FIN", rules: ["dagrobi_bussiness siempre PRIVADO; cuentas individuales.", "Propuestas y facturas solo desde correo @dagrobi.com.", "Revocación de accesos en salida de personal en <4 horas."] },
  { code: "POL-04", title: "Facturación, Cobro y Gastos", owner: "HR-FIN / DA", rules: ["Todo ítem lleva prefijo [DAGROBI] o [STATSOLBI] y NIT 1019606600-1.", "No borrar facturas emitidas: anular solo con contra-asiento.", "Gastos > $1.000.000 COP requieren aprobación previa de DIR."] },
  { code: "POL-05", title: "Calidad de Datos y Código", owner: "DS / DO / CI", rules: ["Cero datos ficticios en análisis y dashboards.", "Python PEP 8, SOLID, pruebas automatizadas y CI/CD en verde.", "Verificar HTTP 200 tras cada despliegue a producción."] },
  { code: "POL-06", title: "Segregación de Funciones y Ética", owner: "DIR / HR-FIN", rules: ["Control SoD entre aprobación y pago de gastos.", "AUDITOR solo lectura; FACTURADOR no anula ni crea asientos manuales.", "Cero reutilización de código o datos confidenciales entre clientes."] },
  { code: "POL-07", title: "Uso de IA y Agentes Markdown", owner: "CI / DS", rules: ["Usar los 10 agentes estandarizados de agents/.", "PROHIBIDO pegar secretos, tokens o PII en LLMs externos.", "Revisión humana obligatoria antes de entregar al cliente."] },
  { code: "POL-08", title: "Trabajo Remoto y SLAs", owner: "DIR / PF", rules: ["Lo que no está en GitHub CRM o Jira no está comprometido.", "Lead comercial <4h hábiles; seguimiento máximo cada 7 días.", "Soporte P1 <2h, P2 <8h, P3 <24h, P4 <48h."] }
];

const AGENTS_DATA = [
  { file: "01-DIR-director-general.md", role: "DIR", unit: "BOTH", prompt: "Actúa como Agente DIR (Director General de DagroBI & StatsolBI, NIT 1019606600-1). Separa siempre impacto [DAGROBI] vs [STATSOLBI], verifica margen/caja real de la Suite Contable, respeta POL-04 y POL-06 (SoD) y entrega un memo ejecutivo con decisión y máximo 5 acciones prioritarias." },
  { file: "02-DA-director-comercial.md", role: "DA", unit: "BOTH", prompt: "Actúa como DA. Clasifica la unidad, prepara la propuesta con tarifas vigentes, vincula Terceros y remite contrato y orden de servicio a Ingeniería. Finanzas valida impuestos." },
  { file: "03-PF-procesos-y-finops.md", role: "PF", unit: "STATSOLBI", prompt: "Actúa como Agente PF ([STATSOLBI] Procesos BPMN y FinOps). Modela AS-IS y TO-BE en BPMN 2.0 Mermaid, entrega matriz RACI y cuantifica ahorros FinOps únicamente con datos reales provistos (POL-05)." },
  { file: "04-DS-product-owner-datos.md", role: "DS", unit: "BOTH", prompt: "Actúa como Agente DS (Chief Data Steward de DagroBI & StatsolBI). Audita calidad ISO/IEC 25012, detecta columnas PII para Ley 1581 (POL-02), documenta linaje oficial y bloquea datos ficticios." },
  { file: "05-DO-dataops-y-plataforma.md", role: "DO", unit: "BOTH", prompt: "Actúa como Agente DO (Ingeniero Líder DataOps y Plataforma). Aplica SWEBOK, SOLID, PEP 8, pruebas automatizadas, cero secretos en Git (POL-01) y trazabilidad Jira CRM-XX." },
  { file: "06-CI-cientifico-datos-y-software.md", role: "CI", unit: "STATSOLBI", prompt: "Actúa como Agente CI ([STATSOLBI] Científico de Datos Senior). Ejecuta CRISP-DM con baseline verificable, torneo ML o Simplex SciPy HiGHS, métricas out-of-sample honestas y código PEP 8 sin PII." },
  { file: "07-BI-analitica-bi-ux.md", role: "BI", unit: "DAGROBI", prompt: "Actúa como Agente BI ([DAGROBI] Analítica BI y UX). Diseña tableros conectados a fuentes certificadas respetando los Design Tokens OKLCH de dagrobi.com y statsolbi con contraste WCAG 2.2 AA." },
  { file: "08-HR-FIN-talento-finanzas-legal.md", role: "HR-FIN", unit: "BOTH", prompt: "Actúa como Agente HR-FIN (Talento, Finanzas y Legal de DagroBI & StatsolBI, NIT 1019606600-1). Verifica NIT DIAN Módulo-11, partida doble PUC, aprobación DIR si gasto >$1M y custodia privada en Drive." },
  { file: "09-TRANSVERSAL-facturador-puc.md", role: "FACTURADOR", unit: "BOTH", prompt: "Actúa como Facturador. Verifica emisor, Terceros, hito y orden. Solicita validación tributaria a Finanzas y vincula la factura emitida." },
  { file: "10-TRANSVERSAL-gestor-crm-jira.md", role: "CRM-JIRA", unit: "BOTH", prompt: "Actúa como Agente Gestor GitHub CRM <-> Jira (DagroBI & StatsolBI). Convierte notas de cliente en Issues estructurados, asigna unidad [DAGROBI]/[STATSOLBI], etiquetas exactas y activa sync:jira." },
  { file: "11-TRANSVERSAL-produccion-documental.md", role: "DOCUMENTAL", unit: "BOTH", prompt: "Actúa como Agente de Producción Documental Empresarial y Legal. Usa SWEBOK y el agente SWE para entregables técnicos. Selecciona unidad, plantilla, fase y firmantes verificados. Genera borradores con Montserrat y registra revisión humana. El Charter excluye cobros." }
];

const LEGAL_ROWS = [
  { id: "LEG-001", cat: "Tributario", doc: "RUT Oficial (NIT 1019606600-1)", status: "Activo", renew: "Revisión anual", owner: "HR-FIN", loc: "Drive/Legal/Tributario/" },
  { id: "LEG-002", cat: "Tributario", doc: "Resolución Facturación Electrónica DIAN", status: "Pendiente", renew: "Según resolución", owner: "HR-FIN", loc: "Drive/Legal/Tributario/" },
  { id: "LEG-003", cat: "Constitución", doc: "Certificado Cámara de Comercio", status: "Activo", renew: "Anual (Marzo)", owner: "DIR", loc: "Drive/Legal/Constitucion/" },
  { id: "LEG-004", cat: "Ley 1581", doc: "Política Privacidad dagrobi.com y /statsolbi", status: "Activo v3.1", renew: "Revisión abogado + anual", owner: "DS / HR-FIN", loc: "Base/docs/10-legal/proteccion-datos/" },
  { id: "LEG-005", cat: "Prop. Intelectual", doc: "Registro marcas DagroBI y StatsolBI (SIC)", status: "Planificado", renew: "10 años", owner: "DIR", loc: "Drive/Legal/PI/" },
  { id: "LEG-006", cat: "Licencias", doc: "Dominio dagrobi.com y certificados TLS", status: "Activo", renew: "Anual", owner: "DO", loc: "Drive/Legal/Licencias/" },
  { id: "LEG-007", cat: "Licencias", doc: "Google Cloud Run / Cloud SQL / Databricks", status: "Activo", renew: "Mensual", owner: "DO / HR-FIN", loc: "Drive/Legal/Licencias/" },
  { id: "LEG-008", cat: "Contratos B2B", doc: "Contrato Marco B2B + SLA Mantenimiento + Wompi", status: "Activo v3.1", renew: "Semestral", owner: "HR-FIN / DA", loc: "Base/docs/10-legal/contratos-clientes/" },
  { id: "LEG-009", cat: "Gobierno IA", doc: "T&C + Política IA Pancha (ISO/IEC 42001)", status: "Activo v3.1", renew: "Anual", owner: "DS / DIR", loc: "Base/docs/10-legal/plantillas/" }
];

const ISO_MATRIX_ROWS = [
  { norm: "ISO 9001:2015", scope: "Gestión de Calidad & 10 Procesos BPMN 2.0", evidence: "Base/docs/08-processes/ + Dashboard Entregables", status: "Implementado" },
  { norm: "ISO/IEC 25010", scope: "Calidad de Software, Hexagonal & SOLID", evidence: "docs/02-architecture/ + 24 Tests Unitarios", status: "Implementado" },
  { norm: "ISO/IEC 25012", scope: "Calidad de Datos (Cero Sintéticos / Partida Doble)", evidence: "money.js + ledgerEngine.js + NIT Mód-11", status: "Implementado" },
  { norm: "ISO/IEC 27001", scope: "Seguridad, PBKDF2, RBAC BPMN & Ley 1581", evidence: "portal/bff/auth.py + POL-01..06", status: "Implementado" },
  { norm: "ISO 9241-210", scope: "Diseño Centrado en Usuario (IHC) & WCAG AA", evidence: "docs/01-requirements/ihc-prototypes/ + Glassmorphism", status: "Implementado" },
  { norm: "ISO/IEC 42001", scope: "Gobierno de IA (Pancha AI + Permiso HITL)", evidence: "pancha_ai_adapter.py + /admin-api/pancha/audit", status: "Implementado" },
  { norm: "ISO/IEC 29148", scope: "Ingeniería de Requerimientos IEEE 830", evidence: "docs/01-requirements/requirements.md + Jira DAG-2..10", status: "Implementado" }
];

const PRICING_ROWS = [
  { code: "SB-S1", unit: "STATSOLBI", name: "S1 · Ingeniería de Procesos BPMN 2.0 (Base Neta)", exp: "$950.000", std: "$2.250.000", crp: "$4.450.000", puc: "415505" },
  { code: "SB-S2", unit: "STATSOLBI", name: "S2 · Ciencia de Datos ML & Simplex (Base Neta)", exp: "$1.450.000", std: "$2.950.000", crp: "$6.250.000", puc: "415505" },
  { code: "DG-S3", unit: "DAGROBI", name: "S3 · Analítica y BI Mercado Nacional (Base Neta)", exp: "$950.000", std: "$2.100.000", crp: "$4.250.000", puc: "415505" },
  { code: "SB-S4", unit: "STATSOLBI", name: "S4 · Curaduría y Calidad DAMA-DMBOK 2 (Base Neta)", exp: "$1.100.000", std: "$2.400.000", crp: "$4.750.000", puc: "415505" },
  { code: "SB-S5", unit: "STATSOLBI", name: "S5 · FinOps y Eficiencia Operativa (Base Neta)", exp: "$1.200.000", std: "$2.600.000", crp: "$4.950.000", puc: "415505" },
  { code: "SB-S6", unit: "STATSOLBI", name: "S6 · Ingeniería de Software (Base Neta)", exp: "$2.000.000", std: "$4.000.000", crp: "$10.000.000", puc: "415505" },
  { code: "DG-SAAS", unit: "DAGROBI", name: "Suite Analítica DagroBI SaaS (Mensual)", exp: "$600.000", std: "—", crp: "$1.400.000", puc: "413505" },
  { code: "DG-AI", unit: "DAGROBI", name: "Agente DataMaster-AI (Mensual)", exp: "$475.000", std: "—", crp: "—", puc: "415510" }
];

const state = {
  activeUnitFilter: "ALL",
  linksQuery: "",
  agentsQuery: "",
  activeRoleCode: "DIR",
  activeProcessType: "ESTRATEGICO",
  crmFilter: "ALL",
  crmIssues: [],
  jiraIssues: [],
  jiraSalesIssues: [],
  bffStatus: { online: false, githubConfigured: false, jiraConfigured: false },
  accountingLoaded: false,
  currentUser: null,
  hubInitialized: false
};

const ADMIN_TOKEN_KEY = "dagrobi_admin_jwt";

function getStoredToken() {
  return localStorage.getItem(ADMIN_TOKEN_KEY) || sessionStorage.getItem(ADMIN_TOKEN_KEY);
}

function setStoredToken(token) {
  localStorage.setItem(ADMIN_TOKEN_KEY, token);
  sessionStorage.removeItem(ADMIN_TOKEN_KEY);
}

function clearStoredToken() {
  localStorage.removeItem(ADMIN_TOKEN_KEY);
  sessionStorage.removeItem(ADMIN_TOKEN_KEY);
}

function esc(val) {
  return String(val ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function showToast(msg) {
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = msg;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 2800);
}

function unitBadge(unit) {
  if (unit === "DAGROBI") return `<span class="badge badge-dagrobi">[DAGROBI]</span>`;
  if (unit === "STATSOLBI" || unit === "STATSFIRMCO") return `<span class="badge badge-sb">[STATSOLBI]</span>`;
  return `<span class="badge badge-both">[STATSOLBI + DAGROBI]</span>`;
}

function bffHeaders() {
  const h = { "Content-Type": "application/json" };
  const token = getStoredToken();
  if (token) h["Authorization"] = `Bearer ${token}`;
  return h;
}

function resolveAccountingUrl() {
  if (state.bffStatus.online) return "/accounting/index.html";
  if (window.location.pathname.includes("/portal")) return "../HR_FIN/accounting-suite/public/index.html";
  return "/accounting/index.html";
}

// ==================== BFF HEALTH ====================
async function checkBffStatus() {
  const dot = document.getElementById("bff-status-dot");
  const text = document.getElementById("bff-status-text");
  try {
    const res = await fetch("/admin-api/status", { headers: bffHeaders() });
    if (!res.ok) throw new Error("offline");
    const data = await res.json();
    state.bffStatus = {
      online: true,
      githubConfigured: Boolean(data.github_configured),
      jiraConfigured: Boolean(data.jira_configured)
    };
    dot.classList.add("ok");
    text.textContent = `BFF Activo · CRM:${data.github_configured ? "ON" : "OFF"} · Jira:${data.jira_configured ? "ON" : "OFF"}`;
  } catch {
    state.bffStatus = { online: false, githubConfigured: false, jiraConfigured: false };
    dot.classList.remove("ok");
    text.textContent = "Modo Estático (inicia BFF para CRM/Jira live)";
  }
}

// ==================== ACCOUNTING EMBEDDED ====================
function loadAccountingFrame(force = false) {
  const iframe = document.getElementById("accounting-iframe");
  const url = resolveAccountingUrl();
  document.getElementById("open-accounting-newtab").href = url;
  if (!state.accountingLoaded || force) {
    iframe.src = url;
    state.accountingLoaded = true;
  }
}

// ==================== LIVE CRM (VIA BFF) ====================
async function loadCrmIssues() {
  const notice = document.getElementById("crm-bff-notice");
  const container = document.getElementById("crm-issues-container");
  if (!state.bffStatus.online) {
    notice.classList.remove("hidden");
    notice.innerHTML = `<strong>BFF local/nube no iniciado:</strong> Ejecuta <code>uvicorn portal.bff.main:app --port 8095</code> con <code>GITHUB_TOKEN</code> en <code>portal/bff/.env</code> para operar el CRM en vivo desde aquí. Mientras tanto puedes abrir <a href="https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues" target="_blank" rel="noopener">GitHub Issues ↗</a>.`;
    container.innerHTML = "";
    return;
  }
  if (!state.bffStatus.githubConfigured) {
    notice.classList.remove("hidden");
    notice.innerHTML = `<strong>Falta configurar <code>GITHUB_TOKEN</code> en el servidor BFF</strong> (<code>portal/bff/.env</code> o Secret Manager) para leer/crear Issues del CRM.`;
    container.innerHTML = "";
    return;
  }
  notice.classList.add("hidden");
  container.innerHTML = `<p class="muted">Cargando registros del CRM desde GitHub…</p>`;
  try {
    const res = await fetch("/admin-api/crm/issues", { headers: bffHeaders() });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.crmIssues = data.items || [];
    document.getElementById("badge-crm-count").textContent = String(state.crmIssues.length);
    renderCrmIssues();
  } catch (err) {
    container.innerHTML = `<div class="callout-gold">Error consultando CRM: ${esc(err.message)}</div>`;
  }
}

function renderCrmIssues() {
  const container = document.getElementById("crm-issues-container");
  const filtered = state.crmIssues.filter((it) => {
    if (state.crmFilter === "ALL") return true;
    return (it.labels || []).includes(state.crmFilter);
  });
  if (!filtered.length) {
    container.innerHTML = `<div class="card"><p class="muted" style="margin:0">No hay registros CRM en este filtro. Usa <strong>+ Nuevo Registro CRM</strong> para crear el primero.</p></div>`;
    return;
  }
  container.innerHTML = `<div class="grid-2">${filtered.map((it) => `
    <article class="card" style="margin:0">
      <div style="display:flex;justify-content:space-between;gap:0.5rem;align-items:center;flex-wrap:wrap;margin-bottom:0.45rem;">
        <span class="badge badge-info">#${it.number}</span>
        <div style="display:flex;gap:0.3rem;flex-wrap:wrap;">${(it.labels || []).map((l) => `<span class="badge badge-muted">${esc(l)}</span>`).join("")}</div>
      </div>
      <h3>${esc(it.title)}</h3>
      <p class="small muted" style="margin:0 0 0.85rem;">Actualizado: ${esc((it.updated_at || "").slice(0, 10))}</p>
      <div style="display:flex;gap:0.4rem;flex-wrap:wrap;">
        <button class="btn btn-outline btn-sm" data-crm-stage="${it.number}" data-next="stage:qualified">Calificar</button>
        <button class="btn btn-outline btn-sm" data-crm-stage="${it.number}" data-next="stage:won">Ganado + Carta Proyecto</button>
        <button class="btn btn-outline btn-sm" data-crm-docs="${it.number}">📄 Docs Cierre</button>
        <button class="btn btn-outline btn-sm" data-crm-case="${it.number}">Expediente</button>
        <button class="btn btn-primary btn-sm" data-crm-bill="${it.number}">Facturar →</button>
        <a class="btn btn-outline btn-sm" href="${esc(it.html_url)}" target="_blank" rel="noopener">GitHub ↗</a>
      </div>
    </article>`).join("")}</div>`;

  container.querySelectorAll("[data-crm-docs]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const num = Number(btn.dataset.crmDocs);
      const deal = state.crmIssues.find((it) => it.number === num);
      if (deal) openLeadCloseModalFromCrmIssue(deal);
    });
  });
  container.querySelectorAll("[data-crm-case]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const deal = state.crmIssues.find((it) => String(it.number) === btn.dataset.crmCase);
      if (deal) document.dispatchEvent(new CustomEvent("corporate-crm", { detail: deal }));
    });
  });

  container.querySelectorAll("[data-crm-stage]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const num = btn.dataset.crmStage;
      const stage = btn.dataset.next;
      const deal = state.crmIssues.find((it) => String(it.number) === String(num));
      const extraLabels = stage === "stage:won" ? ["stage:won", "sync:jira"] : [stage];
      try {
        const res = await fetch(`/admin-api/crm/issues/${num}/labels`, {
          method: "POST",
          headers: bffHeaders(),
          body: JSON.stringify({ labels: extraLabels })
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        showToast(`Issue #${num} actualizado (${extraLabels.join(", ")}).`);
        loadCrmIssues();
        if (stage === "stage:won" && deal) {
          openLeadCloseModalFromCrmIssue(deal);
        }
      } catch (err) {
        showToast(`Error: ${err.message}`);
      }
    });
  });

  container.querySelectorAll("[data-crm-bill]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const num = Number(btn.dataset.crmBill);
      const deal = state.crmIssues.find((it) => it.number === num);
      const unit = deal && /STATSOLBI/i.test(deal.title) ? "STATSOLBI" : "DAGROBI";
      switchView("accounting");
      const iframe = document.getElementById("accounting-iframe");
      const sendPrefill = () => {
        try {
          iframe.contentWindow.postMessage(
            {
              type: "DAGROBI_PREFILL_INVOICE",
              dealNumber: num,
              title: deal ? deal.title : `Deal #${num}`,
              unit
            },
            window.location.origin
          );
        } catch {
          // Ignore if iframe not ready yet
        }
      };
      setTimeout(sendPrefill, 450);
      showToast(`Abriendo Facturador para Deal #${num} ([${unit}])`);
    });
  });
}

// ==================== LIVE JIRA INGENIERIA (DAG) & JIRA VENTAS (CRM) ====================
async function loadJiraIssues() {
  const notice = document.getElementById("jira-bff-notice");
  const container = document.getElementById("jira-board-container");
  if (!state.bffStatus.online) {
    notice.classList.remove("hidden");
    notice.innerHTML = `<strong>BFF local/nube no iniciado:</strong> Ejecuta <code>uvicorn portal.bff.main:app --port 8095</code> con tus credenciales de Jira en <code>portal/bff/.env</code>. Enlace directo: <a href="https://dagrobi.atlassian.net" target="_blank" rel="noopener">dagrobi.atlassian.net ↗</a>.`;
    container.innerHTML = "";
    return;
  }
  if (!state.bffStatus.jiraConfigured) {
    notice.classList.remove("hidden");
    notice.innerHTML = `<strong>Falta configurar <code>JIRA_API_TOKEN</code> en el servidor BFF</strong> para operar el tablero Jira en vivo.`;
    container.innerHTML = "";
    return;
  }
  notice.classList.add("hidden");
  const projFilter = document.getElementById("jira-project-filter")?.value || "DAG";
  container.innerHTML = `<p class="muted">Cargando tablero Jira Ingeniería (${esc(projFilter)})…</p>`;
  try {
    const res = await fetch(`/admin-api/jira/issues?project_key=${encodeURIComponent(projFilter)}`, { headers: bffHeaders() });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.jiraIssues = data.items || [];
    const badge = document.getElementById("badge-jira-count");
    if (badge) badge.textContent = String(state.jiraIssues.length);
    renderJiraKanbanInto(container, state.jiraIssues, loadJiraIssues, { isSalesBoard: false, emptyLabel: projFilter });
  } catch (err) {
    container.innerHTML = `<div class="callout-gold">Error consultando Jira: ${esc(err.message)}</div>`;
  }
}

async function loadJiraSalesIssues() {
  const notice = document.getElementById("jira-sales-bff-notice");
  const container = document.getElementById("jira-sales-board-container");
  if (!container) return;
  if (!state.bffStatus.online || !state.bffStatus.jiraConfigured) {
    notice?.classList.remove("hidden");
    if (notice) {
      notice.innerHTML = `<strong>Conexión Jira requerida:</strong> Verifica el servidor BFF y <code>JIRA_API_TOKEN</code> para operar Jira Ventas (<code>CRM</code>).`;
    }
    container.innerHTML = "";
    return;
  }
  notice?.classList.add("hidden");
  container.innerHTML = `<p class="muted">Cargando pipeline de Jira Ventas (<code>CRM</code>)…</p>`;
  try {
    const res = await fetch("/admin-api/jira/issues?project_key=CRM", { headers: bffHeaders() });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.jiraSalesIssues = data.items || [];
    const badge = document.getElementById("badge-jira-sales-count");
    if (badge) badge.textContent = String(state.jiraSalesIssues.length);
    renderJiraKanbanInto(container, state.jiraSalesIssues, loadJiraSalesIssues, { isSalesBoard: true, emptyLabel: "CRM Ventas" });
  } catch (err) {
    container.innerHTML = `<div class="callout-gold">Error consultando Jira Ventas: ${esc(err.message)}</div>`;
  }
}

function sortJiraKeyNumeric(a, b) {
  const [pa, na] = String(a.key || "").split("-");
  const [pb, nb] = String(b.key || "").split("-");
  if (pa !== pb) return pa.localeCompare(pb);
  return (Number(na) || 0) - (Number(nb) || 0);
}

function renderJiraKanbanInto(container, issues, reloadFn, { isSalesBoard = false, emptyLabel = "DAG" } = {}) {
  if (!issues.length) {
    container.innerHTML = `<div class="card"><p class="muted" style="margin:0">No hay tareas registradas en <code>${esc(emptyLabel)}</code>. Usa el botón <strong>+ Nueva Tarea</strong> arriba a la derecha.</p></div>`;
    return;
  }

  const sorted = [...issues].sort(sortJiraKeyNumeric);
  const byStatus = new Map();
  for (const item of sorted) {
    const st = item.status || "Por hacer";
    if (!byStatus.has(st)) byStatus.set(st, []);
    byStatus.get(st).push(item);
  }

  const statusOrderRank = (name) => {
    const low = String(name).toLowerCase();
    if (low.includes("por hacer") || low.includes("to do") || low.includes("abierto")) return 1;
    if (low.includes("en curso") || low.includes("progress")) return 2;
    if (low.includes("listo") || low.includes("finaliz") || low.includes("done") || low.includes("cerrad")) return 3;
    return 4;
  };
  const orderedColumns = Array.from(byStatus.entries()).sort((a, b) => statusOrderRank(a[0]) - statusOrderRank(b[0]));

  container.innerHTML = `<div class="kanban-board">${orderedColumns.map(([status, items]) => `
    <div class="kanban-col">
      <div class="kanban-col-head"><span>${esc(status)}</span><span class="badge badge-muted">${items.length}</span></div>
      ${items.map((it) => `
        <div class="kanban-item" data-card-key="${esc(it.key)}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:0.35rem;margin-bottom:0.35rem;flex-wrap:wrap;">
            <div style="display:flex;align-items:center;gap:0.3rem;flex-wrap:wrap;">
              <span class="badge badge-sb">${esc(it.key)}</span>
              <span class="badge badge-muted">${esc(it.issue_type || "Tarea")}</span>
              ${it.parent_key ? `<span class="badge badge-dagrobi" title="Épica padre">↳ ${esc(it.parent_key)}</span>` : ""}
            </div>
            <a class="small mono muted" href="${esc(it.url)}" target="_blank" rel="noopener">Abrir ↗</a>
          </div>
          <div style="font-weight:600;font-size:0.86rem;margin-bottom:0.45rem;">${esc(it.summary)}</div>
          <div style="display:flex;gap:0.3rem;flex-wrap:wrap;margin-bottom:0.55rem;">
            ${(it.labels || []).map((l) => `<span class="badge badge-muted">${esc(l)}</span>`).join("")}
          </div>
          <div style="display:flex;gap:0.35rem;flex-wrap:wrap;">
            <button type="button" class="btn btn-outline btn-sm" data-jira-move="${esc(it.key)}" data-current-status="${esc(it.status)}">Mover estado ▾</button>
            <button type="button" class="btn btn-outline btn-sm" data-jira-comment="${esc(it.key)}">Comentar</button>
            ${isSalesBoard ? `<button type="button" class="btn btn-outline btn-sm" data-jira-sales-docs="${esc(it.key)}">📄 Carta Proyecto &amp; Docs</button>` : ""}
            ${isSalesBoard ? `<button type="button" class="btn btn-outline btn-sm" data-jira-sales-case="${esc(it.key)}">Expediente</button>` : ""}
            ${isSalesBoard ? `<button type="button" class="btn btn-primary btn-sm" data-jira-sales-bill="${esc(it.key)}">Facturar →</button>` : ""}
          </div>
          <div class="jira-inline-panel hidden" data-move-panel="${esc(it.key)}"></div>
          <div class="jira-inline-panel hidden" data-comment-panel="${esc(it.key)}">
            <div style="display:flex;gap:0.35rem;">
              <input type="text" class="jira-inline-comment-input" placeholder="Escribe comentario para ${esc(it.key)}…" style="flex:1;padding:0.3rem 0.5rem;font-size:0.78rem;" />
              <button type="button" class="btn btn-primary btn-sm" data-send-jira-comment="${esc(it.key)}">Enviar</button>
            </div>
          </div>
        </div>`).join("")}
    </div>`).join("")}</div>`;

  // Inline 1-click State Transition Handler (NO window.prompt)
  container.querySelectorAll("[data-jira-move]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const key = btn.dataset.jiraMove;
      const currentStatus = (btn.dataset.currentStatus || "").toLowerCase();
      const panel = container.querySelector(`[data-move-panel="${CSS.escape(key)}"]`);
      if (!panel) return;
      if (!panel.classList.contains("hidden")) {
        panel.classList.add("hidden");
        return;
      }
      panel.classList.remove("hidden");
      panel.innerHTML = `<span class="small muted">Consultando estados permitidos…</span>`;
      try {
        const res = await fetch(`/admin-api/jira/issues/${encodeURIComponent(key)}/transitions`, { headers: bffHeaders() });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
        const transitions = data.transitions || [];
        if (!transitions.length) {
          panel.innerHTML = `<span class="small muted">Sin transiciones disponibles para ${esc(key)}.</span>`;
          return;
        }
        panel.innerHTML = `
          <div class="small muted" style="margin-bottom:0.35rem;font-size:0.73rem;">Selecciona nuevo estado para <strong>${esc(key)}</strong>:</div>
          <div style="display:flex;gap:0.35rem;flex-wrap:wrap;">
            ${transitions.map((t) => {
              const targetLabel = t.to_status || t.name;
              const isCurrent = String(targetLabel).toLowerCase() === currentStatus || String(t.name).toLowerCase() === currentStatus;
              return `<button type="button" class="jira-trans-btn ${isCurrent ? "is-current" : ""}" data-apply-trans="${esc(t.id)}" data-trans-name="${esc(targetLabel)}">→ ${esc(t.name)}</button>`;
            }).join("")}
          </div>`;
        panel.querySelectorAll("[data-apply-trans]").forEach((tBtn) => {
          tBtn.addEventListener("click", async () => {
            const transId = tBtn.dataset.applyTrans;
            const transName = tBtn.dataset.transName;
            tBtn.disabled = true;
            tBtn.textContent = "Moviendo…";
            try {
              const apply = await fetch(`/admin-api/jira/issues/${encodeURIComponent(key)}/transitions`, {
                method: "POST",
                headers: bffHeaders(),
                body: JSON.stringify({ transition_id: transId }),
              });
              const applyData = await apply.json().catch(() => ({}));
              if (!apply.ok) throw new Error(applyData.detail || `HTTP ${apply.status}`);
              showToast(`✅ ${key} movido a "${transName}".`);
              const closedDeal = isSalesBoard ? issues.find((it) => it.key === key) : null;
              await reloadFn();
              if (isSalesBoard && closedDeal && /listo|finaliz|done|cerrad|ganad/i.test(String(transName || ""))) {
                openLeadCloseModalFromJiraIssue(closedDeal);
              }
            } catch (err) {
              tBtn.disabled = false;
              tBtn.textContent = `→ ${transName}`;
              showToast(`Error moviendo ${key}: ${err.message}`);
            }
          });
        });
      } catch (err) {
        panel.innerHTML = `<span class="small" style="color:var(--destructive)">Error: ${esc(err.message)}</span>`;
      }
    });
  });

  // Inline Comment Handler (NO window.prompt)
  container.querySelectorAll("[data-jira-comment]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.dataset.jiraComment;
      const panel = container.querySelector(`[data-comment-panel="${CSS.escape(key)}"]`);
      if (!panel) return;
      panel.classList.toggle("hidden");
      if (!panel.classList.contains("hidden")) {
        panel.querySelector(".jira-inline-comment-input")?.focus();
      }
    });
  });

  container.querySelectorAll("[data-send-jira-comment]").forEach((sendBtn) => {
    sendBtn.addEventListener("click", async () => {
      const key = sendBtn.dataset.sendJiraComment;
      const panel = container.querySelector(`[data-comment-panel="${CSS.escape(key)}"]`);
      const input = panel?.querySelector(".jira-inline-comment-input");
      const text = input?.value?.trim() || "";
      if (!text) return showToast("Escribe un comentario antes de enviar.");
      sendBtn.disabled = true;
      try {
        const res = await fetch(`/admin-api/jira/issues/${encodeURIComponent(key)}/comments`, {
          method: "POST",
          headers: bffHeaders(),
          body: JSON.stringify({ text }),
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
        if (input) input.value = "";
        panel?.classList.add("hidden");
        showToast(`Comentario registrado en ${key}.`);
      } catch (err) {
        showToast(`Error comentando ${key}: ${err.message}`);
      } finally {
        sendBtn.disabled = false;
      }
    });
  });

  // Sales Board -> Formal Closing Docs, Corporate Case & Accounting Billing Bridge
  container.querySelectorAll("[data-jira-sales-docs]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.dataset.jiraSalesDocs;
      const deal = issues.find((it) => it.key === key);
      if (deal) openLeadCloseModalFromJiraIssue(deal);
    });
  });

  container.querySelectorAll("[data-jira-sales-case]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.dataset.jiraSalesCase;
      const deal = issues.find((it) => it.key === key);
      if (deal) {
        document.dispatchEvent(
          new CustomEvent("corporate-crm", {
            detail: { number: deal.key, key: deal.key, title: deal.summary, html_url: deal.url },
          })
        );
      }
    });
  });

  container.querySelectorAll("[data-jira-sales-bill]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.dataset.jiraSalesBill;
      const deal = issues.find((it) => it.key === key);
      const unit = deal && /DAGROBI/i.test(deal.summary) && !/STATSOLBI/i.test(deal.summary) ? "DAGROBI" : "STATSOLBI";
      switchView("accounting");
      const iframe = document.getElementById("accounting-iframe");
      setTimeout(() => {
        try {
          iframe.contentWindow.postMessage(
            {
              type: "DAGROBI_PREFILL_INVOICE",
              dealNumber: key,
              title: deal ? deal.summary : key,
              unit,
            },
            window.location.origin
          );
        } catch {
          // Ignore if iframe still booting
        }
      }, 450);
      showToast(`Abriendo Facturador para ${key} ([${unit}])`);
    });
  });
}

// ==================== GOVERNANCE VIEWS ====================
function renderLinks() {
  const grid = document.getElementById("links-grid");
  const q = state.linksQuery.toLowerCase();
  const list = LINKS_DATA.filter((l) =>
    (state.activeUnitFilter === "ALL" || l.unit === state.activeUnitFilter) &&
    (!q || `${l.title} ${l.desc} ${l.url}`.toLowerCase().includes(q))
  );
  grid.innerHTML = list.map((l) => `
    <article class="card" style="margin:0;display:flex;flex-direction:column;justify-content:space-between;gap:0.8rem;">
      <div>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.55rem;">
          ${unitBadge(l.unit)}
          <span class="badge badge-muted">${esc(l.access)}</span>
        </div>
        <h3>${esc(l.title)}</h3>
        <p class="small muted" style="margin:0">${esc(l.desc)}</p>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
        <span class="small mono muted" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:65%">${esc(l.url)}</span>
        <a class="btn btn-primary btn-sm" href="${esc(l.url)}" target="_blank" rel="noopener">Abrir ↗</a>
      </div>
    </article>`).join("") || `<p class="muted">Sin coincidencias.</p>`;
}

async function renderMermaidIn(container) {
  const nodes = container.querySelectorAll(".mermaid");
  if (nodes.length && typeof mermaid !== "undefined") {
    try { await mermaid.run({ nodes }); } catch (e) { console.error(e); }
  }
}

async function renderRoleDetail() {
  const role = ROLES_DATA.find((r) => r.code === state.activeRoleCode) || ROLES_DATA[0];
  const agent = AGENTS_DATA.find((a) => a.role === role.code);
  const panel = document.getElementById("role-detail-panel");
  panel.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.75rem;">
        <div>
          <span class="badge badge-both">${esc(role.code)}</span>
          <span class="badge badge-muted">${esc(role.units)}</span>
          <h3 style="margin-top:0.45rem;font-size:1.25rem;">${esc(role.name)}</h3>
        </div>
        <button id="copy-role-agent-btn" class="btn btn-primary btn-sm">Copiar agente de ${esc(role.code)}</button>
      </div>
      <div class="grid-2" style="margin-top:0.85rem;">
        <div><strong>Procesos que ejecuta</strong><ul class="small">${role.processes.map((p) => `<li>${esc(p)}</li>`).join("")}</ul></div>
        <div>
          <strong>Políticas obligatorias</strong>
          <div style="display:flex;gap:0.35rem;flex-wrap:wrap;margin:0.45rem 0 0.7rem;">${role.policies.map((p) => `<span class="badge badge-dagrobi">${esc(p)}</span>`).join("")}</div>
          <div class="small mono muted">${esc(role.file)} · ${esc(role.agentFile)}</div>
        </div>
      </div>
      <div class="mermaid-well"><div class="mermaid">${role.mermaid}</div></div>
    </div>`;
  document.getElementById("copy-role-agent-btn").addEventListener("click", () => {
    if (agent) {
      navigator.clipboard.writeText(agent.prompt);
      showToast(`Agente ${role.code} copiado al portapapeles.`);
    }
  });
  await renderMermaidIn(panel);
}

async function renderProcesses() {
  const list = PROCESSES_BY_TYPE[state.activeProcessType] || [];
  const container = document.getElementById("processes-container");
  container.innerHTML = list.map((p) => `
    <div class="card">
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;">
        <div><span class="badge badge-dagrobi">${esc(p.code)}</span><h3 style="margin-top:0.35rem;">${esc(p.title)}</h3></div>
        <span class="badge badge-muted">Responsables: ${esc(p.owner)}</span>
      </div>
      <p class="small muted">${esc(p.desc)}</p>
      <div class="mermaid-well"><div class="mermaid">${p.mermaid}</div></div>
    </div>`).join("");
  await renderMermaidIn(container);
}

function renderPolicies() {
  document.getElementById("policies-grid").innerHTML = POLICIES_DATA.map((p) => `
    <article class="card" style="margin:0">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="badge badge-dagrobi">${esc(p.code)}</span>
        <span class="small muted">Resp.: <strong>${esc(p.owner)}</strong></span>
      </div>
      <h3 style="margin-top:0.45rem;">${esc(p.title)}</h3>
      <ul class="small">${p.rules.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
    </article>`).join("");
}

function renderAgents() {
  const q = state.agentsQuery.toLowerCase();
  const list = AGENTS_DATA.filter((a) => !q || `${a.role} ${a.file} ${a.prompt}`.toLowerCase().includes(q));
  const grid = document.getElementById("agents-grid");
  grid.innerHTML = list.map((a, idx) => `
    <article class="card" style="margin:0">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.45rem;">
        <div>${unitBadge(a.unit)} <span class="badge badge-muted">${esc(a.role)}</span></div>
        <button class="btn btn-primary btn-sm" data-copy-agent="${idx}">Copiar prompt</button>
      </div>
      <div class="small mono muted" style="margin-bottom:0.5rem;">agents/${esc(a.file)}</div>
      <div class="prompt-well">${esc(a.prompt)}</div>
    </article>`).join("");
  grid.querySelectorAll("[data-copy-agent]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const a = list[Number(btn.dataset.copyAgent)];
      navigator.clipboard.writeText(a.prompt);
      showToast(`Prompt ${a.role} copiado (recuerda POL-07).`);
    });
  });
}

function renderLegal() {
  document.getElementById("legal-table-wrap").innerHTML = `
    <table>
      <thead><tr><th>ID</th><th>Categoría</th><th>Documento</th><th>Estado</th><th>Vigencia</th><th>Resp.</th><th>Drive Privado</th></tr></thead>
      <tbody>${LEGAL_ROWS.map((r) => `
        <tr>
          <td class="mono"><strong>${esc(r.id)}</strong></td>
          <td>${esc(r.cat)}</td>
          <td>${esc(r.doc)}</td>
          <td><span class="badge ${r.status.startsWith("Activo") ? "badge-dagrobi" : "badge-both"}">${esc(r.status)}</span></td>
          <td>${esc(r.renew)}</td>
          <td><strong>${esc(r.owner)}</strong></td>
          <td class="mono small">${esc(r.loc)}</td>
        </tr>`).join("")}</tbody>
    </table>`;
  const isoWrap = document.getElementById("iso-matrix-wrap");
  if (isoWrap) {
    isoWrap.innerHTML = `<table>
      <thead><tr><th>Norma ISO</th><th>Alcance</th><th>Evidencia en el Sistema</th><th>Estado</th></tr></thead>
      <tbody>${ISO_MATRIX_ROWS.map((row) => `
        <tr>
          <td class="mono"><strong>${esc(row.norm)}</strong></td>
          <td>${esc(row.scope)}</td>
          <td class="small mono">${esc(row.evidence)}</td>
          <td><span class="badge badge-dagrobi">${esc(row.status)}</span></td>
        </tr>`).join("")}</tbody>
    </table>`;
  }
}

function renderPricing() {
  document.getElementById("pricing-table-wrap").innerHTML = `
    <table>
      <thead><tr><th>Código</th><th>Unidad</th><th>Servicio</th><th class="text-right">Express</th><th class="text-right">Estándar</th><th class="text-right">Corporativo</th><th>PUC</th></tr></thead>
      <tbody>${PRICING_ROWS.map((p) => `
        <tr>
          <td class="mono"><strong>${esc(p.code)}</strong></td>
          <td>${unitBadge(p.unit)}</td>
          <td>${esc(p.name)}</td>
          <td class="text-right">${esc(p.exp)}</td>
          <td class="text-right"><strong>${esc(p.std)}</strong></td>
          <td class="text-right">${esc(p.crp)}</td>
          <td class="mono">${esc(p.puc)}</td>
        </tr>`).join("")}</tbody>
    </table>`;
}

function renderTech() {
  document.getElementById("tech-panel").innerHTML = `
    <div class="grid-2">
      <div class="card" style="margin:0">
        <h3>Repositorios y Visibilidad</h3>
        <table>
          <thead><tr><th>Repositorio</th><th>Propósito</th><th>Visibilidad</th></tr></thead>
          <tbody>
            <tr><td class="mono">dagrobi_bussiness</td><td>Hub /admin, BFF, CRM, Políticas, BPMN, Agentes</td><td><span class="badge badge-dagrobi">PRIVADO</span></td></tr>
            <tr><td class="mono">dagrobi-accounting</td><td>App estática GitHub Pages (sin datos)</td><td><span class="badge badge-muted">PÚBLICO</span></td></tr>
            <tr><td class="mono">AgroStatsApp</td><td>Producto cliente (Cloud Run, Databricks, Landing)</td><td><span class="badge badge-dagrobi">PRIVADO</span></td></tr>
          </tbody>
        </table>
      </div>
      <div class="card" style="margin:0">
        <h3>Pipelines CI/CD y BFF</h3>
        <ul class="small">
          <li><strong>BFF Hub Unificado:</strong> <code>portal/bff/main.py</code> (FastAPI + GitHub CRM Adapter + Jira Cloud REST v3 Adapter).</li>
          <li><strong>Sync CRM ↔ Jira:</strong> <code>.github/workflows/crm-jira-sync.yml</code> (proyecto <code>CRM</code>, tipo <code>Tarea</code>).</li>
          <li><strong>Alerta SLA Leads:</strong> <code>.github/workflows/crm-stale-followup.yml</code> (L–V 8:00 AM COT).</li>
          <li><strong>Quality Gate Contabilidad:</strong> <code>deploy-accounting-pages.yml</code> (9 tests unitarios).</li>
        </ul>
      </div>
    </div>`;
}

// ==================== CTRL+K COMMAND PALETTE ====================
function buildCommandIndex() {
  return [
    { label: "Expedientes y operación corporativa (Fases, Sprints, Borradores y Slack)", meta: "Módulo", action: () => switchView("corporate") },
    { label: "Editor de Documentos y Rellenado con Pancha AI (16 Estándares)", meta: "Módulo", action: () => switchView("documents") },
    { label: "Contabilidad y Facturación (en vivo)", meta: "Módulo", action: () => switchView("accounting") },
    { label: "CRM en Vivo (GitHub Issues)", meta: "Módulo", action: () => switchView("crm") },
    { label: "Jira Ingeniería (Tablero DAG)", meta: "Módulo", action: () => switchView("jira") },
    { label: "Jira Ventas (Pipeline Comercial CRM)", meta: "Módulo", action: () => switchView("jira-sales") },
    { label: "Centro de enlaces oficiales", meta: "Ruta", action: () => switchView("home") },
    { label: "Mi rol (8 cargos + BPMN)", meta: "Ruta", action: () => switchView("roles") },
    { label: "Procesos BPMN por tipo", meta: "Ruta", action: () => switchView("processes") },
    { label: "Políticas y reglas (POL-01..08)", meta: "Ruta", action: () => switchView("policies") },
    { label: "Agentes Markdown (10)", meta: "Ruta", action: () => switchView("agents") },
    { label: "Documentación legal (LEG-001..007)", meta: "Ruta", action: () => switchView("legal") },
    { label: "Tarifario S1–S6 (-50%)", meta: "Ruta", action: () => switchView("pricing") },
    { label: "Gerencia técnica y CI/CD", meta: "Ruta", action: () => switchView("tech") },
    ...ROLES_DATA.map((r) => ({ label: `Rol ${r.code} · ${r.name}`, meta: "Rol", action: () => { state.activeRoleCode = r.code; switchView("roles"); } })),
    ...POLICIES_DATA.map((p) => ({ label: `${p.code} · ${p.title}`, meta: "Política", action: () => switchView("policies") })),
    ...LINKS_DATA.map((l) => ({ label: l.title, meta: l.unit, action: () => window.open(l.url, "_blank", "noopener") }))
  ];
}

function openCmdPalette() {
  const overlay = document.getElementById("cmd-overlay");
  const input = document.getElementById("cmd-input");
  overlay.classList.remove("hidden");
  input.value = "";
  renderCmdResults("");
  input.focus();
}

function closeCmdPalette() {
  document.getElementById("cmd-overlay").classList.add("hidden");
}

function renderCmdResults(query) {
  const q = query.trim().toLowerCase();
  const items = buildCommandIndex().filter((i) => !q || `${i.label} ${i.meta}`.toLowerCase().includes(q)).slice(0, 14);
  const box = document.getElementById("cmd-results");
  box.innerHTML = items.map((i, idx) => `
    <button class="cmd-item" data-cmd-idx="${idx}">
      <span>${esc(i.label)}</span>
      <span class="badge badge-muted">${esc(i.meta)}</span>
    </button>`).join("") || `<div class="small muted" style="padding:0.75rem;">Sin resultados</div>`;
  box.querySelectorAll("[data-cmd-idx]").forEach((btn) => {
    btn.addEventListener("click", () => {
      closeCmdPalette();
      items[Number(btn.dataset.cmdIdx)].action();
    });
  });
}

// ==================== ROUTING & INIT ====================
function switchView(viewName) {
  document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
  const target = document.getElementById(`view-${viewName}`);
  if (target) target.classList.remove("hidden");
  document.querySelectorAll(".nav-link-btn").forEach((b) => b.classList.toggle("active", b.dataset.view === viewName));

  if (viewName === "dashboard") loadDashboardDeliverables();
  else if (viewName === "corporate") document.dispatchEvent(new CustomEvent("corporate-refresh"));
  else if (viewName === "home") renderLinks();
  else if (viewName === "accounting") loadAccountingFrame(false);
  else if (viewName === "crm") loadCrmIssues();
  else if (viewName === "jira") loadJiraIssues();
  else if (viewName === "jira-sales") loadJiraSalesIssues();
  else if (viewName === "linear") loadLinearIssues();
  else if (viewName === "meta") loadMetaBusiness();
  else if (viewName === "mail") loadMailAndAlerts();
  else if (viewName === "roles") renderRoleDetail();
  else if (viewName === "processes") renderProcessesV3();
  else if (viewName === "policies") renderPolicies();
  else if (viewName === "agents") renderAgents();
  else if (viewName === "documents") loadDocumentEditorCatalog();
  else if (viewName === "legal") renderLegal();
  else if (viewName === "pricing") renderPricing();
  else if (viewName === "tech") renderTech();
  else if (viewName === "users") loadHubUsers();
}

function hasPerm(perm) {
  return Boolean(state.currentUser && (state.currentUser.permissions || []).includes(perm));
}

function applyRbacToSidebar() {
  const user = state.currentUser;
  if (!user) return;
  document.getElementById("sidebar-user-name").innerHTML = `<strong>${esc(user.full_name)}</strong><div class="small" style="opacity:0.78">${esc(user.email)}</div>`;
  document.getElementById("sidebar-user-role").textContent = `ROL: ${user.role}`;
  const areaEl = document.getElementById("sidebar-user-area");
  if (areaEl) areaEl.textContent = `Área: ${user.area || "Dirección General"}`;

  const isDirAdmin = user.role === "DIR" || user.role === "ADMIN";
  const allowedModules = new Set(user.allowed_modules || []);

  document.querySelectorAll(".nav-link-btn[data-module]").forEach((btn) => {
    const mod = btn.dataset.module;
    if (isDirAdmin) {
      btn.classList.remove("hidden");
      return;
    }
    const visible = allowedModules.size > 0 ? allowedModules.has(mod) : true;
    btn.classList.toggle("hidden", !visible);
  });

  document.getElementById("nav-users-btn")?.classList.toggle("hidden", !hasPerm("users:manage"));
  document.querySelector('[data-view="accounting"]')?.classList.toggle("hidden", !hasPerm("accounting:access"));
  document.querySelector('[data-view="crm"]')?.classList.toggle("hidden", !hasPerm("crm:read"));
  document.querySelector('[data-view="jira"]')?.classList.toggle("hidden", !hasPerm("jira:read"));
  document.querySelector('[data-view="jira-sales"]')?.classList.toggle("hidden", !hasPerm("jira:read"));
  document.querySelector('[data-view="linear"]')?.classList.toggle("hidden", !hasPerm("linear:read"));
  document.querySelector('[data-view="meta"]')?.classList.toggle("hidden", !hasPerm("meta:read"));
  document.querySelector('[data-view="mail"]')?.classList.toggle("hidden", !hasPerm("mail:access") && !hasPerm("alerts:read"));
  document.querySelector('[data-view="documents"]')?.classList.toggle("hidden", !hasPerm("legal:read"));
  document.querySelector('[data-view="legal"]')?.classList.toggle("hidden", !hasPerm("legal:read"));
  document.getElementById("pancha-fab")?.classList.toggle("hidden", !hasPerm("pancha:use"));
}

async function loadHubUsers() {
  const wrap = document.getElementById("hub-users-table");
  wrap.innerHTML = `<p class="muted">Cargando usuarios…</p>`;
  try {
    const res = await fetch("/admin-api/auth/users", { headers: bffHeaders() });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    const rows = data.items || [];
    wrap.innerHTML = `<table>
      <thead><tr><th>Usuario</th><th>Rol</th><th>Estado</th><th>Acción</th></tr></thead>
      <tbody>${rows.map((u) => `
        <tr>
          <td><strong>${esc(u.full_name)}</strong><div class="small muted">${esc(u.email)}</div></td>
          <td><span class="badge badge-dagrobi">${esc(u.role)}</span></td>
          <td><span class="badge ${u.is_active ? "badge-dagrobi" : "badge-danger"}">${u.is_active ? "Activo" : "Inactivo"}</span></td>
          <td>${u.id === state.currentUser.id ? `<span class="small muted">Tú</span>` : `<button class="btn btn-outline btn-sm" data-toggle-user="${u.id}" data-next-active="${!u.is_active}">${u.is_active ? "Desactivar" : "Activar"}</button>`}</td>
        </tr>`).join("")}</tbody>
    </table>`;
    wrap.querySelectorAll("[data-toggle-user]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const uid = btn.dataset.toggleUser;
        const nextActive = btn.dataset.nextActive === "true";
        const r = await fetch(`/admin-api/auth/users/${uid}`, {
          method: "PATCH",
          headers: bffHeaders(),
          body: JSON.stringify({ is_active: nextActive })
        });
        if (r.ok) { showToast("Estado de usuario actualizado."); loadHubUsers(); }
        else { showToast("Error actualizando usuario."); }
      });
    });
  } catch (err) {
    wrap.innerHTML = `<p style="color:var(--destructive)">Error: ${esc(err.message)}</p>`;
  }
}

function initHub() {
  document.querySelectorAll(".nav-link-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });

  // Role tabs
  const roleTabs = document.getElementById("role-tabs");
  roleTabs.innerHTML = ROLES_DATA.map((r, i) => `<button class="seg-btn ${i === 0 ? "active" : ""}" data-role="${r.code}">${r.code}</button>`).join("");
  roleTabs.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-role]");
    if (!btn) return;
    state.activeRoleCode = btn.dataset.role;
    roleTabs.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
    renderRoleDetail();
  });

  // Filters
  document.getElementById("link-unit-filter").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-unit]");
    if (!btn) return;
    state.activeUnitFilter = btn.dataset.unit;
    document.querySelectorAll("#link-unit-filter .seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
    renderLinks();
  });
  document.getElementById("links-search").addEventListener("input", (e) => { state.linksQuery = e.target.value; renderLinks(); });
  document.getElementById("agents-search").addEventListener("input", (e) => { state.agentsQuery = e.target.value; renderAgents(); });

  document.getElementById("process-type-tabs").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-ptype]");
    if (!btn) return;
    state.activeProcessType = btn.dataset.ptype;
    document.querySelectorAll("#process-type-tabs .seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
    renderProcessesV3();
  });

  document.getElementById("docs-refresh-btn")?.addEventListener("click", loadDocumentEditorCatalog);
  document.getElementById("docs-unit-filter")?.addEventListener("change", renderDocumentCatalogList);
  document.getElementById("docs-save-btn")?.addEventListener("click", saveActiveDocument);
  document.getElementById("docs-export-docx-btn")?.addEventListener("click", exportActiveDocumentDocx);
  document.getElementById("pancha-document-fill-form")?.addEventListener("submit", fillDocumentWithPancha);
  document.getElementById("jira-project-filter")?.addEventListener("change", loadJiraIssues);
  document.getElementById("dash-refresh-btn")?.addEventListener("click", loadDashboardDeliverables);
  document.getElementById("linear-refresh-btn")?.addEventListener("click", loadLinearIssues);
  document.getElementById("meta-refresh-btn")?.addEventListener("click", loadMetaBusiness);
  document.getElementById("linear-toggle-form-btn")?.addEventListener("click", () => {
    document.getElementById("linear-create-card")?.classList.toggle("hidden");
  });
  document.getElementById("mail-refresh-btn")?.addEventListener("click", loadMailAndAlerts);
  initV3FormsAndPancha();

  document.getElementById("crm-stage-filter").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-stage]");
    if (!btn) return;
    state.crmFilter = btn.dataset.stage;
    document.querySelectorAll("#crm-stage-filter .seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
    renderCrmIssues();
  });

  // Accounting & Pricing actions
  document.getElementById("reload-accounting-btn").addEventListener("click", () => loadAccountingFrame(true));
  document.getElementById("goto-accounting-from-pricing").addEventListener("click", () => switchView("accounting"));

  // CRM create form
  document.getElementById("crm-refresh-btn").addEventListener("click", loadCrmIssues);
  document.getElementById("crm-toggle-form-btn").addEventListener("click", () => {
    document.getElementById("crm-create-card").classList.toggle("hidden");
  });
  document.getElementById("crm-create-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("/admin-api/crm/issues", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify({
          issue_type: document.getElementById("crm-type").value,
          unit: document.getElementById("crm-unit").value,
          company: document.getElementById("crm-company").value.trim(),
          subject: document.getElementById("crm-subject").value.trim(),
          body: document.getElementById("crm-body").value.trim(),
          sync_jira: document.getElementById("crm-sync-jira").checked
        })
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const created = await res.json();
      e.target.reset();
      document.getElementById("crm-create-card").classList.add("hidden");
      showToast(`Registro CRM #${created.number} creado.`);
      loadCrmIssues();
    } catch (err) {
      showToast(`No se pudo crear en CRM: ${err.message}`);
    }
  });

  // Jira create form
  document.getElementById("jira-refresh-btn").addEventListener("click", loadJiraIssues);
  document.getElementById("jira-toggle-form-btn").addEventListener("click", () => {
    document.getElementById("jira-create-card").classList.toggle("hidden");
  });
  document.getElementById("jira-create-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const unit = document.getElementById("jira-unit").value;
      const labels = document.getElementById("jira-labels").value.split(",").map((s) => s.trim()).filter(Boolean);
      const res = await fetch("/admin-api/jira/issues", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify({
          project_key: document.getElementById("jira-project-key")?.value || "DAG",
          summary: `[${unit}] ${document.getElementById("jira-summary").value.trim()}`,
          description: document.getElementById("jira-description").value.trim(),
          labels
        })
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const created = await res.json();
      e.target.reset();
      document.getElementById("jira-create-card").classList.add("hidden");
      showToast(`Tarea Jira ${created.key} creada.`);
      loadJiraIssues();
    } catch (err) {
      showToast(`No se pudo crear en Jira: ${err.message}`);
    }
  });

  // Jira Ventas (CRM) create form & controls
  document.getElementById("jira-sales-refresh-btn")?.addEventListener("click", loadJiraSalesIssues);
  document.getElementById("jira-sales-toggle-form-btn")?.addEventListener("click", () => {
    document.getElementById("jira-sales-create-card")?.classList.toggle("hidden");
  });
  document.getElementById("jira-sales-create-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const stage = document.getElementById("jira-sales-stage").value;
      const unit = document.getElementById("jira-sales-unit").value;
      const company = document.getElementById("jira-sales-company").value.trim();
      const service = document.getElementById("jira-sales-service").value;
      const amount = document.getElementById("jira-sales-amount").value.trim();
      const contact = document.getElementById("jira-sales-contact").value.trim();
      const rawLabels = document.getElementById("jira-sales-labels").value
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      const notes = document.getElementById("jira-sales-description").value.trim();

      const summary = `[${stage}] [${unit}] ${company} — ${service}`;
      const descLines = [
        `Cliente / Empresa: ${company}`,
        `Unidad de Negocio: [${unit}]`,
        `Servicio / Producto: ${service}`,
        `Etapa Comercial: ${stage}`,
      ];
      if (amount) descLines.push(`Valor Estimado Base (COP): $${Number(amount).toLocaleString("es-CO")}`);
      if (contact) descLines.push(`Contacto: ${contact}`);
      if (notes) descLines.push(`Detalle / Próximo Paso: ${notes}`);

      const labels = Array.from(new Set([...rawLabels, "jira-ventas", unit.toLowerCase(), `stage-${stage.toLowerCase()}`]));
      const res = await fetch("/admin-api/jira/issues", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify({
          project_key: "CRM",
          summary,
          description: descLines.join("\n"),
          labels,
        }),
      });
      const created = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(created.detail || `HTTP ${res.status}`);
      e.target.reset();
      document.getElementById("jira-sales-create-card")?.classList.add("hidden");
      showToast(`✅ Tarea de Ventas ${created.key} creada en Jira CRM.`);
      await loadJiraSalesIssues();
      if (stage === "CIERRE") {
        openLeadCloseModal({
          sourceLabel: `JIRA VENTAS · ${created.key || "CRM"}`,
          jiraKey: created.key || "",
          dealRef: created.key || "",
          unit: unit === "DAGROBI" ? "DagroBI" : "StatsolBI",
          company,
          services: service,
          project: `${company} — ${service}`,
          baseCop: Number(amount) || 4440000,
          email: (contact.match(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i) || [""])[0],
          phone: contact,
          scope: notes,
        });
      }
    } catch (err) {
      showToast(`No se pudo crear tarea de ventas: ${err.message}`);
    }
  });

  // Ctrl+K Command Palette
  document.getElementById("cmd-open-btn").addEventListener("click", openCmdPalette);
  document.getElementById("cmd-input").addEventListener("input", (e) => renderCmdResults(e.target.value));
  document.getElementById("cmd-overlay").addEventListener("click", (e) => {
    if (e.target.id === "cmd-overlay") closeCmdPalette();
  });
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      openCmdPalette();
    } else if (e.key === "Escape") {
      closeCmdPalette();
    }
  });

  // Admin Users form
  document.getElementById("hub-create-user-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("/admin-api/auth/users", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify({
          full_name: document.getElementById("hub-usr-name").value.trim(),
          email: document.getElementById("hub-usr-email").value.trim(),
          role: document.getElementById("hub-usr-role").value,
          password: document.getElementById("hub-usr-pass").value
        })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      e.target.reset();
      showToast(`Usuario ${data.email} (${data.role}) creado.`);
      loadHubUsers();
    } catch (err) {
      showToast(`Error: ${err.message}`);
    }
  });

  // Logout
  document.getElementById("admin-logout-btn").addEventListener("click", () => {
    clearStoredToken();
    window.location.reload();
  });

  state.hubInitialized = true;
  applyRbacToSidebar();
  checkBffStatus().then(() => switchView("dashboard"));
}

function enterAuthenticatedHub(user) {
  state.currentUser = user;
  document.getElementById("admin-auth-gate").classList.add("hidden");
  document.getElementById("portal-shell").classList.remove("hidden");
  if (!state.hubInitialized) initHub();
  else { applyRbacToSidebar(); checkBffStatus().then(() => switchView("dashboard")); }
}

async function boot() {
  const gate = document.getElementById("admin-auth-gate");
  const shell = document.getElementById("portal-shell");
  const bootForm = document.getElementById("admin-bootstrap-form");
  const loginForm = document.getElementById("admin-login-form");
  const offlineBox = document.getElementById("auth-bff-offline");

  shell.classList.add("hidden");
  gate.classList.remove("hidden");

  // 1. Check existing signed session token
  const saved = getStoredToken();
  if (saved) {
    try {
      const meRes = await fetch("/admin-api/auth/me", { headers: { Authorization: `Bearer ${saved}` } });
      if (meRes.ok) {
        const user = await meRes.json();
        setStoredToken(saved);
        enterAuthenticatedHub(user);
        return;
      }
      clearStoredToken();
    } catch {
      // BFF offline handled below
    }
  }

  // 2. Check if initial ADMIN bootstrap is needed
  try {
    const statusRes = await fetch("/admin-api/auth/bootstrap-status");
    if (!statusRes.ok) throw new Error("BFF unavailable");
    const { needs_bootstrap } = await statusRes.json();
    offlineBox.classList.add("hidden");
    bootForm.classList.toggle("hidden", !needs_bootstrap);
    loginForm.classList.toggle("hidden", needs_bootstrap);
  } catch {
    offlineBox.classList.remove("hidden");
    bootForm.classList.add("hidden");
    loginForm.classList.add("hidden");
    return;
  }

  bootForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const errEl = document.getElementById("admin-boot-error");
    errEl.textContent = "";
    try {
      const res = await fetch("/admin-api/auth/bootstrap", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: document.getElementById("boot-admin-name").value.trim(),
          email: document.getElementById("boot-admin-email").value.trim(),
          password: document.getElementById("boot-admin-pass").value
        })
      });
      const data = await res.json();
      if (!res.ok) { errEl.textContent = data.detail || "No se pudo crear el administrador."; return; }
      setStoredToken(data.access_token);
      enterAuthenticatedHub(data.user);
      showToast("Administrador (ROL: ADMIN) creado y autenticado.");
    } catch {
      errEl.textContent = "Error conectando con /admin-api/auth/bootstrap.";
    }
  });

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const errEl = document.getElementById("admin-login-error");
    errEl.textContent = "";
    try {
      const res = await fetch("/admin-api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: document.getElementById("admin-login-email").value.trim(),
          password: document.getElementById("admin-login-pass").value
        })
      });
      const data = await res.json();
      if (!res.ok) { errEl.textContent = data.detail || "Credenciales inválidas."; return; }
      setStoredToken(data.access_token);
      enterAuthenticatedHub(data.user);
      showToast(`Bienvenido, ${data.user.full_name} (${data.user.role}).`);
    } catch {
      errEl.textContent = "Error conectando con /admin-api/auth/login.";
    }
  });
}

// ==================== HUB v4.4 MODULES (14 OMG BPMN 2.0 SUITE + GOOGLE DRIVE AUTO-DOCS) ====================
const BPMN_CATALOG_V3 = {
  CORE: [
    {
      code: "P-CORE-00",
      title: "Ciclo Maestro del Expediente Corporativo y Sincronización Automática Google Drive",
      owner: "DIR · DA · PF · CI · DO · HR-FIN",
      drive: "Árbol Raíz + 9 Subcarpetas BPMN",
      autoDocs: "registro_cliente, ficha_estetica, contrato_servicio, project_charter, plan_sprint, acta_aceptacion, registro_factura",
      bpmn: "/Base/docs/08-processes/bpmn/P-CORE-00_Ciclo_Integral_Expediente_y_Google_Drive.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: [
        "1. Iniciar Expediente Cliente + Terceros [📄 registro_cliente]",
        "2. Crear 9 Subcarpetas en Google Drive [📄 tratamiento_datos]",
        "3. Aprobar Marca, Contrato y SOW [📄 contrato_servicio]",
        "4. Remitir Jira + Charter y SRS [📄 project_charter]",
        "5. Sprints Plan + Control en Drive [📄 plan_sprint]",
        "6. QA, Acta Aceptación y Hitos 25/25/50 [📄 acta_aceptacion]"
      ]
    }
  ],
  ESTRATEGICO: [
    {
      code: "P-EST-01",
      title: "Planeación Estratégica, Metas por Unidad y Presupuesto FinOps",
      owner: "DIR · HR-FIN · DA · PF",
      drive: "07_Financiero_y_Facturacion",
      autoDocs: "pg, acta_compromisos",
      bpmn: "/Base/docs/08-processes/bpmn/P-EST-01_Planeacion_Estrategica_y_Presupuesto.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Metas StatsolBI vs DagroBI", "2. Consolidar P&G y Caja [📄 pg]", "3. Estimar Pipeline y Cloud", "4. Aprobar Presupuesto DIR [📄 acta_compromisos]"]
    },
    {
      code: "P-EST-02",
      title: "Gobierno de Riesgos, Vigencias Legales y Cumplimiento Multi-Norma ISO",
      owner: "DIR · HR-FIN · DS · DO",
      drive: "09_RRHH_Intern_Hub",
      autoDocs: "trazabilidad, acta_problemas",
      bpmn: "/Base/docs/08-processes/bpmn/P-EST-02_Gobierno_Riesgos_Legal_y_Cumplimiento_ISO.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Verificar Vigencias RUT/DIAN/RNBD", "2. Auditar RBAC, Secretos e IA [📄 trazabilidad]", "3. Plan Correctivo Hallazgos [📄 acta_problemas]", "4. Cierre Comité DIR"]
    }
  ],
  MISIONAL: [
    {
      code: "P-MIS-01",
      title: "Captación Comercial, Calificación BANT y Apertura de Expediente en Drive",
      owner: "DA · DIR",
      drive: "01_Captacion_CRM",
      autoDocs: "registro_cliente, acta_reunion",
      bpmn: "/Base/docs/08-processes/bpmn/P-MIS-01_Captacion_Calificacion_BANT_y_Apertura_Expediente.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Registrar Lead en CRM / Jira Ventas", "2. Reunión y Calificación BANT [📄 acta_reunion]", "3. Gate ¿Califica?", "4. Crear Expediente + Drive [📄 registro_cliente]"]
    },
    {
      code: "P-MIS-02",
      title: "Identidad Visual, Ficha Estética de Marca y Remisión Técnica",
      owner: "Mercadeo · DA · Gerencia Técnica",
      drive: "02_Remision_y_Marca",
      autoDocs: "ficha_estetica, remision_cliente",
      bpmn: "/Base/docs/08-processes/bpmn/P-MIS-02_Identidad_Ficha_Estetica_y_Remision_Tecnica.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Autogenerar Docs Fase Remisión [📄 ficha_estetica]", "2. Validar Logos de Unidad y Montserrat", "3. Aprobar Remisión a Ingeniería [📄 remision_cliente]"]
    },
    {
      code: "P-MIS-03",
      title: "Formalización Contractual B2B, Orden de Servicio (SOW), Habeas Data y Jira",
      owner: "DA · HR-FIN · DIR",
      drive: "03_Contratacion_y_Habeas_Data",
      autoDocs: "contrato_servicio, orden_servicio, tratamiento_datos",
      bpmn: "/Base/docs/08-processes/bpmn/P-MIS-03_Formalizacion_Contractual_SOW_NDA_y_Habeas_Data.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Autogenerar Contrato + SOW + 1581 [📄 contrato_servicio]", "2. Validar Emisor, NIT y Terceros [📄 tratamiento_datos]", "3. Remitir a Jira DAG [📄 orden_servicio]"]
    },
    {
      code: "P-MIS-04",
      title: "Ingeniería de Software (S6) bajo Marco PDCO, SOLID, Sprints Scrum y DevOps",
      owner: "Gerencia Técnica · CI · DO · BI",
      drive: "04_Planeacion_y_Charter / 05_Desarrollo_y_Sprints",
      autoDocs: "project_charter, requerimientos, plan_desarrollo, plan_sprint, control_desarrollo",
      bpmn: "/Base/docs/08-processes/bpmn/P-MIS-04_Ingenieria_Software_DevOps_PDCO_y_Sprints.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Aprobar Charter, SRS y Plan [📄 project_charter]", "2. Autogenerar Plan Sprint N [📄 plan_sprint]", "3. Código SOLID + Tests >80% [📄 control_desarrollo]", "4. CI/CD Staging & Cloud Run"]
    },
    {
      code: "P-MIS-05",
      title: "Ciencia de Datos, DataOps, Curaduría DAMA-DMBOK 2, BI y Consultoría (S1–S5)",
      owner: "DS · CI · BI · PF · DO",
      drive: "04_Planeacion_y_Charter / 05_Desarrollo_y_Sprints",
      autoDocs: "acta_proceso, requerimientos, plan_servicio, control_servicio",
      bpmn: "/Base/docs/08-processes/bpmn/P-MIS-05_Ciencia_Datos_DataOps_DAMA_y_BI.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Acta de Proceso y Linaje DAMA [📄 acta_proceso]", "2. Pipelines ETL, ML/Simplex o BI [📄 plan_servicio]", "3. Auditoría Calidad ISO 25012 [📄 control_servicio]", "4. Sincronizar Drive"]
    },
    {
      code: "P-MIS-06",
      title: "Aseguramiento de Calidad (QA), Pruebas UAT, Acta de Aceptación y SLA",
      owner: "Gerencia Técnica · DA · Cliente",
      drive: "06_Calidad_y_Entrega",
      autoDocs: "pruebas, ficha_calidad, acta_aceptacion, sla",
      bpmn: "/Base/docs/08-processes/bpmn/P-MIS-06_Aseguramiento_Calidad_UAT_y_Aceptacion_Cliente.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Autogenerar Protocolo QA [📄 pruebas]", "2. Aprobar Ficha Calidad ISO 25010 [📄 ficha_calidad]", "3. Sesión UAT con Cliente", "4. Aprobar Acta Aceptación [📄 acta_aceptacion]"]
    },
    {
      code: "P-MIS-07",
      title: "Órdenes por Hitos (25% / 25% / 50%), Validación Tributaria, Wompi y PUC",
      owner: "DA · HR-FIN · DIR",
      drive: "07_Financiero_y_Facturacion",
      autoDocs: "prestacion_servicios, registro_factura",
      bpmn: "/Base/docs/08-processes/bpmn/P-MIS-07_Facturacion_Hitos_25_25_50_Wompi_y_PUC.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Crear Orden Hito 25/25/50 [📄 prestacion_servicios]", "2. Validar Impuestos en Suite Contable", "3. Recaudo Wompi Exacto SHA-256", "4. Vincular Factura DIAN [📄 registro_factura]"]
    }
  ],
  APOYO: [
    {
      code: "P-APO-01",
      title: "Talento Humano, Contratación, Cesión PI, RBAC Mínimo Privilegio y Retiro",
      owner: "HR-FIN · DO · DIR",
      drive: "09_RRHH_Intern_Hub",
      autoDocs: "contrato_personal, manual_funciones, acta_inicio, evaluacion",
      bpmn: "/Base/docs/08-processes/bpmn/P-APO-01_Talento_Humano_Onboarding_RBAC_y_Offboarding.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Contrato, Cesión PI y Manual [📄 contrato_personal]", "2. Usuario RBAC + Acta Inicio [📄 acta_inicio]", "3. Evaluación Desempeño [📄 evaluacion]", "4. Revocación <4h en Retiro"]
    },
    {
      code: "P-APO-02",
      title: "Compras, Proveedores, Gastos Cloud/Operativos y Tesorería con Control SoD",
      owner: "HR-FIN · DIR · PF",
      drive: "07_Financiero_y_Facturacion",
      autoDocs: "acta_mantenimiento",
      bpmn: "/Base/docs/08-processes/bpmn/P-APO-02_Compras_Proveedores_Gastos_y_Tesoreria_SoD.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Solicitud + RUT Proveedor", "2. Gate ¿Monto > $1M? -> Aprobación DIR", "3. Pago y Asiento Egreso PUC [📄 acta_mantenimiento]"]
    },
    {
      code: "P-APO-03",
      title: "Soporte Postventa SLA (P1–P4), Resolución Técnica y Gobernanza de Productos",
      owner: "DO · CI · DA · Gerencia Técnica",
      drive: "08_Operacion_y_Soporte",
      autoDocs: "registro_soporte, soporte, producto",
      bpmn: "/Base/docs/08-processes/bpmn/P-APO-03_Soporte_Postventa_SLA_y_Gobernanza_Productos.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Ticket Soporte Cliente [📄 registro_soporte]", "2. Ficha Resolución Ingeniería [📄 soporte]", "3. Calidad Producto/Pancha [📄 producto]", "4. Confirmación Comercial Cliente"]
    },
    {
      code: "P-APO-04",
      title: "Protección de Datos Personales, Atención Derechos ARCO e Incidentes (Ley 1581)",
      owner: "DS · HR-FIN · DO",
      drive: "03_Contratacion_y_Habeas_Data",
      autoDocs: "tratamiento_datos, trazabilidad",
      bpmn: "/Base/docs/08-processes/bpmn/P-APO-04_Proteccion_Datos_Habeas_Data_y_ARCO_Ley1581.bpmn",
      doc: "/Base/docs/08-processes/bpmn/00_CATALOGO_MAESTRO_BPMN_2_0.md",
      steps: ["1. Validar Identidad Titular ARCO", "2. Consultar/Rectificar/Suprimir Cloud [📄 tratamiento_datos]", "3. Respuesta <=10/15 días hábiles", "4. Evidencia sin PII [📄 trazabilidad]"]
    }
  ]
};

let bpmnZoomScale = 1;

function renderProcessesV3() {
  const container = document.getElementById("processes-container");
  if (!container) return;
  if (state.activeProcessType === "ORGANIGRAMA") {
    container.innerHTML = `
      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;margin-bottom:0.9rem;">
          <div>
            <h3 style="margin:0;">Organigrama Empresarial Interactivo — 8 Roles Oficiales BPMN</h3>
            <div class="small muted">Haz clic en cualquier cargo para inspeccionar sus procesos BPMN y abrir su ficha.</div>
          </div>
          <a class="btn btn-outline btn-sm" href="/Base/docs/08-processes/bpmn/P-CORE-00_Ciclo_Integral_Expediente_y_Google_Drive.bpmn" download>⬇ Descargar BPMN Maestro XML</a>
        </div>
        <div class="grid-2" style="grid-template-columns:2fr 1fr;">
          <div class="bpmn-stage">
            <div class="org-grid-tree">
              <div class="org-role-card active" data-org-code="DIR"><strong>DIR</strong><div class="small muted">Dirección General (ADMIN)</div></div>
              <div class="org-level-row">
                <div class="org-role-card" data-org-code="DA"><strong>DA</strong><div class="small muted">Director Comercial</div></div>
                <div class="org-role-card" data-org-code="PF"><strong>PF</strong><div class="small muted">Procesos &amp; FinOps</div></div>
                <div class="org-role-card" data-org-code="DS"><strong>DS</strong><div class="small muted">Data Steward</div></div>
              </div>
              <div class="org-level-row">
                <div class="org-role-card" data-org-code="DO"><strong>DO</strong><div class="small muted">DataOps &amp; Cloud</div></div>
                <div class="org-role-card" data-org-code="CI"><strong>CI</strong><div class="small muted">Datos &amp; Software</div></div>
                <div class="org-role-card" data-org-code="BI"><strong>BI</strong><div class="small muted">Analítica BI &amp; IHC</div></div>
                <div class="org-role-card" data-org-code="HR-FIN"><strong>HR-FIN</strong><div class="small muted">Finanzas &amp; Legal</div></div>
              </div>
            </div>
          </div>
          <div class="card" id="org-side-detail" style="margin:0;"></div>
        </div>
      </div>`;
    const showOrgRole = (code) => {
      const r = ROLES_DATA.find((x) => x.code === code) || ROLES_DATA[0];
      container.querySelectorAll(".org-role-card").forEach((c) => c.classList.toggle("active", c.dataset.orgCode === r.code));
      document.getElementById("org-side-detail").innerHTML = `
        <span class="badge badge-dagrobi">${esc(r.code)}</span>
        <h3 style="margin:0.5rem 0 0.25rem;">${esc(r.name)}</h3>
        <div class="small muted" style="margin-bottom:0.6rem;">${esc(r.units)}</div>
        <ul class="small">${r.processes.map((p) => `<li>${esc(p)}</li>`).join("")}</ul>
        <button class="btn btn-primary btn-sm" id="goto-role-bpmn-btn">Ver ficha completa →</button>`;
      document.getElementById("goto-role-bpmn-btn").addEventListener("click", () => {
        state.activeRoleCode = r.code;
        switchView("roles");
      });
    };
    container.querySelectorAll(".org-role-card").forEach((card) => {
      card.addEventListener("click", () => showOrgRole(card.dataset.orgCode));
    });
    showOrgRole("DIR");
    return;
  }

  const list = BPMN_CATALOG_V3[state.activeProcessType] || BPMN_CATALOG_V3.ESTRATEGICO;
  container.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;margin-bottom:0.85rem;">
      <div class="small muted">Mostrando <strong>${list.length} procesos separados</strong> — cada proceso tiene su flujo legible con zoom independiente.</div>
      <div style="display:flex;gap:0.35rem;">
        <button class="btn btn-outline btn-sm" id="bpmn-zoom-out">− Zoom</button>
        <button class="btn btn-outline btn-sm" id="bpmn-zoom-reset">100%</button>
        <button class="btn btn-outline btn-sm" id="bpmn-zoom-in">+ Zoom</button>
      </div>
    </div>
    ${list.map((p) => `
      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;margin-bottom:0.75rem;">
          <div>
            <span class="badge badge-dagrobi">${esc(p.code)}</span>
            <strong style="margin-left:0.4rem;font-size:1rem;">${esc(p.title)}</strong>
            <div class="small muted" style="margin-top:0.2rem;">Roles BPMN: <strong>${esc(p.owner)}</strong> · Carpeta Google Drive: <code>${esc(p.drive || "Expediente")}</code></div>
            ${p.autoDocs ? `<div class="small muted" style="margin-top:0.15rem;">Documentos <code>.docx</code> autogenerados: <code>${esc(p.autoDocs)}</code></div>` : ""}
          </div>
          <div style="display:flex;gap:0.4rem;flex-wrap:wrap;">
            ${p.bpmn ? `<a class="btn btn-primary btn-sm" href="${esc(p.bpmn)}" download>⬇ .BPMN 2.0 XML</a>` : ""}
            <a class="btn btn-outline btn-sm" href="${esc(p.doc)}" target="_blank" rel="noopener">Ficha Maestra MD ↗</a>
          </div>
        </div>
        <div class="bpmn-stage">
          <div class="bpmn-flow-row" style="transform:scale(${bpmnZoomScale})">
            ${p.steps.map((s, i) => `<div class="bpmn-step-card"><span class="badge badge-muted">${esc(p.code)}</span><div style="margin-top:0.4rem;font-weight:600;font-size:0.84rem;">${esc(s)}</div></div>${i < p.steps.length - 1 ? `<span style="font-size:1.25rem;color:var(--primary);font-weight:700;">→</span>` : ""}`).join("")}
          </div>
        </div>
      </div>`).join("")}`;

  const applyZoom = (delta) => {
    bpmnZoomScale = delta === 0 ? 1 : Math.min(1.3, Math.max(0.75, bpmnZoomScale + delta));
    container.querySelectorAll(".bpmn-flow-row").forEach((el) => { el.style.transform = `scale(${bpmnZoomScale})`; });
  };
  document.getElementById("bpmn-zoom-out")?.addEventListener("click", () => applyZoom(-0.1));
  document.getElementById("bpmn-zoom-reset")?.addEventListener("click", () => applyZoom(0));
  document.getElementById("bpmn-zoom-in")?.addEventListener("click", () => applyZoom(0.1));
}

async function loadDashboardDeliverables() {
  const kpiGrid = document.getElementById("dash-kpis-grid");
  const dagWrap = document.getElementById("dash-recent-dag");
  const alertsWrap = document.getElementById("dash-alerts-preview");
  if (!kpiGrid) return;
  const user = state.currentUser;
  if (user) {
    document.getElementById("dash-role-subtitle").textContent =
      `Espacio ${user.role} (${user.area || "Dirección General"}) · Procesos BPMN: ${(user.bpmn_processes || []).join(", ") || "Todos"}`;
  }
  kpiGrid.innerHTML = `<div class="card"><div class="small muted">Cargando KPIs…</div></div>`;
  try {
    const [dashRes, alertRes] = await Promise.all([
      fetch("/admin-api/dashboard/deliverables", { headers: bffHeaders() }),
      fetch("/admin-api/alerts/compliance", { headers: bffHeaders() })
    ]);
    const dash = dashRes.ok ? await dashRes.json() : { summary: {}, recent_dag: [] };
    const alerts = alertRes.ok ? await alertRes.json() : { items: [], count: 0 };
    const s = dash.summary || {};
    document.getElementById("badge-alerts-count").textContent = String(alerts.count || 0);

    kpiGrid.innerHTML = [
      { label: "Avance Entregables", val: `${s.deliverables_progress_pct ?? 0}%` },
      { label: "Tareas Jira DAG (Ing/IHC)", val: String(s.jira_dag_count ?? 0) },
      { label: "CRM Activos (GitHub crm:*)", val: String(s.github_crm_open ?? 0) },
      { label: "Alertas IA (Jira/GitHub)", val: String(alerts.count ?? 0) }
    ].map((k) => `<div class="card" style="margin:0"><div class="small muted">${esc(k.label)}</div><strong class="tech-num" style="font-size:1.5rem;color:var(--primary)">${esc(k.val)}</strong></div>`).join("");

    const recent = dash.recent_dag || [];
    dagWrap.innerHTML = recent.length
      ? `<table><thead><tr><th>Clave</th><th>Entregable</th><th>Estado</th></tr></thead><tbody>${recent.map((r) => `<tr><td class="mono"><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.key)}</a></td><td>${esc(r.summary)}</td><td><span class="badge badge-dagrobi">${esc(r.status)}</span></td></tr>`).join("")}</tbody></table>`
      : `<p class="small muted">Sin entregables recientes en <code>DAG</code> (o Jira sin configurar).</p>`;

    const aItems = alerts.items || [];
    alertsWrap.innerHTML = aItems.length
      ? aItems.slice(0, 5).map((a) => `<div class="callout-gold" style="margin:0 0 0.55rem;"><strong>[${esc(a.source)}] ${esc(a.title)}</strong><div class="small">${esc(a.detail)}</div></div>`).join("")
      : `<p class="small muted">✅ Sin incumplimientos detectados en Jira ni GitHub.</p>`;
  } catch (err) {
    kpiGrid.innerHTML = `<div class="callout-gold">Error cargando dashboard: ${esc(err.message)}</div>`;
  }
}

async function loadLinearIssues() {
  const notice = document.getElementById("linear-notice");
  const container = document.getElementById("linear-issues-container");
  if (!container) return;
  notice.classList.add("hidden");
  container.innerHTML = `<p class="muted">Cargando equipos e issues de Linear…</p>`;
  try {
    const [teamsRes, issuesRes] = await Promise.all([
      fetch("/admin-api/linear/teams", { headers: bffHeaders() }),
      fetch("/admin-api/linear/issues", { headers: bffHeaders() })
    ]);
    if (teamsRes.status === 503 || issuesRes.status === 503) {
      notice.classList.remove("hidden");
      notice.innerHTML = `<strong>Falta configurar <code>LINEAR_API_KEY</code> en <code>portal/bff/.env</code></strong> para operar Linear en vivo.`;
      container.innerHTML = "";
      return;
    }
    const teamsData = await teamsRes.json();
    const issuesData = await issuesRes.json();
    const teams = teamsData.items || [];
    const teamSel = document.getElementById("linear-team-select");
    if (teamSel) {
      teamSel.innerHTML = teams.map((t) => `<option value="${esc(t.id)}">${esc(t.key)} — ${esc(t.name)}</option>`).join("");
    }
    const statesByTeam = new Map(teams.map((t) => [t.id, t.states || []]));
    const items = issuesData.items || [];
    document.getElementById("badge-linear-count").textContent = String(items.length);
    container.innerHTML = items.length
      ? `<div class="card"><table><thead><tr><th>ID</th><th>Equipo</th><th>Título</th><th>Estado</th><th>Responsable</th><th>Acciones</th></tr></thead><tbody>${items.map((it) => {
          const teamStates = statesByTeam.get(it.team_id) || [];
          const stateOptions = teamStates.map((st) => `<option value="${esc(st.id)}" ${st.id === it.state_id ? "selected" : ""}>${esc(st.name)}</option>`).join("");
          return `<tr>
            <td class="mono"><a href="${esc(it.url)}" target="_blank" rel="noopener">${esc(it.identifier)}</a></td>
            <td><span class="badge badge-muted">${esc(it.team_key)}</span></td>
            <td>${esc(it.title)}</td>
            <td>${stateOptions ? `<select class="pill-input" style="padding:0.2rem 0.45rem;font-size:0.78rem;" data-lin-state="${esc(it.id)}">${stateOptions}</select>` : `<span class="badge badge-dagrobi">${esc(it.state)}</span>`}</td>
            <td>${esc(it.assignee)}</td>
            <td><button class="btn btn-outline btn-sm" data-lin-comment="${esc(it.id)}" data-lin-ident="${esc(it.identifier)}">Comentar</button></td>
          </tr>`;
        }).join("")}</tbody></table></div>`
      : `<div class="card"><p class="muted" style="margin:0">No hay issues abiertos en Linear.</p></div>`;

    container.querySelectorAll("[data-lin-state]").forEach((sel) => {
      sel.addEventListener("change", async () => {
        try {
          const r = await fetch(`/admin-api/linear/issues/${encodeURIComponent(sel.dataset.linState)}/state`, {
            method: "PATCH",
            headers: bffHeaders(),
            body: JSON.stringify({ state_id: sel.value })
          });
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          showToast("Estado actualizado en Linear.");
        } catch (err) {
          showToast(`Error cambiando estado: ${err.message}`);
        }
      });
    });

    container.querySelectorAll("[data-lin-comment]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const text = prompt(`Agregar comentario en Linear ${btn.dataset.linIdent}:`);
        if (!text || !text.trim()) return;
        try {
          const r = await fetch(`/admin-api/linear/issues/${encodeURIComponent(btn.dataset.linComment)}/comments`, {
            method: "POST",
            headers: bffHeaders(),
            body: JSON.stringify({ body: text.trim() })
          });
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          showToast(`Comentario publicado en ${btn.dataset.linIdent}.`);
        } catch (err) {
          showToast(`Error comentando en Linear: ${err.message}`);
        }
      });
    });
  } catch (err) {
    container.innerHTML = `<div class="callout-gold">Error consultando Linear: ${esc(err.message)}</div>`;
  }
}

async function loadMetaBusiness() {
  const notice = document.getElementById("meta-notice");
  const kpiGrid = document.getElementById("meta-kpis-grid");
  const postsWrap = document.getElementById("meta-posts-container");
  const campWrap = document.getElementById("meta-campaigns-container");
  if (!kpiGrid) return;
  notice.classList.add("hidden");
  kpiGrid.innerHTML = `<div class="card"><div class="small muted">Conectando con Meta Graph API v21.0…</div></div>`;
  try {
    const res = await fetch("/admin-api/meta/overview", { headers: bffHeaders() });
    if (res.status === 503) {
      notice.classList.remove("hidden");
      notice.innerHTML = `<strong>Meta Business aún no conectado:</strong> agrega <code>META_ACCESS_TOKEN</code> y <code>META_PAGE_ID</code> en <code>portal/bff/.env</code> (opcional: <code>META_AD_ACCOUNT_ID</code> y <code>META_WHATSAPP_PHONE_ID</code>) y haz clic en <strong>Actualizar Meta</strong>.`;
      kpiGrid.innerHTML = "";
      postsWrap.innerHTML = `<p class="small muted">Pendiente de conexión Meta Graph API.</p>`;
      campWrap.innerHTML = `<p class="small muted">Pendiente de conexión Meta Ads.</p>`;
      return;
    }
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    const page = data.page || {};
    const ig = data.instagram;
    const posts = data.posts || [];
    const camps = data.campaigns || [];
    document.getElementById("badge-meta-count").textContent = "ON";

    kpiGrid.innerHTML = [
      { label: `Facebook (${page.name || "Página"})`, val: `${page.followers_count ?? 0} seg.` },
      { label: ig ? `Instagram (@${ig.username})` : "Instagram Business", val: ig ? `${ig.followers_count ?? 0} seg.` : "Sin vincular" },
      { label: "Publicaciones Recientes", val: String(posts.length) },
      { label: "Campañas Meta Ads", val: String(camps.length) }
    ].map((k) => `<div class="card" style="margin:0"><div class="small muted">${esc(k.label)}</div><strong class="tech-num" style="font-size:1.35rem;color:var(--primary)">${esc(k.val)}</strong></div>`).join("");

    postsWrap.innerHTML = posts.length
      ? `<table><thead><tr><th>Fecha</th><th>Contenido</th><th>Enlace</th></tr></thead><tbody>${posts.map((p) => `<tr><td class="mono small">${esc((p.created_time || "").slice(0, 10))}</td><td class="small">${esc((p.message || "").slice(0, 90))}</td><td>${p.permalink_url ? `<a class="small mono" href="${esc(p.permalink_url)}" target="_blank" rel="noopener">Ver ↗</a>` : "—"}</td></tr>`).join("")}</tbody></table>`
      : `<p class="small muted">Sin publicaciones recientes en la página.</p>`;

    campWrap.innerHTML = camps.length
      ? `<table><thead><tr><th>Campaña</th><th>Objetivo</th><th>Estado</th></tr></thead><tbody>${camps.map((c) => `<tr><td>${esc(c.name)}</td><td class="small">${esc(c.objective)}</td><td><span class="badge badge-dagrobi">${esc(c.status)}</span></td></tr>`).join("")}</tbody></table>`
      : `<p class="small muted">Configura <code>META_AD_ACCOUNT_ID</code> en <code>.env</code> para listar tus campañas de Meta Ads.</p>`;
  } catch (err) {
    kpiGrid.innerHTML = `<div class="callout-gold">Error consultando Meta Business: ${esc(err.message)}</div>`;
  }
}

async function loadMailAndAlerts() {
  const statusEl = document.getElementById("mail-provider-status");
  const listEl = document.getElementById("mail-list-container");
  const alertsEl = document.getElementById("alerts-full-container");
  if (!listEl || !alertsEl) return;
  try {
    const [mailRes, alertRes] = await Promise.all([
      fetch("/admin-api/mail/messages", { headers: bffHeaders() }),
      fetch("/admin-api/alerts/compliance", { headers: bffHeaders() })
    ]);
    const mailData = mailRes.ok ? await mailRes.json() : { configured: false, items: [] };
    const alertData = alertRes.ok ? await alertRes.json() : { items: [] };
    statusEl.innerHTML = mailData.configured
      ? `✅ Proveedor SMTP corporativo conectado.`
      : `⏳ Proveedor SMTP pendiente de credenciales en <code>portal/bff/.env</code> (los envíos se guardan como borradores locales seguros).`;
    listEl.innerHTML = (mailData.items || []).length
      ? mailData.items.map((m) => `<div class="card" style="padding:0.75rem;margin:0 0 0.5rem;"><strong>${esc(m.subject)}</strong> <span class="badge badge-muted">${esc(m.status)}</span><div class="small muted">Para: ${esc(m.to)} · ${esc((m.created_at || "").slice(0, 16))}</div></div>`).join("")
      : `<p class="small muted">Sin correos enviados ni borradores aún.</p>`;
    alertsEl.innerHTML = (alertData.items || []).length
      ? alertData.items.map((a) => `<div class="callout-gold" style="margin:0 0 0.6rem;"><strong>[${esc(a.source)} · ${esc(a.bpmn_process)}] ${esc(a.title)}</strong><div class="small" style="margin:0.25rem 0;">${esc(a.detail)}</div>${a.url ? `<a class="small mono" href="${esc(a.url)}" target="_blank" rel="noopener">Abrir incidencia ↗</a>` : ""}</div>`).join("")
      : `<p class="small muted">✅ No hay advertencias de incumplimiento activas en Jira ni GitHub.</p>`;
  } catch (err) {
    alertsEl.innerHTML = `<div class="callout-gold">Error cargando buzón/alertas: ${esc(err.message)}</div>`;
  }
}

function initV3FormsAndPancha() {
  document.getElementById("linear-create-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("/admin-api/linear/issues", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify({
          team_id: document.getElementById("linear-team-select").value,
          title: document.getElementById("linear-title").value.trim(),
          description: document.getElementById("linear-desc").value.trim(),
          priority: Number(document.getElementById("linear-priority").value)
        })
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const created = await res.json();
      e.target.reset();
      document.getElementById("linear-create-card").classList.add("hidden");
      showToast(`Issue Linear ${created.identifier} creado.`);
      loadLinearIssues();
    } catch (err) {
      showToast(`Error creando en Linear: ${err.message}`);
    }
  });

  document.getElementById("meta-post-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("/admin-api/meta/posts", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify({
          message: document.getElementById("meta-post-msg").value.trim(),
          link: document.getElementById("meta-post-link").value.trim()
        })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      e.target.reset();
      showToast(`Publicado en Facebook Page (ID: ${data.id}).`);
      loadMetaBusiness();
    } catch (err) {
      showToast(`Error publicando en Meta: ${err.message}`);
    }
  });

  document.getElementById("meta-wa-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("/admin-api/meta/whatsapp", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify({
          to_phone: document.getElementById("meta-wa-phone").value.trim(),
          text: document.getElementById("meta-wa-text").value.trim()
        })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      e.target.reset();
      showToast(`WhatsApp enviado a ${data.to}.`);
    } catch (err) {
      showToast(`Error enviando WhatsApp: ${err.message}`);
    }
  });

  document.getElementById("mail-send-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("/admin-api/mail/send", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify({
          to_email: document.getElementById("mail-to").value.trim(),
          subject: document.getElementById("mail-subject").value.trim(),
          body: document.getElementById("mail-body").value.trim()
        })
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const sent = await res.json();
      e.target.reset();
      showToast(`Correo procesado (${sent.status}).`);
      loadMailAndAlerts();
    } catch (err) {
      showToast(`Error enviando correo: ${err.message}`);
    }
  });

  // Pancha AI Business Drawer + Persistent History + Clear Chat + HITL Approval
  const PANCHA_HISTORY_KEY = "dagrobi_pancha_history_v3";
  const drawer = document.getElementById("pancha-drawer");
  const msgs = document.getElementById("pancha-messages");
  const welcomeHtml = `<div class="pancha-bubble ai">Hola, soy <strong>Pancha AI Business</strong>. Adjunta cualquier documento (PDF, Word <code>.docx</code>, TXT o MD) con <strong>📎</strong> para rellenar automáticamente plantillas, Cartas de Proyecto o Expedientes Corporativos, o pídeme administrar tareas y módulos con aprobación ISO 42001.</div>`;

  let panchaHistory = [];
  try {
    panchaHistory = JSON.parse(localStorage.getItem(PANCHA_HISTORY_KEY) || "[]");
    if (!Array.isArray(panchaHistory)) panchaHistory = [];
  } catch {
    panchaHistory = [];
  }

  const renderPanchaHistory = () => {
    if (!msgs) return;
    msgs.innerHTML = welcomeHtml;
    for (const turn of panchaHistory) {
      const cls = turn.role === "user" ? "user" : "ai";
      msgs.insertAdjacentHTML("beforeend", `<div class="pancha-bubble ${cls}">${esc(turn.content)}</div>`);
    }
    msgs.scrollTop = msgs.scrollHeight;
  };
  renderPanchaHistory();

  const fileInputChat = document.getElementById("pancha-chat-file");
  const attachBar = document.getElementById("pancha-attach-bar");
  const attachName = document.getElementById("pancha-attach-name");
  const clearChatAttachment = () => {
    if (fileInputChat) fileInputChat.value = "";
    attachBar?.classList.add("hidden");
    if (attachName) attachName.textContent = "";
  };
  document.getElementById("pancha-attach-btn")?.addEventListener("click", () => fileInputChat?.click());
  fileInputChat?.addEventListener("change", () => {
    const f = fileInputChat.files?.[0];
    if (f) {
      if (attachName) attachName.textContent = `📎 ${f.name} (${Math.max(1, Math.round(f.size / 1024))} KB)`;
      attachBar?.classList.remove("hidden");
    } else {
      clearChatAttachment();
    }
  });
  document.getElementById("pancha-attach-remove")?.addEventListener("click", clearChatAttachment);

  async function applyPanchaUiAction(uiAction) {
    if (!uiAction || !uiAction.type) return;
    if (uiAction.type === "open_and_fill_template") {
      switchView("documents");
      await loadDocumentEditorCatalog();
      await openEditableDocument(uiAction.doc_id);
      if (docEditorState.activeDoc) {
        const current = collectDocumentFormState() || docEditorState.activeDoc;
        current.variables = { ...(current.variables || {}), ...(uiAction.variables || {}) };
        docEditorState.activeDoc = current;
        renderDocumentCatalogList();
        renderDocumentEditorForm();
        const notice = document.getElementById("docs-editor-notice");
        if (notice) {
          notice.textContent = `Pancha AI rellenó "${docEditorState.activeDoc.title}" con los datos extraídos de "${uiAction.filename || "documento"}". Revisa y pulsa Guardar o Descargar Word (.docx).`;
          notice.classList.remove("hidden");
        }
      }
    } else if (uiAction.type === "open_and_fill_lead_close") {
      const f = uiAction.fields || {};
      openLeadCloseModal({
        sourceLabel: "PANCHA AI · EXTRACCIÓN DOCUMENTAL",
        company: f.cliente_razon_social || "",
        nit: f.cliente_nit || "",
        rep: f.cliente_representante || "",
        role: f.cliente_cargo || "Representante Legal",
        repDoc: f.cliente_documento_rep || "",
        email: f.cliente_correo || "",
        city: f.cliente_ciudad || "Bogotá D.C.",
        phone: f.cliente_telefono || "",
        dealRef: f.codigo_contable || "",
        unit: /dagrobi/i.test(f.unidad_negocio || "") ? "DagroBI" : "StatsolBI",
        project: f.proyecto_nombre || "",
        duration: f.plazo_semanas || "8 semanas",
        services: f.servicios_codigos || "S6 · Ingeniería de Software a la Medida",
        scope: f.alcance_resumen || "",
        ent1: f.entregable_1 || "",
        ent2: f.entregable_2 || "",
        ent3: f.entregable_3 || "",
        baseCop: Number(String(f.valor_base_cop || "").replace(/[^0-9.]/g, "")) || 4440000,
      });
      if (f.emisor_nombre && document.getElementById("lc-issuer")) document.getElementById("lc-issuer").value = f.emisor_nombre;
      if (f.emisor_nit && document.getElementById("lc-issuer-nit")) document.getElementById("lc-issuer-nit").value = f.emisor_nit;
      if (f.emisor_firmante && document.getElementById("lc-issuer-signer")) document.getElementById("lc-issuer-signer").value = f.emisor_firmante;
      if (f.terceros_referencia && document.getElementById("lc-third-party")) document.getElementById("lc-third-party").value = f.terceros_referencia;
    } else if (uiAction.type === "open_and_fill_corporate_case") {
      document.dispatchEvent(new CustomEvent("corporate-prefill-case", { detail: uiAction.fields || {} }));
    }
  }

  document.getElementById("pancha-fab")?.addEventListener("click", () => {
    drawer?.classList.toggle("hidden");
    if (drawer && !drawer.classList.contains("hidden")) {
      drawer.querySelector("video")?.play().catch(() => {});
      msgs.scrollTop = msgs.scrollHeight;
    }
  });
  document.getElementById("pancha-close-btn")?.addEventListener("click", () => drawer?.classList.add("hidden"));
  document.getElementById("pancha-clear-btn")?.addEventListener("click", () => {
    panchaHistory = [];
    localStorage.removeItem(PANCHA_HISTORY_KEY);
    clearChatAttachment();
    renderPanchaHistory();
    showToast("Chat de Pancha AI borrado.");
  });

  document.getElementById("pancha-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const input = document.getElementById("pancha-input");
    const attachedFile = fileInputChat?.files?.[0] || null;
    const rawText = input.value.trim();
    const text = rawText || (attachedFile ? `Rellena la plantilla correspondiente usando el archivo ${attachedFile.name}` : "");
    if (!text && !attachedFile) return;

    const sendBtn = document.getElementById("pancha-send-btn");
    input.value = "";
    const userLabel = attachedFile ? `📎 [${attachedFile.name}] ${text}` : text;
    msgs.insertAdjacentHTML("beforeend", `<div class="pancha-bubble user">${esc(userLabel)}</div>`);
    msgs.scrollTop = msgs.scrollHeight;
    if (sendBtn) sendBtn.disabled = true;

    try {
      let res;
      if (attachedFile) {
        const consentOk = Boolean(document.getElementById("pancha-chat-consent")?.checked);
        const fd = new FormData();
        fd.append("message", text);
        fd.append("history_json", JSON.stringify(panchaHistory.slice(-10)));
        fd.append("external_processing_confirmed", String(consentOk));
        fd.append("file", attachedFile);
        const headers = bffHeaders();
        delete headers["Content-Type"];
        res = await fetch("/admin-api/pancha/chat-upload", {
          method: "POST",
          headers,
          body: fd,
        });
      } else {
        res = await fetch("/admin-api/pancha/chat", {
          method: "POST",
          headers: bffHeaders(),
          body: JSON.stringify({ message: text, history: panchaHistory.slice(-10) })
        });
      }
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      clearChatAttachment();

      panchaHistory.push({ role: "user", content: userLabel });
      panchaHistory.push({ role: "assistant", content: data.reply || "" });
      panchaHistory = panchaHistory.slice(-24);
      localStorage.setItem(PANCHA_HISTORY_KEY, JSON.stringify(panchaHistory));
      msgs.insertAdjacentHTML("beforeend", `<div class="pancha-bubble ai">${esc(data.reply)}</div>`);

      if (data.ui_action) {
        await applyPanchaUiAction(data.ui_action);
      }

      if (data.requires_approval && data.pending_action) {
        const act = data.pending_action;
        const cardId = `hitl-${act.action_id}`;
        msgs.insertAdjacentHTML(
          "beforeend",
          `<div class="pancha-hitl-card" id="${esc(cardId)}">
            <strong>🔐 Permiso Requerido (ISO 42001)</strong>
            <div style="margin:0.35rem 0;">Acción: <code>${esc(act.action_type)}</code> → <strong>${esc(act.target)}</strong></div>
            <div style="display:flex;gap:0.45rem;margin-top:0.45rem;">
              <button type="button" class="btn btn-primary btn-sm" data-hitl-approve="${esc(act.action_id)}">Aprobar</button>
              <button type="button" class="btn btn-outline btn-sm" data-hitl-reject="${esc(act.action_id)}">Rechazar</button>
            </div>
          </div>`
        );
      }
      msgs.scrollTop = msgs.scrollHeight;
    } catch (err) {
      msgs.insertAdjacentHTML("beforeend", `<div class="pancha-bubble ai">Error: ${esc(err.message)}</div>`);
    } finally {
      if (sendBtn) sendBtn.disabled = false;
    }
  });

  msgs?.addEventListener("click", async (e) => {
    const appBtn = e.target.closest("[data-hitl-approve]");
    const rejBtn = e.target.closest("[data-hitl-reject]");
    if (!appBtn && !rejBtn) return;
    const actionId = appBtn ? appBtn.dataset.hitlApprove : rejBtn.dataset.hitlReject;
    const endpoint = appBtn ? "approve" : "reject";
    const card = document.getElementById(`hitl-${actionId}`);
    try {
      const res = await fetch(`/admin-api/pancha/actions/${encodeURIComponent(actionId)}/${endpoint}`, {
        method: "POST",
        headers: bffHeaders()
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      if (card) {
        card.innerHTML = appBtn
          ? `<strong>✅ Aprobado y ejecutado</strong><div class="small">${esc(JSON.stringify(data.result || {}))}</div>`
          : `<strong>⛔ Acción rechazada</strong><div class="small">Decisión registrada en auditoría ISO 42001.</div>`;
      }
      if (appBtn && (data.action_type === "create_corporate_case" || data.action_type === "generate_corporate_draft")) {
        switchView("corporate");
      }
    } catch (err) {
      if (card) card.innerHTML = `<strong>Error:</strong> ${esc(err.message)}`;
    }
  });
}

/* ==================== DOCUMENT EDITOR MODULE (StatsolBI DOCX) ==================== */
const docEditorState = {
  items: [],
  activeDoc: null,
};

async function loadDocumentEditorCatalog() {
  const listEl = document.getElementById("docs-catalog-list");
  const notice = document.getElementById("docs-editor-notice");
  if (!listEl) return;
  listEl.innerHTML = `<p class="small muted">Cargando documentos editables…</p>`;
  try {
    const res = await fetch("/admin-api/documents", { headers: bffHeaders() });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    docEditorState.items = data.items || [];
    notice?.classList.add("hidden");
    renderDocumentCatalogList();
    if (!docEditorState.activeDoc && docEditorState.items.length) {
      await openEditableDocument(docEditorState.items[0].id);
    }
  } catch (err) {
    if (notice) {
      notice.textContent = `No se pudo cargar el Editor de Documentos: ${err.message}`;
      notice.classList.remove("hidden");
    }
    listEl.innerHTML = `<p class="small muted">Sin conexión con /admin-api/documents.</p>`;
  }
}

function renderDocumentCatalogList() {
  const listEl = document.getElementById("docs-catalog-list");
  const filter = document.getElementById("docs-unit-filter")?.value || "ALL";
  if (!listEl) return;
  const templateSelect = document.getElementById("pancha-doc-template");
  if (templateSelect) {
    const selectedId = docEditorState.activeDoc?.id || templateSelect.value;
    templateSelect.innerHTML = docEditorState.items
      .map((d) => `<option value="${esc(d.id)}">${esc(d.code)} · ${esc(d.title)}</option>`)
      .join("");
    if (docEditorState.items.some((d) => d.id === selectedId)) templateSelect.value = selectedId;
  }
  const filtered = docEditorState.items.filter((d) => filter === "ALL" || d.group === filter);
  if (!filtered.length) {
    listEl.innerHTML = `<p class="small muted">No hay documentos en esta categoría.</p>`;
    return;
  }
  listEl.innerHTML = filtered
    .map((d) => {
      const isActive = docEditorState.activeDoc && docEditorState.activeDoc.id === d.id;
      return `<button type="button" class="doc-list-item ${isActive ? "active" : ""}" data-doc-id="${esc(d.id)}">
        <div class="mono" style="font-size:0.7rem;opacity:0.8;">${esc(d.code)} · v${esc(d.version)}</div>
        <div style="font-weight:700;font-size:0.86rem;margin-top:2px;">${esc(d.title)}</div>
        <div class="small muted" style="font-size:0.74rem;margin-top:2px;">${esc(d.category)}</div>
      </button>`;
    })
    .join("");
  listEl.querySelectorAll("[data-doc-id]").forEach((btn) => {
    btn.addEventListener("click", () => openEditableDocument(btn.dataset.docId));
  });
}

async function openEditableDocument(docId) {
  const ws = document.getElementById("docs-editor-workspace");
  if (!ws) return;
  ws.innerHTML = `<p class="small muted">Cargando documento…</p>`;
  try {
    const res = await fetch(`/admin-api/documents/${encodeURIComponent(docId)}`, { headers: bffHeaders() });
    const doc = await res.json();
    if (!res.ok) throw new Error(doc.detail || `HTTP ${res.status}`);
    docEditorState.activeDoc = doc;
    renderDocumentCatalogList();
    renderDocumentEditorForm();
  } catch (err) {
    ws.innerHTML = `<p class="small" style="color:var(--destructive)">${esc(err.message)}</p>`;
  }
}

const DOC_VAR_META = {
  fecha_emision: { label: "Fecha de Emisión", type: "date", placeholder: "2026-12-29" },
  codigo_contable: { label: "Código Expediente / Referencia", placeholder: "Ej. CRM-4 / CONT-2026-0001" },
  unidad_negocio: { label: "Unidad Ejecutora", placeholder: "StatsolBI / DagroBI" },
  cliente_razon_social: { label: "Razón Social / Nombre del Cliente", placeholder: "Ej. Advanced Gear S.A.S." },
  cliente_nit: { label: "NIT / Cédula del Cliente", placeholder: "Ej. 900.123.456-7" },
  cliente_ciudad: { label: "Ciudad / Domicilio", placeholder: "Ej. Bogotá D.C." },
  cliente_direccion: { label: "Dirección Comercial", placeholder: "Ej. Cra. 7 # 71-21 Bogotá D.C." },
  cliente_representante: { label: "Representante Legal / Patrocinador", placeholder: "Ej. María Gómez" },
  cliente_cargo: { label: "Cargo del Firmante", placeholder: "Ej. Representante Legal" },
  cliente_documento_rep: { label: "Cédula del Representante", placeholder: "Ej. C.C. 80.123.456" },
  cliente_correo: { label: "Correo Oficial (Contratos / ARCO)", type: "email", placeholder: "contacto@cliente.com" },
  cliente_telefono: { label: "Teléfono / WhatsApp", placeholder: "Ej. +57 310 000 0000" },
  proyecto_nombre: { label: "Nombre Oficial del Proyecto", placeholder: "Ej. Plataforma Centralizada ERP & BI" },
  servicios_codigos: { label: "Servicios Contratados", placeholder: "Ej. S6 · Ingeniería de Software" },
  alcance_resumen: { label: "Resumen Ejecutivo del Alcance", placeholder: "Objetivo, módulos e integraciones incluidas" },
  plazo_semanas: { label: "Plazo / Duración", placeholder: "Ej. 8 semanas" },
  valor_servicios_cop: { label: "Valor Base Servicios (COP)", placeholder: "Ej. $4.000.000 COP" },
  descuento_porcentaje: { label: "Descuento Aplicado", placeholder: "Ej. 0% (o 12%..35%)" },
  valor_neto_cop: { label: "Subtotal Base Neta (COP)", placeholder: "Ej. $4.000.000 COP" },
  retefuente_10_cop: { label: "(+) Retención en la Fuente 10%", placeholder: "Ej. $400.000 COP" },
  reteica_1_cop: { label: "(+) ReteICA 1%", placeholder: "Ej. $40.000 COP" },
  impuestos_retenciones_11_cop: { label: "Total Retenciones (+11%)", placeholder: "Ej. $440.000 COP" },
  iva_cop: { label: "(+) IVA Vigente (COP)", placeholder: "Ej. $0 COP (0% No Responsable <= $54M)" },
  valor_total_cop: { label: "Valor Total Facturado (COP)", placeholder: "Ej. $4.440.000 COP" },
  entregable_1: { label: "Entregable Verificable 1", placeholder: "Arquitectura, diseño y especificación" },
  entregable_2: { label: "Entregable Verificable 2", placeholder: "Sistema / modelo implementado y validado UAT" },
  entregable_3: { label: "Entregable Verificable 3", placeholder: "Documentación técnica y transferencia" },
  titular_nombre: { label: "Nombre Completo del Titular (Ley 1581)", placeholder: "Nombre y apellidos" },
  titular_documento: { label: "Cédula / Documento del Titular", placeholder: "Ej. C.C. 1.019.000.000" },
  cedente_nombre: { label: "Nombre del Cedente (Propiedad Intelectual)", placeholder: "Nombre completo" },
  cedente_documento: { label: "Cédula / NIT del Cedente", placeholder: "Ej. C.C. 1.019.000.000" },
  plan_contratado: { label: "Plan SaaS / IA Contratado", placeholder: "Ej. DagroBI SaaS Corporativo + PanchaAI" },
  modificacion_objeto: { label: "Detalle de Modificación (Otrosí)", placeholder: "Alcance, plazo o valor modificado" },
  contador_nombre: { label: "Contador Público (Nombre y T.P.)", placeholder: "Ej. Juan Pérez · T.P. 123456-T" },
  vigencia_fiscal: { label: "Vigencia Fiscal", placeholder: "Ej. Año gravable 2026" },
};

function extractDocVariableNames(doc) {
  const names = [];
  const add = (k) => { if (k && !names.includes(k)) names.push(k); };
  Object.keys(doc.variables || {}).forEach(add);
  const clone = { ...doc, variables: undefined };
  const raw = JSON.stringify(clone);
  for (const m of raw.matchAll(/\{\{([a-zA-Z0-9_]+)\}\}/g)) {
    add(m[1]);
  }
  return names;
}

function interpolateDocText(text, variables) {
  const str = String(text ?? "");
  return str.replace(/\{\{([a-zA-Z0-9_]+)\}\}/g, (match, key) => {
    const val = (variables && variables[key] ? String(variables[key]).trim() : "");
    return val || match;
  });
}

function renderDocTextWithHighlights(text, variables) {
  const resolved = interpolateDocText(text, variables);
  return esc(resolved).replace(
    /\{\{([a-zA-Z0-9_]+)\}\}/g,
    (_, key) => `<mark style="background:#EFEFF1;color:#1C1F26;border:1px solid #D9DBDE;padding:0 4px;border-radius:3px;font-weight:700;">[${esc(DOC_VAR_META[key]?.label || key)}]</mark>`
  );
}

function collectDocumentFormState() {
  const doc = docEditorState.activeDoc;
  if (!doc) return null;
  const origSections = doc.sections || [];
  const sections = [];
  document.querySelectorAll("[data-doc-section-idx]").forEach((card) => {
    const origIdx = Number(card.dataset.docSectionIdx);
    const origSec = origSections[origIdx] || {};
    const heading = card.querySelector(".doc-sec-heading")?.value || "";
    const body = card.querySelector(".doc-sec-body")?.value || "";
    const bulletsRaw = card.querySelector(".doc-sec-bullets")?.value || "";
    const bullets = bulletsRaw
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);
    const entry = { heading, body, bullets };
    if (origSec.table) entry.table = origSec.table;
    if (origSec.callout) entry.callout = origSec.callout;
    sections.push(entry);
  });
  const variables = { ...(doc.variables || {}) };
  document.querySelectorAll("[data-doc-var-key]").forEach((inp) => {
    variables[inp.dataset.docVarKey] = inp.value || "";
  });
  const dateInputVal = document.getElementById("doc-f-date")?.value || "";
  return {
    ...doc,
    code: document.getElementById("doc-f-code")?.value || doc.code,
    title: document.getElementById("doc-f-title")?.value || doc.title,
    subtitle: document.getElementById("doc-f-subtitle")?.value || "",
    version: document.getElementById("doc-f-version")?.value || "2.0",
    date: dateInputVal || (doc.date === "{{fecha_emision}}" ? "{{fecha_emision}}" : doc.date),
    standards: document.getElementById("doc-f-standards")?.value || "",
    include_wompi: Boolean(document.getElementById("doc-f-wompi")?.checked),
    include_signatures: Boolean(document.getElementById("doc-f-sigs")?.checked),
    left_party: document.getElementById("doc-f-left-party")?.value || "POR STATSOLBI & DAGROBI",
    right_party: document.getElementById("doc-f-right-party")?.value || "POR EL CLIENTE",
    variables,
    sections,
  };
}

function renderDocumentLivePreview() {
  const preview = document.getElementById("doc-live-preview");
  const current = collectDocumentFormState();
  if (!preview || !current) return;
  const vars = current.variables || {};
  preview.innerHTML = `
    <div class="doc-preview-sheet">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;border-bottom:1px solid #D9DBDE;padding-bottom:0.75rem;margin-bottom:0.9rem;">
        <div>
          <div style="font-size:0.72rem;font-weight:700;color:#8A919E;letter-spacing:0.06em;">STATSOLBI · ${esc(current.code)} · v${esc(current.version)}</div>
          <h2 style="margin:0.25rem 0 0.2rem;font-size:1.15rem;color:#1C1F26;">${renderDocTextWithHighlights(current.title, vars)}</h2>
          <div style="font-size:0.82rem;color:#565D6B;">${renderDocTextWithHighlights(current.subtitle, vars)}</div>
        </div>
        <div class="small muted" style="text-align:right;">
          <div>NIT 1019606600-1</div>
          <div>${renderDocTextWithHighlights(current.date, vars)}</div>
        </div>
      </div>
      ${(current.sections || [])
        .map(
          (s) => `<div style="margin-bottom:0.85rem;">
            <h4 style="margin:0 0 0.3rem;font-size:0.88rem;color:#1C1F26;border-bottom:1px solid #D9DBDE;padding-bottom:2px;">${renderDocTextWithHighlights(s.heading, vars)}</h4>
            ${s.body ? `<p style="margin:0 0 0.35rem;font-size:0.82rem;white-space:pre-line;color:#1C1F26;">${renderDocTextWithHighlights(s.body, vars)}</p>` : ""}
            ${s.bullets?.length ? `<ul style="margin:0.25rem 0 0.35rem 1.1rem;font-size:0.8rem;color:#565D6B;">${s.bullets.map((b) => `<li>${renderDocTextWithHighlights(b, vars)}</li>`).join("")}</ul>` : ""}
            ${s.table?.headers && s.table?.rows ? `<table style="width:100%;border-collapse:collapse;font-size:0.78rem;margin:0.4rem 0;"><thead><tr>${s.table.headers.map((h) => `<th style="text-align:left;padding:4px 6px;border-bottom:1px solid #CBD5E1;background:#F8FAFC;">${esc(h)}</th>`).join("")}</tr></thead><tbody>${s.table.rows.map((row) => `<tr>${row.map((cell) => `<td style="padding:4px 6px;border-bottom:1px solid #E2E8F0;">${renderDocTextWithHighlights(cell, vars)}</td>`).join("")}</tr>`).join("")}</tbody></table>` : ""}
          </div>`
        )
        .join("")}
      <div style="margin-top:0.85rem;padding-top:0.5rem;border-top:1px solid #D9DBDE;font-size:0.74rem;color:#8A919E;">
        ${current.include_wompi ? "Incluye bloque QR Wompi · " : ""}${current.include_signatures ? `Firmas: ${renderDocTextWithHighlights(current.left_party, vars)} / ${renderDocTextWithHighlights(current.right_party, vars)}` : "Sin bloque de firmas"}
      </div>
    </div>`;
}

function renderDocumentEditorForm() {
  const ws = document.getElementById("docs-editor-workspace");
  const doc = docEditorState.activeDoc;
  if (!ws || !doc) return;
  const varNames = extractDocVariableNames(doc);
  const vars = doc.variables || {};
  const todayIso = new Date().toISOString().slice(0, 10);
  const dateFieldValue = (doc.date && !String(doc.date).includes("{{")) ? doc.date : (vars.fecha_emision || todayIso);

  ws.innerHTML = `
    <div style="background:#F6F7F8;border:1px solid #D9DBDE;border-left:4px solid #1C1F26;border-radius:8px;padding:0.95rem 1rem;margin-bottom:1rem;">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;flex-wrap:wrap;margin-bottom:0.65rem;">
        <div>
          <h3 style="margin:0;font-size:0.96rem;color:#1C1F26;">Variables dinámicas del documento (${varNames.length})</h3>
          <div class="small muted">Completa los datos del cliente o usa <strong>📄 Expediente Cierre de Lead (.ZIP)</strong> arriba para rellenar todo el paquete automáticamente.</div>
        </div>
        <button type="button" id="doc-clear-vars-btn" class="btn btn-outline btn-sm">Limpiar campos (Nuevo cliente)</button>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:0.65rem;">
        ${varNames
          .map((key) => {
            const meta = DOC_VAR_META[key] || { label: key.replace(/_/g, " "), type: "text", placeholder: `Ingresa ${key}` };
            const val = vars[key] ?? (key === "fecha_emision" ? todayIso : "");
            return `<label class="small" style="display:flex;flex-direction:column;gap:0.2rem;font-weight:600;color:#1C1F26;">
              ${esc(meta.label)}
              <input data-doc-var-key="${esc(key)}" type="${meta.type || "text"}" value="${esc(val)}" placeholder="${esc(meta.placeholder || "")}" />
            </label>`;
          })
          .join("")}
      </div>
    </div>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.75rem;margin-bottom:0.85rem;">
      <label class="small">Título Oficial * <input id="doc-f-title" type="text" value="${esc(doc.title)}" /></label>
      <label class="small">Subtítulo <input id="doc-f-subtitle" type="text" value="${esc(doc.subtitle || "")}" /></label>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr 2fr;gap:0.65rem;margin-bottom:0.85rem;">
      <label class="small">Código <input id="doc-f-code" type="text" value="${esc(doc.code || "")}" /></label>
      <label class="small">Versión <input id="doc-f-version" type="text" value="${esc(doc.version || "2.0")}" /></label>
      <label class="small">Fecha <input id="doc-f-date" type="date" value="${esc(dateFieldValue)}" /></label>
      <label class="small">Marco Legal <input id="doc-f-standards" type="text" value="${esc(doc.standards || "")}" /></label>
    </div>
    <div style="display:flex;gap:1.25rem;flex-wrap:wrap;margin-bottom:0.85rem;align-items:center;">
      <label class="small" style="display:flex;align-items:center;gap:0.35rem;"><input id="doc-f-wompi" type="checkbox" ${doc.include_wompi ? "checked" : ""} /> Incluir bloque de pago Wompi QR</label>
      <label class="small" style="display:flex;align-items:center;gap:0.35rem;"><input id="doc-f-sigs" type="checkbox" ${doc.include_signatures ? "checked" : ""} /> Incluir bloque de firmas (Ley 527/1999)</label>
      <input id="doc-f-left-party" type="text" value="${esc(doc.left_party || "POR STATSOLBI & DAGROBI")}" style="max-width:210px;" title="Firma Izquierda" />
      <input id="doc-f-right-party" type="text" value="${esc(doc.right_party || "POR EL CLIENTE")}" style="max-width:210px;" title="Firma Derecha" />
    </div>

    <div style="display:flex;justify-content:space-between;align-items:center;margin:0.75rem 0 0.5rem;">
      <h3 style="margin:0;">Cláusulas y Secciones Legales</h3>
      <button type="button" id="doc-add-section-btn" class="btn btn-outline btn-sm">+ Agregar Sección</button>
    </div>
    <div id="doc-sections-list">
      ${(doc.sections || [])
        .map(
          (sec, idx) => `<div class="doc-section-card" data-doc-section-idx="${idx}">
            <div style="display:flex;justify-content:space-between;gap:0.5rem;margin-bottom:0.45rem;">
              <input class="doc-sec-heading" type="text" value="${esc(sec.heading)}" placeholder="Título de sección / cláusula" style="font-weight:700;flex:1;" />
              <button type="button" class="btn btn-outline btn-sm" data-remove-sec="${idx}">Eliminar</button>
            </div>
            <textarea class="doc-sec-body" rows="4" placeholder="Texto legal de la cláusula…" style="width:100%;margin-bottom:0.4rem;">${esc(sec.body || "")}</textarea>
            <textarea class="doc-sec-bullets" rows="2" placeholder="Viñetas opcionales (una por línea)…" style="width:100%;font-size:0.8rem;">${esc((sec.bullets || []).join("\n"))}</textarea>
            ${sec.table ? `<div class="small muted" style="margin-top:0.35rem;">Tabla estructurada incluida (${sec.table.rows?.length || 0} filas — se rellena automáticamente con los campos de arriba).</div>` : ""}
          </div>`
        )
        .join("")}
    </div>

    <h3 style="margin:1rem 0 0.5rem;">Vista Previa Editorial (StatsolBI)</h3>
    <div id="doc-live-preview"></div>
  `;

  ws.querySelectorAll("input, textarea").forEach((el) => {
    el.addEventListener("input", renderDocumentLivePreview);
    el.addEventListener("change", renderDocumentLivePreview);
  });
  document.getElementById("doc-clear-vars-btn")?.addEventListener("click", () => {
    ws.querySelectorAll("[data-doc-var-key]").forEach((inp) => {
      inp.value = inp.dataset.docVarKey === "fecha_emision" ? todayIso : "";
    });
    renderDocumentLivePreview();
    showToast("Campos limpiados para un nuevo cliente.");
  });
  ws.querySelectorAll("[data-remove-sec]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const updated = collectDocumentFormState();
      updated.sections.splice(Number(btn.dataset.removeSec), 1);
      docEditorState.activeDoc = updated;
      renderDocumentEditorForm();
    });
  });
  document.getElementById("doc-add-section-btn")?.addEventListener("click", () => {
    const updated = collectDocumentFormState();
    updated.sections.push({ heading: "NUEVA CLÁUSULA", body: "", bullets: [] });
    docEditorState.activeDoc = updated;
    renderDocumentEditorForm();
  });

  renderDocumentLivePreview();
}

async function fillDocumentWithPancha(e) {
  e.preventDefault();
  const status = document.getElementById("pancha-doc-fill-status");
  const button = document.getElementById("pancha-doc-fill-btn");
  const fileInput = document.getElementById("pancha-doc-file");
  const file = fileInput?.files?.[0];
  const docId = document.getElementById("pancha-doc-template")?.value;
  if (!file || !docId) return;
  if (file.size > 10 * 1024 * 1024) {
    status.textContent = "El archivo supera el límite de 10 MB.";
    return;
  }

  button.disabled = true;
  button.textContent = "Analizando documento…";
  status.textContent = "Extrayendo datos para completar la plantilla…";
  try {
    const formData = new FormData();
    formData.append("doc_id", docId);
    formData.append("instructions", document.getElementById("pancha-doc-instructions").value.trim());
    formData.append("external_processing_confirmed", String(document.getElementById("pancha-doc-consent").checked));
    formData.append("file", file);
    const headers = bffHeaders();
    delete headers["Content-Type"];
    const res = await fetch("/admin-api/pancha/fill-document", {
      method: "POST",
      headers,
      body: formData,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);

    if (docEditorState.activeDoc?.id !== data.doc_id) {
      await openEditableDocument(data.doc_id);
      if (docEditorState.activeDoc?.id !== data.doc_id) throw new Error("No se pudo abrir la plantilla seleccionada.");
    }
    const current = collectDocumentFormState() || docEditorState.activeDoc;
    current.variables = { ...(current.variables || {}), ...data.variables };
    docEditorState.activeDoc = current;
    renderDocumentCatalogList();
    renderDocumentEditorForm();

    const missing = data.unfilled || [];
    status.textContent = missing.length
      ? `Borrador listo. Revisa el documento; ${missing.length} campo(s) siguen sin datos en la fuente.`
      : "Borrador listo. Revisa los datos antes de guardar o exportar.";
    const notice = document.getElementById("docs-editor-notice");
    notice.textContent = `Pancha rellenó un borrador usando “${data.filename}”. Revisa la vista previa y completa los campos pendientes antes de guardar.`;
    notice.classList.remove("hidden");
    fileInput.value = "";
    document.getElementById("pancha-doc-instructions").value = "";
    document.getElementById("pancha-doc-consent").checked = false;
  } catch (err) {
    status.textContent = `No se pudo rellenar la plantilla: ${err.message}`;
  } finally {
    button.disabled = false;
    button.textContent = "Rellenar plantilla";
  }
}

async function saveActiveDocument() {
  const payload = collectDocumentFormState();
  if (!payload) return showToast("Selecciona un documento primero.");
  try {
    const res = await fetch(`/admin-api/documents/${encodeURIComponent(payload.id)}`, {
      method: "PUT",
      headers: bffHeaders(),
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    docEditorState.activeDoc = data;
    showToast(`Documento ${data.code} guardado correctamente.`);
    await loadDocumentEditorCatalog();
  } catch (err) {
    showToast(`Error al guardar: ${err.message}`);
  }
}

async function exportActiveDocumentDocx() {
  const payload = collectDocumentFormState();
  if (!payload) return showToast("Selecciona un documento primero.");
  try {
    // Save latest edits first if user has edit role, then download rendered .docx
    await fetch(`/admin-api/documents/${encodeURIComponent(payload.id)}`, {
      method: "PUT",
      headers: bffHeaders(),
      body: JSON.stringify(payload),
    });
    const res = await fetch(`/admin-api/documents/${encodeURIComponent(payload.id)}/export-docx`, {
      method: "POST",
      headers: bffHeaders(),
    });
    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || `HTTP ${res.status}`);
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${payload.code || payload.id}_StatsolBI.docx`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    showToast(`Word profesional descargado: ${a.download}`);
  } catch (err) {
    showToast(`Error al exportar .docx: ${err.message}`);
  }
}

/* ==================== LEAD CLOSING FORMAL EXPEDIENTE GENERATOR (CARTA DE PROYECTO + LEGAL SUITE) ==================== */
const LEAD_CLOSE_BUNDLE_DOCS = [
  { id: "carta-proyecto", title: "1. Carta de Proyecto / Project Charter (PDCO)", checked: true },
  { id: "contrato-b2b", title: "2. Contrato Marco Servicios B2B (15 Cláusulas)", checked: true },
  { id: "orden-servicio-sow", title: "3. Orden de Servicio Específica (SOW)", checked: true },
  { id: "propuesta-comercial", title: "4. Propuesta Comercial y Oferta Aprobada", checked: true },
  { id: "nda-mutuo", title: "5. Acuerdo Mutuo Confidencialidad (NDA)", checked: true },
  { id: "dpa-ley-1581", title: "6. Contrato Transmisión Datos (DPA Ley 1581)", checked: true },
  { id: "autorizacion-datos", title: "7. Autorización Tratamiento Datos (Ley 1581)", checked: true },
  { id: "politica-ley-1581", title: "8. Política Habeas Data y Derechos ARCO", checked: true },
  { id: "sla-tecnico", title: "9. Anexo Técnico SLA (99,5% y DRP)", checked: true },
  { id: "acta-entrega", title: "10. Formato Acta de Entrega y Aceptación", checked: true },
  { id: "contrato-saas-ia", title: "11. Contrato Suscripción SaaS & PanchaAI", checked: false },
  { id: "terminos-ia", title: "12. Términos de Uso y Política IA (ISO 42001)", checked: false },
];

const leadCloseModalState = {
  jiraKey: "",
  crmIssueNumber: null,
};

function formatCopUi(num) {
  const n = Math.round(Number(num) || 0);
  return `$${n.toLocaleString("es-CO")} COP`;
}

function parseDealSummaryFields(rawTitle = "", rawBody = "") {
  let clean = String(rawTitle || "").trim();
  const unit = /DAGROBI/i.test(clean) && !/STATSOLBI/i.test(clean) ? "DagroBI" : "StatsolBI";
  clean = clean.replace(/^(\[[A-Z0-9_-]+\]\s*)+/i, "").trim();
  let company = clean;
  let services = "S6 · Ingeniería de Software a la Medida";
  const parts = clean.split(/\s+[—–-]\s+|\s+:\s+/);
  if (parts.length >= 2) {
    company = parts[0].trim();
    services = parts.slice(1).join(" — ").trim();
  }
  const bodyStr = String(rawBody || "");
  const moneyMatch = bodyStr.match(/\$\s*([0-9][0-9.,]{4,})/);
  const parsedAmount = moneyMatch ? Number(moneyMatch[1].replace(/[.,]/g, "")) : 4440000;
  const emailMatch = bodyStr.match(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i);
  const nitMatch = bodyStr.match(/NIT[:\s]+([0-9.-]{6,15})/i);
  return {
    unit,
    company: company || "Cliente Corporativo B2B",
    services: services || "S6 · Ingeniería de Software a la Medida",
    project: `${company || "Proyecto"} — ${services || "Implementación B2B"}`,
    baseCop: parsedAmount > 0 ? parsedAmount : 4440000,
    email: emailMatch ? emailMatch[0] : "",
    nit: nitMatch ? nitMatch[1] : "",
    scope: bodyStr.slice(0, 900).trim(),
  };
}

function openLeadCloseModalFromCrmIssue(issue) {
  const parsed = parseDealSummaryFields(issue.title, issue.body || "");
  openLeadCloseModal({
    sourceLabel: `CRM GITHUB · #${issue.number}`,
    crmIssueNumber: issue.number,
    jiraKey: "",
    dealRef: `CRM-GH-${issue.number}`,
    ...parsed,
  });
}

function openLeadCloseModalFromJiraIssue(issue) {
  const parsed = parseDealSummaryFields(issue.summary, issue.description || "");
  openLeadCloseModal({
    sourceLabel: `JIRA VENTAS · ${issue.key}`,
    jiraKey: issue.key,
    crmIssueNumber: null,
    dealRef: issue.key,
    ...parsed,
  });
}

function renderLeadCloseChecklist() {
  const wrap = document.getElementById("lc-docs-checklist");
  if (!wrap) return;
  wrap.innerHTML = LEAD_CLOSE_BUNDLE_DOCS.map(
    (d) => `<div class="lead-close-doc-row">
      <label>
        <input type="checkbox" data-lc-doc-check="${esc(d.id)}" ${d.checked ? "checked" : ""} />
        <span>${esc(d.title)}</span>
      </label>
      <button type="button" class="btn btn-outline btn-sm" data-lc-single-docx="${esc(d.id)}" title="Descargar solo este Word (.docx)">⬇ .docx</button>
    </div>`
  ).join("");
  wrap.querySelectorAll("[data-lc-single-docx]").forEach((btn) => {
    btn.addEventListener("click", () => downloadSingleLeadDocx(btn.dataset.lcSingleDocx, btn));
  });
}

function updateLeadCloseTaxSummary() {
  const bar = document.getElementById("lc-tax-summary");
  if (!bar) return;
  const base = Math.max(0, Number(document.getElementById("lc-base-cop")?.value) || 0);
  const disc = Math.min(35, Math.max(0, Number(document.getElementById("lc-discount")?.value) || 0));
  const neto = Math.round(base * (1 - disc / 100));
  bar.textContent = "Base comercial: " + formatCopUi(neto) + " · Impuestos pendientes de validación por Finanzas.";
}

function openLeadCloseModal(prefill = {}) {
  const overlay = document.getElementById("lead-close-overlay");
  if (!overlay) return;
  leadCloseModalState.jiraKey = prefill.jiraKey || "";
  leadCloseModalState.crmIssueNumber = prefill.crmIssueNumber || null;

  const todayIso = new Date().toISOString().slice(0, 10);
  document.getElementById("lc-source-badge").textContent = prefill.sourceLabel || "EXPEDIENTE B2B";
  document.getElementById("lc-company").value = prefill.company || "";
  document.getElementById("lc-nit").value = prefill.nit || "";
  document.getElementById("lc-rep").value = prefill.rep || "";
  document.getElementById("lc-role").value = prefill.role || "Representante Legal";
  document.getElementById("lc-rep-doc").value = prefill.repDoc || "";
  document.getElementById("lc-email").value = prefill.email || "";
  document.getElementById("lc-city").value = prefill.city || "Bogotá D.C.";
  document.getElementById("lc-phone").value = prefill.phone || "";
  document.getElementById("lc-ref").value = prefill.dealRef || "";
  document.getElementById("lc-unit").value = prefill.unit || "StatsolBI";
  document.getElementById("lc-project").value = prefill.project || "";
  document.getElementById("lc-duration").value = prefill.duration || "8 semanas";
  document.getElementById("lc-services").value = prefill.services || "S6 · Ingeniería de Software a la Medida";
  document.getElementById("lc-date").value = prefill.date || todayIso;
  document.getElementById("lc-scope").value = prefill.scope || "";
  document.getElementById("lc-ent1").value = prefill.ent1 || "";
  document.getElementById("lc-ent2").value = prefill.ent2 || "";
  document.getElementById("lc-ent3").value = prefill.ent3 || "";
  document.getElementById("lc-base-cop").value = String(prefill.baseCop ?? 4440000);
  document.getElementById("lc-discount").value = String(prefill.discount ?? 0);
  if (document.getElementById("lc-iva-exceeded")) document.getElementById("lc-iva-exceeded").checked = false;
  document.getElementById("lc-status-msg").textContent = "";

  renderLeadCloseChecklist();
  updateLeadCloseTaxSummary();
  overlay.classList.remove("hidden");
}

function closeLeadCloseModal() {
  document.getElementById("lead-close-overlay")?.classList.add("hidden");
}

function collectLeadClosePayload() {
  const checkedDocs = [];
  document.querySelectorAll("[data-lc-doc-check]").forEach((cb) => {
    if (cb.checked) checkedDocs.push(cb.dataset.lcDocCheck);
  });
  const phoneField = document.getElementById("lc-phone")?.value.trim() || "";
  return {
    fecha_emision: document.getElementById("lc-date")?.value || "",
    codigo_contable: document.getElementById("lc-ref")?.value.trim() || "",
    deal_ref: document.getElementById("lc-ref")?.value.trim() || "",
    unidad_negocio: document.getElementById("lc-unit")?.value || "StatsolBI",
    emisor_nombre: document.getElementById("lc-issuer")?.value.trim() || "",
    emisor_nit: document.getElementById("lc-issuer-nit")?.value.trim() || "",
    emisor_firmante: document.getElementById("lc-issuer-signer")?.value.trim() || "",
    terceros_referencia: document.getElementById("lc-third-party")?.value.trim() || "",
    cliente_razon_social: document.getElementById("lc-company")?.value.trim() || "",
    cliente_nit: document.getElementById("lc-nit")?.value.trim() || "",
    cliente_ciudad: document.getElementById("lc-city")?.value.trim() || "Bogotá D.C.",
    cliente_direccion: phoneField,
    cliente_representante: document.getElementById("lc-rep")?.value.trim() || "",
    cliente_cargo: document.getElementById("lc-role")?.value.trim() || "Representante Legal",
    cliente_documento_rep: document.getElementById("lc-rep-doc")?.value.trim() || "",
    cliente_correo: document.getElementById("lc-email")?.value.trim() || "",
    cliente_telefono: phoneField,
    proyecto_nombre: document.getElementById("lc-project")?.value.trim() || "",
    servicios_codigos: document.getElementById("lc-services")?.value.trim() || "",
    alcance_resumen: document.getElementById("lc-scope")?.value.trim() || "",
    plazo_semanas: document.getElementById("lc-duration")?.value.trim() || "8 semanas",
    valor_base_cop: Number(document.getElementById("lc-base-cop")?.value) || 0,
    descuento_pct: Number(document.getElementById("lc-discount")?.value) || 0,
    excede_umbral_iva_54m: Boolean(document.getElementById("lc-iva-exceeded")?.checked),
    entregable_1: document.getElementById("lc-ent1")?.value.trim() || "",
    entregable_2: document.getElementById("lc-ent2")?.value.trim() || "",
    entregable_3: document.getElementById("lc-ent3")?.value.trim() || "",
    doc_ids: checkedDocs,
    persist_to_editor: true,
  };
}

async function downloadSingleLeadDocx(docId, triggerBtn) {
  const payload = collectLeadClosePayload();
  if (!payload.cliente_razon_social) {
    showToast("Ingresa la Razón Social del Cliente antes de generar el documento.");
    document.getElementById("lc-company")?.focus();
    return;
  }
  const statusEl = document.getElementById("lc-status-msg");
  const prevLabel = triggerBtn ? triggerBtn.textContent : "";
  if (triggerBtn) {
    triggerBtn.disabled = true;
    triggerBtn.textContent = "…";
  }
  if (statusEl) statusEl.textContent = `Generando Word (.docx) formal: ${docId}…`;
  try {
    const res = await fetch(`/admin-api/documents/${encodeURIComponent(docId)}/render-lead-docx`, {
      method: "POST",
      headers: bffHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || `HTTP ${res.status}`);
    }
    const disp = res.headers.get("Content-Disposition") || "";
    const fnameMatch = disp.match(/filename="([^"]+)"/);
    const filename = fnameMatch ? fnameMatch[1] : `${docId}_StatsolBI.docx`;
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    if (statusEl) statusEl.textContent = `✅ Documento descargado: ${filename} (también pre-cargado en el Editor).`;
    showToast(`Word formal descargado: ${filename}`);
  } catch (err) {
    if (statusEl) statusEl.textContent = `Error: ${err.message}`;
    showToast(`Error generando ${docId}: ${err.message}`);
  } finally {
    if (triggerBtn) {
      triggerBtn.disabled = false;
      triggerBtn.textContent = prevLabel;
    }
  }
}

function initLeadCloseFormalWorkflow() {
  document.getElementById("lc-close-btn")?.addEventListener("click", closeLeadCloseModal);
  document.getElementById("lead-close-overlay")?.addEventListener("click", (e) => {
    if (e.target.id === "lead-close-overlay") closeLeadCloseModal();
  });

  ["crm-open-close-modal-btn", "jira-sales-open-close-modal-btn", "docs-open-close-modal-btn"].forEach((id) => {
    document.getElementById(id)?.addEventListener("click", () => {
      const firstSalesDeal = (state.jiraSalesIssues || [])[0];
      if (firstSalesDeal) {
        openLeadCloseModalFromJiraIssue(firstSalesDeal);
      } else {
        openLeadCloseModal({ sourceLabel: "EXPEDIENTE DIRECTO B2B" });
      }
    });
  });

  ["lc-base-cop", "lc-discount", "lc-iva-exceeded"].forEach((id) => {
    const el = document.getElementById(id);
    el?.addEventListener("input", updateLeadCloseTaxSummary);
    el?.addEventListener("change", updateLeadCloseTaxSummary);
  });

  document.getElementById("lc-pancha-fill-btn")?.addEventListener("click", async () => {
    const file = document.getElementById("lc-pancha-file")?.files?.[0];
    const consent = Boolean(document.getElementById("lc-pancha-consent")?.checked);
    const status = document.getElementById("lc-pancha-status");
    const btn = document.getElementById("lc-pancha-fill-btn");
    if (!file) {
      if (status) status.textContent = "Selecciona un archivo PDF, DOCX, TXT o MD.";
      return;
    }
    if (!consent) {
      if (status) status.textContent = "Marca la casilla de autorización para procesar con Gemini.";
      return;
    }
    if (btn) btn.disabled = true;
    if (status) status.textContent = "Pancha AI está extrayendo todos los campos…";
    try {
      const fd = new FormData();
      fd.append("target_mode", "lead_close");
      fd.append("external_processing_confirmed", "true");
      fd.append("file", file);
      const headers = bffHeaders();
      delete headers["Content-Type"];
      const res = await fetch("/admin-api/pancha/fill-corporate-fields", {
        method: "POST",
        headers,
        body: fd,
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      const f = data.fields || {};
      const mapIds = {
        cliente_razon_social: "lc-company",
        cliente_nit: "lc-nit",
        cliente_representante: "lc-rep",
        cliente_cargo: "lc-role",
        cliente_documento_rep: "lc-rep-doc",
        cliente_correo: "lc-email",
        cliente_ciudad: "lc-city",
        cliente_telefono: "lc-phone",
        emisor_nombre: "lc-issuer",
        emisor_nit: "lc-issuer-nit",
        emisor_firmante: "lc-issuer-signer",
        terceros_referencia: "lc-third-party",
        codigo_contable: "lc-ref",
        proyecto_nombre: "lc-project",
        plazo_semanas: "lc-duration",
        servicios_codigos: "lc-services",
        alcance_resumen: "lc-scope",
        entregable_1: "lc-ent1",
        entregable_2: "lc-ent2",
        entregable_3: "lc-ent3",
      };
      for (const [k, domId] of Object.entries(mapIds)) {
        if (f[k] && document.getElementById(domId)) {
          document.getElementById(domId).value = f[k];
        }
      }
      if (f.unidad_negocio && document.getElementById("lc-unit")) {
        document.getElementById("lc-unit").value = /dagrobi/i.test(f.unidad_negocio) ? "DagroBI" : "StatsolBI";
      }
      if (f.valor_base_cop && document.getElementById("lc-base-cop")) {
        const cleanVal = String(f.valor_base_cop).replace(/[^0-9.]/g, "");
        if (cleanVal) document.getElementById("lc-base-cop").value = cleanVal;
      }
      updateLeadCloseTaxSummary();
      if (status) status.textContent = `✅ ${Object.keys(f).length} campo(s) rellenados desde ${data.filename}.`;
    } catch (err) {
      if (status) status.textContent = `Error: ${err.message}`;
    } finally {
      if (btn) btn.disabled = false;
    }
  });

  document.getElementById("lc-open-charter-editor-btn")?.addEventListener("click", async () => {
    const payload = collectLeadClosePayload();
    if (payload.cliente_razon_social) {
      try {
        await fetch("/admin-api/documents/carta-proyecto/render-lead-docx", {
          method: "POST",
          headers: bffHeaders(),
          body: JSON.stringify(payload),
        });
      } catch {
        // Proceed to editor even if pre-save skipped
      }
    }
    closeLeadCloseModal();
    switchView("documents");
    await loadDocumentEditorCatalog();
    await openEditableDocument("carta-proyecto");
    showToast("Carta de Proyecto cargada en el Editor de Documentos.");
  });

  document.getElementById("lc-goto-billing-btn")?.addEventListener("click", () => {
    const payload = collectLeadClosePayload();
    const unit = /DAGROBI/i.test(payload.unidad_negocio) && !/STATSOLBI/i.test(payload.unidad_negocio) ? "DAGROBI" : "STATSOLBI";
    closeLeadCloseModal();
    switchView("accounting");
    const iframe = document.getElementById("accounting-iframe");
    setTimeout(() => {
      try {
        iframe.contentWindow.postMessage(
          {
            type: "DAGROBI_PREFILL_INVOICE",
            dealNumber: payload.codigo_contable || "CIERRE",
            title: `${payload.cliente_razon_social} — ${payload.servicios_codigos}`,
            unit,
          },
          window.location.origin
        );
      } catch {
        // Ignore if iframe booting
      }
    }, 450);
  });

  document.getElementById("lead-close-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = collectLeadClosePayload();
    if (!payload.doc_ids.length) {
      showToast("Selecciona al menos un documento formal para generar.");
      return;
    }
    const submitBtn = document.getElementById("lc-generate-zip-btn");
    const statusEl = document.getElementById("lc-status-msg");
    if (submitBtn) submitBtn.disabled = true;
    if (statusEl) statusEl.textContent = `Generando ${payload.doc_ids.length} documentos Word (.docx) + manifiesto SHA-256…`;
    try {
      const res = await fetch("/admin-api/documents/lead-close-package", {
        method: "POST",
        headers: bffHeaders(),
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `HTTP ${res.status}`);
      }
      const expId = res.headers.get("X-Expediente-Id") || "EXP-2026";
      const docsCount = res.headers.get("X-Documents-Count") || String(payload.doc_ids.length);
      const disp = res.headers.get("Content-Disposition") || "";
      const fnameMatch = disp.match(/filename="([^"]+)"/);
      const zipName = fnameMatch ? fnameMatch[1] : `Expediente_${expId}_StatsolBI.zip`;
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = zipName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      if (leadCloseModalState.jiraKey && state.bffStatus.jiraConfigured) {
        fetch(`/admin-api/jira/issues/${encodeURIComponent(leadCloseModalState.jiraKey)}/comments`, {
          method: "POST",
          headers: bffHeaders(),
          body: JSON.stringify({
            text: `[EXPEDIENTE FORMAL EMITIDO: ${expId}] Se generaron ${docsCount} documentos Word (.docx) oficiales (incluyendo Carta de Proyecto, Contrato B2B, SOW, NDA y Ley 1581 Habeas Data) para ${payload.cliente_razon_social} (${payload.proyecto_nombre}).`,
          }),
        }).catch(() => {});
      }

      if (statusEl) {
        statusEl.textContent = `✅ Expediente ${expId} descargado (${docsCount} archivos Word .docx + manifiesto SHA-256) y sincronizado con el Editor de Documentos.`;
      }
      showToast(`✅ Expediente ${expId} (${docsCount} Word .docx) descargado.`);
      if (docEditorState.items.length) {
        loadDocumentEditorCatalog();
      }
    } catch (err) {
      if (statusEl) statusEl.textContent = `Error generando expediente: ${err.message}`;
      showToast(`Error generando expediente: ${err.message}`);
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  });
}

initLeadCloseFormalWorkflow();
boot();
