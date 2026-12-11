@echo off
cd /d "%~dp0..\.."
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing. See demo\Room_Signal_Project_v5\README.md
  pause
  exit /b 1
)
set "MPLCONFIGDIR=%CD%\..\cache\matplotlib"
".venv\Scripts\python.exe" -X utf8 -m C_modem.live_demo_server
if errorlevel 1 pause
