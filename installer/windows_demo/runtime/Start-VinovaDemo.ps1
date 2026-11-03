# ES: Inicia PostgreSQL, Garnet, Celery y la aplicación web local.
# EN: Starts PostgreSQL, Garnet, Celery, and the local web application.

param(
    [switch]$Quiet,
    [switch]$NoBrowser,
    [switch]$DependenciesOnly
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "Common.ps1")

try {
    $context = Set-VinovaDemoEnvironment
    $paths = $context.Paths
    $state = $context.State
    $python = Join-Path $paths.RuntimeRoot "python\python.exe"
    $pgCtl = Join-Path $paths.RuntimeRoot "postgresql\bin\pg_ctl.exe"
    $garnet = Join-Path $paths.RuntimeRoot "garnet\GarnetServer.exe"
    $garnetConfig = Join-Path $paths.DataRoot "garnet.conf"

    New-Item -ItemType Directory -Force -Path $paths.LogsRoot | Out-Null
    Write-VinovaLifecycleLog "Inicio solicitado. DependenciesOnly=$DependenciesOnly"

    if (-not (Test-VinovaPort $state.Ports.Postgres)) {
        $pgLog = Join-Path $paths.LogsRoot "postgresql.log"
        # ES: Invocar pg_ctl directamente evita que Start-Process -Wait quede
        # esperando al proceso servidor heredado en algunas versiones de Windows.
        # EN: Calling pg_ctl directly prevents Start-Process -Wait from waiting
        # on the inherited server process on some Windows versions.
        & $pgCtl start -D $paths.PostgresData -l $pgLog -w -t 45
        if ($LASTEXITCODE -ne 0) { throw "PostgreSQL no pudo iniciar. Revise $pgLog" }
    }
    Wait-VinovaPort $state.Ports.Postgres 45
    Write-VinovaLifecycleLog "PostgreSQL disponible."

    $processes = [ordered]@{}
    if (-not (Test-VinovaPort $state.Ports.Garnet)) {
        $garnetProcess = Start-VinovaLoggedProcess -Name "garnet" -FilePath $garnet `
            -ArgumentList @("--config-import-path", ('"{0}"' -f $garnetConfig)) -WorkingDirectory $paths.GarnetData
        $processes.Garnet = $garnetProcess.Id
        Write-VinovaLifecycleLog "Garnet iniciado con PID $($garnetProcess.Id)."
    }
    Wait-VinovaPort $state.Ports.Garnet 45
    & $python -c "import os, redis; assert redis.from_url(os.environ['REDIS_URL']).ping()" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Garnet no respondió a la prueba RESP autenticada." }
    Write-VinovaLifecycleLog "Garnet respondió a PING autenticado."

    if (-not $DependenciesOnly) {
        $existing = @{}
        if (Test-Path -LiteralPath $paths.PidFile) {
            $saved = Get-Content -LiteralPath $paths.PidFile -Raw -Encoding UTF8 | ConvertFrom-Json
            $saved.PSObject.Properties | ForEach-Object { $existing[$_.Name] = [int]$_.Value }
        }
        foreach ($entry in $processes.GetEnumerator()) { $existing[$entry.Key] = $entry.Value }

        if (-not ($existing.ContainsKey("Worker") -and (Get-Process -Id $existing.Worker -ErrorAction SilentlyContinue))) {
            $worker = Start-VinovaLoggedProcess -Name "celery-worker" -FilePath $python -ArgumentList @(
                "-m", "celery", "-A", "config", "worker", "-P", "solo", "-Q", "default", "-l", "WARNING",
                "--hostname", "vinova-demo@%h"
            ) -WorkingDirectory $paths.AppRoot
            $existing.Worker = $worker.Id
            Write-VinovaLifecycleLog "Celery worker iniciado con PID $($worker.Id)."
        }
        if (-not ($existing.ContainsKey("Beat") -and (Get-Process -Id $existing.Beat -ErrorAction SilentlyContinue))) {
            $beatSchedule = Join-Path $paths.DataRoot "celerybeat-schedule"
            $beat = Start-VinovaLoggedProcess -Name "celery-beat" -FilePath $python -ArgumentList @(
                "-m", "celery", "-A", "config", "beat", "-l", "WARNING", "--schedule", ('"{0}"' -f $beatSchedule)
            ) -WorkingDirectory $paths.AppRoot
            $existing.Beat = $beat.Id
            Write-VinovaLifecycleLog "Celery beat iniciado con PID $($beat.Id)."
        }
        if (-not ($existing.ContainsKey("Web") -and (Get-Process -Id $existing.Web -ErrorAction SilentlyContinue))) {
            $web = Start-VinovaLoggedProcess -Name "waitress" -FilePath $python -ArgumentList @(
                "-m", "waitress", "--listen=127.0.0.1:$($state.Ports.App)", "--threads=4", "demo_runtime.wsgi:application"
            ) -WorkingDirectory $paths.AppRoot
            $existing.Web = $web.Id
            Write-VinovaLifecycleLog "Waitress iniciado con PID $($web.Id)."
        }
        $existing | ConvertTo-Json | Set-Content -LiteralPath $paths.PidFile -Encoding UTF8

        Wait-VinovaPort $state.Ports.App 60
        $url = "http://127.0.0.1:$($state.Ports.App)/health/live/"
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 15
        if ($response.StatusCode -ne 200) { throw "La aplicación no superó la prueba de arranque HTTP." }
        Write-VinovaLifecycleLog "HTTP live respondió correctamente."

        $workerName = "vinova-demo@$([System.Net.Dns]::GetHostName())"
        $workerReady = $false
        for ($attempt = 0; $attempt -lt 6 -and -not $workerReady; $attempt++) {
            # ES: En Windows, el primer worker puede finalizar durante la
            # negociación inicial del transporte RESP. Se permite un reinicio
            # acotado y verificable; nunca se acepta un worker ausente.
            # EN: On Windows, the first worker may exit during the initial RESP
            # transport negotiation. A bounded, verifiable restart is allowed;
            # a missing worker is never accepted.
            if (-not (Get-Process -Id ([int]$existing.Worker) -ErrorAction SilentlyContinue)) {
                $worker = Start-VinovaLoggedProcess -Name "celery-worker" -FilePath $python -ArgumentList @(
                    "-m", "celery", "-A", "config", "worker", "-P", "solo", "-Q", "default", "-l", "WARNING",
                    "--hostname", "vinova-demo@%h"
                ) -WorkingDirectory $paths.AppRoot
                $existing.Worker = $worker.Id
                $existing | ConvertTo-Json | Set-Content -LiteralPath $paths.PidFile -Encoding UTF8
                Write-VinovaLifecycleLog "Celery worker reiniciado con PID $($worker.Id), intento $($attempt + 1)."
            }
            Start-Sleep -Seconds 4
            # ES: Celery escribe la ausencia temporal de nodos por stderr. Con
            # ErrorActionPreference=Stop PowerShell la convertiría en excepción
            # e impediría reintentar mientras el worker termina de cargar.
            # EN: Celery reports temporary node absence on stderr. With
            # ErrorActionPreference=Stop PowerShell would turn it into an
            # exception and prevent retries while the worker is still loading.
            $previousErrorPreference = $ErrorActionPreference
            $ErrorActionPreference = "SilentlyContinue"
            $ping = & $python -m celery -A config inspect ping --destination=$workerName --timeout=8 2>&1
            $pingExitCode = $LASTEXITCODE
            $ErrorActionPreference = $previousErrorPreference
            $workerReady = ($pingExitCode -eq 0 -and ($ping -join "`n") -match "pong")
        }
        if (-not $workerReady) { throw "El worker Celery local no respondió a la verificación de arranque." }
        Write-VinovaLifecycleLog "Celery worker respondió a PING."

        if (-not $NoBrowser) { Start-Process "http://127.0.0.1:$($state.Ports.App)/" }
        if (-not $Quiet) {
            Show-VinovaMessage "VINOVA PRO DEMO está funcionando en:`nhttp://127.0.0.1:$($state.Ports.App)/`n`nLas credenciales están en el acceso directo local correspondiente."
        }
    }
} catch {
    Write-VinovaLifecycleLog ("Error de inicio: " + $_.Exception.Message)
    if (-not $Quiet) { Show-VinovaMessage $_.Exception.Message "VINOVA PRO DEMO - Error" }
    Write-Error $_
    exit 1
}
