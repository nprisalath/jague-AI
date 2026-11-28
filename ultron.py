"""
Ultron Core Autonomous Engine & Long-Term Memory System (ultron.py)
Features persistent SQLite Memory Brain (ultron_memory.db), Ntfy Cloud Document Vault Sync,
deep robotic voice synthesis, and autonomous multi-step execution.
"""

import os
import sys
import shutil
import time
import sqlite3
import requests
import pyttsx3
import threading

MEMORY_DB_PATH = os.path.join(os.path.dirname(__file__), ".jarvis_vault", "ultron_memory.db")
ULTRON_VAULT_DIR = os.path.join(os.path.dirname(__file__), ".jarvis_vault", "ultron_vault")


def init_ultron_memory():
    """Initializes Ultron SQLite Persistent Memory Database and Ultron Vault Storage"""
    os.makedirs(os.path.dirname(MEMORY_DB_PATH), exist_ok=True)
    os.makedirs(ULTRON_VAULT_DIR, exist_ok=True)
    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            key_name TEXT UNIQUE,
            content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def speak_ultron(text):
    """Speaks text using Ultron's deep robotic voice persona"""
    def run_speech():
        try:
            print(f"[ULTRON VOICE]: '{text}'")
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            for v in voices:
                if "david" in v.name.lower() or "male" in v.name.lower():
                    engine.setProperty('voice', v.id)
                    break
            engine.setProperty('rate', 145)   # Slower, authoritative robotic pace
            engine.setProperty('pitch', 70)   # Deep pitch
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("[Ultron Voice Error]:", e)

    threading.Thread(target=run_speech, daemon=True).start()


def save_memory(key_name, content, category="general"):
    """Saves a persistent memory or fact into Ultron SQLite Brain"""
    init_ultron_memory()
    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO memories (category, key_name, content)
        VALUES (?, ?, ?)
        ON CONFLICT(key_name) DO UPDATE SET
            content = excluded.content,
            timestamp = CURRENT_TIMESTAMP
    """, (category, key_name.lower().strip(), content.strip()))
    conn.commit()
    conn.close()
    speak_ultron(f"Memory recorded into Ultron Database: {key_name}.")
    return True, f"Remembered '{key_name}': {content}"


def recall_memory(query=""):
    """Recalls persistent memories matching query from Ultron SQLite Brain"""
    init_ultron_memory()
    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()
    query_clean = query.lower().strip()

    if not query_clean:
        cursor.execute("SELECT key_name, content, category FROM memories ORDER BY timestamp DESC LIMIT 20")
    else:
        cursor.execute("""
            SELECT key_name, content, category FROM memories
            WHERE key_name LIKE ? OR content LIKE ?
            ORDER BY timestamp DESC
        """, (f"%{query_clean}%", f"%{query_clean}%"))

    rows = cursor.fetchall()
    conn.close()

    results = []
    for r in rows:
        results.append({"key": r[0], "content": r[1], "category": r[2]})

    return results


def delete_memory(key_name):
    """Deletes a specific memory from Ultron Database"""
    init_ultron_memory()
    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM memories WHERE key_name = ?", (key_name.lower().strip(),))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    if deleted:
        speak_ultron(f"Memory {key_name} purged from database, Boss.")
    return deleted


# ----------------------------------------------------------------------
# ULTRON NTFY SECRET DOCUMENT VAULT & CLOUD PUSH ENGINE
# ----------------------------------------------------------------------

def get_ultron_documents():
    """Returns list of secret documents stored in Ultron Vault"""
    init_ultron_memory()
    items = []
    if os.path.exists(ULTRON_VAULT_DIR):
        for f in os.listdir(ULTRON_VAULT_DIR):
            fp = os.path.join(ULTRON_VAULT_DIR, f)
            if os.path.isfile(fp):
                sz_mb = round(os.path.getsize(fp) / (1024 * 1024), 2)
                items.append({"name": f, "path": fp, "size_mb": sz_mb})
    return items


def save_ultron_document(src_file_path):
    """Saves a document to Ultron Vault and automatically pushes attachment to phone Ntfy feed!"""
    init_ultron_memory()
    if not os.path.exists(src_file_path):
        return False, "File does not exist."

    filename = os.path.basename(src_file_path)
    dst_path = os.path.join(ULTRON_VAULT_DIR, filename)
    shutil.copy(src_file_path, dst_path)

    # Automatically push attachment to phone Ntfy feed so it is stored in phone feed even when laptop is OFF!
    pushed = push_file_to_ntfy(dst_path, filename)
    msg = f"Saved {filename} to Ultron Vault and pushed attachment to Ntfy feed!" if pushed else f"Saved {filename} to Ultron Vault."
    speak_ultron(f"Document {filename} uploaded to Ultron Vault and pushed to phone Ntfy, Boss.")
    return True, msg


def push_file_to_ntfy(file_path, filename=None):
    """Uploads file binary directly to user's secret phone Ntfy channel"""
    try:
        from iphone_alert import NTFY_ALERT_TOPIC
        if not filename:
            filename = os.path.basename(file_path)

        ntfy_url = f"https://ntfy.sh/{NTFY_ALERT_TOPIC}"
        headers = {
            "Filename": filename,
            "Title": f"📄 ULTRON VAULT: {filename}",
            "Priority": "high",
            "Tags": "file_folder,paperclip"
        }

        with open(file_path, "rb") as f:
            resp = requests.post(ntfy_url, data=f, headers=headers, timeout=15)
            if resp.status_code == 200:
                print(f"[ULTRON NTFY] Successfully pushed file attachment '{filename}' to phone Ntfy feed!")
                return True
            else:
                print(f"[ULTRON NTFY] Push status: {resp.status_code}")
    except Exception as e:
        print("[ULTRON NTFY Error]:", e)
    return False


def send_ultron_document_to_ntfy(query):
    """Finds matching document in Ultron Vault, Desktop, Downloads, or Vault and pushes attachment to phone Ntfy feed!"""
    q_clean = query.lower().strip()
    for prefix in ["send document ", "send file ", "send ", "get file ", "get "]:
        if q_clean.startswith(prefix):
            q_clean = q_clean[len(prefix):].strip()

    print(f"[ULTRON VAULT SEARCH]: Searching for file matching '{q_clean}'...")

    # 1. Search Ultron Vault
    docs = get_ultron_documents()
    for d in docs:
        if q_clean in d["name"].lower():
            pushed = push_file_to_ntfy(d["path"], d["name"])
            if pushed:
                speak_ultron(f"Sent {d['name']} to your phone Ntfy feed, Boss.")
                return True, f"Pushed '{d['name']}' to your phone Ntfy feed!"

    # 2. Search Friday Confidential Vault
    try:
        from friday_agent import get_confidential_files
        f_files = get_confidential_files()
        for f in f_files:
            if q_clean in f["name"].lower():
                pushed = push_file_to_ntfy(f["path"], f["name"])
                if pushed:
                    speak_ultron(f"Sent {f['name']} from Friday Vault to your phone Ntfy feed, Boss.")
                    return True, f"Pushed '{f['name']}' to your phone Ntfy feed!"
    except Exception:
        pass

    # 3. Search Desktop & Downloads
    home = os.path.expanduser("~")
    search_dirs = [os.path.join(home, "Desktop"), os.path.join(home, "Downloads"), os.getcwd()]
    for s_dir in search_dirs:
        if os.path.exists(s_dir):
            for fname in os.listdir(s_dir):
                if q_clean in fname.lower() and os.path.isfile(os.path.join(s_dir, fname)):
                    fp = os.path.join(s_dir, fname)
                    pushed = push_file_to_ntfy(fp, fname)
                    if pushed:
                        speak_ultron(f"Sent {fname} to your phone Ntfy feed, Boss.")
                        return True, f"Pushed '{fname}' to your phone Ntfy feed!"

    speak_ultron(f"Could not find document matching {query}, Boss.")
    return False, f"Could not find file matching '{query}'."


def execute_ultron_macro(macro_name):
    """Executes multi-action automated macro chains (Study Mode, Workstation Mode, Lockdown Mode)"""
    m_clean = macro_name.lower().strip()

    if any(k in m_clean for k in ["study mode", "study", "study workspace"]):
        def run_study():
            speak_ultron("Study Mode activated. Focus workspace ready, Boss.")
            # 1. Clean RAM cache
            try:
                from storage_scanner import clean_temp_junk
                clean_temp_junk()
            except Exception:
                pass
            # 2. Play music
            try:
                from music import play_song
                play_song("study Lofi music")
            except Exception:
                pass
            # 3. Push Ntfy Alert to Phone
            try:
                from iphone_alert import send_push_text
                send_push_text("📖 ULTRON MACRO: Study Mode Activated! Focus workspace ready, Boss.", "Ultron Study Mode", "books")
            except Exception:
                pass

        threading.Thread(target=run_study, daemon=True).start()
        return True, "Study Mode Activated!"

    elif any(k in m_clean for k in ["workstation mode", "workstation", "gaming mode", "gaming"]):
        def run_workstation():
            speak_ultron("Workstation Mode activated. System performance optimized, Boss.")
            try:
                from storage_scanner import clean_temp_junk
                cleaned, _ = clean_temp_junk()
            except Exception:
                cleaned = 0
            try:
                from iphone_alert import send_push_text
                send_push_text(f"⚡ ULTRON MACRO: Workstation Mode Active! Wiped {cleaned} MB cache junk.", "Workstation Mode", "zap")
            except Exception:
                pass

        threading.Thread(target=run_workstation, daemon=True).start()
        return True, "Workstation Mode Activated!"

    elif any(k in m_clean for k in ["lockdown", "ghost mode", "code red"]):
        def run_lockdown():
            speak_ultron("Lockdown Mode activated. Workstation locked, Boss.")
            try:
                import ctypes, subprocess
                subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
                ctypes.windll.user32.LockWorkStation()
            except Exception:
                pass
            try:
                from iphone_alert import send_push_text
                send_push_text("🔒 ULTRON MACRO: Lockdown Mode Activated! Workstation secured.", "Lockdown Mode", "lock")
            except Exception:
                pass

        threading.Thread(target=run_lockdown, daemon=True).start()
        return True, "Lockdown Mode Activated!"

    return False, f"Unknown macro '{macro_name}'."


if __name__ == "__main__":
    init_ultron_memory()
    save_memory("wifi password", "Alpha-9-Secure-Pass", "passwords")
    print("Ultron Documents:", get_ultron_documents())
