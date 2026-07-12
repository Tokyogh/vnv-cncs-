param(
    [ValidateSet("quick", "full", "release")]
    [string]$Profile = "quick"
)

$ErrorActionPreference = "Stop"
$env:VINOVA_QA_PROFILE = $Profile
$ComposeFiles = @("-f", "docker-compose.yml", "-f", "docker-compose.qa.yml", "--profile", "qa")

docker compose @ComposeFiles up -d web celery_worker celery_beat qa_worker
if ($LASTEXITCODE -ne 0) {
    throw "No se pudo iniciar la infraestructura QA."
}

docker compose @ComposeFiles run --rm qa_runner `
    python manage.py run_quality_checks --profile $Profile

if ($LASTEXITCODE -ne 0) {
    throw "La validación QA '$Profile' terminó con errores."
}
