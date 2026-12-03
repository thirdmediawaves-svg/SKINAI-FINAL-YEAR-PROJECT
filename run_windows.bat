@echo off
REM One-click start for Windows. First run installs the packages (needs internet).
REM PostgreSQL: copy backend\database_url.example.txt to backend\database_url.txt and put your password in it.
REM Without that file the app runs in SQLite demo mode (no database server needed).
cd /d "%~dp0backend"
if exist database_url.txt (
    for /f "usebackq delims=" %%a in ("database_url.txt") do set "DATABASE_URL=%%a"
)
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
)
call .venv\Scripts\activate.bat
echo Installing packages (first time only takes a minute)...
pip install -q -r requirements.txt
echo.
if defined DATABASE_URL (echo  Database: PostgreSQL) else (echo  Database: SQLite demo mode)
echo  App running at:  http://127.0.0.1:8000
echo  API docs at:     http://127.0.0.1:8000/docs
echo  Admin login:     admin@skincare.local  /  Admin@123
echo  Press CTRL+C to stop.
echo.
start "" http://127.0.0.1:8000
uvicorn app.main:app --reload
