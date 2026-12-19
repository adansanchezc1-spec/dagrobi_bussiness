# POL-08 — Política de Trabajo Remoto, Comunicación y Acuerdos de Nivel de Servicio (SLA)

**Entidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Responsable:** `DIR` (Dirección General) y `PF` (Procesos y FinOps)  

---

## 1. Operación Remota y Comunicación
- Toda decisión técnica, compromiso con cliente o cambio de alcance **DEBE** quedar registrado por escrito en **GitHub CRM** (comercial) o **Jira** (técnico/entrega). Lo que no está en un ticket o acta formal no se considera comprometido.
- Los canales de respuesta rápida (WhatsApp Business / chat) sirven para coordinación ágil, pero todo entregable formal **DEBE** enviarse por correo corporativo `@dagrobi.com` o enlace oficial del repositorio/portal.

## 2. Acuerdos de Nivel de Servicio (SLA Internos y B2B)

| Tipo de solicitud | Tiempo máximo de primera respuesta | Canal oficial |
| :--- | :--- | :--- |
| Lead comercial nuevo (`dagrobi.com` / `statsfirmco`) | **< 4 horas hábiles** | GitHub CRM (`crm:lead`) + Correo/WhatsApp |
| Seguimiento de oportunidad abierta | **Máximo cada 7 días** *(alerta automática `crm:needs-followup`)* | GitHub CRM (`crm:activity`) |
| Soporte `P1 Crítica` (caída de producción) | **< 2 horas** | Jira (`CRM`) + GitHub (`crm:support`) |
| Soporte `P2 Alta` (bloqueo funcional) | **< 8 horas hábiles** | Jira (`CRM`) |
| Soporte `P3 Media` / Onboarding | **< 24 horas hábiles** | Jira (`CRM`) |
| Consulta general `P4 Baja` | **< 48 horas hábiles** | Correo / Jira |

## 3. Disciplina Operativa
- Cada proyecto B2B de **DagroBI** o **StatsFirmCo** **DEBE** tener un acta de inicio (alcance, cronograma, responsables) y un acta de entrega/cierre firmada por el cliente.
- Toda reunión con clientes **DEBE** resumirse en un comentario en el Issue del CRM o ticket de Jira el mismo día.
