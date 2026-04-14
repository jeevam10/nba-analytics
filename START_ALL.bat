@echo off
title NBA Analytics - Full System
color 0A
cd /d D:\NBA_Analytics
call venv\Scripts\activate.bat

echo.
echo ========================================
echo   NBA Real-Time Analytics System
echo ========================================
echo.
echo Starting both API and Dashboard...
echo.

REM Start API in background
start "NBA API Server" /min cmd /k "cd /d D:\NBA_Analytics && venv\Scripts\activate.bat && python src\api\enhanced_api.py"

REM Wait a bit for API to start
timeout /t 3 /nobreak >nul

REM Start Dashboard (this will keep the window open)
echo Starting Dashboard...
echo.
echo ========================================
echo   Services Running!
echo ========================================
echo.
echo   API:      http://localhost:5000
echo   Dashboard: http://localhost:8050
echo.
echo   Press Ctrl+C to stop Dashboard
echo   (API is running in background window)
echo.
echo ========================================
echo.

python app.py

pause


