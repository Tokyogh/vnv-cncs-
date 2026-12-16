@echo off
setlocal EnableExtensions
rem ES: Deja http://127.0.0.1:8088 sirviendo el codigo actual de esta carpeta (Portable). No borra datos.
rem EN: Makes http://127.0.0.1:8088 serve this folder's current code (Portable). Never deletes data.
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"
set "VINOVA_PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if not errorlevel 1 set "VINOVA_PY=py -3"
if defined VINOVA_PY goto run
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if not errorlevel 1 set "VINOVA_PY=python"
if defined VINOVA_PY goto run
echo ERROR: No se encontro Python 3.10 o superior.
pause
exit /b 1

:run
%VINOVA_PY% actualizar.py %*
set "VINOVA_EXIT=%errorlevel%"
echo.
if not "%VINOVA_EXIT%"=="0" echo ACTUALIZAR termino con errores. Detalle en portable\logs.
pause
exit /b %VINOVA_EXIT%
