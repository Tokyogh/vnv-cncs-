@echo off
REM ES: Cierra la demostración desde el paquete de contingencia.
REM EN: Stops the demo from the contingency package.
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0Stop-VinovaDemo.ps1"
