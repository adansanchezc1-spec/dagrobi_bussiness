# Ficha BPMN del Rol `DIR` — Director General / Managing Partner (CEO)

**Unidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Tipos de proceso que lidera:** Estratégicos (`P-EST-01`, `P-EST-02`) · Aprobaciones críticas (`P-MIS-01`, `P-APO-02`)  
**Políticas clave:** `POL-01`, `POL-04`, `POL-06`, `POL-08` · **Agente asociado:** `agents/01-DIR-director-general.md`

## Flujo Operativo BPMN del Rol `DIR`

```mermaid
flowchart TD
    START(("Inicio: Ciclo Mensual / Solicitud Escalamiento")) --> D1["Revisar Dashboard Contable: Ingresos [DAGROBI] vs [STATSFIRMCO], Caja y P&G"]
    D1 --> D2["Revisar Pipeline GitHub CRM y Tablero Jira CRM"]
    D2 --> G1{"¿Existen aprobaciones pendientes? (Descuento especial / Gasto >$1M / Contrato)"}
    G1 -->|"Descuento o Contrato B2B"| D3["Verificar margen y checklist legal (10-legal/plantillas/)"]
    D3 --> D4["Aprobar o rechazar por escrito en Issue CRM"]
    G1 -->|"Gasto > $1.000.000 COP"| D5["Validar presupuesto y control SoD (POL-06) -> Aprobar a HR-FIN"]
    G1 -->|"Riesgo Legal / Seguridad"| D6["Activar plan correctivo con DO / HR-FIN en Jira"]
    G1 -->|"Ninguna"| D7["Actualizar metas estratégicas trimestrales"]
    D4 & D5 & D6 & D7 --> END(("Fin: Decisión Trazada"))
```

## Reglas Obligatorias del Rol
- **DEBE** aprobar por escrito todo gasto > \$1.000.000 COP y todo descuento fuera de la matriz oficial.
- **DEBE** revisar mensualmente la tabla de vigencias legales (`Base/docs/10-legal/INDEX.md`) y la ecuación patrimonial.
- **NO DEBE** omitir el registro escrito de decisiones comerciales o técnicas en GitHub CRM / Jira.
