# DagroBI Business

Repositorio de gobierno, operaciones y automatización de **DagroBI / StatsFirm Colombia**.

## Contenido del repositorio

| Ruta | Propósito |
|---|---|
| `.github/` | Formularios del CRM, workflows de automatización y despliegues |
| `Base/` | Portal corporativo, estrategia comercial, recursos humanos, documentación normativa y marketing |
| `CI/modelo_apps/dagrobi_platform/` | Plataforma tecnológica de analítica, BI, identidad y soluciones empresariales |
| `HR_FIN/accounting-suite/` | Suite contable y facturación en el navegador |
| `scripts/` | Sincronización Jira y aprovisionamiento del CRM |
| `tests/` | Pruebas del adaptador de sincronización |
| `docs/` | Documentación de operación general y documentación del CRM |

## CRM B2B

El CRM operativo usa GitHub como fuente de verdad:

- **GitHub Issues:** cuentas, oportunidades, actividades y soporte.
- **Issue Forms:** captura estructurada de datos.
- **GitHub Projects v2:** embudo comercial y vistas de trabajo.
- **GitHub Actions:** incorporación automática, alertas SLA y sincronización Jira.
- **Jira Cloud:** seguimiento técnico de oportunidades ganadas y tickets de soporte.

Consulta la documentación completa:

- [Guía del CRM](docs/CRM.md)
- [Arquitectura CRM B2B y Jira](Base/docs/02-architecture/github-crm-jira-integration.md)
- [Configuración de la plataforma](CI/modelo_apps/dagrobi_platform/README.md)
- [Suite contable](HR_FIN/accounting-suite/README.md)

## Configuración rápida del CRM

### 1. Crear etiquetas y proyecto

En Linux o macOS con GitHub CLI:

```bash
gh auth login
gh auth refresh -h github.com -s project
pwsh -File scripts/setup_crm_github_project.ps1 \
  -Owner "adansanchezc1-spec" \
  -Repo "adansanchezc1-spec/dagrobi_bussiness"
```

En Windows PowerShell:

```powershell
gh auth refresh -h github.com -s project
.\scripts\setup_crm_github_project.ps1 `
  -Owner "adansanchezc1-spec" `
  -Repo "adansanchezc1-spec/dagrobi_bussiness"
```

El script crea las etiquetas CRM, el proyecto **DagroBI CRM B2B**, los campos personalizados y la variable `CRM_PROJECT_URL`.

### 2. Configurar el token del proyecto

En **Settings > Secrets and variables > Actions**, agrega:

- Variable `CRM_PROJECT_URL`
- Secret `CRM_PROJECT_TOKEN`

`CRM_PROJECT_TOKEN` debe tener permisos para editar el repositorio y añadir ítems al Project v2.

### 3. Configurar Jira Cloud

Agrega los siguientes secrets en GitHub Actions:

- `JIRA_BASE_URL`
- `JIRA_USER_EMAIL`
- `JIRA_API_TOKEN`
- `JIRA_PROJECT_KEY`

Opcionalmente, configura la variable `JIRA_ISSUE_TYPE`; el valor predeterminado es `Task`.

## Uso básico

1. Abre la pestaña **Issues** y selecciona **New issue**.
2. Escoge una plantilla:
   - Cuenta B2B
   - Lead / oportunidad
   - Actividad comercial
   - Soporte postventa
3. Completa los campos requeridos.
4. Añade al proyecto mediante el workflow automático.
5. Avanza el lead entre las etiquetas `stage:*`.
6. Para integrar una oportunidad o soporte con Jira, añade `sync:jira` o usa `stage:won`.

## Pruebas

Ejecutar las pruebas del adaptador Jira:

```bash
python -m unittest tests/test_jira_sync.py -v
```

Ejecutar la suite contable:

```bash
node --test HR_FIN/accounting-suite/tests/*.test.mjs
```

## Despliegue contable

La aplicación contable se puede servir localmente con:

```bash
python -m http.server 8090 --directory HR_FIN/accounting-suite/public
```

Disponible en `http://localhost:8090`.

## Seguridad

- No almacenes credenciales, tokens o contraseñas en archivos versionados.
- Mantén los API tokens únicamente en GitHub Actions secrets.
- Usa permisos mínimos para el token de GitHub Projects.
- Revisa los workflows antes de habilitar integraciones externas.
