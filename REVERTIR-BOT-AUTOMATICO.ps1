[CmdletBinding()]
param([Parameter(Position = 0)][string]$ProjectRoot = "")
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
if (-not $ProjectRoot) { $ProjectRoot = (Get-Location).Path }
$ProjectRoot = [System.IO.Path]::GetFullPath($ProjectRoot)
$Pointer = Join-Path $ProjectRoot "private\patch_backups\LAST_BOT_AUTONOMO_BACKUP.txt"
if (-not (Test-Path $Pointer -PathType Leaf)) { throw "No existe un respaldo registrado del bot autonomo." }
$BackupRoot = (Get-Content -LiteralPath $Pointer -Raw).Trim()
$InfoPath = Join-Path $BackupRoot "backup-info.json"
if (-not (Test-Path $InfoPath -PathType Leaf)) { throw "El respaldo esta incompleto: $BackupRoot" }
$Info = Get-Content -LiteralPath $InfoPath -Raw | ConvertFrom-Json
$FilesRoot = Join-Path $BackupRoot "files"
if (Test-Path $FilesRoot -PathType Container) {
    Get-ChildItem -LiteralPath $FilesRoot -File -Recurse | ForEach-Object {
        $Relative = $_.FullName.Substring($FilesRoot.Length).TrimStart([char[]]@("\", "/"))
        $Destination = Join-Path $ProjectRoot $Relative
        New-Item -ItemType Directory -Path (Split-Path -Parent $Destination) -Force | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $Destination -Force
    }
}
foreach ($Relative in $Info.new_files) {
    Remove-Item -LiteralPath (Join-Path $ProjectRoot ([string]$Relative)) -Force -ErrorAction SilentlyContinue
}
Write-Host "Bot autonomo revertido desde: $BackupRoot" -ForegroundColor Green
