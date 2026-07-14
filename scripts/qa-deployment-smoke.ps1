[CmdletBinding()]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$SmokeArguments
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$Python = if ($env:VINOVA_SMOKE_PYTHON) { $env:VINOVA_SMOKE_PYTHON } else { "python" }
& $Python "scripts/run_deployment_smoke.py" @SmokeArguments
exit $LASTEXITCODE
