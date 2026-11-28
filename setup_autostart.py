"""
Windows Single Auto-Startup Installer for Jarvis AI Assistant (jague-AI)
Configures exactly 1 single instance of Jarvis to launch automatically on Windows boot.
"""

import os
import sys
import winreg

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
PYTHON_EXE = os.path.join(PROJECT_ROOT, "venv", "Scripts", "python.exe")
MAIN_SCRIPT = os.path.join(PROJECT_ROOT, "gui_main.py")

STARTUP_DIR = os.path.expanduser("~\\AppData\\Roaming\\Microsoft\\Windows\\Start Menu\\Programs\\Startup")
VBS_PATH = os.path.join(STARTUP_DIR, "JarvisVSCodeLauncher.vbs")

REG_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "JarvisAIAssistant"


def remove_old_registry_and_batch():
    """Removes old registry key and old batch files"""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY_PATH, 0, winreg.KEY_SET_VALUE)
        winreg.DeleteValue(key, APP_NAME)
        winreg.CloseKey(key)
        print("[AUTOSTART] Old registry entry removed.")
    except Exception:
        pass

    try:
        old_bat = os.path.join(STARTUP_DIR, "JarvisAutoStart.bat")
        if os.path.exists(old_bat):
            os.remove(old_bat)
    except Exception:
        pass


def enable_windows_startup():
    """Creates a hidden VBScript launcher in Windows Startup folder running python.exe in project directory exactly like VS Code"""
    try:
        remove_old_registry_and_batch()

        vbs_content = f'''Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "{PROJECT_ROOT}"
WshShell.Run """{PYTHON_EXE}"" ""{MAIN_SCRIPT}""", 0, False
'''
        with open(VBS_PATH, "w", encoding="utf-8") as f:
            f.write(vbs_content)

        print(f"[AUTOSTART] Created VBScript VS Code-style Startup Launcher: '{VBS_PATH}'")
        return True, "Jarvis will now launch automatically on Windows boot running python.exe exactly like VS Code terminal!"
    except Exception as e:
        print("[AUTOSTART] Error creating VBScript launcher:", e)
        return False, str(e)


def disable_windows_startup():
    """Removes VBScript launcher from Windows Startup folder"""
    try:
        remove_old_registry_and_batch()
        if os.path.exists(VBS_PATH):
            os.remove(VBS_PATH)
            print("[AUTOSTART] VBScript launcher removed from Startup folder.")
        return True, "Jarvis auto-start disabled."
    except Exception as e:
        return False, str(e)


def is_startup_enabled():
    """Checks if Jarvis is configured to start on Windows boot"""
    return os.path.exists(VBS_PATH)


if __name__ == "__main__":
    ok, msg = enable_windows_startup()
    print("Status:", msg)
