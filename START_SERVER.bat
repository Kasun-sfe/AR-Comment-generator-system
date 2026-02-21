@echo off
title Secure Claims Excel Server
color 0A

echo ============================================================
echo    Secure Excel Server for RCM Claims Processing
echo    Starting server...
echo ============================================================
echo.

REM Change to script directory
cd /d "%~dp0"

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check if requirements are installed
echo Checking dependencies...
pip show Flask >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing required packages...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo [OK] All dependencies installed
echo.
echo ============================================================
echo    Server is starting on http://0.0.0.0:5000
echo    Press Ctrl+C to stop the server
echo ============================================================
echo.

REM Start the server
python secure_excel_server.py

pause
