[CmdletBinding()]
param([Parameter(Position = 0)][string]$ProjectRoot = "")
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
if (-not $ProjectRoot) { $ProjectRoot = (Get-Location).Path }
$ProjectRoot = [System.IO.Path]::GetFullPath($ProjectRoot)
$Pointer = Join-Path $ProjectRoot "private\patch_backups\LAST_BOT_MANIFEST_BACKUP.txt"
if (-not (Test-Path $Pointer -PathType Leaf)) { throw "No existe un respaldo registrado para esta correccion." }
$BackupRoot = (Get-Content -LiteralPath $Pointer -Raw).Trim()
$BackupFile = Join-Path $BackupRoot "PROBAR-STAGING.ps1"
if (-not (Test-Path $BackupFile -PathType Leaf)) { throw "El respaldo esta incompleto: $BackupRoot" }
Copy-Item -LiteralPath $BackupFile -Destination (Join-Path $ProjectRoot "PROBAR-STAGING.ps1") -Force
Write-Host "Correccion revertida desde: $BackupRoot" -ForegroundColor Green
