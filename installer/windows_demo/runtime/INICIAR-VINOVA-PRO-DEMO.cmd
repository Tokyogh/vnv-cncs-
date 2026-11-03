@echo off
REM ES: Inicia la demostración desde el paquete de contingencia.
REM EN: Starts the demo from the contingency package.
start "VINOVA PRO DEMO" powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0Start-VinovaDemo.ps1"
