param([Parameter(Mandatory=$true)][string]$BaseUrl)
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
& "$PSScriptRoot/qa-deployment-smoke.ps1" $BaseUrl --mode staging `
  --scenario tls --scenario public --scenario auth --scenario health `
  --scenario assets --scenario navigation --scenario security --scenario accessibility `
  --timeout $(if ($env:VINOVA_SMOKE_TIMEOUT) {$env:VINOVA_SMOKE_TIMEOUT} else {30}) `
  --retries $(if ($env:VINOVA_SMOKE_RETRIES) {$env:VINOVA_SMOKE_RETRIES} else {1})
if ($LASTEXITCODE -ne 0) { throw "El smoke de lectura falló." }
