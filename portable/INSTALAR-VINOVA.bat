@echo off
setlocal
rem ES: Inicia el instalador desde su propia carpeta y conserva los errores visibles.
rem EN: Starts the installer from its own directory and keeps errors visible.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 instalador.py %*
) else (
  where python >nul 2>nul
  if %errorlevel%==0 (
    python instalador.py %*
  ) else (
    echo.
    echo ERROR: No se encontro Python 3. Instale Python y vuelva a ejecutar este archivo.
    echo ERROR: Python 3 was not found. Install Python and run this file again.
    pause
    exit /b 1
  )
)
set "VINOVA_EXIT=%errorlevel%"
if not "%VINOVA_EXIT%"=="0" (
  echo.
  echo VINOVA Portable termino con errores. Revise la carpeta logs.
  pause
)
exit /b %VINOVA_EXIT%
