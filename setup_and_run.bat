@echo off
title Jarvis AI - 1-Click Auto Setup & Launcher
color 0B
echo ========================================================
echo       JARVIS & FRIDAY AI - AUTOMATED PC SETUP
echo ========================================================
echo.
cd /d "%~dp0"

echo [*] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [!] ERROR: Python is not detected in your Windows PATH!
    echo.
    echo Please download Python from https://www.python.org/downloads/
    echo IMPORTANT: Check the box "Add Python to PATH" during installation!
    echo.
    pause
    exit /b
)

if not exist "venv\Scripts\activate.bat" (
    echo [*] Creating virtual environment (venv)...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [!] Failed to create venv. Please verify Python installation.
        pause
        exit /b
    )
)

echo [*] Activating environment...
call .\venv\Scripts\activate.bat

echo [*] Installing / Verifying required libraries (this takes 1-2 minutes on first run)...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo ========================================================
echo [SUCCESS] Environment Ready! Starting Jarvis AI...
echo ========================================================
echo.
python main.py
pause
