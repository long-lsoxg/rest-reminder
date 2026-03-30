@echo off
setlocal enabledelayedexpansion

echo ========================================
echo   Rest Reminder - EXE Builder
echo ========================================
echo.

REM Check Python
where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found
    echo.
    echo Install Python from: https://www.python.org/downloads/
    echo Check "Add Python to PATH" during install
    echo.
    pause
    exit /b 1
)

echo [OK] Python found
python --version
echo.

REM Install dependencies
echo Installing dependencies...
pip install pyinstaller pystray Pillow
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install dependencies
    echo.
    pause
    exit /b 1
)

echo.
echo Building EXE...
echo This may take 1-3 minutes...
echo.

REM Build with PyInstaller
pyinstaller --onefile --windowed --name "RestReminder" rest_reminder.py

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed
    echo Check error messages above
    echo.
    pause
    exit /b 1
)

echo.
echo [OK] Build complete!
echo.
echo EXE location: dist\RestReminder.exe
echo.

REM Create release folder
if exist "release" rmdir /s /q "release"
mkdir "release"
copy "dist\RestReminder.exe" "release\"
copy "README.md" "release\"

echo Release files created in: .\release\
echo.
pause

endlocal
