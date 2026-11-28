"""
Ntfy 2-Way Interactive Remote Action Center & Voice/Text Remote Command Engine for Jarvis AI (jague-AI)
Supports real-time push notifications with 3 interactive action buttons on your phone banner:
1. [ LOCK PC ]       -> Instantly locks Windows workstation remotely
2. [ SNAP CAMERA ]   -> Takes a live webcam photo and sends it to your phone
3. [ GOLD PRICE ]    -> Sends live 24K Gold rates (1g & 1 Tola in ₹) to your phone

Supports FULL REMOTE VOICE & TEXT COMMAND EXECUTION from your smartphone:
- "open chrome" / "open youtube" / "open notepad" / "open whatsapp" -> Opens app on laptop!
- "lock" / "lock computer" -> Locks PC workstation remotely!
- "play music" / "play <song>" -> Plays music on laptop!
- "clean" / "wipe cache" -> Wipes RAM cache!
- Any AI Question ("what is python?") -> Runs Ollama AI locally, speaks answer on laptop, and replies to phone!
"""

import os
import cv2
import time
import json
import secrets
import requests
import ctypes
import threading
import datetime
from gold_price import get_gold_price

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "ntfy_config.json")


def load_ntfy_topics():
    """Loads secret channel topics with human-friendly fallback defaults"""
    alert_t = "jarvis_alert_risalath"
    cmd_t = "jarvis_cmd_risalath"

    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                data = json.load(f)
                alert_t = data.get("alert_topic", alert_t)
                cmd_t = data.get("cmd_topic", cmd_t)
                return alert_t, cmd_t
        except Exception:
            pass

    data = {"alert_topic": alert_t, "cmd_topic": cmd_t}
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass

    return alert_t, cmd_t


NTFY_ALERT_TOPIC, NTFY_CMD_TOPIC = load_ntfy_topics()


def get_all_alert_topics():
    """Returns all configured and common alert topics so phone notifications are guaranteed to arrive"""
    topics = [NTFY_ALERT_TOPIC, "jarvis_alert_risalath", "jarvis_risalath", "jarvis_alert_risalath_7e4b7e2b717c1869f3f2"]
    # Preserve order while removing duplicates
    return list(dict.fromkeys(topics))


def get_all_cmd_topics():
    """Returns all command listener topics"""
    topics = [NTFY_CMD_TOPIC, "jarvis_cmd_risalath", "jarvis_cmd_risalath_97a19dfec93a5584a6c4"]
    return list(dict.fromkeys(topics))


def send_push_text(message, title="Jarvis Notification", tags="robot"):
    """Helper to post a text notification to user's phone across all subscribed topics"""
    for topic in get_all_alert_topics():
        try:
            url = f"https://ntfy.sh/{topic}"
            headers = {
                "Title": title,
                "Priority": "high",
                "Tags": tags
            }
            requests.post(url, data=message.encode('utf-8'), headers=headers, timeout=5)
        except Exception as e:
            print(f"[NTFY] Push Text Error for {topic}:", e)


def send_iphone_intruder_alert(intruder_photo_path=None):
    """Sends an instant security alert banner + photo directly to your phone lock screen via Ntfy."""
    alert_body = "🚨 JARVIS SECURITY ALERT: Intruder detected on your laptop! PC Workstation Locked."
    headers = {
        "Title": "Jarvis Security Alert",
        "Priority": "high",
        "Tags": "warning,rotating_light"
    }

    success = False
    for topic in get_all_alert_topics():
        ntfy_url = f"https://ntfy.sh/{topic}"
        try:
            if intruder_photo_path and os.path.exists(intruder_photo_path):
                with open(intruder_photo_path, "rb") as img_file:
                    requests.post(
                        ntfy_url,
                        data=img_file,
                        headers={"Title": "INTRUDER PHOTO DETECTED", "Priority": "high"},
                        timeout=5
                    )

            response = requests.post(ntfy_url, data=alert_body.encode('utf-8'), headers=headers, timeout=5)
            if response.status_code == 200:
                print(f"[NTFY] Instant Phone Alert Sent to: '{topic}'")
                success = True
        except Exception as e:
            print(f"[NTFY] iPhone Alert Error for {topic}:", e)
    return success


def send_ntfy_remote_control_panel():
    """
    Sends an interactive Ntfy push notification to your phone banner with 3 action buttons:
    [ LOCK PC ], [ SNAP CAMERA ], [ SPEAK MIC ]
    """
    from phone_web_mic import get_local_ip
    ip = get_local_ip()

    message = f"Tap [ SPEAK MIC ] to open your Giant Voice Mic, or tap [ LOCK PC ] / [ SNAP CAMERA ]!"

    for alert_top in get_all_alert_topics():
        try:
            ntfy_url = f"https://ntfy.sh/{alert_top}"
            headers = {
                "Title": "JARVIS REMOTE COMMAND CENTER",
                "Priority": "high",
                "Tags": "robot,electric_plug",
                "Actions": f"action=http, label=LOCK PC, url=https://ntfy.sh/{NTFY_CMD_TOPIC}, method=POST, body=lock; action=http, label=SNAP CAMERA, url=https://ntfy.sh/{NTFY_CMD_TOPIC}, method=POST, body=camera; action=view, label=SPEAK MIC, url=http://{ip}:5000"
            }
            resp = requests.post(ntfy_url, data=message.encode('utf-8'), headers=headers, timeout=5)
            if resp.status_code == 200:
                print(f"[NTFY] Remote Control Panel pushed to phone! Topic: '{alert_top}'")
        except Exception as e:
            print(f"[NTFY] Push Error for {alert_top}:", e)


def snap_webcam_photo():
    """Captures a live HD photo from webcam and saves to temp folder"""
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return None
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        time.sleep(0.3)
        ret, frame = cap.read()
        cap.release()
        if ret:
            temp_path = os.path.join(os.path.dirname(__file__), ".jarvis_vault", "temp_snap.jpg")
            os.makedirs(os.path.dirname(temp_path), exist_ok=True)
            cv2.imwrite(temp_path, frame)
            return temp_path
    except Exception as e:
        print("[CAMERA] Webcam Snap Error:", e)
    return None


def send_gold_price_push():
    """Fetches real-time 24K Gold price and pushes notification to phone"""
    try:
        g = get_gold_price()
        msg = f"💰 LIVE 24K GOLD PRICE:\n• 1 Gram: ₹{g['inr_per_gram']:,}\n• 1 Tola (11.66g): ₹{g['inr_per_tola']:,}\n• Spot USD: ${g['usd_per_ounce']}/oz"
        headers = {
            "Title": "24K Gold Price Update",
            "Priority": "high",
            "Tags": "moneybag,coin"
        }
        for topic in get_all_alert_topics():
            try:
                ntfy_url = f"https://ntfy.sh/{topic}"
                requests.post(ntfy_url, data=msg.encode('utf-8'), headers=headers, timeout=5)
            except Exception:
                pass
        print("[NTFY] Live 24K Gold Price pushed to phone!")
    except Exception as e:
        print("[NTFY] Gold Push Error:", e)


def process_phone_remote_command(cmd):
    """
    Executes any remote voice or text command sent from your smartphone directly on your laptop!
    """
    cmd_raw = cmd.strip()
    if not cmd_raw:
        return

    cmd_lower = cmd_raw.lower()
    print(f"[NTFY REMOTE ENGINE] Executing Remote Phone Command: '{cmd_raw}'")

    try:
        from phone_voice_intercom import process_remote_voice_intercom
        process_remote_voice_intercom(cmd_raw)
    except Exception as e:
        print("[NTFY REMOTE ENGINE Error]:", e)

    # 0. Ultron Macro Chains (e.g. "study mode", "workstation mode", "lockdown mode")
    if any(k in cmd_lower for k in ["study mode", "study", "workstation mode", "gaming mode", "lockdown mode", "ghost mode"]):
        try:
            from ultron import execute_ultron_macro
            execute_ultron_macro(cmd_lower)
            return
        except Exception:
            pass

    # 1. Lock Workstation
    if any(k in cmd_lower for k in ["lock", "lock pc", "lock laptop", "lock computer"]):
        try:
            import subprocess
            subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
            ctypes.windll.user32.LockWorkStation()
        except Exception:
            pass
        send_push_text("🔒 PC Workstation Locked remotely from your phone!", "PC Locked", "lock")
        try:
            from speak import speak
            speak("Workstation locked remotely from your phone, Boss.")
        except Exception:
            pass

    # 1.5 Remote Shutdown PC
    elif any(k in cmd_lower for k in ["shutdown", "shutdown pc", "shutdown laptop", "power off"]):
        send_push_text("⚠️ PC Workstation Shutting down remotely in 5 seconds!", "PC Shutdown", "power")
        try:
            from speak import speak
            speak("Shutting down workstation remotely from your phone, Boss.")
        except Exception:
            pass
        os.system("shutdown /s /t 5")

    # 2. Camera Snapshot
    elif any(k in cmd_lower for k in ["camera", "snap", "photo", "webcam"]):
        photo_p = snap_webcam_photo()
        if photo_p and os.path.exists(photo_p):
            for topic in get_all_alert_topics():
                try:
                    with open(photo_p, "rb") as f:
                        requests.post(
                            f"https://ntfy.sh/{topic}",
                            data=f,
                            headers={"Title": "LIVE CAMERA SNAPSHOT", "Priority": "high", "Tags": "camera"},
                            timeout=5
                        )
                except Exception:
                    pass
        else:
            send_push_text("✕ Camera snapshot failed (Camera in use).", "Camera Error")

    # 3. Gold Price
    elif any(k in cmd_lower for k in ["gold", "gold price", "rate"]):
        send_gold_price_push()

    # 4. Clean RAM Memory Cache
    elif any(k in cmd_lower for k in ["clean", "wipe cache", "clear ram"]):
        try:
            from storage_scanner import clean_temp_junk
            cleaned, _ = clean_temp_junk()
            send_push_text(f"🧹 Wiped {cleaned} MB of temp RAM cache junk!", "Temp Cache Cleaned", "broom")
            try:
                from speak import speak
                speak(f"Wiped {cleaned} megabytes of cache memory, Boss.")
            except Exception:
                pass
        except Exception as e:
            send_push_text(f"Clean error: {e}", "Cache Error")

    # 4.5 Send Document / File Push to Ntfy (e.g. "send passport.pdf", "send file report.txt", "send note")
    elif any(cmd_lower.startswith(p) for p in ["send file ", "send doc ", "send document ", "send "]):
        try:
            from ultron import send_ultron_document_to_ntfy
            ok, msg = send_ultron_document_to_ntfy(cmd_raw)
            if not ok:
                send_push_text(f"✕ {msg}", "Ultron Vault File Error")
        except Exception as e:
            send_push_text(f"File Send Error: {e}", "Ultron Vault Error")

    # 5. Open Apps (e.g. "open chrome", "open youtube", "open notepad", "open whatsapp", "open spotify")
    elif cmd_lower.startswith("open "):
        target_app = cmd_lower[5:].strip()
        try:
            from launcher import open_app
            open_app(target_app)
            send_push_text(f"🚀 Opened '{target_app}' on your laptop!", "App Launched", "rocket")
            try:
                from speak import speak
                speak(f"Opening {target_app} on your laptop, Boss.")
            except Exception:
                pass
        except Exception as e:
            send_push_text(f"Failed to open '{target_app}': {e}", "App Launch Error")

    # 6. Play Music (e.g. "play believer", "play music", "play song")
    elif cmd_lower.startswith("play "):
        song_name = cmd_lower[5:].strip()
        try:
            from music import play_song
            play_song(song_name)
            send_push_text(f"🎵 Playing '{song_name}' on your laptop!", "Music Playing", "musical_note")
            try:
                from speak import speak
                speak(f"Playing {song_name} on your laptop, Boss.")
            except Exception:
                pass
        except Exception as e:
            send_push_text(f"Music Error: {e}", "Music Error")

    # 7. Volume Controls
    elif any(k in cmd_lower for k in ["volume up", "volume down", "mute", "unmute"]):
        try:
            from volume_control import volume_control
            volume_control(cmd_lower)
            send_push_text(f"🔊 Volume action executed: '{cmd_lower}'", "Volume Updated", "loud_sound")
        except Exception as e:
            send_push_text(f"Volume error: {e}", "Volume Error")

    # 8. AI General Questions & 2-Way Phone Voice Intercom Audio Stream
    else:
        try:
            from phone_voice_intercom import process_remote_voice_intercom
            process_remote_voice_intercom(cmd_raw)
        except Exception as e:
            send_push_text(f"AI Intercom Error: {e}", "AI Intercom Error")


def _listen_topic_stream(topic):
    """Listens continuously to an individual command topic stream"""
    json_url = f"https://ntfy.sh/{topic}/json"
    print(f"[NTFY] 2-Way Command Listener Active on: '{topic}'")

    while True:
        try:
            resp = requests.get(json_url, stream=True, timeout=65)
            for line in resp.iter_lines():
                if line:
                    try:
                        data = json.loads(line.decode('utf-8'))
                        if data.get("event") == "message":
                            cmd = data.get("message", "").strip()
                            if cmd:
                                process_phone_remote_command(cmd)
                    except Exception:
                        cmd = line.decode('utf-8').strip()
                        if cmd:
                            process_phone_remote_command(cmd)
        except Exception:
            time.sleep(3)


def ntfy_command_listener():
    """
    Starts listener threads for all command topics
    """
    topics = get_all_cmd_topics()
    threads = []
    for top in topics:
        t = threading.Thread(target=_listen_topic_stream, args=(top,), daemon=True)
        t.start()
        threads.append(t)
    for t in threads:
        t.join()


def start_ntfy_listener_thread():
    """Starts the 2-Way Command Listener thread quietly in background"""
    t = threading.Thread(target=ntfy_command_listener, daemon=True)
    t.start()


if __name__ == "__main__":
    print(f"Alert Topics: {get_all_alert_topics()}")
    print(f"Command Topics: {get_all_cmd_topics()}")
    send_ntfy_remote_control_panel()
    ntfy_command_listener()
