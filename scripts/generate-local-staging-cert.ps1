param([string]$HostName = "staging.localhost", [string]$OutputDir = "docker/nginx/certs")
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
if (-not (Get-Command openssl -ErrorAction SilentlyContinue)) { throw "OpenSSL es obligatorio." }
New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
& openssl req -x509 -nodes -newkey rsa:3072 -days 7 `
  -keyout "$OutputDir/privkey.pem" -out "$OutputDir/fullchain.pem" `
  -subj "/CN=$HostName" -addext "subjectAltName=DNS:$HostName,DNS:localhost,IP:127.0.0.1"
if ($LASTEXITCODE -ne 0) { throw "No se pudo generar el certificado." }
Write-Host "Certificado temporal creado. No reutilizar en staging real o producción."
