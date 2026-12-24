/* ==========================================================================
   DagroBI & StatsFirmCo — Unified Hub Controller (Lovable UI + Live BFF)
   Connects: Accounting (Same-Origin), GitHub CRM (/admin-api/crm),
   Jira Cloud (/admin-api/jira), Governance, BPMN, Policies, Agents & Ctrl+K
   ========================================================================== */

mermaid.initialize({
  startOnLoad: false,
  theme: "base",
  themeVariables: {
    primaryColor: "#E4F4EB",
    primaryTextColor: "#0C2419",
    primaryBorderColor: "#1B6E41",
    lineColor: "#0D7A71",
    secondaryColor: "#FBF5E4",
    tertiaryColor: "#EDF3EF"
  }
});

const LINKS_DATA = [
  { title: "Sitio Web DagroBI", unit: "DAGROBI", access: "Público", url: "https://dagrobi.com", desc: "Portal corporativo, propuesta agroindustrial y captura de leads B2B." },
  { title: "Sitio Web StatsFirmCo", unit: "STATSFIRMCO", access: "Público", url: "https://dagrobi.com/statsfirmco", desc: "Subempresa de consultoría en procesos BPMN, ciencia de datos, FinOps y software." },
  { title: "Plataforma AgroStats", unit: "DAGROBI", access: "Según cuenta", url: "https://dagrobi.com/agrostats", desc: "Suite analítica nacional de precios mayoristas, abastecimiento, clima e insumos." },
  { title: "CRM Comercial (GitHub Issues)", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues", desc: "Fuente del módulo CRM en Vivo: Cuentas B2B, Deals, Actividades y Soporte." },
  { title: "Crear Registro en CRM (GitHub)", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness/issues/new/choose", desc: "Formularios YAML estructurados (también operables desde CRM en Vivo)." },
  { title: "Jira Cloud (Proyecto CRM)", unit: "BOTH", access: "Privado Atlassian", url: "https://dagrobi.atlassian.net", desc: "Entregas técnicas, sprints S1–S6 y soporte (también operable desde Jira en Vivo)." },
  { title: "Suite Contable y Facturación", unit: "BOTH", access: "Login PBKDF2", url: "https://adansanchezc1-spec.github.io/dagrobi-accounting/", desc: "Facturación [DAGROBI]/[STATSFIRMCO], S1–S6 y PUC (embebida también en este portal)." },
  { title: "Visor de 58 Diagramas Mermaid", unit: "BOTH", access: "Interno Repo", url: "../Base/visor-diagramas-mermaid.html", desc: "Atlas arquitectónico completo de DagroBI v3.2.0 (C4, UML, ER, BPMN)." },
  { title: "Repo Privado Corporativo", unit: "BOTH", access: "Privado GitHub", url: "https://github.com/adansanchezc1-spec/dagrobi_bussiness", desc: "Fuente única de políticas, BPMN, agentes, precios y documentación legal." }
];

const ROLES_DATA = [
  { code: "DIR", name: "Director General (CEO)", units: "DagroBI + StatsFirmCo", processes: ["P-EST-01 Planeación y Presupuesto", "P-EST-02 Riesgos y Legal", "Aprobación gastos > $1M y descuentos"], policies: ["POL-01", "POL-04", "POL-06", "POL-08"], file: "Base/docs/08-processes/roles/DIR-director-general.md", agentFile: "agents/01-DIR-director-general.md", mermaid: `flowchart LR\n  S(("Mensual / Escalamiento")) --> A["Revisar P&G [DAGROBI] vs [STATSFIRMCO]"]\n  A --> B["Revisar CRM y Jira"]\n  B --> C{"¿Aprobación?"}\n  C -->|"Gasto >$1M / Descuento"| D["Validar margen + SoD -> Aprobar"]\n  C -->|"Riesgo Legal"| E["Plan correctivo DO / HR-FIN"]` },
  { code: "DA", name: "Director Comercial (Account Owner)", units: "DagroBI + StatsFirmCo", processes: ["P-MIS-01 Captación, BANT y Cierre CRM", "Apoyo a Cobro y Postventa"], policies: ["POL-02", "POL-03", "POL-04", "POL-08"], file: "Base/docs/08-processes/roles/DA-director-comercial.md", agentFile: "agents/02-DA-director-comercial.md", mermaid: `flowchart LR\n  S(("Lead B2B")) --> A["Crear [DEAL] CRM (<4h)"]\n  A --> B["BANT + Demo + Cotizar S1–S6"]\n  B --> C{"¿Ganado?"}\n  C -->|"No"| D["stage:lost + motivo"]\n  C -->|"Sí"| E["Checklist Legal + sync:jira -> HR-FIN Factura"]` },
  { code: "PF", name: "Consultor Senior Procesos BPMN y FinOps", units: "[STATSFIRMCO] S1 y S5", processes: ["P-MIS-02 S1 BPMN y S5 FinOps", "P-MIS-03 Fase PLAN S6"], policies: ["POL-05", "POL-08"], file: "Base/docs/08-processes/roles/PF-procesos-y-finops.md", agentFile: "agents/03-PF-procesos-y-finops.md", mermaid: `flowchart LR\n  S(("Jira CRM-XX")) --> A["Levantar AS-IS y costos reales"]\n  A --> B["Modelar TO-BE BPMN 2.0 + RACI"]\n  B --> C{"¿ISO 9001 OK?"}\n  C -->|"No"| B\n  C -->|"Sí"| D["Entregar roadmap y cerrar Jira"]` },
  { code: "DS", name: "Product Owner de Datos / Chief Data Steward", units: "DagroBI + [STATSFIRMCO] S4", processes: ["P-MIS-02 Curaduría DAMA S4", "P-APO-04 Ley 1581 (ARCO)"], policies: ["POL-02", "POL-05", "POL-07"], file: "Base/docs/08-processes/roles/DS-product-owner-datos.md", agentFile: "agents/04-DS-product-owner-datos.md", mermaid: `flowchart LR\n  S(("Dataset / ARCO")) --> A["Auditar fuente y nulos (DAMA)"]\n  A --> B{"¿PII o baja calidad?"}\n  B -->|"Sí"| C["Anonimizar (Ley 1581) / Curar"]\n  B -->|"No"| D["Certificar Capa Gold"]\n  C --> D` },
  { code: "DO", name: "Ingeniero Líder DataOps y Plataforma", units: "DagroBI + [STATSFIRMCO] S6", processes: ["P-MIS-03 Ingeniería S6", "P-APO-01 Accesos (<4h)", "P-APO-03 Soporte/Despliegues"], policies: ["POL-01", "POL-03", "POL-05", "POL-08"], file: "Base/docs/08-processes/roles/DO-dataops-y-plataforma.md", agentFile: "agents/05-DO-dataops-y-plataforma.md", mermaid: `flowchart LR\n  S(("Jira / Incidente")) --> A["Rama feature/CRM-XX + SOLID + Tests"]\n  A --> B["PR + CI/CD (Lint + Tests)"]\n  B --> C{"¿Verde?"}\n  C -->|"No"| A\n  C -->|"Sí"| D["Deploy Cloud Run + HTTP 200"]` },
  { code: "CI", name: "Científico de Datos Senior e Inv. Operaciones", units: "[STATSFIRMCO] S2/S6 + DataMaster-AI", processes: ["P-MIS-02 Ciencia de Datos S2", "P-MIS-03 Algoritmos S6"], policies: ["POL-05", "POL-07"], file: "Base/docs/08-processes/roles/CI-cientifico-datos-y-software.md", agentFile: "agents/06-CI-cientifico-datos-y-software.md", mermaid: `flowchart LR\n  S(("Dataset Gold")) --> A["EDA + Baseline CRISP-DM"]\n  A --> B["Torneo ML / Simplex SciPy"]\n  B --> C{"¿Sin leakage?"}\n  C -->|"No"| B\n  C -->|"Sí"| D["PEP 8 + Tests -> DO/BI"]` },
  { code: "BI", name: "Especialista Senior Analítica BI y UX", units: "[DAGROBI] S3 + /statsfirmco UI", processes: ["P-MIS-02 Analítica BI S3", "P-MIS-03 UI/UX S6"], policies: ["POL-05", "POL-08"], file: "Base/docs/08-processes/roles/BI-analitica-bi-ux.md", agentFile: "agents/07-BI-analitica-bi-ux.md", mermaid: `flowchart LR\n  S(("Ticket S3 / UI")) --> A["KPIs con cliente y DS"]\n  A --> B["Vistas Gold + Design Tokens OKLCH"]\n  B --> C{"¿WCAG 2.2 AA?"}\n  C -->|"No"| B\n  C -->|"Sí"| D["Entregar tablero + guía"]` },
  { code: "HR-FIN", name: "Coordinador Talento, Finanzas y Legal", units: "DagroBI + StatsFirmCo", processes: ["P-MIS-04 Facturación PUC", "P-APO-01 Talento", "P-APO-02 Gastos", "P-APO-04 Legal"], policies: ["POL-01", "POL-02", "POL-04", "POL-06"], file: "Base/docs/08-processes/roles/HR-FIN-talento-finanzas-legal.md", agentFile: "agents/08-HR-FIN-talento-finanzas-legal.md", mermaid: `flowchart LR\n  S(("Deal / Gasto / Legal")) --> A["NIT DIAN Mód-11 + [DAGROBI]/[STATSFIRMCO]"]\n  A --> B["FE-XXXX / EG-XXXX (Partida Doble)"]\n  B --> C["Drive Legal Privado + INDEX.md + Backup .sqlite"]` }
];

const PROCESSES_BY_TYPE = {
  ESTRATEGICO: [
    { code: "P-EST-01", title: "Planeación Estratégica y Presupuesto Anual", owner: "DIR + HR-FIN + DA", desc: "Metas separadas [DAGROBI] vs [STATSFIRMCO], presupuesto Cloud/Equipo y seguimiento mensual contra P&G.", mermaid: `flowchart LR\n  A(("Q4 / Mensual")) --> B["DIR: Metas [DAGROBI] y [STATSFIRMCO]"]\n  B --> C["HR-FIN: P&G y Caja"]\n  C --> D["DA + DO: Pipeline CRM y Costos Cloud"]\n  D --> E{"¿Caja positiva?"}\n  E -->|"Sí"| F["Aprobar y registrar en Legal"]` },
    { code: "P-EST-02", title: "Gobierno de Riesgos, Legal y Cumplimiento", owner: "HR-FIN + DO + DIR", desc: "Control mensual de vigencias legales, auditoría 2FA y backups .sqlite.", mermaid: `flowchart LR\n  A(("1er Lunes")) --> B["HR-FIN: Revisar 10-legal/INDEX.md"]\n  B --> C["DO: Auditar 2FA y backups .sqlite"]\n  C --> D{"¿Hallazgo?"}\n  D -->|"Sí"| E["Ticket Jira P1/P2 -> Remediar <24h"]\n  D -->|"No"| F(("Cumplimiento OK"))` }
  ],
  MISIONAL: [
    { code: "P-MIS-01 -> 04", title: "Cadena Completa: CRM -> Jira -> Entrega S1–S6 -> Facturación PUC", owner: "DA -> Equipo Técnico -> HR-FIN", desc: "Flujo unificado ejecutable 100% desde los módulos en vivo de este Hub.", mermaid: `flowchart LR\n  L(("Lead B2B")) --> C1["CRM en Vivo: [DEAL] (<4h)"]\n  C1 --> C2["Cotizar [DAGROBI]/[STATSFIRMCO] (-12%..-35%)"]\n  C2 --> J1["stage:won + sync:jira -> Jira CRM-XX"]\n  J1 --> E1["Ejecución S1–S6 (PDCO / SOLID)"]\n  E1 --> F1["Contabilidad: FE-XXXX (NIT 1019606600-1) + PUC"]` }
  ],
  APOYO: [
    { code: "P-APO-01..04", title: "Accesos, Compras/Gastos (SoD), Soporte SLA y Ley 1581", owner: "HR-FIN + DO + DS", desc: "Onboarding/Offboarding (<4h revocación), gastos >$1M aprobados por DIR, soporte Jira y PQRs ARCO.", mermaid: `flowchart TD\n  A["P-APO-01: Alta/Baja -> Drive Legal -> DO Accesos / Revocación <4h"]\n  B["P-APO-02: Gasto -> ¿>$1M? DIR Aprueba -> Egreso EG-XXXX (<5 días)"]\n  C["P-APO-03: Soporte [SUPPORT] -> Jira CRM -> SLA P1 <2h / P2 <8h"]\n  D["P-APO-04: Ley 1581 -> DS/DO Suprimir PII -> Respuesta 10–15 días"]` }
  ]
};

const POLICIES_DATA = [
  { code: "POL-01", title: "Seguridad de la Información", owner: "DO / DIR", rules: ["2FA obligatorio en todas las plataformas.", "Cero contraseñas o tokens en Git; rotar en <24h si se exponen.", "Backup semanal .sqlite a Drive privado; reportar incidentes en <2h."] },
  { code: "POL-02", title: "Protección de Datos (Ley 1581)", owner: "DS / HR-FIN", rules: ["Autorización expresa del titular antes de recolectar datos.", "NO subir cédulas, contratos firmados ni PII a Git.", "Responder consultas en 10 días hábiles y reclamos en 15 días."] },
  { code: "POL-03", title: "Herramientas y Accesos", owner: "DO / HR-FIN", rules: ["dagrobi_bussiness siempre PRIVADO; cuentas individuales.", "Propuestas y facturas solo desde correo @dagrobi.com.", "Revocación de accesos en salida de personal en <4 horas."] },
  { code: "POL-04", title: "Facturación, Cobro y Gastos", owner: "HR-FIN / DA", rules: ["Todo ítem lleva prefijo [DAGROBI] o [STATSFIRMCO] y NIT 1019606600-1.", "No borrar facturas emitidas: anular solo con contra-asiento.", "Gastos > $1.000.000 COP requieren aprobación previa de DIR."] },
  { code: "POL-05", title: "Calidad de Datos y Código", owner: "DS / DO / CI", rules: ["Cero datos ficticios en análisis y dashboards.", "Python PEP 8, SOLID, pruebas automatizadas y CI/CD en verde.", "Verificar HTTP 200 tras cada despliegue a producción."] },
  { code: "POL-06", title: "Segregación de Funciones y Ética", owner: "DIR / HR-FIN", rules: ["Control SoD entre aprobación y pago de gastos.", "AUDITOR solo lectura; FACTURADOR no anula ni crea asientos manuales.", "Cero reutilización de código o datos confidenciales entre clientes."] },
  { code: "POL-07", title: "Uso de IA y Agentes Markdown", owner: "CI / DS", rules: ["Usar los 10 agentes estandarizados de agents/.", "PROHIBIDO pegar secretos, tokens o PII en LLMs externos.", "Revisión humana obligatoria antes de entregar al cliente."] },
  { code: "POL-08", title: "Trabajo Remoto y SLAs", owner: "DIR / PF", rules: ["Lo que no está en GitHub CRM o Jira no está comprometido.", "Lead comercial <4h hábiles; seguimiento máximo cada 7 días.", "Soporte P1 <2h, P2 <8h, P3 <24h, P4 <48h."] }
];

const AGENTS_DATA = [
  { file: "01-DIR-director-general.md", role: "DIR", unit: "BOTH", prompt: "Actúa como Agente DIR (Director General de DagroBI & StatsFirmCo, NIT 1019606600-1). Separa siempre impacto [DAGROBI] vs [STATSFIRMCO], verifica margen/caja real de la Suite Contable, respeta POL-04 y POL-06 (SoD) y entrega un memo ejecutivo con decisión y máximo 5 acciones prioritarias." },
  { file: "02-DA-director-comercial.md", role: "DA", unit: "BOTH", prompt: "Actúa como Agente DA (Director Comercial de DagroBI & StatsFirmCo). Clasifica la oportunidad como [DAGROBI] o [STATSFIRMCO], aplica BANT, cotiza con Base/prices/README.md (S1–S5 al 50% + S6 $2M/$4M/$10M + rebajas -12%..-35% + IVA 19%) y genera el Issue [DEAL] y correo desde @dagrobi.com." },
  { file: "03-PF-procesos-y-finops.md", role: "PF", unit: "STATSFIRMCO", prompt: "Actúa como Agente PF ([STATSFIRMCO] Procesos BPMN y FinOps). Modela AS-IS y TO-BE en BPMN 2.0 Mermaid, entrega matriz RACI y cuantifica ahorros FinOps únicamente con datos reales provistos (POL-05)." },
  { file: "04-DS-product-owner-datos.md", role: "DS", unit: "BOTH", prompt: "Actúa como Agente DS (Chief Data Steward de DagroBI & StatsFirmCo). Audita calidad ISO/IEC 25012, detecta columnas PII para Ley 1581 (POL-02), documenta linaje oficial y bloquea datos ficticios." },
  { file: "05-DO-dataops-y-plataforma.md", role: "DO", unit: "BOTH", prompt: "Actúa como Agente DO (Ingeniero Líder DataOps y Plataforma). Aplica SWEBOK, SOLID, PEP 8, pruebas automatizadas, cero secretos en Git (POL-01) y trazabilidad Jira CRM-XX." },
  { file: "06-CI-cientifico-datos-y-software.md", role: "CI", unit: "STATSFIRMCO", prompt: "Actúa como Agente CI ([STATSFIRMCO] Científico de Datos Senior). Ejecuta CRISP-DM con baseline verificable, torneo ML o Simplex SciPy HiGHS, métricas out-of-sample honestas y código PEP 8 sin PII." },
  { file: "07-BI-analitica-bi-ux.md", role: "BI", unit: "DAGROBI", prompt: "Actúa como Agente BI ([DAGROBI] Analítica BI y UX). Diseña tableros conectados a fuentes certificadas respetando los Design Tokens OKLCH de dagrobi.com y statsfirmco con contraste WCAG 2.2 AA." },
  { file: "08-HR-FIN-talento-finanzas-legal.md", role: "HR-FIN", unit: "BOTH", prompt: "Actúa como Agente HR-FIN (Talento, Finanzas y Legal de DagroBI & StatsFirmCo, NIT 1019606600-1). Verifica NIT DIAN Módulo-11, partida doble PUC, aprobación DIR si gasto >$1M y custodia privada en Drive." },
  { file: "09-TRANSVERSAL-facturador-puc.md", role: "FACTURADOR", unit: "BOTH", prompt: "Actúa como Agente Facturador PUC (DagroBI & StatsFirmCo, NIT 1019606600-1). Liquida ítems con prefijo [DAGROBI]/[STATSFIRMCO], rebajas (-12%..-35%), IVA 19%, ReteFuente, ReteICA y muestra asiento cuadrado." },
  { file: "10-TRANSVERSAL-gestor-crm-jira.md", role: "CRM-JIRA", unit: "BOTH", prompt: "Actúa como Agente Gestor GitHub CRM <-> Jira (DagroBI & StatsFirmCo). Convierte notas de cliente en Issues estructurados, asigna unidad [DAGROBI]/[STATSFIRMCO], etiquetas exactas y activa sync:jira." }
];

const LEGAL_ROWS = [
  { id: "LEG-001", cat: "Tributario", doc: "RUT Oficial (NIT 1019606600-1)", status: "Activo", renew: "Revisión anual", owner: "HR-FIN", loc: "Drive/Legal/Tributario/" },
  { id: "LEG-002", cat: "Tributario", doc: "Resolución Facturación Electrónica DIAN", status: "Pendiente", renew: "Según resolución", owner: "HR-FIN", loc: "Drive/Legal/Tributario/" },
  { id: "LEG-003", cat: "Constitución", doc: "Certificado Cámara de Comercio", status: "Activo", renew: "Anual (Marzo)", owner: "DIR", loc: "Drive/Legal/Constitucion/" },
  { id: "LEG-004", cat: "Ley 1581", doc: "Política Privacidad dagrobi.com y /statsfirmco", status: "Borrador", renew: "Revisión abogado + anual", owner: "DS / HR-FIN", loc: "Drive/Legal/Proteccion_Datos/" },
  { id: "LEG-005", cat: "Prop. Intelectual", doc: "Registro marcas DagroBI y StatsFirmCo (SIC)", status: "Planificado", renew: "10 años", owner: "DIR", loc: "Drive/Legal/PI/" },
  { id: "LEG-006", cat: "Licencias", doc: "Dominio dagrobi.com y certificados TLS", status: "Activo", renew: "Anual", owner: "DO", loc: "Drive/Legal/Licencias/" },
  { id: "LEG-007", cat: "Licencias", doc: "Google Cloud Run / Cloud SQL / Databricks", status: "Activo", renew: "Mensual", owner: "DO / HR-FIN", loc: "Drive/Legal/Licencias/" }
];

const PRICING_ROWS = [
  { code: "SF-S1", unit: "STATSFIRMCO", name: "S1 · Ingeniería de Procesos BPMN 2.0", exp: "$1.054.500", std: "$2.497.500", crp: "$4.939.500", puc: "415505" },
  { code: "SF-S2", unit: "STATSFIRMCO", name: "S2 · Ciencia de Datos ML & Simplex", exp: "$1.609.500", std: "$3.274.500", crp: "$6.937.500", puc: "415505" },
  { code: "DG-S3", unit: "DAGROBI", name: "S3 · Analítica y BI Mercado Nacional", exp: "$950.000", std: "$2.100.000", crp: "$4.250.000", puc: "415505" },
  { code: "SF-S4", unit: "STATSFIRMCO", name: "S4 · Curaduría y Calidad DAMA-DMBOK 2", exp: "$1.221.000", std: "$2.664.000", crp: "$5.272.500", puc: "415505" },
  { code: "SF-S5", unit: "STATSFIRMCO", name: "S5 · FinOps y Eficiencia Operativa", exp: "$1.332.000", std: "$2.886.000", crp: "$5.494.500", puc: "415505" },
  { code: "SF-S6", unit: "STATSFIRMCO", name: "S6 · Ingeniería de Software (NUEVO)", exp: "$2.220.000", std: "$4.440.000", crp: "$11.100.000", puc: "415505" },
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
  if (unit === "STATSFIRMCO") return `<span class="badge badge-sf">[STATSFIRMCO]</span>`;
  return `<span class="badge badge-both">[DAGROBI + STATSFIRMCO]</span>`;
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
        <button class="btn btn-outline btn-sm" data-crm-stage="${it.number}" data-next="stage:won">Ganado + Jira</button>
        <button class="btn btn-primary btn-sm" data-crm-bill="${it.number}">Facturar →</button>
        <a class="btn btn-outline btn-sm" href="${esc(it.html_url)}" target="_blank" rel="noopener">GitHub ↗</a>
      </div>
    </article>`).join("")}</div>`;

  container.querySelectorAll("[data-crm-stage]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const num = btn.dataset.crmStage;
      const stage = btn.dataset.next;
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
      } catch (err) {
        showToast(`Error: ${err.message}`);
      }
    });
  });

  container.querySelectorAll("[data-crm-bill]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const num = Number(btn.dataset.crmBill);
      const deal = state.crmIssues.find((it) => it.number === num);
      const unit = deal && /STATSFIRMCO/i.test(deal.title) ? "STATSFIRMCO" : "DAGROBI";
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

// ==================== LIVE JIRA (VIA BFF) ====================
async function loadJiraIssues() {
  const notice = document.getElementById("jira-bff-notice");
  const container = document.getElementById("jira-board-container");
  if (!state.bffStatus.online) {
    notice.classList.remove("hidden");
    notice.innerHTML = `<strong>BFF local/nube no iniciado:</strong> Ejecuta <code>uvicorn portal.bff.main:app --port 8095</code> con tus credenciales de Jira en <code>portal/bff/.env</code> para usar Jira desde aquí. Enlace directo: <a href="https://dagrobi.atlassian.net" target="_blank" rel="noopener">dagrobi.atlassian.net ↗</a>.`;
    container.innerHTML = "";
    return;
  }
  if (!state.bffStatus.jiraConfigured) {
    notice.classList.remove("hidden");
    notice.innerHTML = `<strong>Falta configurar <code>JIRA_API_TOKEN</code> en el servidor BFF</strong> (<code>portal/bff/.env</code> o Secret Manager) para operar el tablero Jira en vivo.`;
    container.innerHTML = "";
    return;
  }
  notice.classList.add("hidden");
  container.innerHTML = `<p class="muted">Cargando tablero Jira (proyecto CRM)…</p>`;
  try {
    const res = await fetch("/admin-api/jira/issues", { headers: bffHeaders() });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.jiraIssues = data.items || [];
    document.getElementById("badge-jira-count").textContent = String(state.jiraIssues.length);
    renderJiraBoard();
  } catch (err) {
    container.innerHTML = `<div class="callout-gold">Error consultando Jira: ${esc(err.message)}</div>`;
  }
}

function renderJiraBoard() {
  const container = document.getElementById("jira-board-container");
  if (!state.jiraIssues.length) {
    container.innerHTML = `<div class="card"><p class="muted" style="margin:0">No hay tareas en el proyecto Jira <code>CRM</code>. Usa <strong>+ Nueva Tarea Jira</strong>.</p></div>`;
    return;
  }
  const byStatus = new Map();
  for (const item of state.jiraIssues) {
    const st = item.status || "Sin estado";
    if (!byStatus.has(st)) byStatus.set(st, []);
    byStatus.get(st).push(item);
  }
  container.innerHTML = `<div class="kanban-board">${Array.from(byStatus.entries()).map(([status, items]) => `
    <div class="kanban-col">
      <div class="kanban-col-head"><span>${esc(status)}</span><span class="badge badge-muted">${items.length}</span></div>
      ${items.map((it) => `
        <div class="kanban-item">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.35rem;">
            <span class="badge badge-dagrobi">${esc(it.key)}</span>
            <a class="small mono muted" href="${esc(it.url)}" target="_blank" rel="noopener">Abrir ↗</a>
          </div>
          <div style="font-weight:600;font-size:0.86rem;margin-bottom:0.45rem;">${esc(it.summary)}</div>
          <div style="display:flex;gap:0.3rem;flex-wrap:wrap;margin-bottom:0.55rem;">
            ${(it.labels || []).map((l) => `<span class="badge badge-muted">${esc(l)}</span>`).join("")}
          </div>
          <div style="display:flex;gap:0.35rem;flex-wrap:wrap;">
            <button class="btn btn-outline btn-sm" data-jira-move="${esc(it.key)}">Mover estado</button>
            <button class="btn btn-outline btn-sm" data-jira-comment="${esc(it.key)}">Comentar</button>
          </div>
        </div>`).join("")}
    </div>`).join("")}</div>`;

  container.querySelectorAll("[data-jira-move]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const key = btn.dataset.jiraMove;
      try {
        const res = await fetch(`/admin-api/jira/issues/${encodeURIComponent(key)}/transitions`, { headers: bffHeaders() });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        const transitions = data.transitions || [];
        if (!transitions.length) { showToast(`Sin transiciones disponibles para ${key}.`); return; }
        const menu = transitions.map((t, i) => `${i + 1}. ${t.name}`).join("\n");
        const choice = window.prompt(`Mover ${key} a estado (escribe el número):\n${menu}`);
        const idx = Number(choice) - 1;
        if (!choice || !transitions[idx]) return;
        const apply = await fetch(`/admin-api/jira/issues/${encodeURIComponent(key)}/transitions`, {
          method: "POST",
          headers: bffHeaders(),
          body: JSON.stringify({ transition_id: transitions[idx].id })
        });
        if (!apply.ok) throw new Error(`HTTP ${apply.status}`);
        showToast(`${key} movido a "${transitions[idx].name}".`);
        loadJiraIssues();
      } catch (err) {
        showToast(`Error moviendo ${key}: ${err.message}`);
      }
    });
  });

  container.querySelectorAll("[data-jira-comment]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const key = btn.dataset.jiraComment;
      const text = window.prompt(`Nuevo comentario para ${key}:`);
      if (!text || !text.trim()) return;
      try {
        const res = await fetch(`/admin-api/jira/issues/${encodeURIComponent(key)}/comments`, {
          method: "POST",
          headers: bffHeaders(),
          body: JSON.stringify({ text: text.trim() })
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        showToast(`Comentario agregado a ${key}.`);
      } catch (err) {
        showToast(`Error comentando ${key}: ${err.message}`);
      }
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
          <td><span class="badge ${r.status === "Activo" ? "badge-dagrobi" : "badge-both"}">${esc(r.status)}</span></td>
          <td>${esc(r.renew)}</td>
          <td><strong>${esc(r.owner)}</strong></td>
          <td class="mono small">${esc(r.loc)}</td>
        </tr>`).join("")}</tbody>
    </table>`;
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
    { label: "Contabilidad y Facturación (en vivo)", meta: "Módulo", action: () => switchView("accounting") },
    { label: "CRM en Vivo (GitHub Issues)", meta: "Módulo", action: () => switchView("crm") },
    { label: "Jira en Vivo (Tablero CRM)", meta: "Módulo", action: () => switchView("jira") },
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

  if (viewName === "home") renderLinks();
  else if (viewName === "accounting") loadAccountingFrame(false);
  else if (viewName === "crm") loadCrmIssues();
  else if (viewName === "jira") loadJiraIssues();
  else if (viewName === "roles") renderRoleDetail();
  else if (viewName === "processes") renderProcesses();
  else if (viewName === "policies") renderPolicies();
  else if (viewName === "agents") renderAgents();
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
  document.getElementById("sidebar-user-name").innerHTML = `<strong>${esc(user.full_name)}</strong><div class="small" style="opacity:0.75">${esc(user.email)}</div>`;
  document.getElementById("sidebar-user-role").textContent = `ROL: ${user.role} · NIT 1019606600-1`;

  document.getElementById("nav-users-btn").classList.toggle("hidden", !hasPerm("users:manage"));
  document.querySelector('[data-view="accounting"]').classList.toggle("hidden", !hasPerm("accounting:access"));
  document.querySelector('[data-view="crm"]').classList.toggle("hidden", !hasPerm("crm:read"));
  document.querySelector('[data-view="jira"]').classList.toggle("hidden", !hasPerm("jira:read"));
  document.querySelector('[data-view="legal"]').classList.toggle("hidden", !hasPerm("legal:read"));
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
    renderProcesses();
  });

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
  checkBffStatus().then(() => renderLinks());
}

function enterAuthenticatedHub(user) {
  state.currentUser = user;
  document.getElementById("admin-auth-gate").classList.add("hidden");
  document.getElementById("portal-shell").classList.remove("hidden");
  if (!state.hubInitialized) initHub();
  else { applyRbacToSidebar(); checkBffStatus().then(() => renderLinks()); }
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

boot();
