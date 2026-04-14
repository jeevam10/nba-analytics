@echo off
cd /d D:\NBA_Analytics
call venv\Scripts\activate.bat
echo ========================================
echo NBA Analytics System - Starting...
echo ========================================
echo.
echo Starting API server...
start "NBA API" cmd /k "cd /d D:\NBA_Analytics && venv\Scripts\activate.bat && python src\api\enhanced_api.py"
timeout /t 3 /nobreak >nul
echo.
echo Starting Dashboard...
start "NBA Dashboard" cmd /k "cd /d D:\NBA_Analytics && venv\Scripts\activate.bat && python app.py"
echo.
echo ========================================
echo Services Started!
echo ========================================
echo API: http://localhost:5000
echo Dashboard: http://localhost:8050
echo.
echo Two windows opened - one for API, one for Dashboard
echo Close this window - services will keep running
echo Press Ctrl+C in each service window to stop
timeout /t 5

