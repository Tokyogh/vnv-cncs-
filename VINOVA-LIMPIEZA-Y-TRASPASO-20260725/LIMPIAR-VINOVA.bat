@echo off
setlocal EnableExtensions
chcp 65001 >nul

set "PROJECT=%~1"
if "%PROJECT%"=="" set "PROJECT=%CD%"

set "DEEP="
set "AUTO="
if /I "%~2"=="PROFUNDO" set "DEEP=-Deep"
if /I "%~2"=="AUTO" set "AUTO=-AutoConfirm"
if /I "%~3"=="AUTO" set "AUTO=-AutoConfirm"

powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass ^
  -File "%~dp0scripts\Limpiar-Vinova.ps1" ^
  -ProjectRoot "%PROJECT%" %DEEP% %AUTO%

set "EXITCODE=%ERRORLEVEL%"
echo.
if not "%EXITCODE%"=="0" (
  echo La limpieza no termino correctamente. No se eliminaron datos empresariales de forma intencional.
) else (
  echo Limpieza finalizada.
)
pause
exit /b %EXITCODE%
