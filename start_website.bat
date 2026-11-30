@echo off
setlocal
cd /d "%~dp0"
title Asra AI Assistant - Local Launcher

echo Closing old Asra servers on ports 5501 and 8018...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ports = @(5501,8018); foreach ($port in $ports) { Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue } }"
timeout /t 2 /nobreak >nul

if exist ".venv\Scripts\python.exe" (
  set "PY=.venv\Scripts\python.exe"
) else (
  set "PY=py -3.13"
)

echo Starting FastAPI backend on http://127.0.0.1:8018 ...
start "Asra Backend" cmd /k "%PY% -m uvicorn backend.main:app --host 127.0.0.1 --port 8018"
timeout /t 3 /nobreak >nul

echo Starting frontend on http://localhost:5501 ...
start "Asra Frontend" cmd /k "%PY% -m http.server 5501 --directory frontend"
timeout /t 2 /nobreak >nul
start "" "http://localhost:5501/"
echo Both servers started. Keep both server windows open.
endlocal
