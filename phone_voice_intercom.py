"""
2-Way Smartphone Voice Intercom Engine for Jarvis AI (jague-AI)
Captures voice/text commands from smartphone Ntfy app anywhere in the world,
executes tasks on laptop, synthesizes voice audio response (.wav/.mp3),
and streams audio answer directly back to smartphone speaker!
"""

import os
import sys
import time
import requests
import pyttsx3
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_AUDIO_PATH = os.path.join(BASE_DIR, "temp_phone_reply.wav")


def speak_to_phone(text, title="🎙️ JARVIS VOICE ANSWER", topic=None):
    """
    Synthesizes text into audio file and pushes audio attachment directly to phone Ntfy feed.
    Your phone speaker automatically plays Jarvis's spoken voice answer!
    """
    if not topic:
        from iphone_alert import NTFY_ALERT_TOPIC
        topic = NTFY_ALERT_TOPIC

    def run_phone_voice():
        try:
            print(f"[PHONE VOICE INTERCOM]: Synthesizing audio for phone -> '{text[:60]}...'")
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            for v in voices:
                if "david" in v.name.lower() or "male" in v.name.lower():
                    engine.setProperty('voice', v.id)
                    break
            engine.setProperty('rate', 160)
            engine.save_to_file(text, TEMP_AUDIO_PATH)
            engine.runAndWait()

            if os.path.exists(TEMP_AUDIO_PATH):
                ntfy_url = f"https://ntfy.sh/{topic}"
                headers = {
                    "Title": title,
                    "Priority": "high",
                    "Tags": "loudspeaker,speech_balloon",
                    "Filename": "jarvis_voice_reply.wav"
                }

                with open(TEMP_AUDIO_PATH, "rb") as f:
                    resp = requests.post(ntfy_url, data=f, headers=headers, timeout=10)
                    if resp.status_code == 200:
                        print(f"[PHONE VOICE INTERCOM] Audio answer successfully pushed to phone speaker!")
                    else:
                        print(f"[PHONE VOICE INTERCOM] Push status: {resp.status_code}")

                # Clean temp audio file
                try:
                    os.remove(TEMP_AUDIO_PATH)
                except Exception:
                    pass

        except Exception as e:
            print("[PHONE VOICE INTERCOM Error]:", e)

    threading.Thread(target=run_phone_voice, daemon=True).start()


def process_remote_voice_intercom(cmd_raw):
    """
    Processes incoming voice/text command from phone, executes action on laptop,
    and streams voice response directly to phone speaker!
    """
    cmd_lower = cmd_raw.lower().strip()
    for prefix in ["jarvis ", "hey jarvis ", "please ", "can you "]:
        if cmd_lower.startswith(prefix):
            cmd_lower = cmd_lower[len(prefix):].strip()

    print(f"[PHONE VOICE INTERCOM] Executing remote phone command: '{cmd_lower}'")

    # 1. Lock Workstation
    if any(k in cmd_lower for k in ["lock", "lock pc", "lock laptop", "lock computer"]):
        try:
            import ctypes, subprocess
            subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
            ctypes.windll.user32.LockWorkStation()
        except Exception:
            pass
        msg = "Workstation locked remotely from your phone, Boss."
        speak_to_phone(msg, "🔒 WORKSTATION LOCKED")
        return True, msg

    # 2. Remote Shutdown PC
    elif any(k in cmd_lower for k in ["shutdown", "shutdown pc", "shutdown laptop", "power off"]):
        msg = "Shutting down workstation remotely in 5 seconds, Boss."
        speak_to_phone(msg, "⚠️ PC SHUTDOWN")
        import os
        os.system("shutdown /s /t 5")
        return True, msg

    # 3. Clean RAM Cache
    elif any(k in cmd_lower for k in ["clean", "wipe cache", "clear ram"]):
        try:
            from storage_scanner import clean_temp_junk
            cleaned, _ = clean_temp_junk()
            msg = f"Wiped {cleaned} megabytes of cache memory, Boss."
            speak_to_phone(msg, "🧹 RAM CACHE CLEANED")
            return True, msg
        except Exception as e:
            err_msg = f"Clean error: {e}"
            speak_to_phone(err_msg, "✕ Clean Error")
            return False, err_msg

    # 4. Ultron Macro Chains
    elif any(k in cmd_lower for k in ["study mode", "study", "workstation mode", "gaming mode", "lockdown mode", "ghost mode"]):
        try:
            from ultron import execute_ultron_macro
            execute_ultron_macro(cmd_lower)
            msg = f"Executed Ultron macro: {cmd_lower.title()}, Boss."
            speak_to_phone(msg, "⚡ ULTRON MACRO EXECUTED")
            return True, msg
        except Exception as e:
            err_msg = f"Macro error: {e}"
            speak_to_phone(err_msg, "✕ Macro Error")
            return False, err_msg

    # 5. Open Apps
    elif cmd_lower.startswith("open "):
        target_app = cmd_lower[5:].strip()
        try:
            from launcher import open_app
            open_app(target_app)
            msg = f"Opening {target_app} on your laptop, Boss."
            speak_to_phone(msg, f"🚀 OPENED {target_app.upper()}")
            return True, msg
        except Exception as e:
            err_msg = f"Failed to open {target_app}: {e}"
            speak_to_phone(err_msg, "✕ App Error")
            return False, err_msg

    # 6. Weather Query
    elif "weather" in cmd_lower:
        try:
            from weather_fetcher import get_weather
            w_msg = get_weather("Vijayawada")
            speak_to_phone(w_msg, "🌤️ VIJAYAWADA WEATHER")
            return True, w_msg
        except Exception as e:
            err_msg = f"Could not fetch weather: {e}"
            speak_to_phone(err_msg, "✕ Weather Error")
            return False, err_msg

    # 7. Gold Price Query
    elif any(k in cmd_lower for k in ["gold", "gold price", "rate"]):
        try:
            from gold_price import get_gold_price, format_gold_speech
            data = get_gold_price()
            g_msg = format_gold_speech(data)
            speak_to_phone(g_msg, "💰 LIVE GOLD RATES")
            return True, g_msg
        except Exception as e:
            err_msg = f"Could not fetch gold price: {e}"
            speak_to_phone(err_msg, "✕ Gold Error")
            return False, err_msg

    # 8. Storage / Disk Query
    elif any(k in cmd_lower for k in ["storage", "disk", "disk space", "memory free"]):
        try:
            from storage_scanner import get_storage_breakdown
            s_data = get_storage_breakdown()
            s_msg = f"Boss, you have {s_data['free_gb']} gigabytes of free storage out of {s_data['total_gb']} gigabytes on Drive C."
            speak_to_phone(s_msg, "💾 STORAGE STATUS")
            return True, s_msg
        except Exception as e:
            err_msg = f"Could not check storage: {e}"
            speak_to_phone(err_msg, "✕ Storage Error")
            return False, err_msg

    # 9. General AI Knowledge Question (Ollama / Offline Smart Fallback)
    else:
        try:
            from ai import ask_ai
            answer = ask_ai(cmd_raw)
            clean_ans = answer.replace("*", "").replace("#", "").strip()
            speak_to_phone(clean_ans, "🤖 JARVIS AI VOICE ANSWER")
            return True, clean_ans
        except Exception as e:
            err_msg = f"Sorry Boss, AI engine error: {e}"
            speak_to_phone(err_msg, "✕ AI Error")
            return False, err_msg


if __name__ == "__main__":
    speak_to_phone("Testing Jarvis 2-Way Smartphone Voice Intercom!", "TEST")
