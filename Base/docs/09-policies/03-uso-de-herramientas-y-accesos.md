# POL-03 — Política de Uso de Herramientas, Cuentas y Accesos

**Entidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Responsable:** `DO` (Plataforma) y `HR-FIN` (Onboarding/Offboarding)  

---

## 1. Herramientas Oficiales y Reglas de Uso

| Herramienta | Uso autorizado | Regla clave |
| :--- | :--- | :--- |
| **GitHub (`dagrobi_bussiness`)** | CRM (Issues), documentación corporativa, políticas, BPMN, agentes | **DEBE** mantenerse **PRIVADO**. Todo lead usa Issue Forms. |
| **GitHub (`dagrobi-accounting`)** | Hosting público estático de la app contable | **NO DEBE** contener datos reales de clientes ni secretos. |
| **Jira (`dagrobi.atlassian.net`)** | Gestión técnica de sprints, onboarding y soporte (proyecto `CRM`) | **DEBE** enlazarse desde GitHub mediante etiqueta `sync:jira` o `stage:won`. |
| **Contabilidad (`dagrobi-accounting`)** | Emisión de facturas, gastos, Libro Diario y Estados Financieros | Cada usuario **DEBE** operar con su propio rol RBAC (`ADMIN`, `CONTADOR`, `FACTURADOR`, `AUDITOR`). |
| **Google Cloud / Databricks** | Producción de `dagrobi.com`, `dagrobi.com/statsfirmco` y Lakehouse | Acceso bajo principio de mínimo privilegio (IAM). |
| **Correo Corporativo (`@dagrobi.com`)** | Comunicación comercial, propuestas y soporte B2B | **NO DEBE** usarse correo personal para enviar propuestas formales ni facturas. |

## 2. Reglas de Gestión de Accesos (Alta y Baja)
- **Principio de mínimo privilegio:** Cada empleado **DEBE** recibir únicamente los permisos necesarios para su rol (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`).
- **Cuentas individuales:** **NO DEBE** compartirse una misma contraseña o cuenta entre dos personas.
- **Revocación en salida (Offboarding):** Al terminar cualquier vínculo laboral o contractual, `HR-FIN` **DEBE** notificar a `DO` el mismo día para revocar accesos en GitHub, Jira, Cloud, Drive y Contabilidad en menos de **4 horas**.
