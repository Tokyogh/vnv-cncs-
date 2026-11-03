# ES: Orquesta inicialización, primer arranque y verificación del instalador.
# EN: Orchestrates installer initialization, first startup, and verification.

$ErrorActionPreference = "Stop"

& (Join-Path $PSScriptRoot "Initialize-VinovaDemo.ps1") -Quiet
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& (Join-Path $PSScriptRoot "Start-VinovaDemo.ps1") -Quiet -NoBrowser
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& (Join-Path $PSScriptRoot "Verify-VinovaDemo.ps1") -Quiet
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

exit 0
