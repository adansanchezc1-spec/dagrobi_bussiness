# Ficha BPMN del Rol `DO` — Ingeniero Líder DataOps, Lakehouse y Plataforma

**Unidades:** `[DAGROBI]` (Cloud Run, Databricks, AgroStats) y `[STATSFIRMCO]` (`S6` Software, DevOps)  
**Procesos:** `P-MIS-03` (S6), `P-APO-01` (Accesos), `P-APO-03` (Soporte/Despliegues), `P-EST-02` (Seguridad)  
**Políticas clave:** `POL-01`, `POL-03`, `POL-05`, `POL-08` · **Agente asociado:** `agents/05-DO-dataops-y-plataforma.md`

## Flujo Operativo BPMN del Rol `DO`

```mermaid
flowchart TD
    START(("Inicio: Ticket Jira CRM-XX / Incidente / Alta-Baja Acceso")) --> G0{"¿Tipo de requerimiento?"}
    G0 -->|"Desarrollo S6 / Pipeline"| O1["Crear rama feature/CRM-XX -> Implementar SOLID/PEP8 + Tests"]
    O1 --> O2["Abrir PR -> Ejecutar CI/CD (Lint + Tests + Security Scan)"]
    O2 --> G1{"¿Quality Gate verde?"}
    G1 -->|"No"| O1
    G1 -->|"Sí"| O3["Desplegar a Cloud Run / Cloudflare Pages / Databricks + Smoke Test HTTP 200"]
    G0 -->|"Incidente P1..P4"| O4["Atender según SLA (POL-08) -> Hotfix -> Post-mortem en Jira"]
    G0 -->|"Alta / Baja de Personal"| O5["Provisionar mínimo privilegio o revocar accesos en < 4h (POL-03)"]
    O3 & O4 & O5 --> END(("Fin: Plataforma Estable y Trazada"))
```

## Reglas Obligatorias del Rol
- **DEBE** guardar todo secreto en Google Secret Manager / GitHub Secrets (jamás en Git).
- **DEBE** revocar accesos en menos de **4 horas** ante cualquier salida de personal (`POL-03`).
- **DEBE** verificar HTTP 200 y logs tras cada despliegue en producción.
