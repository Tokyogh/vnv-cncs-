[CmdletBinding()]
param([string]$ProjectRoot = "")

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$Root = [System.IO.Path]::GetFullPath($(if ($ProjectRoot) { $ProjectRoot } else { (Get-Location).Path }))
foreach ($marker in @("manage.py", "docker-compose.prod.yml", "config")) {
    if (-not (Test-Path -LiteralPath (Join-Path $Root $marker))) {
        throw "La ruta no parece ser Vinova Pro: $Root"
    }
}

$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$parent = Split-Path -Parent $Root
$zipPath = Join-Path $parent "vinova-pro-clean-$timestamp.zip"
$temp = Join-Path ([System.IO.Path]::GetTempPath()) ("vinova-package-" + [Guid]::NewGuid().ToString("N"))
$stage = Join-Path $temp "vinova-pro"
New-Item -ItemType Directory -Path $stage -Force | Out-Null

$excludedDirs = @(
    ".git", ".venv", ".venv-smoke", "venv", "node_modules", "__pycache__",
    ".pytest_cache", ".ruff_cache", ".mypy_cache", ".cache", "htmlcov",
    "playwright-report", "test-results", "logs", "staticfiles", "patch_backups",
    "cleanup_reports", "media", "storage", "documents", "uploads", "certs"
)
$excludedFileExtensions = @(".pyc", ".pyo", ".tmp", ".bak", ".orig", ".log")

try {
    Get-ChildItem -LiteralPath $Root -Force -Recurse -ErrorAction Stop | ForEach-Object {
        $relative = $_.FullName.Substring($Root.Length).TrimStart('\', '/')
        if (-not $relative) { return }
        $parts = $relative -split '[\\/]'
        if ($parts | Where-Object { $excludedDirs -contains $_ }) { return }
        if (-not $_.PSIsContainer -and $excludedFileExtensions -contains $_.Extension.ToLowerInvariant()) { return }
        if (-not $_.PSIsContainer -and $_.Name.Equals("nd.txt", [System.StringComparison]::OrdinalIgnoreCase)) { return }
        if (-not $_.PSIsContainer -and $_.Name -match "^\.env($|\.)" -and $_.Name -notmatch "\.example$") { return }
        if (-not $_.PSIsContainer -and $_.Name -match '^(VINOVA-.*\.(zip|sha256)|evidence.*\.zip)$') { return }

        $destination = Join-Path $stage $relative
        if ($_.PSIsContainer) {
            New-Item -ItemType Directory -Path $destination -Force | Out-Null
        } else {
            New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force | Out-Null
            Copy-Item -LiteralPath $_.FullName -Destination $destination -Force
        }
    }

    if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
    Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zipPath -CompressionLevel Optimal
    $hash = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash.ToLowerInvariant()
    Set-Content -LiteralPath "$zipPath.sha256" -Value "$hash  $([System.IO.Path]::GetFileName($zipPath))" -Encoding ASCII
    Write-Host "ZIP: $zipPath" -ForegroundColor Green
    Write-Host "SHA256: $hash"
}
finally {
    Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
}
