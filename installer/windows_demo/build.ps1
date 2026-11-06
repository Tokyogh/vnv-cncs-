# ES: Construye el instalador y paquete de contingencia offline de VINOVA PRO DEMO.
# EN: Builds the offline VINOVA PRO DEMO installer and contingency package.

[CmdletBinding()]
param(
    [string]$BuildRoot = "C:\VINOVA-F18-BUILD",
    [string]$OutputRoot = "C:\VINOVA-PRO-DEMO-DELIVERY",
    [string]$Python312 = "C:\Users\elias\AppData\Local\Programs\Python\Python312\python.exe"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$downloads = Join-Path $BuildRoot "downloads"
$stage = Join-Path $BuildRoot "stage"
$temporary = Join-Path $BuildRoot "temporary"

# ES: Las funciones siguientes validan rutas, preparan descargas y componen el
# paquete sin exponer secretos ni rutas no autorizadas.
# EN: The following functions validate paths, prepare downloads, and compose the
# package without exposing secrets or unauthorized paths.
function Assert-SafeChildPath([string]$Path, [string]$Parent) {
    $fullPath = [IO.Path]::GetFullPath($Path).TrimEnd("\")
    $fullParent = [IO.Path]::GetFullPath($Parent).TrimEnd("\") + "\"
    if (-not $fullPath.StartsWith($fullParent, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Ruta de construcción no segura: $fullPath"
    }
}

function Reset-BuildDirectory([string]$Path) {
    Assert-SafeChildPath $Path $BuildRoot
    if (Test-Path -LiteralPath $Path) { Remove-Item -LiteralPath $Path -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $Path | Out-Null
}

function Get-Download {
    param(
        [string]$Name,
        [string]$Url,
        [string]$Sha256,
        [string]$Sha512 = ""
    )
    $destination = Join-Path $downloads $Name
    if (-not (Test-Path -LiteralPath $destination)) {
        Write-Host "Descargando $Name..."
        & curl.exe -fL --retry 3 --output $destination $Url
        if ($LASTEXITCODE -ne 0) { throw "No se pudo descargar $Name" }
    }
    $actual256 = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual256 -ne $Sha256.ToLowerInvariant()) { throw "SHA-256 inválido para $Name" }
    if ($Sha512) {
        $actual512 = (Get-FileHash -LiteralPath $destination -Algorithm SHA512).Hash.ToLowerInvariant()
        if ($actual512 -ne $Sha512.ToLowerInvariant()) { throw "SHA-512 inválido para $Name" }
    }
    return $destination
}

function Copy-Tree([string]$Source, [string]$Destination) {
    if (-not (Test-Path -LiteralPath $Source)) { throw "No existe la fuente: $Source" }
    Copy-Item -LiteralPath $Source -Destination $Destination -Recurse -Force
}

New-Item -ItemType Directory -Force -Path $BuildRoot, $downloads, $OutputRoot | Out-Null
Assert-SafeChildPath $stage $BuildRoot
Assert-SafeChildPath $temporary $BuildRoot
Reset-BuildDirectory $stage
Reset-BuildDirectory $temporary

$drive = Get-PSDrive -Name ([IO.Path]::GetPathRoot($BuildRoot).Substring(0, 1))
if ($drive.Free -lt 3GB) { throw "Se requieren al menos 3 GB libres para construir el paquete." }
if (-not [Environment]::Is64BitOperatingSystem) { throw "La construcción requiere Windows x64." }
if (-not (Test-Path -LiteralPath $Python312)) { throw "No se encontró Python 3.12 para construir dependencias." }

$pythonZip = Get-Download -Name "python-3.12.10-embed-amd64.zip" `
    -Url "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip" `
    -Sha256 "4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3"
$postgresZip = Get-Download -Name "postgresql-16.15-1-windows-x64-binaries.zip" `
    -Url "https://get.enterprisedb.com/postgresql/postgresql-16.15-1-windows-x64-binaries.zip" `
    -Sha256 "25e6fcdfb8caec38691bf461125e7564508760666f7b8e5dc6a5f0818f58f81e"
$garnetZip = Get-Download -Name "garnet-win-x64-v2.2.5.zip" `
    -Url "https://github.com/microsoft/garnet/releases/download/v2.2.5/win-x64-based-readytorun.zip" `
    -Sha256 "48103d4e02a90081d6050bc932227c0908947568ce1caed208e2daf095a798c3"
$dotnetZip = Get-Download -Name "dotnet-runtime-10.0.7-win-x64.zip" `
    -Url "https://builds.dotnet.microsoft.com/dotnet/Runtime/10.0.7/dotnet-runtime-10.0.7-win-x64.zip" `
    -Sha256 "c50f78c35dc74385928039d793f98bf40506a8af6481568b2561bb51302b67b5" `
    -Sha512 "5595e4a6a87aee15d3b12444f7f1b80f5a4eef219cc66a620b8c1466b3fa210f1b67dbdf88d51f63a2163e882d3d24c4aba91a5f9d652c0402c6d23a18e821fa"
$garnetLicense = Get-Download -Name "GARNET-LICENSE.txt" `
    -Url "https://raw.githubusercontent.com/microsoft/garnet/v2.2.5/LICENSE" `
    -Sha256 "c2cfccb812fe482101a8f04597dfc5a9991a6b2748266c47ac91b6a5aae15383"

$appStage = Join-Path $stage "app"
$runtimeStage = Join-Path $stage "runtime"
$launcherStage = Join-Path $stage "launcher"
$licensesStage = Join-Path $stage "licenses"
$assetsStage = Join-Path $stage "assets"
New-Item -ItemType Directory -Force -Path $appStage, $runtimeStage, $launcherStage, $licensesStage, $assetsStage | Out-Null

# Copy only the application allowlist. Personal files, Git history, tests,
# web_carros and environment files never enter the package.
# Copia sólo la lista permitida de la aplicación. Archivos personales, historial
# Git, pruebas, web_carros y archivos de entorno nunca entran al paquete.
foreach ($directory in @("apps", "config", "static", "templates")) {
    Copy-Tree (Join-Path $repoRoot $directory) $appStage
}
Copy-Item -LiteralPath (Join-Path $repoRoot "manage.py") -Destination $appStage -Force
Copy-Tree (Join-Path $PSScriptRoot "runtime\demo_runtime") $appStage

# Remove development-only trees that can be nested below each application.
# Elimina árboles exclusivos de desarrollo que pueden estar dentro de cada app.
$developmentDirectories = Get-ChildItem -LiteralPath $appStage -Directory -Recurse -Force |
    Where-Object { $_.Name -in @("tests", "__pycache__") } |
    Sort-Object { $_.FullName.Length } -Descending
foreach ($directory in $developmentDirectories) {
    Assert-SafeChildPath $directory.FullName $appStage
    Remove-Item -LiteralPath $directory.FullName -Recurse -Force
}
Get-ChildItem -LiteralPath $appStage -File -Recurse -Force |
    Where-Object { $_.Extension -in @(".pyc", ".pyo") } |
    ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force }

Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot "runtime") -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $launcherStage -Force
}
Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot "docs") -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $stage -Force
}

$pythonStage = Join-Path $runtimeStage "python"
New-Item -ItemType Directory -Path $pythonStage | Out-Null
& tar.exe -xf $pythonZip -C $pythonStage
if ($LASTEXITCODE -ne 0) { throw "No se pudo extraer Python embebido." }
New-Item -ItemType Directory -Force -Path (Join-Path $pythonStage "Lib\site-packages") | Out-Null
@(
    "python312.zip",
    ".",
    "..\..\app",
    "Lib/site-packages",
    "import site"
) | Set-Content -LiteralPath (Join-Path $pythonStage "python312._pth") -Encoding ASCII

& $Python312 -m pip install --require-hashes --only-binary=:all: --no-compile `
    --target (Join-Path $pythonStage "Lib\site-packages") -r (Join-Path $PSScriptRoot "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "No se pudieron instalar las dependencias Python fijadas." }

$postgresExtract = Join-Path $temporary "postgresql"
New-Item -ItemType Directory -Path $postgresExtract | Out-Null
& tar.exe -xf $postgresZip -C $postgresExtract
if ($LASTEXITCODE -ne 0) { throw "No se pudo extraer PostgreSQL." }
$postgresSource = Join-Path $postgresExtract "pgsql"
$postgresStage = Join-Path $runtimeStage "postgresql"
New-Item -ItemType Directory -Path $postgresStage | Out-Null
foreach ($directory in @("bin", "lib", "share")) {
    Copy-Tree (Join-Path $postgresSource $directory) $postgresStage
}
Copy-Item -LiteralPath (Join-Path $postgresSource "server_license.txt") -Destination $licensesStage -Force
Copy-Item -LiteralPath (Join-Path $postgresSource "commandlinetools_3rd_party_licenses.txt") -Destination $licensesStage -Force
Copy-Item -LiteralPath (Join-Path $pythonStage "vcruntime140.dll") -Destination (Join-Path $postgresStage "bin") -Force

$garnetExtract = Join-Path $temporary "garnet"
$dotnetStage = Join-Path $runtimeStage "dotnet"
New-Item -ItemType Directory -Path $garnetExtract, $dotnetStage | Out-Null
& tar.exe -xf $garnetZip -C $garnetExtract
if ($LASTEXITCODE -ne 0) { throw "No se pudo extraer Garnet." }
Copy-Tree (Join-Path $garnetExtract "net10.0") (Join-Path $runtimeStage "garnet")
& tar.exe -xf $dotnetZip -C $dotnetStage
if ($LASTEXITCODE -ne 0) { throw "No se pudo extraer .NET Runtime." }
Copy-Item -LiteralPath $garnetLicense -Destination $licensesStage -Force
Copy-Item -LiteralPath (Join-Path $pythonStage "LICENSE.txt") -Destination (Join-Path $licensesStage "PYTHON-LICENSE.txt") -Force
Copy-Item -LiteralPath (Join-Path $dotnetStage "LICENSE.txt") -Destination (Join-Path $licensesStage "DOTNET-LICENSE.txt") -Force
Copy-Item -LiteralPath (Join-Path $dotnetStage "ThirdPartyNotices.txt") -Destination (Join-Path $licensesStage "DOTNET-ThirdPartyNotices.txt") -Force

# Generate a local brand mark for the installer without importing external assets.
# Genera una marca local para el instalador sin importar recursos externos.
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class VinovaIconNative {
    [DllImport("user32.dll", CharSet = CharSet.Auto)]
    public static extern bool DestroyIcon(IntPtr handle);
}
"@
$bitmap = New-Object System.Drawing.Bitmap 256, 256
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$graphics.Clear([System.Drawing.Color]::FromArgb(239, 248, 255))
$blueBrush = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(24, 112, 184))
$whiteBrush = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::White)
$graphics.FillEllipse($blueBrush, 12, 12, 232, 232)
$font = New-Object System.Drawing.Font "Segoe UI", 132, ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
$format = New-Object System.Drawing.StringFormat
$format.Alignment = [System.Drawing.StringAlignment]::Center
$format.LineAlignment = [System.Drawing.StringAlignment]::Center
$graphics.DrawString("V", $font, $whiteBrush, (New-Object System.Drawing.RectangleF 0, 0, 256, 246), $format)
$iconHandle = $bitmap.GetHicon()
$icon = [System.Drawing.Icon]::FromHandle($iconHandle)
$iconStream = [IO.File]::Create((Join-Path $assetsStage "vinova-demo.ico"))
try { $icon.Save($iconStream) } finally { $iconStream.Dispose(); $icon.Dispose(); [VinovaIconNative]::DestroyIcon($iconHandle) | Out-Null }
$small = New-Object System.Drawing.Bitmap $bitmap, 58, 58
$small.Save((Join-Path $assetsStage "vinova-wizard-small.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$small.Dispose(); $format.Dispose(); $font.Dispose(); $whiteBrush.Dispose(); $blueBrush.Dispose(); $graphics.Dispose(); $bitmap.Dispose()

$embeddedPython = Join-Path $pythonStage "python.exe"
& $embeddedPython -c "import celery, django, psycopg, redis, waitress, whitenoise; print('Runtime Python OK')"
if ($LASTEXITCODE -ne 0) { throw "El runtime Python embebido no superó la importación." }
& (Join-Path $postgresStage "bin\initdb.exe") --version
if ($LASTEXITCODE -ne 0) { throw "El runtime PostgreSQL no puede ejecutarse." }
$env:DOTNET_ROOT = $dotnetStage
$env:DOTNET_MULTILEVEL_LOOKUP = "0"
& (Join-Path $runtimeStage "garnet\GarnetServer.exe") --version
if ($LASTEXITCODE -ne 0) { throw "El runtime Garnet no puede ejecutarse." }

$forbidden = Get-ChildItem -LiteralPath $stage -Recurse -Force | Where-Object {
    $_.Name -in @("nd.txt", ".git", "web_carros", ".env")
}
if ($forbidden) { throw "El paquete contiene una ruta prohibida." }

$head = (& git -C $repoRoot rev-parse HEAD).Trim()
$metadata = [ordered]@{
    Product = "VINOVA PRO DEMO"
    ProductVersion = "2.0.0-F18"
    BuiltAt = (Get-Date).ToString("o")
    SourceCommit = $head
    SourceBranch = (& git -C $repoRoot branch --show-current).Trim()
    Architecture = "win-x64"
    Python = "3.12.10"
    PostgreSQL = "16.15"
    Garnet = "2.2.5"
    DotNetRuntime = "10.0.7"
    Waitress = "3.0.2"
}
$metadata | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $stage "BUILD-METADATA.json") -Encoding UTF8

$componentHashes = Get-ChildItem -LiteralPath $downloads -File | Sort-Object Name | ForEach-Object {
    "{0}  {1}" -f (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant(), $_.Name
}
$componentHashes | Set-Content -LiteralPath (Join-Path $stage "COMPONENT-HASHES-SHA256.txt") -Encoding ASCII

$manifestPath = Join-Path $stage "MANIFEST-SHA256.txt"
Get-ChildItem -LiteralPath $stage -Recurse -File | Sort-Object FullName | ForEach-Object {
    $relative = $_.FullName.Substring($stage.Length + 1).Replace("\", "/")
    "{0}  {1}" -f (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant(), $relative
} | Set-Content -LiteralPath $manifestPath -Encoding ASCII

$innoCandidates = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 7\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 7\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 7\ISCC.exe"
)
$iscc = $innoCandidates | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup 7 no está instalado en el equipo de construcción." }

$setupPath = Join-Path $OutputRoot "VINOVA-PRO-DEMO-Setup.exe"
$contingencyPath = Join-Path $OutputRoot "VINOVA-PRO-DEMO-Contingencia.zip"
if (Test-Path -LiteralPath $setupPath) { Remove-Item -LiteralPath $setupPath -Force }
if (Test-Path -LiteralPath $contingencyPath) { Remove-Item -LiteralPath $contingencyPath -Force }

& $iscc "/Qp" "/DStageDir=$stage" "/DOutputDir=$OutputRoot" (Join-Path $PSScriptRoot "VINOVA-PRO-DEMO.iss")
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $setupPath)) { throw "Inno Setup no pudo compilar el instalador." }

& tar.exe -a -cf $contingencyPath -C $stage .
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $contingencyPath)) { throw "No se pudo crear el paquete de contingencia." }

Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot "docs") -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $OutputRoot -Force
}
Copy-Item -LiteralPath (Join-Path $stage "COMPONENT-HASHES-SHA256.txt") -Destination $OutputRoot -Force
Copy-Item -LiteralPath $manifestPath -Destination $OutputRoot -Force
Copy-Item -LiteralPath (Join-Path $stage "BUILD-METADATA.json") -Destination $OutputRoot -Force

$setupHash = (Get-FileHash -LiteralPath $setupPath -Algorithm SHA256).Hash.ToLowerInvariant()
$contingencyHash = (Get-FileHash -LiteralPath $contingencyPath -Algorithm SHA256).Hash.ToLowerInvariant()
@(
    "$setupHash  VINOVA-PRO-DEMO-Setup.exe",
    "$contingencyHash  VINOVA-PRO-DEMO-Contingencia.zip"
) | Set-Content -LiteralPath (Join-Path $OutputRoot "SHA256SUMS.txt") -Encoding ASCII

Write-Host "Instalador: $setupPath"
Write-Host "Contingencia: $contingencyPath"
Write-Host "SHA-256: $setupHash"
