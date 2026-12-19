# Marco Maestro de Políticas y Reglas Corporativas — DagroBI & StatsFirmCo

**Entidad Legal y Unidades:** DagroBI (Plataforma & Analítica Agro) y StatsFirmCo (Subempresa de Consultoría, Procesos, Ciencia de Datos e Ingeniería de Software)  
**NIT Oficial:** `1019606600-1`  
**Dominios:** `https://dagrobi.com` · `https://dagrobi.com/statsfirmco`  
**Versión:** `1.0.0` · **Fecha:** `2026-12-19`  
**Estado:** Borrador operativo interno *(los aspectos jurídicos y laborales deben ser validados por asesoría legal externa antes de su firma contractual)*

---

## 1. Principio General de Cumplimiento
Todo colaborador, contratista y líder de **DagroBI** y **StatsFirmCo** debe conocer y aplicar estas políticas. Todas las reglas se redactan de forma explícita con verbos de obligación (**DEBE** / **NO DEBE**) y están enlazadas a los procesos BPMN (`Base/docs/08-processes/`) y a los agentes por rol (`agents/`).

## 2. Índice de Políticas Corporativas

| Código | Documento | Alcance principal | Responsable | Revisión |
| :--- | :--- | :--- | :--- | :--- |
| `POL-01` | [01-seguridad-de-la-informacion.md](01-seguridad-de-la-informacion.md) | Secretos, contraseñas, repositorios, backups, incidentes | `DO` / `DIR` | Semestral |
| `POL-02` | [02-proteccion-de-datos-ley-1581.md](02-proteccion-de-datos-ley-1581.md) | Habeas Data Colombia (Ley 1581 de 2012), datos de clientes y empleados | `DS` / `HR-FIN` | Anual |
| `POL-03` | [03-uso-de-herramientas-y-accesos.md](03-uso-de-herramientas-y-accesos.md) | GitHub, Jira, CRM, correo corporativo, Google Cloud, Databricks | `DO` / `HR-FIN` | Semestral |
| `POL-04` | [04-facturacion-cobro-y-gastos.md](04-facturacion-cobro-y-gastos.md) | Facturación `[DAGROBI]` y `[STATSFIRMCO]`, tarifas, rebajas, gastos y PUC | `HR-FIN` / `DA` | Semestral |
| `POL-05` | [05-calidad-de-datos-y-codigo.md](05-calidad-de-datos-y-codigo.md) | Cero datos ficticios, DAMA-DMBOK, SWEBOK, SOLID, pruebas y CI/CD | `DS` / `DO` / `CI` | Semestral |
| `POL-06` | [06-segregacion-de-funciones-y-etica.md](06-segregacion-de-funciones-y-etica.md) | Conflictos de interés, SoD, confidencialidad y código de conducta | `DIR` / `HR-FIN` | Anual |
| `POL-07` | [07-uso-de-ia-y-agentes.md](07-uso-de-ia-y-agentes.md) | Uso seguro de agentes Markdown, LLMs, privacidad y verificación humana | `CI` / `DS` | Semestral |
| `POL-08` | [08-trabajo-remoto-y-operaciones.md](08-trabajo-remoto-y-operaciones.md) | Horarios, comunicación, entregas, SLAs y continuidad operativa | `DIR` / `PF` | Anual |

## 3. Reglas Transversales Innegociables (Resumen Rápido)
1. **Separación de marca:** Todo servicio, factura y entregable **DEBE** indicar explícitamente si pertenece a **`[DAGROBI]`** o a **`[STATSFIRMCO]`**.
2. **Cero secretos en Git:** **NO DEBE** subirse ninguna contraseña, API Token, llave privada o `.env` real a ningún repositorio.
3. **Privacidad de repositorios:** El repositorio corporativo `dagrobi_bussiness` **DEBE** permanecer **PRIVADO**. Los documentos legales con datos personales **NO DEBEN** subirse a sitios públicos.
4. **Trazabilidad CRM → Jira → Contabilidad:** Todo cliente B2B **DEBE** entrar por el CRM (GitHub Issues), pasar a Jira (`sync:jira` / `stage:won`) para entrega técnica y facturarse con `NIT 1019606600-1` en la suite contable.
5. **Cero datos ficticios en entregables:** Ningún análisis, tablero o modelo para clientes **DEBE** contener cifras inventadas o sin fuente oficial trazable.
