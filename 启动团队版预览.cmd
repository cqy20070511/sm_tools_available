@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" -X utf8 team_server.py --preview
pause
