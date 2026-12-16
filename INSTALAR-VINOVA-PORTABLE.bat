@echo off
rem ES: Atajo para el ZIP de GitHub: abre el instalador Portable que esta en la carpeta portable.
rem EN: Shortcut for the GitHub ZIP: opens the Portable installer inside the portable folder.
call "%~dp0portable\INSTALAR-VINOVA.bat" %*
exit /b %errorlevel%
