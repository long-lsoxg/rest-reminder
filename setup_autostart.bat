@echo off
setlocal enabledelayedexpansion

echo ========================================
echo   Rest Reminder - AutoStart Setup
echo ========================================
echo.

REM Get current directory
set SCRIPT_DIR=%~dp0

REM Create shortcut in startup folder
echo Creating startup shortcut...

REM Method 1: Using PowerShell
powershell -Command "$WshShell = New-Object -ComObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\RestReminder.lnk'); $Shortcut.TargetPath = 'pythonw.exe'; $Shortcut.Arguments = '\"%SCRIPT_DIR%rest_reminder.py\"'; $Shortcut.WorkingDirectory = '%SCRIPT_DIR%'; $Shortcut.Description = 'Rest Reminder - Auto Start'; $Shortcut.WindowStyle = 1; $Shortcut.Save()"

if errorlevel 1 (
    echo [WARN] PowerShell method failed, trying alternative...
    
    REM Method 2: Copy batch file to startup
    copy "%~f0" "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\RestReminder.bat" /Y
    if errorlevel 1 (
        echo [ERROR] Failed to create startup shortcut
        echo.
        echo Manual setup required:
        echo 1. Create a shortcut to: %SCRIPT_DIR%run_simple.bat
        echo 2. Place it in: %APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\
        echo.
        pause
        exit /b 1
    )
)

echo.
echo [OK] Auto-start shortcut created!
echo.
echo Location: %APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\
echo.
echo The program will start automatically when Windows boots.
echo.
echo To remove auto-start, delete the shortcut from startup folder.
echo.
pause

endlocal
