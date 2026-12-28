# Documentación de API REST — Hub Corporativo Unificado BFF v3.1
**Base URL**: `/admin-api` | **Autenticación**: `Authorization: Bearer <HMAC-SHA256 Token>`  
**Fase PDCO**: `DEVELOPMENT` | **Skill Activa**: `03-development`

| Método | Ruta | Permiso RBAC | Descripción |
| :---: | :--- | :--- | :--- |
| `GET` | `/admin-api/health` | Público | Healthcheck del servicio FastAPI BFF (`v3.1.0`). |
| `POST` | `/admin-api/auth/login` | Público | Autentica y retorna token + `role`, `area`, `team`, `allowed_modules`, `bpmn_processes`. |
| `GET` | `/admin-api/auth/me` | Autenticado | Perfil actual del usuario con rol BPMN, área y módulos autorizados. |
| `GET/POST` | `/admin-api/auth/users` | `users:manage` (`DIR`/`ADMIN`) | Listar y crear usuarios asignando cualquiera de los **8 roles BPMN**. |
| `GET` | `/admin-api/dashboard/deliverables` | `dashboard:read` | Resumen de avance de entregables (`DAG`, `CRM`, GitHub CRM y Linear). |
| `GET/POST` | `/admin-api/crm/issues` | `crm:read` / `crm:write` | CRM aislado estrictamente a etiquetas `crm:*` en GitHub. |
| `GET` | `/admin-api/jira/projects` | `jira:read` | Lista proyectos de Jira Cloud (`DAG`, `CRM`). |
| `GET/POST` | `/admin-api/jira/issues` | `jira:read` / `jira:write` | Lista filtrable por `?project_key=DAG\|CRM\|ALL`; crea por defecto en `DAG`. |
| `GET/POST` | `/admin-api/linear/issues` | `linear:read` / `linear:write` | CRUD completo de Linear (`teams`, `issues`, `comments`, `state`). |
| `GET/POST` | `/admin-api/mail/messages` & `/send` | `mail:access` | Correo corporativo vía `EmailProviderPort` (SMTP o borradores locales). |
| `GET` | `/admin-api/alerts/compliance` | `alerts:read` | Advertencias proactivas IA por incumplimientos SLA en Jira y PRs GitHub. |
| `POST` | `/admin-api/pancha/chat` | `pancha:use` | Chat con **Pancha AI Business** (DeepSeek V3 / Qwen). |
| `POST` | `/admin-api/pancha/actions/{id}/approve` | `pancha:use` + permiso acción | Aprueba y ejecuta una acción propuesta (*Human-in-the-Loop* ISO 42001). |
| `POST` | `/admin-api/pancha/actions/{id}/reject` | `pancha:use` | Rechaza una acción propuesta dejando log auditable. |
