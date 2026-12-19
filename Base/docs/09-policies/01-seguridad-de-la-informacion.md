# POL-01 — Política de Seguridad de la Información

**Entidades:** DagroBI & StatsFirmCo (`NIT 1019606600-1`)  
**Responsable:** `DO` (Ingeniero Líder DataOps y Plataforma) y `DIR` (Dirección General)  
**Marco de referencia:** ISO/IEC 27001:2022 · OWASP ASVS  

---

## 1. Propósito y Alcance
Proteger la confidencialidad, integridad y disponibilidad de los activos de información, código fuente, bases de datos y credenciales de **DagroBI** y **StatsFirmCo**. Aplica a todos los roles (`DIR`, `DA`, `PF`, `DS`, `DO`, `CI`, `BI`, `HR-FIN`) y contratistas.

## 2. Reglas Obligatorias

### 2.1 Credenciales y Secretos
- **DEBE** utilizarse autenticación multifactor (2FA/MFA) obligatoria en GitHub, Atlassian/Jira, Google Cloud, Databricks, Cloudflare y correo corporativo.
- **NO DEBE** escribirse jamás una contraseña, API Token, llave SSH o archivo `.env` con credenciales reales en código fuente, comentarios, chats no seguros o repositorios Git.
- **DEBE** rotarse de inmediato (en menos de 24 horas) cualquier token o contraseña que se haya compartido por chat, correo o pantalla compartida.
- **DEBE** gestionarse todo secreto de producción en **Google Secret Manager** o **GitHub Actions Secrets**.

### 2.2 Clasificación de la Información
| Nivel | Ejemplos | Regla de almacenamiento |
| :--- | :--- | :--- |
| **Público** | Landing `dagrobi.com`, `dagrobi.com/statsfirmco`, blogs técnicos, app estática sin datos | Puede publicarse en web / GitHub Pages público |
| **Interno** | Políticas, procesos BPMN, agentes, manuales, CRM | Solo en repositorio privado o portal protegido con login |
| **Confidencial / Legal** | Contratos firmados, cédulas, RUT, nómina, bases SQLite contables, datos de clientes | Drive corporativo cifrado / Cloud SQL privado / Backup cifrado |

### 2.3 Respaldos y Continuidad
- **DEBE** descargarse un respaldo binario `.sqlite` de la Suite Contable al menos una vez por semana (o usar Supabase PostgreSQL con backups automáticos) y guardarlo en el Drive corporativo privado.
- **DEBE** reportarse cualquier sospecha de incidente de seguridad, phishing o fuga de credenciales a `DIR` y `DO` en menos de **2 horas**.

## 3. Excepciones y Sanciones
Cualquier excepción temporal requiere aprobación escrita de `DIR`. El incumplimiento reiterado o la filtración intencional de credenciales conlleva revocación inmediata de accesos y las medidas disciplinarias o contractuales correspondientes.
