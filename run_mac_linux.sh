#!/usr/bin/env bash
# One-command start for macOS / Linux. First run installs the packages (needs internet).
# PostgreSQL: copy backend/database_url.example.txt to backend/database_url.txt and add your password.
# Without that file the app runs in SQLite demo mode.
set -e
cd "$(dirname "$0")/backend"
[ -f database_url.txt ] && export DATABASE_URL="$(head -n1 database_url.txt)"
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip install -q -r requirements.txt
echo ""
if [ -n "$DATABASE_URL" ]; then echo "  Database: PostgreSQL"; else echo "  Database: SQLite demo mode"; fi
echo "  App running at:  http://127.0.0.1:8000"
echo "  API docs at:     http://127.0.0.1:8000/docs"
echo "  Admin login:     admin@skincare.local  /  Admin@123"
echo ""
uvicorn app.main:app --reload
