# Biblioteca de Agentes Estandarizados — DagroBI & StatsolBI

**Entidades:** DagroBI & StatsolBI (`NIT 1019606600-1`)  
**Política rectora:** `Base/docs/09-policies/07-uso-de-ia-y-agentes.md` (`POL-07`)  

## Cómo usar estos agentes
1. Selecciona el archivo `.md` correspondiente a tu rol o tarea transversal.
2. Cópialo como *system prompt* o referencia en tu herramienta de IA autorizada.
3. Entrega únicamente insumos permitidos (**NUNCA pegues contraseñas, API tokens, cédulas, contratos firmados ni PII de clientes**).
4. Revisa y valida siempre la salida antes de enviarla a un cliente o subirla a producción (*Human-in-the-Loop*).

## Catálogo de agentes

| Archivo | Rol / Función | Unidad | BPMN vinculado |
| :--- | :--- | :--- | :--- |
| [_TEMPLATE-agente-estandar.md](_TEMPLATE-agente-estandar.md) | Plantilla oficial para nuevos agentes | Ambas | — |
| [01-DIR-director-general.md](01-DIR-director-general.md) | `DIR` Director General (CEO) | Ambas | `roles/DIR-director-general.md` |
| [02-DA-director-comercial.md](02-DA-director-comercial.md) | `DA` Director Comercial (CRM / Ventas) | Ambas | `roles/DA-director-comercial.md` |
| [03-PF-procesos-y-finops.md](03-PF-procesos-y-finops.md) | `PF` Procesos BPMN y FinOps (`S1`, `S5`) | `[STATSOLBI]` | `roles/PF-procesos-y-finops.md` |
| [04-DS-product-owner-datos.md](04-DS-product-owner-datos.md) | `DS` Chief Data Steward (`S4`, Ley 1581) | Ambas | `roles/DS-product-owner-datos.md` |
| [05-DO-dataops-y-plataforma.md](05-DO-dataops-y-plataforma.md) | `DO` DataOps, Plataforma y DevOps (`S6`) | Ambas | `roles/DO-dataops-y-plataforma.md` |
| [06-CI-cientifico-datos-y-software.md](06-CI-cientifico-datos-y-software.md) | `CI` Ciencia de Datos y Software (`S2`, `S6`) | `[STATSOLBI]` | `roles/CI-cientifico-datos-y-software.md` |
| [07-BI-analitica-bi-ux.md](07-BI-analitica-bi-ux.md) | `BI` Analítica BI y Diseño UX (`S3`) | `[DAGROBI]` | `roles/BI-analitica-bi-ux.md` |
| [08-HR-FIN-talento-finanzas-legal.md](08-HR-FIN-talento-finanzas-legal.md) | `HR-FIN` Talento, Finanzas y Legal | Ambas | `roles/HR-FIN-talento-finanzas-legal.md` |
| [09-TRANSVERSAL-facturador-puc.md](09-TRANSVERSAL-facturador-puc.md) | Facturación `[DAGROBI]` / `[STATSOLBI]` y PUC | Ambas | `02-procesos-misionales.md` |
| [10-TRANSVERSAL-gestor-crm-jira.md](10-TRANSVERSAL-gestor-crm-jira.md) | Operación diaria GitHub CRM ↔ Jira `CRM-XX` | Ambas | `02-procesos-misionales.md` |
| [11-TRANSVERSAL-produccion-documental.md](11-TRANSVERSAL-produccion-documental.md) | Producción documental empresarial y legal | Ambas | [Operación corporativa](../docs/operacion-corporativa.md) |
