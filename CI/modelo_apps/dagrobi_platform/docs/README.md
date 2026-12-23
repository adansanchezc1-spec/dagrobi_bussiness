# Centro de Documentación Técnica · DagroBI (`v4.3.0`)

**Plataforma**: DagroBI · BI Empresarial, Ciencia de Datos e Ingeniería de Software Adaptable  
**Marco de Trabajo**: **PDCO** (*Plan · Development · Control · Operations*)  
**Estándares**: SWEBOK v4 · DAMA-DMBOK 2 · IEEE 830 / ISO 29148 · SOLID · Ley 1581 de 2012

---

## Mapa Documental por Fase PDCO

```mermaid
flowchart LR
    PLAN["PLAN\nanalysis/bi-empresarial-audit.md\n02-architecture/adr/ADR-008..013"] --> DEV["DEVELOPMENT\n02-architecture/bi-empresarial-c4.md\n02-architecture/kpi-catalog-guide.md\n03-bpmn/bi-empresarial-onboarding.md"]
    DEV --> CTRL["CONTROL\n06-testing/quality-gates.md\ntests/unit + tests/integration + locustfile.py"]
    CTRL --> OPS["OPERATIONS\n07-operations/runbook.md\nscripts/new_tenant.py"]
```

## Índice de Documentos Vigentes

| Área | Documento | Propósito |
|---|---|---|
| **Auditoría inicial** | [bi-empresarial-audit.md](analysis/bi-empresarial-audit.md) | Diagnóstico de módulos, seguridad multi-tenant y plan por fases. |
| **Arquitectura C4** | [bi-empresarial-c4.md](02-architecture/bi-empresarial-c4.md) | Contexto, contenedores (`api`, `web`, `bi-studio`, `bi-dash`, PG RLS, Redis) y capas hexagonales. |
| **Catálogo de KPIs** | [kpi-catalog-guide.md](02-architecture/kpi-catalog-guide.md) | Referencia oficial de los 31 KPIs (Finanzas, Contabilidad, Talento Humano), fórmulas y privacidad. |
| **ADRs** | `02-architecture/adr/ADR-008` a `ADR-015` | Decisiones de RLS, gateway auth, ingesta segura, fábrica de soluciones, stacks por rol y módulos adaptables. |
| **Proceso BPMN** | [bi-empresarial-onboarding.md](03-bpmn/bi-empresarial-onboarding.md) | Flujo completo desde manifiesto/Estudio hasta `DashboardSpec` en `bi-dash`. |
| **Calidad y Gates** | [quality-gates.md](06-testing/quality-gates.md) | Puertas de calidad (`ruff`, `pytest >= 85%`, RLS, OWASP). |
| **Operación** | [runbook.md](07-operations/runbook.md) | Despliegue Compose/Prod/Cloud Build, `scripts/new_tenant.py`, Locust y respaldos. |
