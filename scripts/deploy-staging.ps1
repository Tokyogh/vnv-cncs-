param([string]$EnvFile = ".env.staging")
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& "$PSScriptRoot/staging-preflight.ps1" -EnvFile $EnvFile
& docker compose --env-file $EnvFile -f docker-compose.prod.yml -f docker-compose.staging.yml build --pull
if ($LASTEXITCODE -ne 0) { throw "Falló el build de staging." }
& docker compose --env-file $EnvFile -f docker-compose.prod.yml -f docker-compose.staging.yml up -d
if ($LASTEXITCODE -ne 0) { throw "Falló el arranque de staging." }
& docker compose --env-file $EnvFile -f docker-compose.prod.yml -f docker-compose.staging.yml ps
Write-Host "Despliegue iniciado. Ejecute validate-staging.ps1 antes de aprobar staging."
