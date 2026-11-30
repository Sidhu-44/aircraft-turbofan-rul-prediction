@echo off
echo ========================================================
echo   Running Automated Test Suite (Pytest)...
echo ========================================================
cd /d "%~dp0backend"
call venv\Scripts\activate.bat
python -m pytest -v
pause
