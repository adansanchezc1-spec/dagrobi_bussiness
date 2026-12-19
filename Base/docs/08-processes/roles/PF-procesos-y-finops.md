# Ficha BPMN del Rol `PF` — Consultor Senior de Procesos BPMN y FinOps

**Unidades:** `[STATSFIRMCO]` (Servicios `S1` y `S5`) y mejora interna `DagroBI & StatsFirmCo`  
**Procesos:** `P-MIS-02` (S1/S5), `P-MIS-03` (Fase PLAN S6), `P-EST-01` (Eficiencia)  
**Políticas clave:** `POL-05`, `POL-08` · **Agente asociado:** `agents/03-PF-procesos-y-finops.md`

## Flujo Operativo BPMN del Rol `PF`

```mermaid
flowchart TD
    START(("Inicio: Ticket Jira CRM-XX (S1 BPMN / S5 FinOps / Plan S6)")) --> P1["Ejecutar Kick-off y levantar situación AS-IS con cliente"]
    P1 --> P2["Identificar cuellos de botella, costos ocultos y riesgos operativos"]
    P2 --> P3["Modelar procesos TO-BE en BPMN 2.0 + matriz RACI + KPIs FinOps"]
    P3 --> G1{"¿Validado contra ISO 9001 y datos reales (cero cifras ficticias)?"}
    G1 -->|"No"| P3
    G1 -->|"Sí"| P4["Presentar entregable, plan de ahorro y roadmap de implementación"]
    P4 --> P5["Cerrar tarea en Jira y subir documentación al repositorio del proyecto"]
    P5 --> END(("Fin: Proceso / FinOps Entregado"))
```

## Reglas Obligatorias del Rol
- **DEBE** modelar primero (diagrama BPMN / SRS) antes de que ingeniería escriba código.
- **DEBE** sustentar todo ahorro FinOps con datos verificables del cliente o de la nube (Google Cloud / Databricks).
