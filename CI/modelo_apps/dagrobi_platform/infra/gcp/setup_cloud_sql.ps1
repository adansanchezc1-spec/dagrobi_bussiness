<#
.SYNOPSIS
  Provisiona Google Cloud SQL (PostgreSQL 16) y una Service Account para la VM de DagroBI.
.EXAMPLE
  .\infra\gcp\setup_cloud_sql.ps1 -ProjectId "dagrobi" -Region "us-central1" -InstanceName "dagrobi-pg-prod" -Tier "db-custom-2-7680"
#>
param(
    [Parameter(Mandatory = $true)][string]$ProjectId,
    [string]$Region = "us-central1",
    [string]$InstanceName = "dagrobi-pg-prod",
    [string]$DatabaseName = "dagrobi_prod",
    [string]$DbUser = "dagrobi_app",
    [Parameter(Mandatory = $true)][string]$Tier,
    [string]$ServiceAccountName = "dagrobi-cloudsql-client"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command gcloud -ErrorAction SilentlyContinue)) {
    Write-Error "Google Cloud CLI (gcloud) no esta instalado. Instalalo desde https://cloud.google.com/sdk/docs/install o sigue docs/07-operations/gcp-cloud-sql-setup.md"
    exit 1
}

Write-Host "[1/6] Configurando proyecto GCP: $ProjectId" -ForegroundColor Green
gcloud config set project $ProjectId

Write-Host "[2/5] Habilitando API de Cloud SQL..." -ForegroundColor Green
gcloud services enable sqladmin.googleapis.com

Write-Host "[3/5] Creando instancia Cloud SQL PostgreSQL 16 ($InstanceName en $Region, tier $Tier)..." -ForegroundColor Green
gcloud sql instances create $InstanceName `
    --database-version=POSTGRES_16 `
    --tier=$Tier `
    --region=$Region `
    --storage-type=SSD `
    --storage-size=20GB `
    --storage-auto-increase `
    --backup-start-time=03:00 `
    --enable-point-in-time-recovery `
    --require-ssl

Write-Host "[4/5] Creando base de datos '$DatabaseName' y usuario '$DbUser'..." -ForegroundColor Green
gcloud sql databases create $DatabaseName --instance=$InstanceName

$securePass = Read-Host -Prompt "Ingresa una contrasena segura para el usuario '$DbUser'" -AsSecureString
$passwordPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($securePass)
try {
    $plainPass = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($passwordPtr)
    gcloud sql users create $DbUser --instance=$InstanceName --password=$plainPass
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($passwordPtr)
    Remove-Variable plainPass -ErrorAction SilentlyContinue
}

Write-Host "[5/5] Creando Service Account '$ServiceAccountName' con rol roles/cloudsql.client..." -ForegroundColor Green
$saEmail = "$ServiceAccountName@$ProjectId.iam.gserviceaccount.com"
gcloud iam service-accounts create $ServiceAccountName --display-name="DagroBI Cloud SQL Client"
gcloud projects add-iam-policy-binding $ProjectId --member="serviceAccount:$saEmail" --role="roles/cloudsql.client"

Write-Host "Completado. Agrega esto a tu archivo .env (NO lo subas a Git):" -ForegroundColor Cyan
$connName = "$ProjectId`:$Region`:$InstanceName"
Write-Host "GCP_PROJECT_ID=$ProjectId"
Write-Host "GCP_REGION=$Region"
Write-Host "CLOUD_SQL_CONNECTION_NAME=$connName"
Write-Host "CLOUD_SQL_DB=$DatabaseName"
Write-Host "CLOUD_SQL_USER=$DbUser"
Write-Host "CLOUD_SQL_PASSWORD=<TU_CONTRASENA>"
Write-Host "GCP_VM_SERVICE_ACCOUNT=$saEmail"
Write-Host ""
Write-Host "Adjunta esta Service Account a la VM de Compute Engine y otórgale acceso API Cloud Platform."
Write-Host "Luego ejecuta desde la raíz del repositorio en la VM:"
Write-Host "  docker compose -f docker-compose.yml -f docker-compose.prod.yml -f infra/docker-compose.gcp.yml up -d --build --wait"
