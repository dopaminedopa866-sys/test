@echo off
REM ==================== QUICK START LAUNCHER ====================
REM This script installs dependencies and runs the game

echo.
echo ========================================
echo   FUTURE FIRE - QUICK START
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python from: https://www.python.org/
    echo (Make sure to check "Add Python to PATH" during installation)
    echo.
    pause
    exit /b 1
)

echo Installing dependencies...
python -m pip install --upgrade pip >nul 2>&1
python -m pip install ursina panda3d >nul 2>&1

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Starting FUTURE FIRE...
echo ========================================
echo.
echo Controls:
echo   - W/A/S/D: Move
echo   - Mouse: Aim and Shoot (Left Click)
echo   - 1/2/3: Switch Weapons
echo   - U: Upgrade
echo   - ESC: Pause/Menu
echo.
echo Have fun!
echo.

REM Run the game
python FutureFire.py
