@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1
if not exist .env copy .env.example .env
 echo Open http://localhost:8000/lab.html
.venv\Scripts\python.exe -m uvicorn app.main:app
