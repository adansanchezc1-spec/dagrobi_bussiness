# Procesos de Apoyo (BPMN) — DagroBI & StatsFirmCo

**Tipo de proceso:** Apoyo (Talento, Accesos, Compras/Gastos, Soporte Técnico y Habeas Data)  
**Políticas vinculadas:** `POL-01`, `POL-02`, `POL-03`, `POL-04`, `POL-06`, `POL-08`  

---

## P-APO-01: Contratación, Onboarding y Gestión de Accesos (Alta y Baja)

```mermaid
flowchart LR
    START(("Inicio: Nueva Contratación o Retiro")) --> G0{"¿Alta o Baja?"}
    G0 -->|"Alta"| A1["HR-FIN: Firmar contrato + NDA + archivar PDF en Drive Legal"]
    A1 --> A2["DO: Crear accesos mínimo privilegio (GitHub, Jira, Correo, Cloud)"]
    A2 --> A3["PF / HR-FIN: Inducción al Portal Interno, Políticas, BPMN y Agente de Rol"]
    A3 --> END1(("Fin: Empleado Activo"))
    G0 -->|"Baja"| B1["HR-FIN: Notificar retiro a DO el mismo día"]
    B1 --> B2["DO: Revocar todos los accesos y rotar tokens compartidos en < 4h"]
    B2 --> B3["HR-FIN: Liquidación final y cierre de expediente en Drive Legal"]
    B3 --> END2(("Fin: Offboarding Cerrado"))
```

---

## P-APO-02: Compras, Gastos Operativos y Tesorería (Con Control SoD)

```mermaid
flowchart LR
    START(("Inicio: Necesidad de Gasto Cloud / Licencias / Proveedor")) --> C1["Solicitante: Registrar solicitud con cotización y cuenta PUC"]
    C1 --> G1{"¿Valor > $1.000.000 COP?"}
    G1 -->|"Sí"| C2["DIR: Aprobar gasto por escrito (POL-04 / POL-06)"]
    G1 -->|"No"| C3["HR-FIN: Validar presupuesto y proveedor con NIT DIAN"]
    C2 --> C3
    C3 --> C4["HR-FIN: Ejecutar pago y registrar Egreso EG-XXXX en Suite Contable (< 5 días)"]
    C4 --> C5["Sistema: Contabilizar Gasto + IVA Descontable (240802) + ReteFuente (236540)"]
    C5 --> END(("Fin: Gasto Contabilizado"))
```

---

## P-APO-03: Soporte Postventa, Incidentes y Cambios en Producción

```mermaid
flowchart LR
    START(("Inicio: Incidente o Solicitud Cliente")) --> S1["DA / Cliente: Crear Issue [SUPPORT] en GitHub CRM (etiqueta sync:jira)"]
    S1 --> S2["GitHub Actions: Crear ticket CRM-XX en Jira automáticamente"]
    S2 --> S3["DO: Clasificar severidad SLA (P1 <2h, P2 <8h, P3 <24h, P4 <48h)"]
    S3 --> S4["DO / CI: Investigar, corregir en rama fix/CRM-XX y correr pruebas"]
    S4 --> G1{"¿Tests pasan y verificación en producción OK?"}
    G1 -->|"No"| S4
    G1 -->|"Sí"| S5["DO: Cerrar ticket Jira y comentar solución en GitHub CRM"]
    S5 --> S6["DA: Confirmar satisfacción del cliente"]
    S6 --> END(("Fin: Incidente Resuelto"))
```

---

## P-APO-04: Protección de Datos y Atención de Solicitudes ARCO (Ley 1581)

```mermaid
flowchart LR
    START(("Inicio: Consulta o Reclamo de Titular de Datos")) --> D1["HR-FIN: Registrar solicitud en Drive Legal (Protección de Datos)"]
    D1 --> G1{"¿Consulta (10 días hábiles) o Reclamo/Supresión (15 días)?"}
    G1 -->|"Consulta"| D2["DS: Ubicar datos almacenados en CRM, Cloud SQL o Analytics"]
    G1 -->|"Reclamo / Supresión"| D3["DS + DO: Rectificar o anonimizar/eliminar registro en todos los sistemas"]
    D2 --> D4["HR-FIN: Enviar respuesta formal al titular dentro del plazo legal"]
    D3 --> D4
    D4 --> END(("Fin: PQR ARCO Cerrada"))
```
