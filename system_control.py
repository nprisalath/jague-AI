import os
import ctypes


def system_control(action):

    action = action.lower()

    if action == "shutdown":

        os.system("shutdown /s /t 1")

        return "Shutting down."

    elif action == "restart":

        os.system("shutdown /r /t 1")

        return "Restarting."

    elif action == "lock":

        ctypes.windll.user32.LockWorkStation()

        return "Locking your computer, Boss."

    elif action == "sleep":

        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

        return "Putting your computer to sleep, Boss."

    elif action == "logoff":

        os.system("shutdown /l")

        return "Signing out, Boss."

    return "Unknown command."