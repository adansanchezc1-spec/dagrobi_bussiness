# Procesos Misionales (BPMN) — Cadena de Valor DagroBI & StatsFirmCo

**Tipo de proceso:** Misional (Ventas B2B, Entrega Técnica S1–S6 y Facturación)  
**Políticas vinculadas:** `POL-03`, `POL-04`, `POL-05`, `POL-08`  

---

## P-MIS-01: Captación, Calificación y Cierre Comercial (GitHub CRM)

```mermaid
flowchart LR
    START(("Inicio: Lead entra por dagrobi.com, /statsfirmco o WhatsApp")) --> M1["DA: Crear Issue CRM [DEAL] con unidad [DAGROBI] o [STATSFIRMCO]"]
    M1 --> M2["DA: Contactar en < 4h hábiles y calificar BANT (POL-08)"]
    M2 --> G1{"¿Lead calificado?"}
    G1 -->|"No"| M3["DA: Etiquetar stage:lost con motivo y cerrar Issue"]
    M3 --> END1(("Fin: Descartado"))
    G1 -->|"Sí"| M4["DA + PF/CI: Ejecutar demo o diagnóstico técnico y registrar [ACT]"]
    M4 --> M5["DA: Cotizar con matriz Base/prices/README.md (-12%..-35%)"]
    M5 --> G2{"¿Requiere descuento fuera de matriz?"}
    G2 -->|"Sí"| M6["DIR: Aprobar o rechazar excepción por escrito"]
    G2 -->|"No"| M7["DA: Enviar propuesta formal desde correo @dagrobi.com"]
    M6 --> M7
    M7 --> G3{"¿Cliente acepta propuesta?"}
    G3 -->|"No"| M3
    G3 -->|"Sí"| M8["DA: Verificar checklist legal B2B + etiquetar stage:won y sync:jira"]
    M8 --> M9["GitHub Actions: Crear ticket CRM-XX en Jira automáticamente"]
    M9 --> END2(("Fin: Pasa a Entrega y Facturación"))
```

---

## P-MIS-02: Entrega de Servicios de Consultoría y Analítica (`S1–S5` + SaaS)

```mermaid
flowchart LR
    START(("Inicio: Ticket CRM-XX en Jira + Anticipo 50% confirmado")) --> E1["PF / DS: Reunión Kick-off y Acta de Inicio (alcance y fuentes)"]
    E1 --> E2["DS / DO: Ingesta y curaduría de datos (DAMA-BOK / Cero datos ficticios)"]
    E2 --> E3["CI / BI / PF: Ejecución técnica (BPMN, ML/Simplex, BI o FinOps)"]
    E3 --> G1{"¿Pasa Puertas de Calidad QG-1..QG-5 y POL-05?"}
    G1 -->|"No"| E4["Equipo Técnico: Corregir hallazgos y re-ejecutar pruebas"]
    E4 --> G1
    G1 -->|"Sí"| E5["DA + Equipo: Presentación de entregables y Acta de Cierre firmada"]
    E5 --> E6["DO / HR-FIN: Cerrar ticket Jira y habilitar cobro del 50% restante"]
    E6 --> END(("Fin: Proyecto Entregado"))
```

---

## P-MIS-03: Entrega de Servicio `S6` — Ingeniería de Software (`[STATSFIRMCO]`)

```mermaid
flowchart LR
    START(("Inicio: Ticket CRM-XX (S6 Express / Estándar / Corporativo)")) --> S1["PF / CI: Fase PLAN — SRS (RF/RNF), entidades y casos de uso"]
    S1 --> S2["DO / CI: Fase ARCHITECTURE — Diagramas UML, SOLID, ADR y BD"]
    S2 --> G1{"¿Arquitectura aprobada por cliente y líder técnico?"}
    G1 -->|"No"| S2
    G1 -->|"Sí"| S3["DO / CI / BI: Fase DEVELOPMENT — Ramas feature/CRM-XX, Clean Code y PRs"]
    S3 --> S4["CI / GitHub Actions: Fase CONTROL — Lint, Pruebas Unitarias >80%, SAST"]
    S4 --> G2{"¿CI/CD en verde y revisión de pares aprobada?"}
    G2 -->|"No"| S3
    G2 -->|"Sí"| S5["DO: Fase OPERATIONS — Despliegue Cloud Run / Pages + verificación HTTP 200"]
    S5 --> S6["DA + DO: Entrega de repositorio, manual operativo y Acta de Cierre"]
    S6 --> END(("Fin: Software en Producción"))
```

---

## P-MIS-04: Facturación, Cobro y Contabilización Automática (PUC)

```mermaid
flowchart LR
    START(("Inicio: Deal Ganado o Hito de Entrega Cumplido")) --> F1["HR-FIN: Registrar cliente en Suite Contable con NIT validado DIAN Mód-11"]
    F1 --> F2["HR-FIN: Seleccionar servicios [DAGROBI] / [STATSFIRMCO] (S1–S6 o personalizado)"]
    F2 --> F3["Sistema: Calcular rebaja multi-servicio, IVA 19% y retenciones"]
    F3 --> F4["Sistema: Emitir factura FE-XXXX y generar asiento automático Partida Doble"]
    F4 --> F5["HR-FIN: Descargar PDF y enviar al cliente desde @dagrobi.com"]
    F5 --> G1{"¿Pago recibido en Bancos / Caja?"}
    G1 -->|"No (Vencido)"| F6["DA + HR-FIN: Gestión de cartera y seguimiento CRM"]
    F6 --> G1
    G1 -->|"Sí"| F7["HR-FIN: Registrar Recaudo en Suite Contable (111005 vs 130505)"]
    F7 --> F8["HR-FIN: Descargar backup .sqlite semanal a Drive privado"]
    F8 --> END(("Fin: Factura Pagada y Contabilizada"))
```
