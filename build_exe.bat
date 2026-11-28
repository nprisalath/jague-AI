@echo off
title Packaging Jarvis AI to Standalone Executable (.exe)
echo ========================================================
echo       BUILDING JARVIS AI STANDALONE WINDOWS APP
echo ========================================================
echo.
cd /d "%~dp0"
call .\venv\Scripts\activate
python package_to_exe.py
echo.
echo ========================================================
echo Build process finished! Check the dist\Jarvis folder.
echo ========================================================
pause
