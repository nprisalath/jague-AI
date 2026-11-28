"""
Main Entry Point for Jarvis AI Assistant (jague-AI)
Launches the Cyber Matrix Dashboard UI & Voice Assistant (gui_main.py)
"""

import os
import sys

# Ensure working directory is the application root (handles both .py and PyInstaller .exe)
if getattr(sys, 'frozen', False):
    app_dir = os.path.dirname(sys.executable)
else:
    app_dir = os.path.dirname(os.path.abspath(__file__))

os.chdir(app_dir)
if app_dir not in sys.path:
    sys.path.insert(0, app_dir)

from gui_main import main as launch_gui

if __name__ == "__main__":
    launch_gui()
