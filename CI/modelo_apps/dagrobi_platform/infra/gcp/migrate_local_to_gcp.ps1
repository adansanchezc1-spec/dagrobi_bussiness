<#
.SYNOPSIS
  Exporta el PostgreSQL local y restaura un dump en una base Cloud SQL vacía mediante Cloud SQL Auth Proxy.
.NOTES
  La restauración reemplaza objetos con nombres coincidentes en la base destino. Haz un backup de Cloud SQL y confirma
  que elegiste la base correcta antes de continuar.
#>
param(
    [string]$LocalDb = "agrostats",
    [string]$LocalUser = "agrostats",
    [string]$DumpFile = "data\dagrobi_local_backup.dump"
)

$ErrorActionPreference = "Stop"
$DockerPath = (Get-Command docker -ErrorAction Stop).Source
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $RepoRoot

function Invoke-DockerToBinaryFile {
    param([string[]]$DockerArguments, [string]$OutputPath)

    $startInfo = [System.Diagnostics.ProcessStartInfo]::new($DockerPath)
    $startInfo.UseShellExecute = $false
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    foreach ($argument in $DockerArguments) { [void]$startInfo.ArgumentList.Add($argument) }

    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $startInfo
    [void]$process.Start()
    $stderrTask = $process.StandardError.ReadToEndAsync()
    $output = [System.IO.File]::Create($OutputPath)
    try { $process.StandardOutput.BaseStream.CopyTo($output) }
    finally { $output.Dispose() }
    $process.WaitForExit()
    $stderr = $stderrTask.GetAwaiter().GetResult()
    if ($process.ExitCode -ne 0) {
        throw "docker $($DockerArguments -join ' ') falló ($($process.ExitCode)): $stderr"
    }
}

function Invoke-DockerChecked {
    param([string[]]$DockerArguments)
    & $DockerPath @DockerArguments
    if ($LASTEXITCODE -ne 0) { throw "docker $($DockerArguments -join ' ') falló ($LASTEXITCODE)." }
}

$compose = @("compose", "--env-file", ".env", "-f", "docker-compose.yml")
$gcpCompose = $compose + @("-f", "docker-compose.prod.yml", "-f", "infra/docker-compose.gcp.yml")
$dumpFullPath = [System.IO.Path]::GetFullPath($DumpFile)
New-Item -ItemType Directory -Path (Split-Path $dumpFullPath) -Force | Out-Null

Write-Host "[1/4] Exportando PostgreSQL local a $dumpFullPath..." -ForegroundColor Green
Invoke-DockerToBinaryFile -DockerArguments ($compose + @("exec", "-T", "postgres", "pg_dump", "-U", $LocalUser, "-d", $LocalDb, "-Fc")) -OutputPath $dumpFullPath

$confirm = Read-Host "Esto restaura el dump sobre Cloud SQL y reemplaza objetos coincidentes. Escribe RESTORE para continuar"
if ($confirm -cne "RESTORE") { throw "Restauración cancelada. El dump local quedó guardado en $dumpFullPath." }

Write-Host "[2/4] Iniciando Cloud SQL Auth Proxy..." -ForegroundColor Green
Invoke-DockerChecked -DockerArguments ($gcpCompose + @("up", "-d", "--wait", "cloud-sql-proxy-probe"))

Write-Host "[3/4] Restaurando el dump en la base Cloud SQL configurada..." -ForegroundColor Green
$mountPath = $dumpFullPath.Replace("\", "/")
$restore = $gcpCompose + @(
    "run", "--rm", "--no-deps", "-T", "--volume", "${mountPath}:/tmp/dagrobi.dump:ro",
    "--entrypoint", "pg_restore", "postgres",
    "--host=cloud-sql-proxy", "--port=5432", "--clean", "--if-exists", "--no-owner", "--no-privileges",
    "/tmp/dagrobi.dump"
)
Invoke-DockerChecked -DockerArguments $restore

Write-Host "[4/4] Aplicando migraciones pendientes y levantando la aplicación..." -ForegroundColor Green
Invoke-DockerChecked -DockerArguments ($gcpCompose + @("up", "-d", "--build", "--wait", "--wait-timeout", "180", "--remove-orphans"))
Write-Host "Migración completada. El dump original se conserva en $dumpFullPath" -ForegroundColor Cyan
