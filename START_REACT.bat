@echo off
cd /d D:\NBA_Analytics\frontend
echo ========================================
echo Starting React Frontend...
echo ========================================
echo.
echo Installing dependencies (first time only)...
call npm install
echo.
echo Starting development server...
call npm run dev
pause


