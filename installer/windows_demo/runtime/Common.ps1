# ES: Funciones compartidas para el ciclo de vida local de VINOVA PRO DEMO.
# EN: Shared functions for the local VINOVA PRO DEMO lifecycle.

$ErrorActionPreference = "Stop"

function Get-VinovaDemoPaths {
    $installRoot = Split-Path -Parent $PSScriptRoot
    $dataRoot = Join-Path $env:LOCALAPPDATA "VINOVA PRO Demo"
    return [pscustomobject]@{
        InstallRoot = $installRoot
        AppRoot = Join-Path $installRoot "app"
        RuntimeRoot = Join-Path $installRoot "runtime"
        DataRoot = $dataRoot
        StateFile = Join-Path $dataRoot "state.json"
        PidFile = Join-Path $dataRoot "processes.json"
        LogsRoot = Join-Path $dataRoot "logs"
        PostgresData = Join-Path $dataRoot "postgresql"
        GarnetData = Join-Path $dataRoot "garnet"
        CredentialsFile = Join-Path $dataRoot "CREDENCIALES-DEMO.txt"
    }
}

function New-VinovaDemoSecret([int]$Bytes = 48) {
    $buffer = New-Object byte[] $Bytes
    $generator = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $generator.GetBytes($buffer) } finally { $generator.Dispose() }
    return [Convert]::ToBase64String($buffer).TrimEnd("=").Replace("+", "A").Replace("/", "B")
}

function Test-VinovaPort([int]$Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $async = $client.BeginConnect("127.0.0.1", $Port, $null, $null)
        if (-not $async.AsyncWaitHandle.WaitOne(250)) { return $false }
        $client.EndConnect($async)
        return $true
    } catch {
        return $false
    } finally {
        $client.Dispose()
    }
}

function Get-VinovaFreePort([int]$PreferredPort) {
    if (-not (Test-VinovaPort $PreferredPort)) { return $PreferredPort }
    $listener = New-Object System.Net.Sockets.TcpListener([Net.IPAddress]::Loopback, 0)
    try {
        $listener.Start()
        return ([Net.IPEndPoint]$listener.LocalEndpoint).Port
    } finally {
        $listener.Stop()
    }
}

function Wait-VinovaPort([int]$Port, [int]$TimeoutSeconds = 30) {
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    do {
        if (Test-VinovaPort $Port) { return }
        Start-Sleep -Milliseconds 300
    } while ((Get-Date) -lt $deadline)
    throw "El puerto local $Port no quedó disponible dentro del tiempo esperado."
}

function Get-VinovaDemoState {
    $paths = Get-VinovaDemoPaths
    if (-not (Test-Path -LiteralPath $paths.StateFile)) {
        throw "VINOVA PRO DEMO aún no está inicializado. Ejecute nuevamente el instalador."
    }
    return Get-Content -LiteralPath $paths.StateFile -Raw -Encoding UTF8 | ConvertFrom-Json
}

# ES: La sección siguiente configura el entorno local con secretos sintéticos
# generados por el instalador y límites de proceso explícitos.
# EN: The following section configures the local environment with synthetic
# installer-generated secrets and explicit process limits.
function Set-VinovaDemoEnvironment {
    $paths = Get-VinovaDemoPaths
    $state = Get-VinovaDemoState
    $env:DJANGO_SETTINGS_MODULE = "demo_runtime.settings"
    $env:VINOVA_ENVIRONMENT = "demo"
    $env:VINOVA_QA_IGNORE_PROJECT_ENV = "true"
    $env:VINOVA_DEMO_DATA_ROOT = $paths.DataRoot
    $env:VINOVA_DEMO_APP_PORT = [string]$state.Ports.App
    $env:SECRET_KEY = $state.Secrets.Django
    $env:VINOVA_API_TOKEN_PEPPER = $state.Secrets.ApiPepper
    $env:DATABASE_URL = "postgresql://vinova_demo:$($state.Secrets.Database)@127.0.0.1:$($state.Ports.Postgres)/vinova_demo"
    $env:REDIS_URL = "redis://:$($state.Secrets.Garnet)@127.0.0.1:$($state.Ports.Garnet)/0"
    $env:CELERY_BROKER_URL = $env:REDIS_URL
    $env:CELERY_RESULT_BACKEND = $env:REDIS_URL
    $env:DOTNET_ROOT = Join-Path $paths.RuntimeRoot "dotnet"
    $env:DOTNET_MULTILEVEL_LOOKUP = "0"
    $env:PYTHONUTF8 = "1"
    $env:PYTHONDONTWRITEBYTECODE = "1"
    return [pscustomobject]@{ Paths = $paths; State = $state }
}

function Start-VinovaLoggedProcess {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$FilePath,
        [Parameter(Mandatory = $true)][string[]]$ArgumentList,
        [Parameter(Mandatory = $true)][string]$WorkingDirectory
    )
    $paths = Get-VinovaDemoPaths
    New-Item -ItemType Directory -Force -Path $paths.LogsRoot | Out-Null
    $stdout = Join-Path $paths.LogsRoot "$Name.out.log"
    $stderr = Join-Path $paths.LogsRoot "$Name.err.log"
    return Start-Process -FilePath $FilePath -ArgumentList $ArgumentList -WorkingDirectory $WorkingDirectory `
        -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
}

function Show-VinovaMessage([string]$Message, [string]$Title = "VINOVA PRO DEMO") {
    Add-Type -AssemblyName PresentationFramework
    [System.Windows.MessageBox]::Show($Message, $Title, "OK", "Information") | Out-Null
}

function Write-VinovaLifecycleLog([string]$Message) {
    $paths = Get-VinovaDemoPaths
    New-Item -ItemType Directory -Force -Path $paths.LogsRoot | Out-Null
    "{0} {1}" -f (Get-Date).ToString("o"), $Message | Add-Content -LiteralPath (Join-Path $paths.LogsRoot "lifecycle.log") -Encoding UTF8
}
