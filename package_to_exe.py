"""
Automated PyInstaller Build Script for Jarvis & Friday AI Operating System (jague-AI)
Packages the complete application into a standalone Windows Executable folder: dist/Jarvis/
"""

import os
import sys
import shutil
import subprocess

def run_build():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)

    python_exe = sys.executable
    print(f"[*] Starting Jarvis AI Packaging with Python: {python_exe}")

    # Files and folders to bundle
    ui_assets = os.path.join(base_dir, "ui", "assets")
    icon_path = os.path.join(base_dir, "icon.ico")
    main_py = os.path.join(base_dir, "main.py")

    cmd = [
        python_exe, "-m", "PyInstaller",
        "--noconfirm",
        "--onedir",
        "--windowed",
        "--name=Jarvis",
    ]

    if os.path.exists(icon_path):
        cmd.extend(["--icon", icon_path])

    # Add UI assets
    if os.path.exists(ui_assets):
        cmd.extend(["--add-data", f"{ui_assets};ui/assets"])

    # Add AI models & Cascades
    for model_file in [
        "haarcascade_frontalface_default.xml",
        "haarcascade_profileface.xml",
        "hand_landmarker.task",
        "icon.ico",
        "icon.png",
    ]:
        p = os.path.join(base_dir, model_file)
        if os.path.exists(p):
            cmd.extend(["--add-data", f"{p};."])

    # Collect heavy/dynamic modules
    cmd.extend([
        "--collect-all", "mediapipe",
        "--collect-all", "cvzone",
        "--collect-all", "pyttsx3",
        "--hidden-import", "PySide6.QtWebEngineWidgets",
        "--hidden-import", "PySide6.QtWebEngineCore",
        "--hidden-import", "cv2",
        "--hidden-import", "edge_tts",
        "--hidden-import", "speech_recognition",
        "--hidden-import", "pycaw",
        "--hidden-import", "psutil",
        "--hidden-import", "pystray",
        main_py
    ])

    print("[*] Running PyInstaller command...")
    result = subprocess.run(cmd)

    if result.returncode != 0:
        print("[!] PyInstaller build failed with exit code:", result.returncode)
        return False

    print("\n[+] PyInstaller compilation successful!")

    # Target directory
    dist_dir = os.path.join(base_dir, "dist", "Jarvis")
    if not os.path.exists(dist_dir):
        print("[!] Target directory does not exist:", dist_dir)
        return False

    # Copy external config files & face models so user can customize without recompiling
    configs_to_copy = [
        "groq_config.json",
        "groq_config.json.example",
        "ntfy_config.json",
        "ntfy_config.json.example",
        "friday_pin.json",
        "ultron_pin.json",
        "audio_config.json",
        "app_database.json",
        "my_playlist.json",
        "whatsapp_contacts.json",
        "boss_face_model.xml",
        "face_user_map.json",
        "haarcascade_frontalface_default.xml",
        "haarcascade_profileface.xml",
        "hand_landmarker.task",
        "icon.ico",
        "icon.png",
    ]

    print("[*] Copying configuration & asset files to dist/Jarvis/...")
    for cfg in configs_to_copy:
        src = os.path.join(base_dir, cfg)
        dst = os.path.join(dist_dir, cfg)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"  -> Copied {cfg}")

    # Copy UI assets directly into dist/Jarvis/ui/assets
    dist_ui_assets = os.path.join(dist_dir, "ui", "assets")
    if os.path.exists(ui_assets):
        os.makedirs(dist_ui_assets, exist_ok=True)
        for item in ["images", "audio"]:
            src_item = os.path.join(ui_assets, item)
            dst_item = os.path.join(dist_ui_assets, item)
            if os.path.exists(src_item):
                if os.path.exists(dst_item):
                    shutil.rmtree(dst_item)
                shutil.copytree(src_item, dst_item)
                print(f"  -> Copied ui/assets/{item}")

    print("\n" + "=" * 60)
    print("SUCCESS: Jarvis AI Standalone Application Built Successfully!")
    print(f"Executable Location: {os.path.join(dist_dir, 'Jarvis.exe')}")
    print("=" * 60)
    return True

if __name__ == "__main__":
    run_build()
