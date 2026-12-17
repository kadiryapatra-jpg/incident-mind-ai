#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
printf 'Open http://localhost:8000/lab.html\n'
.venv/bin/python -m uvicorn app.main:app
