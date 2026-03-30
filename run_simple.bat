@echo off
setlocal enabledelayedexpansion

echo ========================================
echo   Rest Reminder - Startup Script
echo ========================================
echo.

REM Check Python installation
where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python from: https://www.python.org/downloads/
    echo IMPORTANT: Check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo [OK] Python found
python --version
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install dependencies
    echo.
    echo Try manual install:
    echo   pip install pystray Pillow
    echo.
    pause
    exit /b 1
)

echo.
echo Starting Rest Reminder...
echo.

REM Run the program
python rest_reminder.py

if errorlevel 1 (
    echo.
    echo [ERROR] Program failed to start
    echo.
    echo Please check error messages above
    echo.
    pause
)

endlocal
