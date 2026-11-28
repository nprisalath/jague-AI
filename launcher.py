import json
import os
import sys
import subprocess

from rapidfuzz import process, fuzz


# --------------------------------------
# Get Project Directory
# --------------------------------------
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE = os.path.join(BASE_DIR, "app_database.json")


# --------------------------------------
# Load Database
# --------------------------------------
def load_database():

    if not os.path.exists(DATABASE):
        print("Database not found:", DATABASE)
        return {}

    with open(DATABASE, "r", encoding="utf-8") as f:
        return json.load(f)


apps = load_database()


# --------------------------------------
# Clean Voice Command
# --------------------------------------
def clean_command(command):

    words = [
        "open",
        "launch",
        "start",
        "run",
        "please",
        "jarvis",
        "boss"
    ]

    command = command.lower()

    for word in words:
        command = command.replace(word, "")

    return command.strip()


# --------------------------------------
# Open Application
# --------------------------------------
def open_app(command):

    global apps

    if not apps:
        apps = load_database()

    raw_command = command.lower().strip()
    clean_cmd = clean_command(command)

    # 1. Popular Web Applications
    WEB_APPS = {
        "youtube": "https://www.youtube.com",
        "google": "https://www.google.com",
        "instagram": "https://www.instagram.com",
        "facebook": "https://www.facebook.com",
        "github": "https://www.github.com",
        "chatgpt": "https://chat.openai.com",
        "twitter": "https://www.x.com",
        "x": "https://www.x.com",
        "netflix": "https://www.netflix.com",
        "amazon": "https://www.amazon.com",
        "gmail": "https://mail.google.com",
        "linkedin": "https://www.linkedin.com",
        "reddit": "https://www.reddit.com",
        "spotify": "https://open.spotify.com",
    }

    if clean_cmd in WEB_APPS or raw_command in WEB_APPS:
        target_url = WEB_APPS.get(clean_cmd) or WEB_APPS.get(raw_command)
        import webbrowser
        webbrowser.open(target_url)
        return f"Opening {clean_cmd.title()} Web App, Boss."

    if clean_cmd.startswith("http") or any(clean_cmd.endswith(ext) for ext in [".com", ".org", ".net", ".in", ".io"]):
        target_url = clean_cmd if clean_cmd.startswith("http") else f"https://{clean_cmd}"
        import webbrowser
        webbrowser.open(target_url)
        return f"Opening {clean_cmd}, Boss."

    command = clean_cmd

    app_names = list(apps.keys())

    if not app_names:
        return "Application database not found."

    match = process.extractOne(
        command,
        app_names,
        scorer=fuzz.WRatio
    )

    if not match:
        return None

    app_name, score, _ = match

    print(f"Matched : {app_name}")
    print(f"Score   : {score}")

    if score < 70:
        return None

    app = apps[app_name]

    app_type = app["type"]
    value = app["value"]

    try:

        # -----------------------------
        # EXE
        # -----------------------------
        if app_type == "exe":
            subprocess.Popen(value)

        # -----------------------------
        # Shortcut
        # -----------------------------
        elif app_type == "shortcut":
            os.startfile(value)

        # -----------------------------
        # Folder
        # -----------------------------
        elif app_type == "folder":
            os.startfile(value)

        # -----------------------------
        # UWP Apps
        # -----------------------------
        elif app_type == "uwp":
            os.system(f'explorer.exe shell:AppsFolder\\{value}')

        else:
            return "Unsupported application type."

        return f"Opening {app_name.title()}, Boss."

    except Exception as e:

        print(e)

        return f"Sorry Boss. I couldn't open {app_name.title()}."


# --------------------------------------
# Test
# --------------------------------------
if __name__ == "__main__":

    while True:

        cmd = input("Open App: ")

        if cmd.lower() == "exit":
            break

        print(open_app(cmd))