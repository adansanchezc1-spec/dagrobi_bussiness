# Especificación de Requerimientos de Software (SRS) — Refactorización Integral
**Proyecto**: DagroBI & StatsFirmCo — Hub Corporativo Unificado v3.0  
**NIT Oficial**: `1019606600-1`  
**Versión**: `3.1.0-plan`  
**Fecha**: `2026-12-25`  
**Fase PDCO**: `PLAN`  
**Skill Activa**: `01-requirements`  
**Estándar**: IEEE 830 / ISO/IEC/IEEE 29148:2018 · SWEBOK v4 · DAMA-DMBOK 2  

---

## 1. Definición y Segmentación del Problema

### ¿Qué problema resuelve?
El ecosistema administrativo actual de **DagroBI** y **StatsFirmCo** presenta fricción operativa y visual:
1. **Contabilidad incompleta para operación SaaS/Apps**: no permite registrar ni editar costos de mantenimiento recurrentes asociados a aplicaciones desplegadas ni automatizar la generación de facturas corporativas listas para cobro con pasarela **Wompi** y logos oficiales.
2. **Contaminación CRM ↔ Ingeniería**: en GitHub y Jira se mezclan tareas generales con registros CRM (todo cae bajo el prefijo/proyecto `CRM`), dificultando la gestión y filtrado independiente de tareas operativas.
3. **Baja usabilidad (IHC) y diagramas ilegibles**: los diagramas Mermaid sueltos y el visor actual son difíciles de explorar; el organigrama empresarial no es interactivo ni claro; la interfaz requiere estética moderna (*glassmorphism*, transparencias, *hovers* y micro-animaciones).
4. **Falta de segmentación por equipos/roles y automatización**: los 5 roles actuales en `auth.py` no reflejan los 8 roles reales del organigrama ni permiten espacios segmentados por equipos; faltan bandeja de correo corporativo, menú completo de **Linear**, cumplimiento auditable de normas **ISO**, documentación legal completa y un copiloto empresarial (**Pancha AI Business**).

### ¿Cómo lo resuelve?
Refactorizando el **Hub Corporativo Unificado** (`portal/` + `portal/bff/` + `HR_FIN/accounting-suite/`) bajo Clean Architecture, principios SOLID y estándares ISO, integrando:
- Contabilidad con módulo editable de **Costos de Mantenimiento por App Desplegada**, **Facturación Automática** con logo oficial y **QR/Link Wompi** (`https://checkout.wompi.co/l/VPOS_RzGW6s`).
- **Separación estricta** CRM (`CRM` en Jira + `crm:*` en GitHub) vs. Ingeniería/Operaciones (`DAG` en Jira + issues técnicos GitHub), más **Menú Linear** CRUD completo.
- **Espacios de trabajo segmentados** por **8 roles corporativos** (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`) y **4 equipos funcionales** (Dirección, Comercial, Ingeniería/Datos, Finanzas/Legal).
- **Visor interactivo de diagramas** (pan/zoom/minimap/filtros) y **Organigrama Empresarial interactivo**.
- **Centro de Correo Corporativo** (enviar/recibir mediante patrón *Adapter* desacoplado) y **Pancha AI Business** (avatar animado con `DagroBI_video.mp4`, motor DeepSeek/Qwen económico y confirmación explícita *Human-in-the-Loop* antes de cualquier acción de escritura).
- **Centro Legal + Matriz de Cumplimiento de 7 Normas ISO**.

### Stakeholders
| Rol / Grupo | Interés Principal | Nivel de Influencia |
| :--- | :--- | :---: |
| **DIR** (Dirección General) | Gobierno, rentabilidad por app, cumplimiento ISO/Legal, visibilidad ejecutiva | Alto |
| **DA** (Dirección Comercial) | CRM limpio sin ruido técnico, emisión ágil de facturas + Wompi | Alto |
| **PF** (Procesos y FinOps) | Diagramas BPMN legibles, costos FinOps de mantenimiento por despliegue | Alto |
| **DS** (Data Steward / PO Datos) | Gobierno DAMA-DMBOK, calidad ISO 25012, auditoría de IA (ISO 42001) | Alto |
| **DO / CI / BI** (Ingeniería, Datos, IHC) | Jira (`DAG`), Linear, GitHub técnico separado del CRM, visor interactivo | Alto |
| **HR-FIN** (Talento, Finanzas, Legal) | Contabilidad PUC, facturación automática, vigencia de contratos y documentos legales | Alto |
| **Clientes B2B** | Recibir factura corporativa con logo y pagar en 1 clic/QR vía Wompi | Medio |

---

## 2. Requerimientos Funcionales (RF)

| ID | Módulo | Descripción | Prioridad | Entidad | UC |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **RF-001** | Contabilidad & Precios | El sistema debe permitir: (a) seleccionar y sumar **servicios de desarrollo y consultoría (`S1–S6`) de pago único (*one-time*)** junto con **suscripciones SaaS y mantenimiento mensual (*recurrente*)**, diferenciando explícitamente periodicidad en subtotal e impuestos; y (b) registrar/editar **costos de mantenimiento por app desplegada** (Cloud, Dominio/DNS/SSL, APIs/LLM, Soporte/Horas, Licencias) con mapeo PUC y margen neto. | Alta | `AppMaintenanceCost`, `ServiceCatalogItem` | `UC-ACC-01` |
| **RF-002** | Facturación, Abonos & Wompi | El sistema contable (tanto independiente en `HR_FIN/accounting-suite/` como embebido en `/accounting/`) debe ofrecer **botones de selección de servicios** que generan un **código contable de pre-factura** (`CONT-YYYY-XXXX`), permitir registrar **abonos parciales** (con saldo pendiente en tiempo real) y **verificar obligatoriamente que el monto esté pagado al 100% (`saldo_pendiente == 0`) antes de habilitar la emisión de la Factura Oficial** con logo (`dagrobi-logo-official.png`), enlace Wompi (`https://checkout.wompi.co/l/VPOS_RzGW6s`) y QR (`wompi-qr-pago.png`). | Alta | `Invoice`, `PaymentInstallment`, `WompiPayment` | `UC-ACC-02` |
| **RF-003** | Conciliación & Partida Doble | Cada abono o pago total verificado (Wompi o transferencia) debe registrar su asiento contable PUC (anticipo/recaudo) y actualizar el estado del ciclo de vida (`PRE_INVOICE → PARTIALLY_PAID → PAID_IN_FULL → ISSUED`), manteniendo la suite contable operable como **aplicación independiente** y embebida. | Alta | `WompiPayment`, `JournalEntry` | `UC-ACC-03` |
| **RF-004** | CRM & GitHub | El adaptador CRM de GitHub debe filtrar y administrar **exclusivamente** issues con etiquetas `crm:*` (`crm:account`, `crm:lead`, `crm:activity`, `crm:support`), manteniendo separados los issues técnicos del repositorio. | Alta | `CrmRecord` | `UC-CRM-01` |
| **RF-005** | Jira Multi-Proyecto | El adaptador Jira debe soportar múltiples proyectos (`CRM` exclusivamente para tickets originados en CRM; `DAG` para ingeniería, producto, refactorización e IHC), permitiendo filtrar por proyecto, estado, responsable y etiqueta, ver detalles completos, comentar, crear y transicionar tareas. | Alta | `JiraIssue` | `UC-JIRA-01` |
| **RF-006** | Linear | El portal debe incorporar un menú **Linear** con operaciones completas: listar equipos/ciclos/issues, filtrar por estado/prioridad, crear issues, agregar comentarios y actualizar estados. | Alta | `LinearIssue` | `UC-LIN-01` |
| **RF-007** | Equipos y RBAC BPMN | El sistema debe asignar a cada usuario un **rol oficial** (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`) y su **área/equipo**, restringiendo estrictamente vistas y acciones a las responsabilidades definidas en sus procesos BPMN. El rol **`DIR` (ADMIN)** tiene visibilidad total y puede auditar todos los espacios. El pie lateral debe mostrar permanentemente **Nombre de usuario, Rol y Área**. | Alta | `UserAccount`, `TeamWorkspace` | `UC-AUTH-01` |
| **RF-008** | Visor BPMN por Proceso | El sistema debe reemplazar los diagramas sueltos por un **Visor Interactivo separado por cada uno de los 10 procesos BPMN fundamentales** (`P-EST-01..02`, `P-MIS-01..04`, `P-APO-01..04`) más las 8 fichas por rol, con pan/zoom, filtros por categoría (Estratégicos, Misionales, Apoyo) y pantalla completa. | Alta | `DiagramAsset` | `UC-DIAG-01` |
| **RF-009** | Organigrama | El portal debe incluir un **Organigrama Empresarial Interactivo** donde cada nodo muestre rol, equipo, responsabilidades RACI, agentes asociados y accesos rápidos. | Alta | `OrgNode` | `UC-DIAG-02` |
| **RF-010** | Correo Corporativo | El sistema debe ofrecer un módulo de **Correo Corporativo** (bandeja de entrada, lectura, redacción, envío y adjunto de facturas) implementado sobre una interfaz `EmailProviderPort` desacoplada para conectar Gmail API / IMAP-SMTP / Zoho cuando se configuren credenciales. | Media | `CorporateEmail` | `UC-MAIL-01` |
| **RF-011** | Pancha AI Business | El portal debe integrar el chatbot empresarial **Pancha AI Business** con el video oficial **`pancha-ai-avatar.mp4`** como avatar animado (botón flotante y cabecera del chat), conectado a un modelo LLM económico de alto rendimiento (DeepSeek V3 / Qwen vía interfaz compatible OpenAI). | Alta | `PanchaSession` | `UC-AI-01` |
| **RF-012** | Pancha AI — Permisos | **Pancha AI Business** podrá leer contexto autorizado del portal según el rol del usuario, pero **DEBE solicitar confirmación explícita en UI (*Human-in-the-Loop*)** antes de ejecutar cualquier acción de escritura (crear ticket Jira/Linear/CRM, generar factura o enviar correo), dejando log auditable (ISO/IEC 42001). | Alta | `AiActionApproval` | `UC-AI-02` |
| **RF-013** | Legal & Cumplimiento | El sistema debe completar y centralizar la documentación legal (`Política de Privacidad Ley 1581`, `Términos y Condiciones`, `Contrato Marco B2B`, `NDA`, `SLA de Mantenimiento`, `Política de Uso de IA`) y el control de vigencias (`INDEX.md`) sin almacenar datos personales sensibles en Git. | Alta | `LegalDocument` | `UC-LEG-01` |
| **RF-014** | Cumplimiento ISO | El portal debe incluir un tablero auditable de **Cumplimiento ISO** que mapee evidencias y controles para las **7 normas ISO** (`9001`, `25010`, `25012`, `27001`, `9241-210`, `42001`, `29148`). | Alta | `IsoControl` | `UC-ISO-01` |
| **RF-015** | Prototipos IHC + Jira | El proyecto debe contar con prototipos IHC interactivos de alta fidelidad trazados 1:1 con épicas y tareas en el proyecto `DAG` de Jira. | Alta | `IhcPrototype`, `JiraIssue` | `UC-IHC-01` |
| **RF-016** | Dashboard de Entregables | El portal debe incluir un **Dashboard de Entregables** que muestre el estado de avance por proyecto/equipo, cumplimiento de hitos en Jira `DAG` y Linear, entregables pendientes/vencidos, alertas IA y métricas financieras (pago único vs. recurrente). | Alta | `DeliverableMetric` | `UC-DASH-01` |
| **RF-017** | Correos y Alertas IA | El menú de **Correos y Advertencias IA** debe centralizar el buzón corporativo y las **alertas automáticas generadas por Pancha AI** cuando un usuario incumple sus procesos BPMN en **Jira** (tickets vencidos, sin transición o sin responsable) o sus estándares de desarrollo en **GitHub** (PRs bloqueados, falta de pruebas/CI o commits fuera de norma). | Alta | `AiComplianceAlert`, `CorporateEmail` | `UC-AI-03` |
| **RF-018** | Menú App/Archivos Legal | El portal debe incluir un **menú dedicado de Documentación y App Legal** que permita consultar y abrir directamente la aplicación/repositorio de archivos legales (vigencias, contratos B2B, Ley 1581, Drive cifrado) según permiso RBAC (`DIR`, `HR-FIN`, `DS`, `AUDITOR`). | Alta | `LegalDocument` | `UC-LEG-02` |

---

## 3. Requerimientos No Funcionales (RNF) y Matriz ISO

| ID | Norma ISO | Categoría | Requerimiento y Métrica Verificable |
| :--- | :--- | :--- | :--- |
| **RNF-001** | **ISO 9241-210** | Usabilidad / IHC | Interfaz moderna con *glassmorphism* (transparencias calibradas con `backdrop-filter`), estados *hover* claros, micro-animaciones suaves (`<= 250ms`, respetando `prefers-reduced-motion`), contraste WCAG 2.2 AA (`>= 4.5:1`) y navegación de máximo 2 clics a cualquier módulo. |
| **RNF-002** | **ISO/IEC 25010** | Rendimiento | Tiempo de respuesta P95 del BFF `< 250ms` para consultas locales y `< 1.2s` para adaptadores externos (Jira/GitHub/Linear) con caché TTL corto. |
| **RNF-003** | **ISO/IEC 25010** | Mantenibilidad | Arquitectura limpia por capas (Domain / Application / Infrastructure / Presentation), cumplimiento estricto de **SOLID**, PEP 8 en Python, cobertura de pruebas unitarias `>= 80%`. |
| **RNF-004** | **ISO/IEC 27001** | Seguridad | Autenticación PBKDF2-SHA256 (`>= 200.000` iteraciones) + tokens firmados HMAC-SHA256, RBAC estricto por equipo y rol, cero secretos en Git (`POL-01`), sanitización XSS en renderizado de correos, issues y respuestas IA. |
| **RNF-005** | **ISO/IEC 25012** | Calidad de Datos | Cero fabricación de datos (*Zero-Synthetic-Fallback*), precisión monetaria en centavos enteros (`money.js`), validación NIT Módulo-11 DIAN y partida doble cuadrada (`Débito == Crédito`). |
| **RNF-006** | **ISO/IEC 42001** | Gobierno de IA | Trazabilidad completa de prompts, herramientas invocadas y aprobaciones humanas (*Human-in-the-Loop*) de **Pancha AI Business**; prohibición de acciones autónomas no aprobadas. |
| **RNF-007** | **ISO 9001:2015** | Gestión de Calidad | Versionado documental, procesos BPMN legibles, control de cambios y trazabilidad requisito ↔ arquitectura ↔ código ↔ prueba ↔ Jira (`DAG`). |
| **RNF-008** | **ISO/IEC/IEEE 29148** | Requerimientos | Requerimientos numerados (`RF-*`, `RNF-*`, `R-*`), verificables, sin ambigüedad y trazables a casos de uso y prototipos IHC. |

---

## 4. Restricciones (R)

| ID | Descripción |
| :--- | :--- |
| **R-001** | Mantener compatibilidad con despliegue en **Google Cloud Run** (`portal/Dockerfile`, `cloudbuild.admin.yaml`) y suite contable embebida en el mismo origen (`/accounting/`). |
| **R-002** | Stack backend en **Python 3.11+ / FastAPI** (PEP 8) y frontend desacoplado sin dependencias pesadas innecesarias (HTML5 / CSS3 moderno / ES Modules). |
| **R-003** | Nunca versionar tokens (`.env`, API keys de Jira/GitHub/Linear/DeepSeek/Email) ni PDFs con datos personales (Ley 1581 de 2012 Colombia) en Git. |
| **R-004** | Las facturas deben usar el logo oficial `dagrobi-logo-official.png` y el QR/link oficial de Wompi `https://checkout.wompi.co/l/VPOS_RzGW6s`. |
| **R-005** | En Jira, el proyecto `CRM` se reserva exclusivamente para tickets nacidos del CRM; toda ingeniería, producto y prototipos IHC van al proyecto `DAG`. |

---

## 5. Glosario del Dominio

| Término | Definición |
| :--- | :--- |
| **DagroBI / StatsFirmCo** | Unidades operativas bajo el NIT `1019606600-1` (plataforma analítica agro y firma de consultoría/datos/software). |
| **Pancha AI Business** | Asistente conversacional corporativo con avatar en video (`DagroBI_video.mp4`), motor LLM económico (DeepSeek/Qwen) y aprobación humana obligatoria para acciones. |
| **Wompi** | Pasarela de pagos colombiana usada para cobro de facturas vía enlace de pago y código QR. |
| **PUC** | Plan Único de Cuentas de Colombia (Decreto 2650) aplicado en la suite contable. |
| **IHC** | Interacción Humano-Computador (diseño centrado en el usuario bajo ISO 9241-210). |
| **Human-in-the-Loop** | Control de gobernanza IA que exige aprobación explícita del usuario antes de ejecutar mutaciones externas. |
