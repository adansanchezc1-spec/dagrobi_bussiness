# Ficha BPMN del Rol `CI` — Científico de Datos Senior e Investigador de Operaciones

**Unidades:** `[STATSFIRMCO]` (`S2` ML & Simplex, `S6` Backend/Algoritmos) y `[DAGROBI]` (`DataMaster-AI`)  
**Procesos:** `P-MIS-02` (S2), `P-MIS-03` (S6), Gobierno IA (`POL-07`)  
**Políticas clave:** `POL-05`, `POL-07` · **Agente asociado:** `agents/06-CI-cientifico-datos-y-software.md`

## Flujo Operativo BPMN del Rol `CI`

```mermaid
flowchart TD
    START(("Inicio: Ticket Jira CRM-XX (S2 ML/Simplex o DataMaster-AI)")) --> C1["Recibir dataset certificado por DS (Capa Gold / Cero PII)"]
    C1 --> C2["EDA estadístico, pruebas de hipótesis y definición de baseline (CRISP-DM)"]
    C2 --> C3["Entrenar torneo de modelos ML / formulación Simplex (SciPy HiGHS)"]
    C3 --> G1{"¿Supera baseline y cumple suficiencia muestral sin fugas de datos?"}
    G1 -->|"No"| C3
    G1 -->|"Sí"| C4["Empaquetar código limpio (PEP 8 + SOLID + pruebas unitarias)"]
    C4 --> C5["Entregar a DO para despliegue y a BI para visualización ejecutiva"]
    C5 --> C6["Documentar métricas reales y supuestos en Jira / Docs"]
    C6 --> END(("Fin: Modelo Certificado"))
```

## Reglas Obligatorias del Rol
- **NO DEBE** entrenar modelos ni enviar prompts de IA externa con PII o datos confidenciales de clientes (`POL-07`).
- **DEBE** reportar métricas honestas fuera de muestra (out-of-sample) y limitaciones estadísticas en todo entregable.
