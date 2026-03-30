# Rest Reminder v2.1

> Long-time work essential, reminds you to take breaks regularly

## Quick Start

### Option A: Run Directly (Recommended)
1. Extract to `C:\rest-reminder\`
2. Double-click `run_simple.bat`
3. First run will auto-install dependencies
4. Done!

### Option B: Build EXE
1. Extract files
2. Double-click `build_simple.bat`
3. Wait 1-3 minutes
4. Get EXE in `release\` folder

## Features v2.2

| Feature | Description |
|---------|-------------|
| **Work Timer** | 10-120 minutes (default 45) |
| **Rest Timer** | 1-30 minutes (default 5) |
| **Auto-start Rest** | Rest countdown starts automatically |
| **Auto-pause** | Pause when idle X minutes (default 10) |
| **Lock Detection** | Pause when system locked/sleep |
| **System Tray** | Minimize to tray, right-click menu |
| **Daily Stats** | Auto-record work/rest sessions & time |
| **Save Settings** | Auto-save your preferences |
| **Auto-start** | Optional Windows startup |

## What's New in v2.2

### Fixed Issues (from v2.1)
1. **Settings now save correctly** - Your work/rest time preferences persist
2. **Tray icon works properly** - Clicking tray menu no longer exits the program
3. **Window close = minimize** - Closing window minimizes to tray (use Exit from tray menu to quit)

### New in v2.2

1. **Auto-start Rest Countdown** 
   - Click "Start Rest" → rest timer starts automatically
   - No need to manually click start button

2. **System Lock/Sleep Detection**
   - Lock computer (Win+L) → timer pauses automatically
   - Unlock → timer resumes
   - Perfect for lunch breaks or meetings!

3. **Improved Stats Display**
   - Clear explanation of what's counted
   - Work session = completed work timer
   - Rest session = completed rest timer
   - Shows average work session length

### How Stats Work

| Event | When Counted |
|-------|--------------|
| Work session +1 | When work timer reaches 0 |
| Rest session +1 | When rest timer reaches 0 |
| Work minutes +1 | Every minute during work |
| Rest minutes +1 | Every minute during rest |

Example: Work 45min → Rest 5min → Work 45min
- Stats: 2 work sessions (90 min), 1 rest session (5 min)

## Usage Tips

1. **Recommended Settings**:
   - Work: 45-50 minutes
   - Rest: 5-8 minutes
   - Auto-pause: 10-15 minutes

2. **During Rest**:
   - Stand up and walk around
   - Drink water
   - Look far away (protect eyesight)
   - Rotate your neck, stretch

3. **System Tray**:
   - Close window = minimize to tray (program keeps running)
   - Right-click tray icon for quick actions
   - Select "Exit" to fully quit

4. **Auto-start**:
   - Run `setup_autostart.bat` once
   - Program will start automatically on Windows boot
   - To remove: delete shortcut from Startup folder

## Files

| File | Description |
|------|-------------|
| `rest_reminder.py` | Main program |
| `run_simple.bat` | Quick start (recommended) |
| `build_simple.bat` | Build EXE |
| `setup_autostart.bat` | Setup Windows auto-start |
| `requirements.txt` | Python dependencies |
| `rest_config.json` | Your settings (auto-created) |
| `daily_stats.json` | Daily statistics (auto-created) |

## Troubleshooting

**Problem: BAT file flashes and closes**
- Run via CMD to see errors:
  ```
  Win+R → cmd → cd /d C:\rest-reminder → run_simple.bat
  ```

**Problem: Python not found**
- Install Python 3.8+ from python.org
- Check "Add Python to PATH" during installation

**Problem: Tray icon not visible**
- Check hidden icons (^) in system tray
- Some systems may need restart

**Problem: Settings not saving**
- Check if `rest_config.json` is created in the same folder
- Ensure folder has write permissions

---

*Made with care | Remember to take breaks!*
