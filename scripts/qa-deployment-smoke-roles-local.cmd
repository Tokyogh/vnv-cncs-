@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%qa-deployment-smoke-roles-local.ps1" %*
exit /b %ERRORLEVEL%
