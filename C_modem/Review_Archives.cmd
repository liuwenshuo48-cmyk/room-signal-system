@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Review_Archives.ps1" %*
pause
