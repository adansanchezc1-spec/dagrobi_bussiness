# Matriz de Trazabilidad Prototipos IHC v3.1 ↔ Requerimientos ↔ Jira (`DAG`)
**Fase PDCO**: `PLAN` | **Skill Activa**: `01-requirements` | **Estándar**: ISO 9241-210 & ISO 29148  
**Épica Jira Maestra**: [`DAG-2`](https://dagrobi.atlassian.net/browse/DAG-2) (`[Refactor v3.0] Hub Corporativo Unificado — Requisitos e IHC`)  
**Prototipo Interactivo v3.1**: [index.html](file:///c:/Users/ADAN/OneDrive/Documentos/Agrostatsbussiness/docs/01-requirements/ihc-prototypes/index.html)

| ID Prototipo | Módulo IHC | Requerimientos | Proyecto Jira | Clave Jira | Criterio de Aceptación IHC |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **IHC-01** | Contabilidad — Servicios Desarrollo S1–S6 (Pago Único) + Costos Apps (Mensual) | `RF-001`, `RNF-005` | `DAG` | [`DAG-3`](https://dagrobi.atlassian.net/browse/DAG-3) | Selector y suma de desarrollo pago único + rubros editables mensuales + margen neto PUC. |
| **IHC-02** | Facturación Automática (Pago Único + Mensual) + Logo Oficial + QR/Link Wompi | `RF-002`, `RF-003`, `R-004` | `DAG` | [`DAG-4`](https://dagrobi.atlassian.net/browse/DAG-4) | Factura clara separando periodicidad, `dagrobi-logo-official.png`, QR `wompi-qr-pago.png` y botón `https://checkout.wompi.co/l/VPOS_RzGW6s`. |
| **IHC-03** | Operación Separada: CRM (`CRM`) vs. Jira (`DAG`) vs. Linear CRUD | `RF-004`, `RF-005`, `RF-006` | `DAG` | [`DAG-5`](https://dagrobi.atlassian.net/browse/DAG-5) | Filtros independientes por origen; ningún issue técnico recibe código `CRM`. |
| **IHC-04** | Visor Interactivo de los 10 Procesos BPMN Separados + Organigrama Empresarial | `RF-008`, `RF-009`, `RNF-001` | `DAG` | [`DAG-6`](https://dagrobi.atlassian.net/browse/DAG-6) | Separación por `P-EST-01..02`, `P-MIS-01..04`, `P-APO-01..04` + Organigrama RACI con zoom. |
| **IHC-05** | RBAC Estricto por BPMN (`DIR` ve todo) + Footer Usuario/Rol/Área + Correo | `RF-007`, `RF-010`, `RNF-004` | `DAG` | [`DAG-7`](https://dagrobi.atlassian.net/browse/DAG-7) | Cada rol solo ve/ejecuta sus procesos BPMN; pie lateral permanente con Nombre, Rol y Área. |
| **IHC-06** | Pancha AI Business (Video Oficial `pancha-ai-avatar.mp4` + DeepSeek/Qwen + HITL) | `RF-011`, `RF-012`, `RNF-006` | `DAG` | [`DAG-8`](https://dagrobi.atlassian.net/browse/DAG-8) | Botón flotante y drawer con video oficial, confirmación explícita antes de escribir (ISO 42001). |
| **IHC-07** | Dashboard de Entregables y Cumplimiento Operativo | `RF-016` | `DAG` | [`DAG-9`](https://dagrobi.atlassian.net/browse/DAG-9) | Avance de entregables por proyecto/rol, tareas `DAG`/Linear, alertas IA y resumen financiero. |
| **IHC-08** | Menú App/Archivos Legales + Advertencias Proactivas IA (Jira & GitHub) | `RF-013`, `RF-014`, `RF-017`, `RF-018` | `DAG` | [`DAG-10`](https://dagrobi.atlassian.net/browse/DAG-10) | Acceso directo a repositorio/app legal, matriz 7 ISO y alertas IA de incumplimientos Jira/GitHub. |
