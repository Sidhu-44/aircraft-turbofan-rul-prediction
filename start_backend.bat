@echo off
echo ========================================================
echo   Starting Aircraft Turbofan RUL Backend Service...
echo ========================================================
cd /d "%~dp0backend"
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found in backend\venv.
    echo Please create it: py -3.13 -m venv backend\venv
    pause
    exit /b 1
)
call venv\Scripts\activate.bat
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
