@echo off
title Jarvis AI Assistant
color 0A
cd /d "%~dp0"
call .\venv\Scripts\activate.bat
python main.py
if %errorlevel% neq 0 (
    echo.
    echo Jarvis encountered an error. Run setup_and_run.bat to repair dependencies.
    pause
)
