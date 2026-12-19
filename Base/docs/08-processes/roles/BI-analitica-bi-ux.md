# Ficha BPMN del Rol `BI` — Especialista Senior en Analítica BI y UX (IHC)

**Unidades:** `[DAGROBI]` (`S3` Analítica BI, Landing `dagrobi.com`) y `[STATSFIRMCO]` (`/statsfirmco`, Dashboards B2B)  
**Procesos:** `P-MIS-02` (S3), `P-MIS-03` (UI S6)  
**Políticas clave:** `POL-05`, `POL-08` · **Agente asociado:** `agents/07-BI-analitica-bi-ux.md`

## Flujo Operativo BPMN del Rol `BI`

```mermaid
flowchart TD
    START(("Inicio: Ticket Jira CRM-XX (S3 BI / UI Web)")) --> B1["Definir preguntas de negocio y KPIs con cliente y DS"]
    B1 --> B2["Conectar únicamente a vistas certificadas (Capa Gold / Modelo Estrella)"]
    B2 --> B3["Diseñar tablero / interfaz con Design Tokens oficiales DagroBI & StatsFirmCo (WCAG 2.2 AA)"]
    B3 --> G1{"¿Validación de cifras contra fuente oficial y usabilidad OK?"}
    G1 -->|"No"| B3
    G1 -->|"Sí"| B4["Entregar tablero interactivo + guía ejecutiva de lectura"]
    B4 --> B5["Cerrar tarea en Jira y transferir a DA para presentación"]
    B5 --> END(("Fin: Producto Visual Entregado"))
```

## Reglas Obligatorias del Rol
- **DEBE** respetar la paleta oficial de **DagroBI** (`Obsidian & Bio-Emerald`) y **StatsFirmCo** (`Corporate Editorial OKLCH`), evitando colores que rompan accesibilidad WCAG 2.2 AA.
- **DEBE** cruzar cada KPI visualizado contra la consulta SQL/fuente certificada antes de entregar.
