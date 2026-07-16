param([string]$EnvFile = ".env.staging", [string]$BaseUrl = "")
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

function Read-EnvValue([string]$Key) {
    $line = Get-Content -LiteralPath $EnvFile | Where-Object { $_ -match "^\s*$([regex]::Escape($Key))=" } | Select-Object -Last 1
    if (-not $line) { return "" }
    return ($line -split "=", 2)[1].Trim()
}
function Require-SafeValue([string]$Key) {
    $value = Read-EnvValue $Key
    if ([string]::IsNullOrWhiteSpace($value)) { throw "Falta $Key en $EnvFile." }
    if ($value -match "CHANGE_ME|example\.com|GENERATE-") { throw "$Key conserva un marcador inseguro." }
    return $value
}

if (-not (Test-Path -LiteralPath $EnvFile -PathType Leaf)) { throw "No existe $EnvFile." }
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { throw "Docker no está disponible." }
& docker compose version | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Docker Compose v2 no está disponible." }

$required = "SECRET_KEY","ALLOWED_HOSTS","CSRF_TRUSTED_ORIGINS","DATABASE_URL","REDIS_URL","VINOVA_API_TOKEN_PEPPER","VINOVA_HEALTHCHECK_HOST","NGINX_SERVER_NAME"
foreach ($key in $required) { [void](Require-SafeValue $key) }
if ((Read-EnvValue "DEBUG") -ne "False") { throw "DEBUG debe ser False." }
if ((Read-EnvValue "VINOVA_API_DOCS_PUBLIC") -ne "False") { throw "VINOVA_API_DOCS_PUBLIC debe ser False." }
if ((Read-EnvValue "VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS") -ne "False") { throw "VINOVA_WEBHOOK_ALLOW_PRIVATE_NETWORKS debe ser False." }
$secret = Read-EnvValue "SECRET_KEY"; $pepper = Read-EnvValue "VINOVA_API_TOKEN_PEPPER"
if ($secret.Length -lt 32 -or $pepper.Length -lt 32) { throw "Los secretos deben tener al menos 32 caracteres." }
if ($secret -eq $pepper) { throw "SECRET_KEY y VINOVA_API_TOKEN_PEPPER deben ser distintos." }

& docker compose --env-file $EnvFile -f docker-compose.prod.yml -f docker-compose.staging.yml config --quiet
if ($LASTEXITCODE -ne 0) { throw "La configuración Compose no es válida." }
if ($BaseUrl) {
    $uri = [Uri]$BaseUrl
    if ($uri.Scheme -ne "https") { throw "BaseUrl debe usar HTTPS." }
    [void][System.Net.Dns]::GetHostAddresses($uri.Host)
    Invoke-WebRequest -Uri "$($BaseUrl.TrimEnd('/'))/nginx-health" -Method Get -UseBasicParsing | Out-Null
}
Write-Host "Preflight de staging aprobado para $EnvFile."
