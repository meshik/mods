@echo off
setlocal
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0Collect-Enderal-Inputs.ps1"
if errorlevel 1 echo Collection failed. See the error above.
pause
