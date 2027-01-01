@echo off
cd /d "%~dp0"
echo Starting TinyASR Local Server at http://127.0.0.1:8080/web/
start "" http://127.0.0.1:8080/web/
python server.py
pause
