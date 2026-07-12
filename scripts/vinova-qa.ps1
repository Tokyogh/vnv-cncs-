param(
    [ValidateSet("quick", "full", "release")]
    [string]$Profile = "quick"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Push-Location $ProjectRoot
try {
    docker info *> $null
    if ($LASTEXITCODE -ne 0) { throw "Docker Desktop no está iniciado o el motor Docker no responde." }

    $Compose = @("compose", "-f", "docker-compose.yml", "-f", "docker-compose.qa.yml", "--profile", "qa")
    & docker @Compose config --quiet
    if ($LASTEXITCODE -ne 0) { throw "La configuración de Docker Compose no es válida." }

    Write-Host "Construyendo el runner QA aislado..."
    & docker @Compose build qa_runner
    if ($LASTEXITCODE -ne 0) { throw "No se pudo construir la imagen QA." }

    Write-Host "Iniciando PostgreSQL y Redis temporales..."
    & docker @Compose up -d --wait qa_db qa_redis
    if ($LASTEXITCODE -ne 0) {
        & docker @Compose ps --all
        & docker @Compose logs --tail=120 qa_db qa_redis
        throw "No se pudo iniciar la infraestructura QA. Revisa el diagnóstico anterior."
    }

    $env:VINOVA_QA_PROFILE = $Profile
    & docker @Compose run --rm qa_runner python manage.py run_quality_checks --profile $Profile
    if ($LASTEXITCODE -ne 0) { throw "La validación QA '$Profile' terminó con errores." }
}
finally {
    try { & docker compose -f docker-compose.yml -f docker-compose.qa.yml --profile qa stop qa_db qa_redis *> $null } catch {}
    Pop-Location
}
