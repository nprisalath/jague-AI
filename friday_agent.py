"""
F.R.I.D.A.Y. Confidential Core Engine for Jarvis AI (jague-AI)
Manages hidden confidential storage (.friday_confidential/), secret file downloads,
file sorting, and large data task execution.
"""

import os
import json
import shutil
import datetime
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIDENTIAL_DIR = os.path.join(BASE_DIR, ".friday_confidential")
DOWNLOADS_DIR = os.path.join(CONFIDENTIAL_DIR, "downloads")
VAULT_FILES_DIR = os.path.join(CONFIDENTIAL_DIR, "vault_data")
LOG_PATH = os.path.join(CONFIDENTIAL_DIR, "activity_log.json")


def init_friday_system():
    """Initializes hidden confidential directories"""
    os.makedirs(CONFIDENTIAL_DIR, exist_ok=True)
    os.makedirs(DOWNLOADS_DIR, exist_ok=True)
    os.makedirs(VAULT_FILES_DIR, exist_ok=True)

    # Hide folder on Windows
    try:
        subprocess.run(f'attrib +H "{CONFIDENTIAL_DIR}"', shell=True, capture_output=True)
    except Exception:
        pass


def log_friday_activity(action, details=""):
    """Logs activity into hidden confidential log"""
    init_friday_system()
    logs = []
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, "r") as f:
                logs = json.load(f)
        except Exception:
            pass

    logs.append({
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action": action,
        "details": details
    })

    with open(LOG_PATH, "w") as f:
        json.dump(logs, f, indent=2)


def get_confidential_files():
    """Returns list of files stored in Friday's confidential vault"""
    init_friday_system()
    file_list = []
    for root_dir in [DOWNLOADS_DIR, VAULT_FILES_DIR]:
        if os.path.exists(root_dir):
            for f in os.listdir(root_dir):
                full_p = os.path.join(root_dir, f)
                if os.path.isfile(full_p):
                    sz_mb = round(os.path.getsize(full_p) / (1024 * 1024), 2)
                    file_list.append({
                        "name": f,
                        "size_mb": sz_mb,
                        "path": full_p
                    })
    return file_list


def add_file_to_confidential_vault(file_path):
    """Copies any file into Friday's secret confidential storage"""
    init_friday_system()
    if not os.path.exists(file_path):
        return False, "File does not exist."

    filename = os.path.basename(file_path)
    dest_path = os.path.join(VAULT_FILES_DIR, filename)

    try:
        shutil.copy2(file_path, dest_path)
        log_friday_activity("File Imported", filename)
        return True, f"'{filename}' saved securely to Friday Confidential Vault."
    except Exception as e:
        return False, str(e)


def download_confidential_youtube(url):
    """Downloads YouTube video/song secretly into Friday's confidential storage"""
    init_friday_system()
    try:
        import yt_dlp
        out_template = os.path.join(DOWNLOADS_DIR, "%(title)s.%(ext)s")
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': out_template,
            'quiet': True
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'Video')
            log_friday_activity("YouTube Downloaded", title)
            return True, f"'{title}' downloaded secretly to Friday storage."
    except Exception as e:
        return False, str(e)


def open_confidential_file(file_path):
    """Opens a confidential file using Windows default viewer"""
    if os.path.exists(file_path):
        os.startfile(file_path)
        return True
    return False


def open_incognito_browser(url="https://www.google.com"):
    """Launches Edge/Chrome in private incognito mode or opens default web browser cleanly"""
    try:
        subprocess.Popen(["msedge.exe", "-inprivate", url])
        return True
    except Exception:
        try:
            subprocess.Popen(["chrome.exe", "-incognito", url])
            return True
        except Exception:
            import webbrowser
            webbrowser.open(url)
            return True


if __name__ == "__main__":
    init_friday_system()
    print("Friday Confidential System Initialized!")
    print("Files:", get_confidential_files())
