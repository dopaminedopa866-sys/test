@echo off
REM ==================== FUTURE FIRE - BUILD SCRIPT ====================
REM This script will install dependencies and create an EXE file

echo.
echo ========================================
echo   FUTURE FIRE - GAME BUILDER
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
python -m pip install --upgrade pip >nul 2>&1
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [2/3] Building executable...
echo Please wait, this may take a minute...
echo.

REM Build the executable with PyInstaller
pyinstaller --onefile --windowed --icon=NONE --name "FutureFire" ^
    --add-data "." --distpath "./dist" --buildpath "./build" ^
    FutureFire.py 2>&1 | findstr /V "^$"

if errorlevel 1 (
    echo ERROR: Failed to build executable
    pause
    exit /b 1
)

echo.
echo [3/3] Build complete!
echo.
echo ========================================
echo   SUCCESS!
echo ========================================
echo.
echo Your game executable is ready:
echo Location: dist\FutureFire.exe
echo.
echo To run the game, double-click:
echo   dist\FutureFire.exe
echo.
echo Or run: .\dist\FutureFire.exe
echo.
pause
