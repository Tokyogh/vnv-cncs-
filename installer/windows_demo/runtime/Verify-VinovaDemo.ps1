# ES: Verifica servicios, cola, HTTP y persistencia sin revelar credenciales.
# EN: Verifies services, queue, HTTP, and persistence without exposing credentials.

param([switch]$Quiet)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "Common.ps1")

try {
    & (Join-Path $PSScriptRoot "Start-VinovaDemo.ps1") -Quiet -NoBrowser
    $context = Set-VinovaDemoEnvironment
    $paths = $context.Paths
    $state = $context.State
    $python = Join-Path $paths.RuntimeRoot "python\python.exe"
    $pgIsReady = Join-Path $paths.RuntimeRoot "postgresql\bin\pg_isready.exe"

    & $pgIsReady -h 127.0.0.1 -p $state.Ports.Postgres -d vinova_demo -q
    if ($LASTEXITCODE -ne 0) { throw "PostgreSQL no está listo." }

    & $python -c "import os, redis; r=redis.from_url(os.environ['REDIS_URL']); r.set('vinova:demo:verify','ok',ex=30); assert r.get('vinova:demo:verify')==b'ok'; r.delete('vinova:demo:verify')"
    if ($LASTEXITCODE -ne 0) { throw "La prueba de lectura/escritura RESP falló." }

    $workerName = "vinova-demo@$([System.Net.Dns]::GetHostName())"
    $previousErrorPreference = $ErrorActionPreference
    $ErrorActionPreference = "SilentlyContinue"
    $ping = & $python -m celery -A config inspect ping --destination=$workerName --timeout=12 2>&1
    $pingExitCode = $LASTEXITCODE
    $ErrorActionPreference = $previousErrorPreference
    if ($pingExitCode -ne 0 -or ($ping -join "`n") -notmatch "pong") { throw "El worker Celery no respondió." }

    $live = Invoke-WebRequest -Uri "http://127.0.0.1:$($state.Ports.App)/health/live/" -UseBasicParsing -TimeoutSec 15
    $ready = Invoke-WebRequest -Uri "http://127.0.0.1:$($state.Ports.App)/health/ready/" -UseBasicParsing -TimeoutSec 15
    if ($live.StatusCode -ne 200 -or $ready.StatusCode -ne 200) { throw "La verificación HTTP falló." }

    $manage = Join-Path $paths.AppRoot "manage.py"
    & $python $manage shell -c "from django.contrib.auth import get_user_model; from apps.vehicles.models import Vehicle, VehicleLinkCode; assert get_user_model().objects.count() >= 3; assert Vehicle.objects.count() >= 1; assert VehicleLinkCode.objects.filter(status='active').exists()"
    if ($LASTEXITCODE -ne 0) { throw "Los datos sintéticos esperados no están disponibles." }

    $report = @(
        "VINOVA PRO DEMO - VERIFICACION LOCAL",
        "Fecha: $((Get-Date).ToString('o'))",
        "PostgreSQL: OK",
        "Garnet/RESP: OK",
        "Celery worker: OK",
        "HTTP live/ready: OK",
        "Datos sintéticos: OK",
        "Credenciales: no incluidas en este informe"
    )
    $report | Set-Content -LiteralPath (Join-Path $paths.DataRoot "ULTIMA-VERIFICACION.txt") -Encoding UTF8
    if (-not $Quiet) { Show-VinovaMessage "La verificación local terminó correctamente." }
} catch {
    if (-not $Quiet) { Show-VinovaMessage $_.Exception.Message "VINOVA PRO DEMO - Verificación fallida" }
    Write-Error $_
    exit 1
}
