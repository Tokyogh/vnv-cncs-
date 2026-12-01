# ES: Inicia la demostración R14 aislada sin alterar la configuración habitual de VINOVA.
# EN: Starts the isolated R14 demo without changing VINOVA's regular configuration.

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$demoRoot = Join-Path ([System.IO.Path]::GetTempPath()) "opencode\vinova-r14-demo"
$databasePath = Join-Path $demoRoot "demo.sqlite3"
$settingsPath = Join-Path $demoRoot "demo_r14_settings.py"

if (-not (Test-Path -LiteralPath (Join-Path $repoRoot "manage.py"))) {
    throw "No se encontró manage.py en el repositorio esperado."
}
if (-not (Test-Path -LiteralPath $databasePath) -or -not (Test-Path -LiteralPath $settingsPath)) {
    throw "El entorno DEMO R14 no está completo en $demoRoot."
}

# ES: Reutiliza el servidor correcto; rechaza cualquier proceso ajeno en el puerto DEMO.
# EN: Reuses the expected server and rejects any unrelated process on the demo port.
$listener = Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue
if ($listener) {
    $process = Get-CimInstance Win32_Process -Filter "ProcessId = $($listener.OwningProcess)"
    if ($process.CommandLine -notmatch "manage.py runserver 127.0.0.1:8765") {
        throw "El puerto 8765 está ocupado por un proceso que no es VINOVA DEMO."
    }
    Write-Host "VINOVA DEMO ya está disponible en http://127.0.0.1:8765"
    exit 0
}

$databaseUrlPath = $databasePath.Replace("\", "/")
$env:PYTHONPATH = "$demoRoot;$repoRoot"
$env:DJANGO_SETTINGS_MODULE = "demo_r14_settings"
$env:TEST_DATABASE_URL = "sqlite:///$databaseUrlPath"
$env:VINOVA_QA_RUNTIME_ROOT = Join-Path $demoRoot "runtime"
$env:VINOVA_ENVIRONMENT = "demo"
$env:VINOVA_QA_IGNORE_PROJECT_ENV = "true"
$env:VINOVA_MODULE_SRI_ENABLED = "False"
$env:VINOVA_QA_PROFILE_LOGIN_ENABLED = "False"

Write-Host "Iniciando VINOVA DEMO en http://127.0.0.1:8765"
Write-Host "Mantén esta ventana abierta durante la sustentación."
Push-Location $repoRoot
try {
    & python manage.py runserver 127.0.0.1:8765 --noreload
}
finally {
    Pop-Location
}
