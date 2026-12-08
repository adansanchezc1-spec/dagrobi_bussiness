param(
    [string]$Owner = "adansanchezc1-spec",
    [string]$Repo = "adansanchezc1-spec/dagrobi_bussiness",
    [string]$ProjectTitle = "DagroBI CRM B2B",
    [switch]$LabelsOnly
)

$ErrorActionPreference = "Stop"

$ghCmd = Get-Command gh -ErrorAction SilentlyContinue
if ($ghCmd) {
    $gh = $ghCmd.Source
} elseif (Test-Path "C:\Program Files\GitHub CLI\gh.exe") {
    $gh = "C:\Program Files\GitHub CLI\gh.exe"
} else {
    throw "GitHub CLI (gh) no encontrado. Instálalo con: winget install --id GitHub.cli"
}

Write-Host "Usando GitHub CLI: $gh" -ForegroundColor Cyan

# 1. Crear/actualizar labels idempotentes del CRM
$labels = @(
    @{ name = "crm:account";        color = "0E8A16"; desc = "Cuenta corporativa B2B (Empresa)" },
    @{ name = "crm:lead";           color = "1D76DB"; desc = "Lead u oportunidad comercial (Deal)" },
    @{ name = "crm:activity";       color = "5319E7"; desc = "Actividad comercial: llamada, demo, correo o reunión" },
    @{ name = "crm:support";        color = "D93F0B"; desc = "Onboarding o soporte postventa de cliente" },
    @{ name = "crm:needs-followup"; color = "B60205"; desc = "Alerta SLA: lead sin actividad reciente" },
    @{ name = "stage:new";          color = "C5DEF5"; desc = "Etapa 01: Lead nuevo" },
    @{ name = "stage:qualified";    color = "BFD4F2"; desc = "Etapa 02: Lead calificado (MQL/SQL)" },
    @{ name = "stage:demo";         color = "FBCA04"; desc = "Etapa 03: Demo o diagnóstico técnico" },
    @{ name = "stage:proposal";     color = "F9D0C4"; desc = "Etapa 04: Propuesta económica enviada" },
    @{ name = "stage:negotiation";  color = "E99695"; desc = "Etapa 05: Negociación y cierre" },
    @{ name = "stage:won";          color = "0E8A16"; desc = "Etapa 06: Negocio ganado (dispara pase a Jira)" },
    @{ name = "stage:lost";         color = "6A737D"; desc = "Etapa 07: Oportunidad perdida" },
    @{ name = "channel:landing";    color = "006B75"; desc = "Lead capturado desde dagrobi.com" },
    @{ name = "channel:whatsapp";   color = "25D366"; desc = "Lead capturado vía WhatsApp Business" },
    @{ name = "channel:linkedin";   color = "0A66C2"; desc = "Lead capturado vía LinkedIn / redes" },
    @{ name = "sync:jira";          color = "0052CC"; desc = "Sincronizar automáticamente con Jira Cloud" }
)

Write-Host "`n[1/4] Configurando etiquetas CRM en $Repo..." -ForegroundColor Yellow
foreach ($lbl in $labels) {
    & $gh label create $lbl.name --repo $Repo --color $lbl.color --description $lbl.desc --force
    if ($LASTEXITCODE -ne 0) {
        throw "Error creando la etiqueta $($lbl.name)"
    }
}
Write-Host "OK: $($labels.Count) etiquetas CRM sincronizadas." -ForegroundColor Green

if ($LabelsOnly) {
    Write-Host "Flag -LabelsOnly activo. Finalizado." -ForegroundColor Cyan
    exit 0
}

# 2. Verificar si el token tiene scope 'project'
Write-Host "`n[2/4] Verificando permisos de GitHub Projects v2..." -ForegroundColor Yellow
$prevPref = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$existingProjectsJson = & $gh project list --owner $Owner --format json 2>&1
$projectListExit = $LASTEXITCODE
$ErrorActionPreference = $prevPref
if ($projectListExit -ne 0) {
    Write-Host "Tu sesión actual de gh no tiene el scope 'project'." -ForegroundColor Red
    Write-Host "Ejecuta primero este comando (solo toma 10 segundos en el navegador):" -ForegroundColor Yellow
    Write-Host "  `"$gh`" auth refresh -s project" -ForegroundColor White
    Write-Host "Y luego vuelve a correr:" -ForegroundColor Yellow
    Write-Host "  .\scripts\setup_crm_github_project.ps1 -Owner `"$Owner`" -Repo `"$Repo`"" -ForegroundColor White
    exit 2
}

$existingProjects = ($existingProjectsJson | ConvertFrom-Json).projects
$project = $existingProjects | Where-Object { $_.title -eq $ProjectTitle } | Select-Object -First 1

if ($null -eq $project) {
    Write-Host "[3/4] Creando GitHub Project v2 '$ProjectTitle'..." -ForegroundColor Yellow
    $createdJson = & $gh project create --owner $Owner --title $ProjectTitle --format json
    if ($LASTEXITCODE -ne 0) { throw "No se pudo crear el GitHub Project." }
    $project = $createdJson | ConvertFrom-Json
} else {
    Write-Host "[3/4] GitHub Project '$ProjectTitle' ya existe (#$($project.number)). Reutilizando..." -ForegroundColor Cyan
}

$projectNumber = $project.number
$projectUrl = $project.url
Write-Host "Project URL: $projectUrl" -ForegroundColor Green

# Vincular el Project al repositorio
& $gh project link $projectNumber --owner $Owner --repo $Repo | Out-Null

# 4. Crear campos personalizados del CRM (idempotente)
Write-Host "`n[4/4] Configurando campos personalizados del CRM..." -ForegroundColor Yellow
$existingFields = ((& $gh project field-list $projectNumber --owner $Owner --format json) | ConvertFrom-Json).fields
$existingFieldNames = @($existingFields | ForEach-Object { $_.name })

$singleSelectFields = @(
    @{
        name = "Entity Type"
        options = "Account,Deal,Activity,Support"
    },
    @{
        name = "Service Line"
        options = "Suite DagroBI SaaS,S1 Process Engineering,S2 Data Science & ML,S3 Analytics & BI,S4 Data Curation DAMA,S5 FinOps & Efficiency,Multi-Service Bundle"
    },
    @{
        name = "Pipeline Stage"
        options = "01. Lead Nuevo,02. Calificado,03. Demo / Diagnóstico,04. Propuesta Enviada,05. Negociación,06. Ganado (Won),07. Perdido (Lost),08. Postventa / Activo"
    },
    @{
        name = "Channel"
        options = "Landing dagrobi.com,WhatsApp Business,LinkedIn / Redes,Referido,Outbound,Evento / Gremio"
    },
    @{
        name = "Priority"
        options = "P1 Crítica,P2 Alta,P3 Media,P4 Baja"
    }
)

foreach ($f in $singleSelectFields) {
    if ($existingFieldNames -notcontains $f.name) {
        & $gh project field-create $projectNumber --owner $Owner --name $f.name --data-type SINGLE_SELECT --single-select-options $f.options | Out-Null
        Write-Host "  + Campo SINGLE_SELECT creado: $($f.name)" -ForegroundColor Green
    } else {
        Write-Host "  = Campo ya existe: $($f.name)" -ForegroundColor DarkGray
    }
}

$typedFields = @(
    @{ name = "Deal Value USD"; type = "NUMBER" },
    @{ name = "Probability %";  type = "NUMBER" },
    @{ name = "Expected Close"; type = "DATE" },
    @{ name = "Next Follow-up"; type = "DATE" },
    @{ name = "Jira Key";       type = "TEXT" }
)

foreach ($tf in $typedFields) {
    if ($existingFieldNames -notcontains $tf.name) {
        & $gh project field-create $projectNumber --owner $Owner --name $tf.name --data-type $tf.type | Out-Null
        Write-Host "  + Campo $($tf.type) creado: $($tf.name)" -ForegroundColor Green
    } else {
        Write-Host "  = Campo ya existe: $($tf.name)" -ForegroundColor DarkGray
    }
}

# Guardar variable CRM_PROJECT_URL en GitHub Actions del repositorio
& $gh variable set CRM_PROJECT_URL --repo $Repo --body $projectUrl | Out-Null
Write-Host "`nVariable CRM_PROJECT_URL configurada en Actions: $projectUrl" -ForegroundColor Green
Write-Host "Listo. Abre tu CRM en: $projectUrl" -ForegroundColor Cyan
