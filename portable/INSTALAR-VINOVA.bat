@echo off
setlocal EnableExtensions
rem ES: Inicia el instalador desde su propia carpeta, localiza Python 3.10+ y conserva los errores visibles.
rem EN: Starts the installer from its own folder, finds Python 3.10+ and keeps errors visible.
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"
set "VINOVA_PY="

rem ES: Se prueba ejecutando Python: "where" no basta porque el alias de Microsoft Store enga~na.
rem EN: Probe by running Python: "where" is not enough because the Microsoft Store alias misleads.
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if not errorlevel 1 set "VINOVA_PY=py -3"
if defined VINOVA_PY goto run
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if not errorlevel 1 set "VINOVA_PY=python"
if defined VINOVA_PY goto run
for %%V in (313 312 311 310) do (
  if not defined VINOVA_PY if exist "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" set "VINOVA_PY="%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe""
  if not defined VINOVA_PY if exist "%ProgramFiles%\Python%%V\python.exe" set "VINOVA_PY="%ProgramFiles%\Python%%V\python.exe""
)
if defined VINOVA_PY goto run

echo.
echo No se encontro Python 3.10 o superior. / Python 3.10+ was not found.
where winget >nul 2>nul
if errorlevel 1 goto nopython
echo Instalando Python 3.12 solo para este usuario (no requiere administrador)...
winget install --exact --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "VINOVA_PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
if defined VINOVA_PY goto run

:nopython
echo.
echo ERROR: Instale Python 3.12 desde https://www.python.org/downloads/ marcando "Add python.exe to PATH"
echo        y vuelva a ejecutar este archivo. No hace falta ser administrador.
echo ERROR: Install Python 3.12 from python.org and run this file again.
pause
exit /b 1

:run
%VINOVA_PY% instalador.py %*
set "VINOVA_EXIT=%errorlevel%"
echo.
if not "%VINOVA_EXIT%"=="0" goto failed
rem ES: Doble clic (sin argumentos): mantener la ventana abierta para leer el resultado.
rem EN: Double-click (no arguments): keep the window open to read the result.
if "%~1"=="" pause
exit /b 0

:failed
echo VINOVA Portable termino con errores. Lea el mensaje anterior; el detalle completo esta en la carpeta logs.
pause
exit /b %VINOVA_EXIT%
