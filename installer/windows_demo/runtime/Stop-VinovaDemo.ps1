# ES: Detiene ordenadamente todos los procesos de VINOVA PRO DEMO.
# EN: Gracefully stops every VINOVA PRO DEMO process.

param([switch]$Quiet)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "Common.ps1")

try {
    $paths = Get-VinovaDemoPaths
    if (-not (Test-Path -LiteralPath $paths.StateFile)) { exit 0 }
    $context = Set-VinovaDemoEnvironment
    $state = $context.State
    $python = Join-Path $paths.RuntimeRoot "python\python.exe"
    $pgCtl = Join-Path $paths.RuntimeRoot "postgresql\bin\pg_ctl.exe"

    $processes = $null
    if (Test-Path -LiteralPath $paths.PidFile) {
        $processes = Get-Content -LiteralPath $paths.PidFile -Raw -Encoding UTF8 | ConvertFrom-Json
    }

    # Ask an existing Celery worker to finish current work before the fallback
    # process stop. Dependency-only initialization has no worker to contact.
    # Se solicita a un worker Celery existente terminar el trabajo actual antes
    # de la parada de respaldo. La inicialización de dependencias no tiene worker.
    if ($processes -and $processes.PSObject.Properties.Name -contains "Worker" -and `
        (Get-Process -Id ([int]$processes.Worker) -ErrorAction SilentlyContinue)) {
        # ES: La ausencia temporal de respuesta no debe impedir la parada de
        # respaldo por PID. PowerShell puede convertir stderr nativo en error.
        # EN: A temporary missing response must not prevent PID-based fallback
        # shutdown. PowerShell may turn native stderr into a terminating error.
        $previousErrorPreference = $ErrorActionPreference
        $ErrorActionPreference = "SilentlyContinue"
        & $python -m celery -A config control shutdown --timeout=8 2>&1 | Out-Null
        $ErrorActionPreference = $previousErrorPreference
        Start-Sleep -Seconds 2
    }
    foreach ($name in @("Web", "Beat", "Worker")) {
        if ($processes -and $processes.PSObject.Properties.Name -contains $name) {
            Stop-Process -Id ([int]$processes.$name) -Force -ErrorAction SilentlyContinue
        }
    }

    if (Test-VinovaPort $state.Ports.Garnet) {
        & $python -c "import os, redis; redis.from_url(os.environ['REDIS_URL']).execute_command('SAVE')" 2>$null | Out-Null
        if ($processes -and $processes.PSObject.Properties.Name -contains "Garnet") {
            Stop-Process -Id ([int]$processes.Garnet) -Force -ErrorAction SilentlyContinue
        } else {
            Get-CimInstance Win32_Process -Filter "Name='GarnetServer.exe'" | Where-Object {
                $_.ExecutablePath -like "$($paths.RuntimeRoot)*"
            } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
        }
    }

    if (Test-Path -LiteralPath (Join-Path $paths.PostgresData "postmaster.pid")) {
        # ES: La invocación directa espera solo a pg_ctl, no al árbol del servidor.
        # EN: Direct invocation waits only for pg_ctl, not for the server process tree.
        & $pgCtl stop -D $paths.PostgresData -m fast -w -t 45
        if ($LASTEXITCODE -ne 0) { throw "PostgreSQL no pudo detenerse ordenadamente." }
    }

    if (Test-Path -LiteralPath $paths.PidFile) { Remove-Item -LiteralPath $paths.PidFile -Force }
    if (-not $Quiet) { Show-VinovaMessage "VINOVA PRO DEMO se cerró correctamente." }
} catch {
    if (-not $Quiet) { Show-VinovaMessage $_.Exception.Message "VINOVA PRO DEMO - Error al cerrar" }
    Write-Error $_
    exit 1
}
