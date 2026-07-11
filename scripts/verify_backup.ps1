param([Parameter(Mandatory=$true)][string]$BackupId)
$ErrorActionPreference = "Stop"
docker compose run --rm web python manage.py verify_vinova_backup $BackupId
if ($LASTEXITCODE -ne 0) { throw "La verificación falló." }
