@echo off
setlocal
cd /d "%~dp0.."
set "MPLCONFIGDIR=%CD%\..\cache\matplotlib"
"%CD%\.venv\Scripts\python.exe" -X utf8 -m C_modem.demo_app
if errorlevel 1 pause
