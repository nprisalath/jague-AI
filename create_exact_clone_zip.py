"""
Create Exact Clone ZIP archives for running Jarvis on another computer.
Includes Mohammed's exact personal configurations, face models, and API keys.
"""

import os
import shutil
import zipfile

def create_exact_clones():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dist_dir = os.path.join(base_dir, "dist")
    os.makedirs(dist_dir, exist_ok=True)

    # ========================================================
    # Package 1: Exact Source Code Clone (Portable Project)
    # ========================================================
    source_zip_path = os.path.join(dist_dir, "Jarvis-EXACT-SOURCE-CLONE.zip")
    print(f"[*] Creating Exact Source Code Clone ZIP: {source_zip_path}...")

    # Files to include directly from root
    root_files_to_include = [
        "ai.py", "app_database.json", "app_scanner.py", "audio_config.json",
        "boss_face_model.xml", "brightness_control.py", "build_exe.bat",
        "create_shareable_zip.py", "enroll_boss.py", "enroll_friend_face.py",
        "enroll_user.py", "face_security.py", "face_user_map.json",
        "friday_agent.py", "friday_pin.json", "friday_voice.py",
        "gold_price.py", "groq_config.json", "groq_config.json.example",
        "gui_main.py", "haarcascade_frontalface_default.xml",
        "haarcascade_profileface.xml", "hand_landmarker.task", "hand_mouse.py",
        "icon.ico", "icon.png", "iphone_alert.py", "launcher.py", "listen.py",
        "main.py", "music.py", "my_playlist.json", "net_speed.py",
        "news_fetcher.py", "ntfy_config.json", "ntfy_config.json.example",
        "package_to_exe.py", "passive_listener.py", "phone_locator.py",
        "phone_voice_intercom.py", "phone_web_mic.py", "README.md",
        "requirements.txt", "run_jarvis.bat", "run_jarvis_silent.vbs",
        "screenshot.py", "setup_and_run.bat", "setup_autostart.py",
        "setup_startup.vbs", "speak.py", "startup_audio.py", "storage_scanner.py",
        "system_control.py", "ultron.py", "ultron_agent.py", "ultron_pin.json",
        "voice_cloning.py", "volume_control.py", "wake_word.py",
        "weather_fetcher.py", "web_research_engine.py", "whatsapp_contacts.json",
        "whatsapp_engine.py"
    ]

    with zipfile.ZipFile(source_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add root files
        for fname in root_files_to_include:
            p = os.path.join(base_dir, fname)
            if os.path.exists(p):
                zipf.write(p, os.path.join("jague-AI", fname))

        # Add UI folder
        ui_dir = os.path.join(base_dir, "ui")
        if os.path.exists(ui_dir):
            for root, dirs, files in os.walk(ui_dir):
                if "__pycache__" in root:
                    continue
                for file in files:
                    full_p = os.path.join(root, file)
                    rel_p = os.path.relpath(full_p, base_dir)
                    zipf.write(full_p, os.path.join("jague-AI", rel_p))

    source_mb = os.path.getsize(source_zip_path) / (1024 * 1024)
    print(f"  [+] Created Source Clone: {source_mb:.1f} MB")

    # ========================================================
    # Package 2: Exact Compiled App Clone (dist/Jarvis with User's Keys & Face)
    # ========================================================
    compiled_zip_path = os.path.join(dist_dir, "Jarvis-EXACT-STANDALONE-APP.zip")
    compiled_source = os.path.join(dist_dir, "Jarvis")

    if os.path.exists(compiled_source):
        print(f"[*] Creating Exact Compiled App Clone ZIP: {compiled_zip_path}...")
        with zipfile.ZipFile(compiled_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(compiled_source):
                for file in files:
                    full_p = os.path.join(root, file)
                    rel_p = os.path.relpath(full_p, compiled_source)
                    zipf.write(full_p, os.path.join("Jarvis-AI", rel_p))

        app_mb = os.path.getsize(compiled_zip_path) / (1024 * 1024)
        print(f"  [+] Created Standalone Clone: {app_mb:.1f} MB")

    print("\n" + "=" * 60)
    print("ALL EXACT CLONE PACKAGES CREATED SUCCESSFULLY!")
    print(f"1. Source Code Package:  {source_zip_path} ({source_mb:.1f} MB)")
    if os.path.exists(compiled_zip_path):
        print(f"2. Standalone App Package: {compiled_zip_path} ({app_mb:.1f} MB)")
    print("=" * 60)

if __name__ == "__main__":
    create_exact_clones()
