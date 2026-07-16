param([Parameter(Mandatory=$true)][string]$BaseUrl, [string]$EnvFile = ".env.staging")
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& "$PSScriptRoot/staging-preflight.ps1" -EnvFile $EnvFile -BaseUrl $BaseUrl
& docker compose --env-file $EnvFile -f docker-compose.prod.yml -f docker-compose.staging.yml ps
Invoke-WebRequest -Uri "$($BaseUrl.TrimEnd('/'))/health/live/" -UseBasicParsing | Out-Null
Invoke-WebRequest -Uri "$($BaseUrl.TrimEnd('/'))/health/ready/" -UseBasicParsing | Out-Null
& "$PSScriptRoot/smoke-staging-read.ps1" -BaseUrl $BaseUrl
Write-Host "Validación de lectura ejecutada. Revise summary.json antes de aprobar staging."
