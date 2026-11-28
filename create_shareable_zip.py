"""
Script to create a clean, safe, and shareable ZIP package of Jarvis AI for other users.
Removes private biometric data and personal API keys so anyone can run it safely.
"""

import os
import shutil
import zipfile

def create_shareable_package():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    source_dir = os.path.join(base_dir, "dist", "Jarvis")
    output_dir = os.path.join(base_dir, "dist", "Jarvis_Shareable")
    zip_path = os.path.join(base_dir, "dist", "Jarvis-AI-Portable.zip")

    if not os.path.exists(source_dir):
        print(f"[!] Error: {source_dir} not found. Run package_to_exe.py first.")
        return

    print("[*] Creating clean shareable folder...")
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)

    # Copy base dist files
    shutil.copytree(source_dir, output_dir)

    # 1. Clean out private biometric model so it doesn't lock out other users
    for private_file in ["boss_face_model.xml", "face_user_map.json"]:
        p = os.path.join(output_dir, private_file)
        if os.path.exists(p):
            os.remove(p)
            print(f"  [-] Removed private biometric file: {private_file}")

    # 2. Reset Groq config to placeholder template
    groq_cfg = os.path.join(output_dir, "groq_config.json")
    with open(groq_cfg, "w", encoding="utf-8") as f:
        f.write('{\n  "api_key": "YOUR_GROQ_API_KEY_HERE"\n}\n')
    print("  [*] Sanitized groq_config.json template")

    # 3. Add Quick Start Guide for the other user
    readme_content = """============================================================
           JARVIS & FRIDAY AI OPERATING SYSTEM
============================================================

Thank you for downloading Jarvis AI!

QUICK START INSTRUCTIONS:
1. Keep all files inside this extracted folder together.
2. Double-click "Jarvis.exe" to start the AI operating system.
3. If Windows Defender shows "Windows protected your PC":
   - Click "More info"
   - Click "Run anyway"
   (This appears because the executable is compiled from source).

REQUIREMENTS:
- Working Webcam (for Face ID & Hand Tracking gestures)
- Working Microphone & Speakers (for voice commands)

HOW TO ADD CLOUD AI (Optional but Recommended):
1. Open "groq_config.json" with Notepad.
2. Get a free API key at https://console.groq.com
3. Paste your key inside the quotes:
   {
     "api_key": "gsk_..."
   }
4. Save the file and restart Jarvis.

Enjoy your personal Stark AI Assistant!
============================================================
"""
    with open(os.path.join(output_dir, "README_QUICK_START.txt"), "w", encoding="utf-8") as f:
        f.write(readme_content)
    print("  [+] Added README_QUICK_START.txt")

    # 4. Create ZIP archive
    print(f"[*] Compressing into portable zip archive: {zip_path}...")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(output_dir):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, output_dir)
                zipf.write(full_path, os.path.join("Jarvis-AI", rel_path))

    # Clean up intermediate folder
    shutil.rmtree(output_dir)

    zip_size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print("\n" + "=" * 60)
    print("SUCCESS: Shareable Portable ZIP Created!")
    print(f"File Location: {zip_path}")
    print(f"File Size:     {zip_size_mb:.1f} MB")
    print("=" * 60)

if __name__ == "__main__":
    create_shareable_package()
