# Ficha BPMN del Rol `DA` — Director Comercial (*Account Owner*)

**Unidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Procesos:** `P-MIS-01` (Ventas CRM), apoyo a `P-MIS-04` (Cobro) y `P-APO-03` (Postventa)  
**Políticas clave:** `POL-02`, `POL-03`, `POL-04`, `POL-08` · **Agente asociado:** `agents/02-DA-director-comercial.md`

## Flujo Operativo BPMN del Rol `DA`

```mermaid
flowchart TD
    START(("Inicio: Nuevo Lead B2B")) --> A1["Crear Issue [DEAL] en GitHub CRM con unidad [DAGROBI] o [STATSFIRMCO]"]
    A1 --> A2["Primer contacto en < 4h hábiles (POL-08) y calificación BANT"]
    A2 --> G1{"¿Califica?"}
    G1 -->|"No"| A3["Etiquetar stage:lost + documentar motivo + cerrar Issue"]
    G1 -->|"Sí"| A4["Coordinar demo / diagnóstico con PF, CI o BI y registrar Issue [ACT]"]
    A4 --> A5["Cotizar con Base/prices/README.md (rebajas -12%..-35%)"]
    A5 --> A6["Enviar propuesta desde correo @dagrobi.com y dar seguimiento cada <=7 días"]
    A6 --> G2{"¿Cliente aprueba?"}
    G2 -->|"No"| A3
    G2 -->|"Sí"| A7["Completar checklist legal B2B + etiquetar stage:won y sync:jira"]
    A7 --> A8["Notificar a HR-FIN para facturación FE-XXXX (50% anticipo)"]
    A3 & A8 --> END(("Fin: Ciclo Comercial Cerrado"))
```

## Reglas Obligatorias del Rol
- **DEBE** registrar todo prospecto y seguimiento en GitHub CRM (`dagrobi_bussiness/issues`) y nunca dejar un lead abierto >7 días sin actividad.
- **DEBE** indicar claramente si la venta es **`[DAGROBI]`** o **`[STATSFIRMCO]`** antes de pasar a Jira y Contabilidad.
- **NO DEBE** prometer precios fuera del tarifario ni fechas de entrega técnica sin validación de `PF`/`DO`.
