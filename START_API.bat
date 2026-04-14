@echo off
cd /d D:\NBA_Analytics
call venv\Scripts\activate.bat
echo ========================================
echo Starting NBA Analytics API Server...
echo ========================================
echo.
python src\api\enhanced_api.py
pause


