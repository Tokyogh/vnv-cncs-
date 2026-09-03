@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0PROBAR-STAGING.ps1" %*
set "EXIT_CODE=%ERRORLEVEL%"
if not "%EXIT_CODE%"=="0" (
  echo.
  echo El bot encontro un problema. Revise la salida y el evidence.zip mas reciente.
  pause
)
exit /b %EXIT_CODE%
