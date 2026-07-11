$ErrorActionPreference = "Stop"
Write-Host "Creando backup completo verificable de Vinova Pro..."
docker compose run --rm web python manage.py create_vinova_backup --type full
if ($LASTEXITCODE -ne 0) { throw "El backup no pudo completarse." }
Write-Host "Consulta el historial en http://localhost:8000/dashboard/continuity/"
