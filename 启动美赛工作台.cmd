@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Python environment is missing. See README.md.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -X utf8 workbench.py
if errorlevel 1 pause
