# Procesos Estratégicos (BPMN) — DagroBI & StatsFirmCo

**Tipo de proceso:** Estratégico (Dirección, Presupuesto, Riesgos y Cumplimiento)  
**Políticas vinculadas:** `POL-01`, `POL-04`, `POL-06`  

---

## P-EST-01: Planeación Estratégica y Presupuesto Anual (`[DAGROBI]` + `[STATSFIRMCO]`)

```mermaid
flowchart LR
    START(("Inicio: Q4 / Revisión Trimestral")) --> P1["DIR: Definir metas ingresos [DAGROBI] y [STATSFIRMCO]"]
    P1 --> P2["HR-FIN: Extraer P&G, Balance y flujo de caja desde Suite Contable"]
    P2 --> P3["DA: Proyectar pipeline comercial CRM (S1–S6 + SaaS)"]
    P3 --> P4["DO / PF: Estimar presupuesto Cloud Run, Databricks y horas equipo"]
    P4 --> G1{"¿Margen proyectado >= objetivo y caja positiva?"}
    G1 -->|"No"| P5["DIR + HR-FIN: Ajustar tarifas, gastos o metas comerciales"]
    P5 --> P4
    G1 -->|"Sí"| P6["DIR: Aprobar presupuesto anual y registrar acta en Legal/INDEX.md"]
    P6 --> END(("Fin: Plan Vigente"))
```

### Reglas del proceso
- **DEBE** separarse la meta de ingresos recurrentes **`[DAGROBI]`** (SaaS / S3 / DataMaster-AI) de los proyectos de consultoría y software **`[STATSFIRMCO]`** (S1, S2, S4, S5, S6).
- **DEBE** revisarse el cumplimiento real contra presupuesto el primer lunes de cada mes usando el Estado de Resultados de la Suite Contable.

---

## P-EST-02: Gobierno de Riesgos, Cumplimiento Legal y Auditoría

```mermaid
flowchart LR
    START(("Inicio: Revisión Mensual / Nuevo Contrato")) --> R1["HR-FIN: Revisar tabla de vigencias en 10-legal/INDEX.md"]
    R1 --> G1{"¿Documento o licencia vence en < 30 días?"}
    G1 -->|"Sí"| R2["HR-FIN / DO: Gestionar renovación (DIAN, Cámara, Dominio, Cloud)"]
    R2 --> R3["DIR: Revisar y aprobar renovación"]
    G1 -->|"No"| R4["DO: Auditar accesos GitHub, Jira, Cloud, 2FA y backups .sqlite"]
    R3 --> R4
    R4 --> G2{"¿Hallazgo de seguridad o SoD?"}
    G2 -->|"Sí"| R5["DO + DIR: Abrir ticket P1/P2 en Jira y remediar en < 24h"]
    G2 -->|"No"| R6["HR-FIN: Registrar cierre de auditoría en audit_log"]
    R5 --> R6
    R6 --> END(("Fin: Cumplimiento Verificado"))
```
