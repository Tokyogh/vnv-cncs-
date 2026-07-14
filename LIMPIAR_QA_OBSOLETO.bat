@echo off
setlocal EnableExtensions
chcp 65001 >nul

rem =============================================================
rem VINOVA PRO v0.23.2.8 - LIMPIEZA SEGURA DE QA OBSOLETO
rem Coloque este BAT en la raiz del proyecto, junto a manage.py.
rem =============================================================

set "ROOT=%~dp0"
pushd "%ROOT%" >nul 2>&1

if not exist "manage.py" (
    echo.
    echo [ERROR] Este archivo debe ejecutarse desde la raiz de Vinova.
    echo No se encontro: %ROOT%manage.py
    echo No se elimino ningun archivo.
    echo.
    pause
    exit /b 1
)

if not exist "scripts\qa-e2e.cmd" (
    echo.
    echo [ERROR] No se encontro scripts\qa-e2e.cmd.
    echo Primero copie o extraiga el reemplazo QA nuevo en esta carpeta.
    echo No se elimino ningun archivo.
    echo.
    pause
    exit /b 1
)

echo.
echo =============================================================
echo VINOVA - LIMPIEZA SEGURA DE ARCHIVOS QA OBSOLETOS
echo =============================================================
echo.
echo Se eliminaran solamente:
echo   - tests\e2e\test_functional_flows.py
echo   - scripts\vinova-e2e.cmd
echo   - scripts\vinova-e2e.ps1
echo   - scripts\vinova-e2e.sh
echo   - .pytest_cache\
echo   - .ruff_cache\
echo   - carpetas __pycache__\
echo   - staticfiles\
echo   - run\qa\
echo   - logs\*.log
echo   - test.sqlite3
echo   - celerybeat-schedule
echo.
echo NO se eliminaran .env, media, private, backups, certificados,
echo bases PostgreSQL ni volumenes Docker.
echo.
set /p "CONFIRMAR=Escriba SI para continuar: "

if /I not "%CONFIRMAR%"=="SI" (
    echo.
    echo Limpieza cancelada. No se elimino ningun archivo.
    popd >nul 2>&1
    exit /b 0
)

set "VINOVA_CLEAN_ROOT=%ROOT%"

powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$root=[IO.Path]::GetFullPath($env:VINOVA_CLEAN_ROOT);" ^
  "$files=@('tests\e2e\test_functional_flows.py','scripts\vinova-e2e.cmd','scripts\vinova-e2e.ps1','scripts\vinova-e2e.sh','test.sqlite3','celerybeat-schedule');" ^
  "$dirs=@('.pytest_cache','.ruff_cache','staticfiles','run\qa');" ^
  "$deleted=0;" ^
  "foreach($rel in $files){$p=Join-Path $root $rel;if(Test-Path -LiteralPath $p -PathType Leaf){Remove-Item -LiteralPath $p -Force;Write-Host ('[ELIMINADO] '+$rel);$deleted++}else{Write-Host ('[NO EXISTE] '+$rel)}};" ^
  "foreach($rel in $dirs){$p=Join-Path $root $rel;if(Test-Path -LiteralPath $p -PathType Container){Remove-Item -LiteralPath $p -Recurse -Force;Write-Host ('[ELIMINADO] '+$rel+'\');$deleted++}else{Write-Host ('[NO EXISTE] '+$rel+'\')}};" ^
  "$py=Get-ChildItem -LiteralPath $root -Directory -Recurse -Force -Filter '__pycache__' -ErrorAction SilentlyContinue | Sort-Object FullName -Descending;" ^
  "foreach($d in $py){if(Test-Path -LiteralPath $d.FullName){Remove-Item -LiteralPath $d.FullName -Recurse -Force;Write-Host ('[ELIMINADO] '+$d.FullName.Substring($root.Length));$deleted++}};" ^
  "$logs=Join-Path $root 'logs';if(Test-Path -LiteralPath $logs -PathType Container){Get-ChildItem -LiteralPath $logs -File -Recurse -Filter '*.log' -ErrorAction SilentlyContinue | ForEach-Object {Remove-Item -LiteralPath $_.FullName -Force;Write-Host ('[ELIMINADO] '+$_.FullName.Substring($root.Length));$deleted++}};" ^
  "Write-Host '';Write-Host ('Limpieza terminada. Elementos eliminados: '+$deleted);"

set "RESULTADO=%ERRORLEVEL%"
set "VINOVA_CLEAN_ROOT="

if not "%RESULTADO%"=="0" (
    echo.
    echo [ERROR] La limpieza no pudo completarse. Revise el mensaje anterior.
    popd >nul 2>&1
    pause
    exit /b %RESULTADO%
)

echo.
echo [OK] Limpieza terminada correctamente.
echo [OK] No se tocaron .env, media, private, backups ni volumenes Docker.
echo.
echo Siguiente prueba recomendada:
echo   scripts\qa-e2e.cmd documents --rebuild
echo.
popd >nul 2>&1
pause
exit /b 0
