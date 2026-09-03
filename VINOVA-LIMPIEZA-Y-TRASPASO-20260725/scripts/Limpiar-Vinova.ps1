[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$ProjectRoot = "",
    [switch]$Deep,
    [switch]$AutoConfirm
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

function Resolve-VinovaRoot {
    param([string]$Requested)

    $candidate = if ($Requested) { $Requested } else { (Get-Location).Path }
    $resolved = [System.IO.Path]::GetFullPath($candidate)
    $required = @("manage.py", "docker-compose.prod.yml", "config")
    foreach ($item in $required) {
        if (-not (Test-Path -LiteralPath (Join-Path $resolved $item))) {
            throw "La ruta no parece ser la raiz de Vinova Pro: $resolved (falta $item)"
        }
    }
    return $resolved.TrimEnd('\', '/')
}

function Get-RelativePathSafe {
    param([string]$Root, [string]$FullName)
    $rootWithSlash = $Root.TrimEnd('\', '/') + [System.IO.Path]::DirectorySeparatorChar
    if ($FullName.StartsWith($rootWithSlash, [System.StringComparison]::OrdinalIgnoreCase)) {
        return $FullName.Substring($rootWithSlash.Length)
    }
    return $FullName
}

function Test-IsUnder {
    param([string]$FullName, [string]$Directory)
    $directoryWithSlash = $Directory.TrimEnd('\', '/') + [System.IO.Path]::DirectorySeparatorChar
    return $FullName.Equals($Directory, [System.StringComparison]::OrdinalIgnoreCase) -or
        $FullName.StartsWith($directoryWithSlash, [System.StringComparison]::OrdinalIgnoreCase)
}

function Test-ProtectedPath {
    param([string]$Path, [string]$Root)

    if ([System.IO.Path]::GetFileName($Path).Equals("nd.txt", [System.StringComparison]::OrdinalIgnoreCase)) {
        return $true
    }

    $protected = @(
        (Join-Path $Root "media"),
        (Join-Path $Root "private\storage"),
        (Join-Path $Root "private\documents"),
        (Join-Path $Root "private\uploads"),
        (Join-Path $Root "private\cleanup_reports"),
        (Join-Path $Root "docker\nginx\certs")
    )
    foreach ($directory in $protected) {
        if (Test-IsUnder -FullName $Path -Directory $directory) {
            return $true
        }
    }
    return $false
}

function Get-DirectoryBytes {
    param([string]$Path)
    $sum = 0L
    Get-ChildItem -LiteralPath $Path -File -Force -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
        $sum += $_.Length
    }
    return $sum
}

function Format-Bytes {
    param([long]$Bytes)
    if ($Bytes -ge 1GB) { return ("{0:N2} GB" -f ($Bytes / 1GB)) }
    if ($Bytes -ge 1MB) { return ("{0:N2} MB" -f ($Bytes / 1MB)) }
    if ($Bytes -ge 1KB) { return ("{0:N2} KB" -f ($Bytes / 1KB)) }
    return "$Bytes B"
}

function Add-Candidate {
    param(
        [System.Collections.Generic.List[object]]$List,
        [string]$Path,
        [string]$Reason,
        [string]$Root
    )

    if (-not (Test-Path -LiteralPath $Path)) { return }
    if (Test-ProtectedPath -Path $Path -Root $Root) { return }
    if ([System.IO.Path]::GetFileName($Path).Equals("nd.txt", [System.StringComparison]::OrdinalIgnoreCase)) { return }

    $full = [System.IO.Path]::GetFullPath($Path)
    if ($List | Where-Object { $_.Path.Equals($full, [System.StringComparison]::OrdinalIgnoreCase) }) {
        return
    }

    $bytes = if (Test-Path -LiteralPath $full -PathType Container) {
        Get-DirectoryBytes -Path $full
    } else {
        (Get-Item -LiteralPath $full -Force).Length
    }
    $List.Add([pscustomobject]@{
        Path = $full
        Relative = Get-RelativePathSafe -Root $Root -FullName $full
        Reason = $Reason
        Bytes = $bytes
    })
}

function Remove-CandidateSafely {
    param([object]$Candidate, [System.Collections.Generic.List[string]]$LogLines)
    try {
        Remove-Item -LiteralPath $Candidate.Path -Recurse -Force -ErrorAction Stop
        $LogLines.Add("REMOVED | $($Candidate.Relative) | $($Candidate.Reason) | $($Candidate.Bytes)")
        return $true
    }
    catch {
        $LogLines.Add("FAILED  | $($Candidate.Relative) | $($_.Exception.Message)")
        return $false
    }
}

$Root = Resolve-VinovaRoot -Requested $ProjectRoot
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$reportRoot = Join-Path $Root "private\cleanup_reports\cleanup-$timestamp"
New-Item -ItemType Directory -Path $reportRoot -Force | Out-Null
$logPath = Join-Path $reportRoot "cleanup.log"
$notesBackup = Join-Path $reportRoot "preserved-nd"

Write-Host "Proyecto detectado: $Root" -ForegroundColor Green
Write-Host "Modo: $(if ($Deep) { 'PROFUNDO (.git incluido)' } else { 'SEGURO (.git conservado)' })" -ForegroundColor Cyan

# Proteccion adicional de todas las notas nd.txt.
$noteFiles = @(Get-ChildItem -LiteralPath $Root -File -Force -Recurse -ErrorAction SilentlyContinue |
    Where-Object { $_.Name.Equals("nd.txt", [System.StringComparison]::OrdinalIgnoreCase) })
foreach ($note in $noteFiles) {
    $relative = Get-RelativePathSafe -Root $Root -FullName $note.FullName
    $destination = Join-Path $notesBackup $relative
    New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force | Out-Null
    Copy-Item -LiteralPath $note.FullName -Destination $destination -Force
}
Write-Host "nd.txt protegidos: $($noteFiles.Count)" -ForegroundColor Green

$beforeBytes = Get-DirectoryBytes -Path $Root
$candidates = New-Object 'System.Collections.Generic.List[object]'

# Directorios generados, caches y dependencias recreables.
$generatedNames = @(
    "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".hypothesis",
    ".tox", ".nox", "htmlcov", "playwright-report", "test-results", "node_modules",
    ".venv", ".venv-smoke", "venv", ".cache", "dist", "build"
)
$allDirs = @(Get-ChildItem -LiteralPath $Root -Directory -Force -Recurse -ErrorAction SilentlyContinue)
foreach ($dir in $allDirs) {
    if ($generatedNames -contains $dir.Name -or $dir.Name.EndsWith(".egg-info", [System.StringComparison]::OrdinalIgnoreCase)) {
        if (-not (Test-IsUnder -FullName $dir.FullName -Directory (Join-Path $Root ".git"))) {
            Add-Candidate -List $candidates -Path $dir.FullName -Reason "Directorio generado o cache recreable" -Root $Root
        }
    }
}

# Directorios generados en la raiz.
foreach ($relative in @("logs", "staticfiles", "evidence_latest")) {
    Add-Candidate -List $candidates -Path (Join-Path $Root $relative) -Reason "Salida generada recreable" -Root $Root
}

# Archivos temporales y caches. No se entra a almacenamiento privado ni media.
$tempPatterns = @("*.pyc", "*.pyo", "*.tmp", "*.bak", "*.orig", "*.rej", "*.log", "*~")
foreach ($pattern in $tempPatterns) {
    Get-ChildItem -LiteralPath $Root -File -Force -Recurse -Filter $pattern -ErrorAction SilentlyContinue | ForEach-Object {
        if (-not (Test-ProtectedPath -Path $_.FullName -Root $Root) -and
            -not (Test-IsUnder -FullName $_.FullName -Directory (Join-Path $Root ".git"))) {
            Add-Candidate -List $candidates -Path $_.FullName -Reason "Archivo temporal o cache" -Root $Root
        }
    }
}
foreach ($name in @(".coverage", "coverage.xml", "Thumbs.db", ".DS_Store", "desktop.ini")) {
    Get-ChildItem -LiteralPath $Root -File -Force -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq $name } | ForEach-Object {
        if (-not (Test-ProtectedPath -Path $_.FullName -Root $Root) -and
            -not (Test-IsUnder -FullName $_.FullName -Directory (Join-Path $Root ".git"))) {
            Add-Candidate -List $candidates -Path $_.FullName -Reason "Resultado local recreable" -Root $Root
        }
    }
}

# Instaladores y archivos de hotfix ya aplicados en la raiz.
$obsoletePrefixes = @(
    "APLICAR-CONSOLIDACION", "REVERTIR-CONSOLIDACION",
    "INSTALAR-BOT-AUTOMATICO", "INSTALAR-CORRECCION-MANIFEST",
    "INSTALAR-SMOKE-R", "REVERTIR-SMOKE-R",
    "INSTALAR-NGINX-R", "REVERTIR-NGINX-R"
)
Get-ChildItem -LiteralPath $Root -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
    $name = $_.Name
    $obsolete = $false
    foreach ($prefix in $obsoletePrefixes) {
        if ($name.StartsWith($prefix, [System.StringComparison]::OrdinalIgnoreCase)) {
            $obsolete = $true
            break
        }
    }
    if ($obsolete -and -not $name.StartsWith("LIMPIAR-VINOVA", [System.StringComparison]::OrdinalIgnoreCase)) {
        Add-Candidate -List $candidates -Path $_.FullName -Reason "Instalador o reversor de hotfix ya aplicado" -Root $Root
    }
    elseif (($name.StartsWith("VINOVA-", [System.StringComparison]::OrdinalIgnoreCase) -or
             $name.StartsWith("vinova_", [System.StringComparison]::OrdinalIgnoreCase) -or
             $name.StartsWith("vinova-pro", [System.StringComparison]::OrdinalIgnoreCase) -or
             $name.StartsWith("evidence", [System.StringComparison]::OrdinalIgnoreCase)) -and
            ($_.Extension -in @(".zip", ".sha256", ".7z", ".rar"))) {
        Add-Candidate -List $candidates -Path $_.FullName -Reason "Paquete anidado ya aplicado" -Root $Root
    }
    elseif ($name -like "PATCH-R*.md") {
        Add-Candidate -List $candidates -Path $_.FullName -Reason "Nota historica de hotfix" -Root $Root
    }
}

# Respaldos de parches: ya no son necesarios tras un smoke aprobado.
Add-Candidate -List $candidates -Path (Join-Path $Root "private\patch_backups") -Reason "Respaldos de hotfixes ya consolidados" -Root $Root

# Reportes QA: conservar el ultimo run y el ultimo staging-approved.
$qaRoot = Join-Path $Root "private\qa_reports"
if (Test-Path -LiteralPath $qaRoot -PathType Container) {
    $qaDirs = @(Get-ChildItem -LiteralPath $qaRoot -Directory -Force -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending)
    $keep = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)
    if ($qaDirs.Count -gt 0) { [void]$keep.Add($qaDirs[0].FullName) }
    $latestApproved = $qaDirs | Where-Object { $_.Name -like "staging-approved-*" } | Select-Object -First 1
    if ($latestApproved) { [void]$keep.Add($latestApproved.FullName) }

    foreach ($dir in $qaDirs) {
        if (-not $keep.Contains($dir.FullName)) {
            Add-Candidate -List $candidates -Path $dir.FullName -Reason "Reporte QA antiguo; se conserva el ultimo y el ultimo aprobado" -Root $Root
        }
    }

    $qaLoose = @(Get-ChildItem -LiteralPath $qaRoot -File -Force -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending)
    $latestEvidence = $qaLoose | Where-Object { $_.Name -like "*evidence*.zip" } | Select-Object -First 1
    foreach ($file in $qaLoose) {
        if ($latestEvidence -and $file.FullName -eq $latestEvidence.FullName) { continue }
        if ($file.Extension -in @(".zip", ".log", ".tmp")) {
            Add-Candidate -List $candidates -Path $file.FullName -Reason "Evidencia QA suelta antigua" -Root $Root
        }
    }
}

if ($Deep) {
    Add-Candidate -List $candidates -Path (Join-Path $Root ".git") -Reason "Historial Git local (modo profundo solicitado)" -Root $Root
}

# Evita eliminar hijos por separado cuando ya se eliminara un directorio padre.
$ordered = @($candidates | Sort-Object { $_.Path.Length })
$finalCandidates = New-Object 'System.Collections.Generic.List[object]'
foreach ($candidate in $ordered) {
    $covered = $false
    foreach ($existing in $finalCandidates) {
        if ((Test-Path -LiteralPath $existing.Path -PathType Container) -and
            (Test-IsUnder -FullName $candidate.Path -Directory $existing.Path)) {
            $covered = $true
            break
        }
    }
    if (-not $covered) { $finalCandidates.Add($candidate) }
}

$totalBytes = [long](($finalCandidates | Measure-Object -Property Bytes -Sum).Sum)
Write-Host ""
Write-Host "Elementos detectados: $($finalCandidates.Count)" -ForegroundColor Yellow
Write-Host "Espacio estimado a liberar: $(Format-Bytes $totalBytes)" -ForegroundColor Yellow
Write-Host "Se conservaran: codigo, migraciones, .env, certificados, media, privados, ultima evidencia y todos los nd.txt." -ForegroundColor Cyan
if (-not $Deep) {
    Write-Host ".git se conserva. Para borrarlo use: LIMPIAR-VINOVA.bat `"$Root`" PROFUNDO" -ForegroundColor DarkGray
}

$previewPath = Join-Path $reportRoot "preview.txt"
$finalCandidates | ForEach-Object {
    "{0}`t{1}`t{2}" -f (Format-Bytes $_.Bytes), $_.Relative, $_.Reason
} | Set-Content -LiteralPath $previewPath -Encoding UTF8
Write-Host "Vista previa: $previewPath"

if (-not $AutoConfirm) {
    $answer = Read-Host "Escriba LIMPIAR para confirmar"
    if ($answer -cne "LIMPIAR") {
        Write-Host "Operacion cancelada. No se elimino ningun candidato." -ForegroundColor Yellow
        exit 2
    }
}

$logLines = New-Object 'System.Collections.Generic.List[string]'
$logLines.Add("Vinova cleanup: $timestamp")
$logLines.Add("Root: $Root")
$logLines.Add("Mode: $(if ($Deep) { 'deep' } else { 'safe' })")
$logLines.Add("nd.txt protected: $($noteFiles.Count)")
$removedBytes = 0L
$failed = 0
foreach ($candidate in ($finalCandidates | Sort-Object { $_.Path.Length } -Descending)) {
    if (Remove-CandidateSafely -Candidate $candidate -LogLines $logLines) {
        $removedBytes += [long]$candidate.Bytes
    } else {
        $failed++
    }
}

# Actualiza manifest/checksums con la herramienta oficial del proyecto cuando exista.
$refreshScript = Join-Path $Root "scripts\refresh_release_hashes.py"
if (Test-Path -LiteralPath $refreshScript -PathType Leaf) {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCommand) {
        Push-Location $Root
        try {
            & $pythonCommand.Source $refreshScript 2>&1 | ForEach-Object { $logLines.Add("HASHES | $_") }
            if ($LASTEXITCODE -ne 0) {
                $logLines.Add("WARNING | No se pudieron actualizar manifest/checksums con Python local.")
            }
        }
        finally { Pop-Location }
    }
    else {
        $logLines.Add("WARNING | Python local no disponible; ejecute scripts/refresh_release_hashes.py antes de una entrega oficial.")
    }
}

$afterBytes = Get-DirectoryBytes -Path $Root
$actualFreed = [Math]::Max(0L, $beforeBytes - $afterBytes)
$logLines.Add("Estimated removed bytes: $removedBytes")
$logLines.Add("Measured freed bytes: $actualFreed")
$logLines.Add("Failures: $failed")
$logLines | Set-Content -LiteralPath $logPath -Encoding UTF8

Write-Host ""
Write-Host "Limpieza completada." -ForegroundColor Green
Write-Host "Espacio liberado medido: $(Format-Bytes $actualFreed)" -ForegroundColor Green
Write-Host "Errores al eliminar: $failed"
Write-Host "Reporte: $logPath"
Write-Host "Copia de seguridad de nd.txt: $notesBackup"

if ($failed -gt 0) { exit 1 }
exit 0
