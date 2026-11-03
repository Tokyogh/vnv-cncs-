# ES: Inicializa de forma idempotente la base, datos sintéticos y archivos locales.
# EN: Idempotently initializes the database, synthetic data, and local files.

param([switch]$Quiet)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "Common.ps1")

try {
    $paths = Get-VinovaDemoPaths
    foreach ($directory in @(
        $paths.DataRoot,
        $paths.LogsRoot,
        $paths.PostgresData,
        $paths.GarnetData,
        (Join-Path $paths.DataRoot "media"),
        (Join-Path $paths.DataRoot "private"),
        (Join-Path $paths.DataRoot "staticfiles")
    )) {
        New-Item -ItemType Directory -Force -Path $directory | Out-Null
    }

    if (-not (Test-Path -LiteralPath $paths.StateFile)) {
        $state = [ordered]@{
            Schema = 1
            InstalledAt = (Get-Date).ToString("o")
            Ports = [ordered]@{
                App = Get-VinovaFreePort 8765
                Postgres = Get-VinovaFreePort 55432
                Garnet = Get-VinovaFreePort 56379
            }
            Secrets = [ordered]@{
                Django = New-VinovaDemoSecret 64
                ApiPepper = New-VinovaDemoSecret 48
                DatabaseAdmin = New-VinovaDemoSecret 32
                Database = New-VinovaDemoSecret 32
                Garnet = New-VinovaDemoSecret 32
            }
        }
        $state | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $paths.StateFile -Encoding UTF8
    }

    $context = Set-VinovaDemoEnvironment
    $state = $context.State
    $python = Join-Path $paths.RuntimeRoot "python\python.exe"
    $initdb = Join-Path $paths.RuntimeRoot "postgresql\bin\initdb.exe"
    $psql = Join-Path $paths.RuntimeRoot "postgresql\bin\psql.exe"

    if (-not (Test-Path -LiteralPath (Join-Path $paths.PostgresData "PG_VERSION"))) {
        $existing = Get-ChildItem -LiteralPath $paths.PostgresData -Force -ErrorAction SilentlyContinue
        if ($existing) { $existing | Remove-Item -Recurse -Force }
        $passwordFile = Join-Path $paths.DataRoot ".postgres-admin-password.tmp"
        try {
            Set-Content -LiteralPath $passwordFile -Value $state.Secrets.DatabaseAdmin -Encoding ASCII -NoNewline
            & $initdb -D $paths.PostgresData --username=postgres --pwfile=$passwordFile `
                --auth-host=scram-sha-256 --auth-local=scram-sha-256 --encoding=UTF8 --locale=C
            if ($LASTEXITCODE -ne 0) { throw "No se pudo inicializar PostgreSQL." }
        } finally {
            if (Test-Path -LiteralPath $passwordFile) { Remove-Item -LiteralPath $passwordFile -Force }
        }

        Add-Content -LiteralPath (Join-Path $paths.PostgresData "postgresql.conf") -Encoding UTF8 -Value @"

# VINOVA PRO DEMO: local-only embedded database / base embebida solo local
listen_addresses = '127.0.0.1'
port = $($state.Ports.Postgres)
password_encryption = 'scram-sha-256'
max_connections = 40
shared_buffers = '128MB'
dynamic_shared_memory_type = 'windows'
"@
        Set-Content -LiteralPath (Join-Path $paths.PostgresData "pg_hba.conf") -Encoding ASCII -Value @"
# VINOVA PRO DEMO: no remote database access / sin acceso remoto a la base
host all all 127.0.0.1/32 scram-sha-256
"@
    }

    $garnetConfig = [ordered]@{
        Port = [int]$state.Ports.Garnet
        Address = "127.0.0.1"
        ProtectedMode = "True"
        AuthenticationMode = "Password"
        Password = $state.Secrets.Garnet
        LogMemorySize = "128m"
        PageSize = "1m"
        SegmentSize = "64m"
        IndexMemorySize = "16m"
        EnableAOF = $true
        AofMemorySize = "16m"
        AofPageSize = "2m"
        AofSegmentSize = "64m"
        CommitFrequencyMs = 1000
        WaitForCommit = $true
        CheckpointDir = $paths.GarnetData
        CheckpointFrequencySecs = 300
        Recover = $true
        FailOnRecoveryError = $true
    }
    $garnetConfig | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $paths.DataRoot "garnet.conf") -Encoding UTF8

    # Restrict state and credentials to the current Windows identity when possible.
    # Restringe estado y credenciales a la identidad Windows actual cuando es posible.
    try {
        $identity = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
        & icacls.exe $paths.DataRoot /inheritance:r /grant:r "${identity}:(OI)(CI)F" | Out-Null
    } catch {
        Write-Warning "No se pudo reforzar la ACL; se conserva la protección del perfil del usuario."
    }

    & (Join-Path $PSScriptRoot "Start-VinovaDemo.ps1") -DependenciesOnly -Quiet
    Set-VinovaDemoEnvironment | Out-Null

    $env:PGPASSWORD = $state.Secrets.DatabaseAdmin
    $bootstrapSql = Join-Path $paths.DataRoot ".bootstrap-database.tmp.sql"
    try {
        $databasePassword = $state.Secrets.Database
        Set-Content -LiteralPath $bootstrapSql -Encoding UTF8 -Value @"
DO `$vinova`$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'vinova_demo') THEN
        CREATE ROLE vinova_demo LOGIN PASSWORD '$databasePassword';
    ELSE
        ALTER ROLE vinova_demo WITH LOGIN PASSWORD '$databasePassword';
    END IF;
END
`$vinova`$;
SELECT 'CREATE DATABASE vinova_demo OWNER vinova_demo'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'vinova_demo')\gexec
"@
        & $psql -h 127.0.0.1 -p $state.Ports.Postgres -U postgres -d postgres `
            --no-password --set ON_ERROR_STOP=1 --file $bootstrapSql | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "No se pudo preparar la base de datos de demostración." }
    } finally {
        $env:PGPASSWORD = $null
        if (Test-Path -LiteralPath $bootstrapSql) { Remove-Item -LiteralPath $bootstrapSql -Force }
    }

    $manage = Join-Path $paths.AppRoot "manage.py"
    & $python $manage migrate --noinput
    if ($LASTEXITCODE -ne 0) { throw "Fallaron las migraciones de VINOVA PRO DEMO." }

    $seedCommands = @(
        "seed_roles",
        "seed_api_scopes",
        "seed_demo_organization",
        "seed_enterprise_control_center",
        "seed_help_center",
        "seed_privacy_policies",
        "provision_qa_role_accounts",
        "seed_demo_vehicles",
        "seed_demo_inventory",
        "seed_demo_customers",
        "seed_demo_leads",
        "seed_demo_sales",
        "seed_demo_invoices",
        "seed_demo_documents",
        "seed_demo_notifications"
    )
    foreach ($command in $seedCommands) {
        & $python $manage $command
        if ($LASTEXITCODE -ne 0) { throw "Falló la carga sintética: $command" }
    }

    $generatedCredentials = Join-Path $paths.AppRoot "private\qa_credentials.txt"
    if (-not (Test-Path -LiteralPath $generatedCredentials)) {
        throw "No se generó el archivo local de credenciales de demostración."
    }
    Move-Item -LiteralPath $generatedCredentials -Destination $paths.CredentialsFile -Force

    # ES: El código VNV sintético se crea en la base y se entrega únicamente
    # en el archivo local protegido; nunca se imprime ni se incorpora al paquete.
    # EN: The synthetic VNV code is created in the database and delivered only
    # in the protected local file; it is never printed or bundled.
    & $python -m demo_runtime.seed_vnv --credentials-file $paths.CredentialsFile
    if ($LASTEXITCODE -ne 0) { throw "No se pudo preparar el código VNV sintético." }

    & $python $manage collectstatic --noinput --clear | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "No se pudieron preparar los archivos estáticos." }
    & $python $manage check
    if ($LASTEXITCODE -ne 0) { throw "Django detectó errores de configuración en la demo." }

    Set-Content -LiteralPath (Join-Path $paths.DataRoot "initialized.ok") -Encoding ASCII -Value (Get-Date).ToString("o")
    & (Join-Path $PSScriptRoot "Stop-VinovaDemo.ps1") -Quiet
    if (-not $Quiet) { Show-VinovaMessage "VINOVA PRO DEMO quedó inicializado correctamente." }
} catch {
    if (-not $Quiet) { Show-VinovaMessage $_.Exception.Message "VINOVA PRO DEMO - Error de inicialización" }
    Write-Error $_
    exit 1
}
