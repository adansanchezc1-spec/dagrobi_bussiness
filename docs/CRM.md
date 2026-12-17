# CRM B2B de DagroBI

**Repositorio:** `adansanchezc1-spec/dagrobi_bussiness`

**Herramientas:** GitHub Issues, Issue Forms, GitHub Projects v2, GitHub Actions y Jira Cloud

## 1. Propósito

El CRM de DagroBI registra y gobierna el ciclo comercial B2B sin incorporar otra base de datos o licencia adicional. GitHub Issues representa las entidades operativas, GitHub Projects representa el tablero de seguimiento y GitHub Actions automatiza el flujo.

El modelo cubre:

- cuentas y empresas prospecto;
- leads y oportunidades;
- llamadas, demos y reuniones;
- onboarding y soporte postventa;
- seguimiento de oportunidades próximas a quedar sin atención;
- entrega técnica a Jira Cloud.

## 2. Entidades

| Entidad | Representación | Plantilla | Etiqueta |
|---|---|---|---|
| Cuenta | Issue de empresa | `.github/ISSUE_TEMPLATE/01-crm-account.yml` | `crm:account` |
| Oportunidad | Issue de venta | `.github/ISSUE_TEMPLATE/02-crm-deal.yml` | `crm:lead` |
| Actividad | Issue de seguimiento | `.github/ISSUE_TEMPLATE/03-crm-activity.yml` | `crm:activity` |
| Soporte | Issue postventa | `.github/ISSUE_TEMPLATE/04-crm-support-ticket.yml` | `crm:support` |

Cada entidad conserva el historial, los comentarios, los cambios de estado y las integraciones dentro de GitHub. Una oportunidad se puede relacionar manualmente con una cuenta mediante el número de su Issue.

## 3. Embudo comercial

Las etapas están representadas por etiquetas:

| Etiqueta | Etapa |
|---|---|
| `stage:new` | Lead nuevo |
| `stage:qualified` | Calificado |
| `stage:demo` | Demo o diagnóstico |
| `stage:proposal` | Propuesta enviada |
| `stage:negotiation` | Negociación |
| `stage:won` | Negocio ganado |
| `stage:lost` | Negocio perdido |

Además existen los canales `channel:landing`, `channel:whatsapp`, `channel:linkedin`, `channel:referido`, `channel:outbound` y `channel:evento`, según la configuración aplicada en cada lead.

## 4. Campos del Project

El proyecto **DagroBI CRM B2B** utiliza los siguientes campos:

| Campo | Uso |
|---|---|
| Entity Type | Tipo de registro CRM |
| Pipeline Stage | Etapa del proceso comercial |
| Service Line | Servicio o producto relacionado |
| Deal Value USD | Valor estimado de la oportunidad |
| Probability % | Probabilidad de cierre |
| Channel | Canal de adquisición |
| Priority | Severidad o prioridad |
| Expected Close | Fecha estimada de cierre |
| Next Follow-up | Próximo seguimiento |
| Jira Key | Identificador del ticket Jira vinculado |

El script `scripts/setup_crm_github_project.ps1` crea estos campos de forma idempotente y vincula el proyecto al repositorio.

## 5. Automatizaciones

### Incorporación al tablero

`.github/workflows/crm-project-sync.yml` escucha:

- la creación o etiquetado de Issues CRM;
- los eventos `repository_dispatch` de tipo `dagrobi_lead_created`.

Los Issues con una etiqueta `crm:*` se añaden al Project v2 cuando están configuradas `CRM_PROJECT_URL` y `CRM_PROJECT_TOKEN`.

Los leads capturados desde la web generan automáticamente un Issue con las etiquetas `crm:lead`, `stage:new` y `channel:landing`.

### Alerta de seguimiento

`.github/workflows/crm-stale-followup.yml` se ejecuta de lunes a viernes a las 13:00 UTC.

Busca leads abiertos sin actualización por más de siete días y aplica:

- `crm:needs-followup`;
- un comentario operativo indicando que se debe registrar seguimiento o cambiar la etapa.

Las oportunidades `stage:won` y `stage:lost` quedan excluidas.

### Sincronización con Jira

`.github/workflows/crm-jira-sync.yml` usa `scripts/jira_sync.py`.

La sincronización comienza cuando un Issue recibe `sync:jira` o `stage:won`. El adaptador:

1. crea el ticket en Jira mediante REST API v3;
2. añade las etiquetas `github-crm` y `dagrobi`;
3. añade la clave Jira al título del Issue, por ejemplo `[AGRO-42]`;
4. publica en GitHub el enlace al ticket Jira;
5. reenvía comentarios nuevos;
6. informa a Jira cuando el Issue se cierra.

Los comentarios generados por el bot llevan la marca `<!-- dagrobi-crm-jira-sync -->` para evitar bucles.

## 6. Configuración

### GitHub Actions variables

- `CRM_PROJECT_URL`: URL del Project v2.
- `JIRA_ISSUE_TYPE`: tipo Jira opcional; predeterminado `Task`.

### GitHub Actions secrets

- `CRM_PROJECT_TOKEN`: autenticación para añadir Issues al Project v2.
- `JIRA_BASE_URL`: URL de Jira Cloud.
- `JIRA_USER_EMAIL`: usuario Atlassian.
- `JIRA_API_TOKEN`: token de API Atlassian.
- `JIRA_PROJECT_KEY`: clave del proyecto Jira.

Configúralos en **Settings > Secrets and variables > Actions**.

## 7. Instalación del CRM

Desde PowerShell:

```powershell
gh auth refresh -h github.com -s project
.\scripts\setup_crm_github_project.ps1 `
  -Owner "adansanchezc1-spec" `
  -Repo "adansanchezc1-spec/dagrobi_bussiness"
```

El script es idempotente. Puede crear o reutilizar el Project y las etiquetas sin duplicar campos existentes.

Para ejecutar solamente las etiquetas:

```powershell
.\scripts\setup_crm_github_project.ps1 `
  -Owner "adansanchezc1-spec" `
  -Repo "adansanchezc1-spec/dagrobi_bussiness" `
  -LabelsOnly
```

## 8. Operación diaria

### Nueva cuenta

1. Crea un Issue con la plantilla de cuenta.
2. Registra NIT, segmento, ubicación y contacto decisor.
3. Vincula sus oportunidades desde el campo de empresa o usando `#<número>`.

### Nuevo lead

1. Crea un Issue con la plantilla de oportunidad.
2. Completa valor, probabilidad, canal y fecha estimada.
3. Describe el dolor, el alcance y el próximo paso.
4. Cambia la etapa con etiquetas `stage:*`.

### Seguimiento

1. Crea una actividad ligada al Issue de cuenta o oportunidad.
2. Registra acuerdos y responsables.
3. Define `Next Follow-up`.
4. Cierra o actualiza el lead para quitar alertas antiguas.

### Soporte postventa

1. Crea el ticket de soporte.
2. Selecciona prioridad y categoría.
3. Conserva criterios de aceptación verificables.
4. Añade `sync:jira` si debe ser gestionado por ingeniería.

## 9. Criterios de calidad

- Ningún lead puede quedar sin propietario o siguiente acción.
- Los datos de contacto deben corresponder a una persona y empresa verificables.
- Las fechas deben usar formato `YYYY-MM-DD`.
- Los tickets P1 y P2 deben incluir impacto, urgencia y criterios de aceptación.
- Los acuerdos comerciales no deben incluir secretos o datos sensibles en comentarios públicos.
- Jira debe utilizarse como destino técnico; GitHub conserva la trazabilidad comercial y operacional.

## 10. Pruebas

Prueba el adaptador Jira:

```bash
python -m unittest tests/test_jira_sync.py -v
```

La suite valida la extracción de claves Jira, la carga parcial de configuración y el formato Atlassian Document Format.
