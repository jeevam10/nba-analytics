# Install Node.js for React Frontend

## Quick Installation Guide

### Step 1: Download Node.js
1. Go to: **https://nodejs.org/**
2. Download the **LTS version** (recommended)
3. Choose the **Windows Installer (.msi)** for your system (64-bit)

### Step 2: Install Node.js
1. Run the downloaded installer
2. Click "Next" through the installation wizard
3. **Important**: Check "Automatically install the necessary tools" if prompted
4. Click "Install" and wait for completion
5. Restart your computer (recommended)

### Step 3: Verify Installation
1. Open a **new** PowerShell window
2. Run:
   ```powershell
   node --version
   npm --version
   ```
3. You should see version numbers (e.g., v20.x.x and 10.x.x)

### Step 4: Start React Frontend
After Node.js is installed:
1. Double-click `START_REACT.bat` in `D:\NBA_Analytics`
2. Or run manually:
   ```powershell
   cd D:\NBA_Analytics\frontend
   npm install
   npm run dev
   ```

## Alternative: Use Python Backend Only

If you prefer not to install Node.js, you can use the Python Dash dashboard instead:
- Run: `python app.py` (the old dashboard)
- Or: `python app_backup.py` if you want the previous version

## Need Help?
- Node.js website: https://nodejs.org/
- Installation takes about 5 minutes
- No configuration needed - just install and go!


