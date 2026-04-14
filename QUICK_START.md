# Quick Start Guide

## ✅ Easiest Way to Start

### Option 1: Double-Click START.bat
1. Go to `D:\NBA_Analytics` in File Explorer
2. Double-click `START.bat`
3. This will open both API and Dashboard in separate windows

### Option 2: Double-Click START_SIMPLE.bat
1. Go to `D:\NBA_Analytics` in File Explorer  
2. Double-click `START_SIMPLE.bat`
3. This starts only the Dashboard (simpler, no API needed for basic use)

### Option 3: Manual (PowerShell)
1. Open PowerShell
2. Run these commands:
   ```powershell
   cd D:\NBA_Analytics
   .\venv\Scripts\Activate.ps1
   python app.py
   ```

## 🌐 Access the Dashboard

After starting, open your browser and go to:
**http://localhost:8050**

## ⚠️ Important Notes

- **Make sure you're in D:\NBA_Analytics** (not C drive!)
- The virtual environment must be activated (the .bat files do this automatically)
- If you see import errors, make sure you're using the D drive project

## 🛑 To Stop

Press `Ctrl+C` in the terminal window, or just close the window.


