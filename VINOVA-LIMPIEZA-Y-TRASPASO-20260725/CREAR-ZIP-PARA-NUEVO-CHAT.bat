@echo off
setlocal EnableExtensions
chcp 65001 >nul
set "PROJECT=%~1"
if "%PROJECT%"=="" set "PROJECT=%CD%"

powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass ^
  -File "%~dp0scripts\Empaquetar-Vinova.ps1" ^
  -ProjectRoot "%PROJECT%"

set "EXITCODE=%ERRORLEVEL%"
echo.
if not "%EXITCODE%"=="0" (
  echo No se pudo crear el ZIP limpio.
) else (
  echo ZIP limpio creado correctamente.
)
pause
exit /b %EXITCODE%
