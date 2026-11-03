@echo off
REM ES: Inicializa y verifica el paquete de contingencia sin instalarlo.
REM EN: Initializes and verifies the contingency package without installing it.
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-VinovaDemo.ps1"
if errorlevel 1 (
  echo VINOVA PRO DEMO no pudo inicializarse. Revise los registros locales.
  pause
  exit /b 1
)
echo VINOVA PRO DEMO fue preparado y verificado correctamente.
pause
