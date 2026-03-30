@echo off
chcp 65001 >nul
echo 🐣 正在启动休息提醒小助手 v2.0...
echo.

:: 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到 Python！
    echo.
    echo 请先安装 Python：https://www.python.org/downloads/
    echo 安装时请勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

:: 检查并安装依赖
echo 📦 检查依赖包...
pip show pystray >nul 2>&1
if errorlevel 1 (
    echo ⏳ 正在安装依赖包（首次运行可能需要几分钟）...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ❌ 依赖安装失败！请手动运行：pip install -r requirements.txt
        pause
        exit /b 1
    )
) else (
    echo ✅ 依赖包已安装
)

echo.
echo 🚀 启动中...
echo.
python rest_reminder.py

if errorlevel 1 (
    echo.
    echo ❌ 启动失败！
    echo.
    echo 请尝试手动安装依赖：
    echo   pip install -r requirements.txt
    echo.
    pause
)
