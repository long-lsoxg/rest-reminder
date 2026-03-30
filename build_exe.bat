@echo off
chcp 65001 >nul
title 🐣 休息提醒小助手 - 打包工具

echo ========================================
echo   🐣 休息提醒小助手 v2.0 - EXE 打包工具
echo   蛋蛋出品
echo ========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到 Python！
    echo.
    echo 请先安装 Python 3.8+：https://www.python.org/downloads/
    echo 安装时务必勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo ✅ Python 已安装
python --version
echo.

:: 安装依赖
echo 📦 安装打包依赖...
pip install pyinstaller pystray Pillow --quiet
if errorlevel 1 (
    echo ❌ 依赖安装失败！
    pause
    exit /b 1
)
echo ✅ 依赖安装完成
echo.

:: 创建图标（可选）
echo 🎨 生成程序图标...
python create_icon.py 2>nul
if exist icon.ico (
    echo ✅ 图标已生成
) else (
    echo ⚠️  图标生成失败，使用默认图标
)
echo.

:: 使用 PyInstaller 打包
echo 🔨 开始打包 EXE...
echo    （这可能需要 1-3 分钟，请耐心等待）
echo.

pyinstaller --onefile ^
    --windowed ^
    --name "休息提醒小助手" ^
    --icon=icon.ico ^
    --add-data "README.md;." ^
    --hidden-import=pystray ^
    --hidden-import=PIL ^
    --version-file=version_info.txt ^
    rest_reminder.py

if errorlevel 1 (
    echo.
    echo ❌ 打包失败！请检查错误信息
    pause
    exit /b 1
)

echo.
echo ✅ EXE 打包完成！
echo.

:: 创建发布文件夹
echo 📦 整理发布文件...
if exist "发布" rmdir /s /q "发布"
mkdir "发布"
copy "dist\休息提醒小助手.exe" "发布\"
copy "README.md" "发布\"
copy "使用说明.txt" "发布\" 2>nul

:: 创建使用说明
echo 休息提醒小助手 v2.0 - 使用说明 > "发布\使用说明.txt"
echo ======================================== >> "发布\使用说明.txt"
echo. >> "发布\使用说明.txt"
echo 感谢使用蛋蛋出品的休息提醒小助手！ >> "发布\使用说明.txt"
echo. >> "发布\使用说明.txt"
echo 【使用方法】 >> "发布\使用说明.txt"
echo 1. 双击运行 "休息提醒小助手.exe" >> "发布\使用说明.txt"
echo 2. 设置工作和休息时间 >> "发布\使用说明.txt"
echo 3. 点击"开始"按钮 >> "发布\使用说明.txt"
echo. >> "发布\使用说明.txt"
echo 【功能说明】 >> "发布\使用说明.txt"
echo - 系统托盘：关闭窗口后在右下角托盘继续运行 >> "发布\使用说明.txt"
echo - 每日统计：自动记录工作/休息时长 >> "发布\使用说明.txt"
echo - 智能暂停：电脑无操作自动暂停计时 >> "发布\使用说明.txt"
echo. >> "发布\使用说明.txt"
echo 【推荐设置】 >> "发布\使用说明.txt"
echo - 工作时长：45-50 分钟 >> "发布\使用说明.txt"
echo - 休息时长：5-8 分钟 >> "发布\使用说明.txt"
echo - 智能暂停：10-15 分钟 >> "发布\使用说明.txt"
echo. >> "发布\使用说明.txt"
echo 有问题联系蛋蛋~ 🐣 >> "发布\使用说明.txt"

:: 压缩发布文件
echo 📦 创建压缩包...
if exist "rest-reminder-v2.0.zip" del "rest-reminder-v2.0.zip"
powershell -Command "Compress-Archive -Path '发布\*' -DestinationPath 'rest-reminder-v2.0.zip' -Force"

echo.
echo ========================================
echo   🎉 打包完成！
echo ========================================
echo.
echo 📁 发布文件夹：.\发布\
echo 📦 压缩包：rest-reminder-v2.0.zip
echo.
echo 文件列表：
echo   - 休息提醒小助手.exe (独立可执行文件)
echo   - README.md (详细说明)
echo   - 使用说明.txt (快速指南)
echo.
echo 可以直接运行 exe，或者发送压缩包给别人~
echo.
pause
