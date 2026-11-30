@echo off
cd /d "%~dp0"
py FIX_ASRA_API_CONFIG.py
if errorlevel 1 python FIX_ASRA_API_CONFIG.py
