@echo off
cd /d "%~dp0"
echo Repairing Asra AI Assistant API connections...
python repair_asra_project.py
if errorlevel 1 (
  echo.
  echo Repair did not finish. Make sure Python is installed and this file is beside the backend and frontend folders.
  pause
  exit /b 1
)
echo.
echo Repair completed. A backup folder was created in this project directory.
pause
