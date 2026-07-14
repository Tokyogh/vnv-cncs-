@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "VINOVA_E2E_RAW_ARGS=%*"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0qa-e2e.ps1"
set "VINOVA_E2E_EXIT_CODE=%ERRORLEVEL%"
endlocal & exit /b %VINOVA_E2E_EXIT_CODE%
