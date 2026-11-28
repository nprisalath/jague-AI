"""
GUI Entry Point for Jarvis AI Assistant (jague-AI)
Launches PySide6 Glassmorphic UI with strict Face ID Security Scan, Intruder Lockdown,
Automatic Offline Music Theme on Boss Verification, and background voice processing thread.
"""

import os
import sys
import time
import threading

# 100% Permanently Suppress C++ Chromium GPU DirectX Log Warnings in Terminal & Handle pythonw.exe Boot
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

if sys.platform == "win32":
    try:
        nul_fd = os.open("NUL", os.O_WRONLY)
        os.dup2(nul_fd, 2)  # Redirect C-level stderr (fd 2) to NUL
        os.close(nul_fd)
    except Exception:
        pass

from PySide6.QtCore import Qt, QThread, Signal, Slot, QCoreApplication
from PySide6.QtWidgets import QApplication

from ui.splash import JarvisSplashScreen
from ui.main_window import JarvisMainWindow


class JarvisVoiceThread(QThread):
    """Background thread running Face ID scan, Intruder Detection, Voice listening, and AI processing"""
    sig_state = Signal(str, str)     # (state_name, sub_text)
    sig_waveform = Signal(bool)     # (is_active)
    sig_mouse = Signal(bool)        # (is_mouse_active)
    sig_user_said = Signal(str)     # (text)
    sig_open_browser = Signal(str, str)  # (url, title)
    sig_open_friday_whatsapp = Signal(str) # (url)
    sig_open_vault = Signal()              # Open Secret File Vault
    sig_open_ai_chat = Signal()            # Open AI Chat Dialog

    def __init__(self, parent=None):
        super().__init__(parent)
        self.running = True

    def stop(self):
        self.running = False
        self.quit()
        self.wait(1000)

    def run(self):
        # Initial 2-second delay for Windows audio & camera driver stabilization on boot
        time.sleep(2.0)

        # -----------------------------
        # 1. Face ID Security Verification Scan & Intruder Alert
        # -----------------------------
        self.sig_state.emit("face_scan", "FACIAL SCAN: VERIFYING BOSS...")
        
        try:
            from face_security import verify_boss_face, lock_pc
            boss_verified, user_name, intruder_photo = verify_boss_face(timeout_seconds=5)
        except Exception as e:
            print("Face ID Warning:", e)
            boss_verified, user_name, intruder_photo = True, "Boss", None

        # Lazy import voice & AI backend modules
        from speak import speak
        from listen import listen
        from ai import ask_ai
        from launcher import open_app
        from wake_word import wait_for_wake_word
        from music import play_song
        from volume_control import volume_control
        from brightness_control import brightness_control
        from screenshot import take_screenshot
        from system_control import system_control
        from hand_mouse import start_mouse, stop_mouse

        # Strict Security Enforcement
        if not boss_verified:
            print("🔴 SECURITY ALERT: INTRUDER DETECTED! LOCKING PC.")
            self.sig_state.emit("error", "INTRUDER DETECTED // SECURITY LOCK")
            speak("Access denied! Intruder face detected. Locking computer.")
            time.sleep(1.5)
            lock_pc()
            sys.exit()

        # Play Offline Music Theme automatically when Boss is verified
        try:
            from startup_audio import play_startup_theme, wait_until_startup_theme_finished
            play_startup_theme()
        except Exception:
            pass

        # Start Ntfy 2-Way Command Listener Thread & Push Control Panel with Action Buttons
        try:
            from iphone_alert import start_ntfy_listener_thread, send_ntfy_remote_control_panel
            start_ntfy_listener_thread()
            send_ntfy_remote_control_panel()
        except Exception as e:
            print("Ntfy Remote Control Init Error:", e)

        # Start Jarvis Phone Web Mic Intercom Server (Giant Phone Mic Button)
        try:
            from phone_web_mic import start_phone_web_mic_server
            threading.Thread(target=start_phone_web_mic_server, daemon=True).start()
        except Exception as e:
            print("Phone Web Mic Server Error:", e)

        # Wait until the startup music theme finishes playing completely before Jarvis speaks
        try:
            wait_until_startup_theme_finished()
        except Exception:
            pass

        # Initial Greeting for Verified Boss
        greeting = f"Hello {user_name}! I am Jarvis. I am online and listening for your commands."
        self.sig_state.emit("speaking", greeting)
        speak(greeting)

        while self.running:
            self.sig_state.emit("listening", f"Listening for command, {user_name}...")
            command = listen()

            if not command:
                continue

            command = command.lower().strip()
            print("Command Received:", command)
            self.sig_user_said.emit(command)

            # Sleep / Exit
            if command in ["bye", "goodbye", "go to sleep"]:
                self.sig_state.emit("speaking", f"Going back to sleep, {user_name}.")
                speak(f"Okay {user_name}. Going back to sleep.")
                break

            elif command in ["exit jarvis", "shutdown jarvis", "close jarvis"]:
                self.sig_state.emit("speaking", f"Goodbye {user_name}.")
                speak(f"Goodbye {user_name}.")
                sys.exit()

            # Wake Word / Callout Name Response
            elif command in ["jarvis", "hey jarvis", "hi jarvis", "okay jarvis", "ok jarvis", "hello jarvis", "jarvis online"]:
                self.sig_state.emit("speaking", f"Yes {user_name}, I am listening.")
                speak(f"Yes {user_name}, I am listening. How can I help you?")

            elif "hello" in command or "hi" in command:
                self.sig_state.emit("speaking", f"Hello {user_name}!")
                speak(f"Hello {user_name}!")

            # Hand Mouse Control
            elif any(word in command for word in [
                "mouse", "hand mouse", "mouse control", "most control",
                "mouth control", "must control", "start mouse", "open mouse",
                "enable mouse", "turn on mouse", "gesture mouse"
                ]) and not any(sw in command for sw in ["stop", "close", "off", "disable"]):

                start_mouse()
                self.sig_mouse.emit(True)
                self.sig_state.emit("speaking", f"Hand mouse activated, {user_name}.")
                speak(f"Hand mouse activated, {user_name}.")

            elif any(word in command for word in [
                "stop mouse", "close mouse", "disable mouse",
                "stop hand mouse", "turn off mouse", "off mouse", "stop mouse control"
                ]):

                stop_mouse()
                self.sig_mouse.emit(False)
                self.sig_state.emit("speaking", f"Hand mouse deactivated, {user_name}.")
                speak(f"Hand mouse deactivated, {user_name}.")

            # Autonomous Web Research Engine
            elif "research" in command:
                topic = command.replace("research", "").replace("and create a doc in my vault", "").replace("and save to vault", "").replace("and create doc in my vault", "").strip(" ,.:;")
                if not topic:
                    topic = "top 5 laptops under 60k"
                from web_research_engine import run_autonomous_research
                self.sig_state.emit("thinking", f"Autonomous Web Researching: '{topic}'...")
                def res_worker():
                    run_autonomous_research(topic, speak_status=True)
                threading.Thread(target=res_worker, daemon=True).start()

            # Gold Price
            elif "gold" in command or "gold price" in command:
                from gold_price import get_gold_price, format_gold_speech
                data = get_gold_price()
                msg = format_gold_speech(data)
                self.sig_state.emit("speaking", msg)
                speak(msg)

            # Ultron Autonomous Coding Agent (OpenCode-style)
            elif "ultron" in command and any(w in command for w in [
                "build", "make", "create", "write", "fix", "agent", "project",
                "develop", "program", "code", "construct", "generate", "create app",
                "make app", "build app", "script", "website", "game", "program file"
                ]):
                from ultron_agent import run_agent, load_groq_key
                from ultron import speak_ultron

                task = command.replace("ultron", "", 1).strip(" ,.:;")
                if not task:
                    task = command

                self.sig_state.emit("thinking", f"ULTRON AGENT working on: {task}")
                speak(f"Ultron agent starting. Working on: {task}")

                def ultron_voice_worker():
                    workspace = os.path.join(os.path.expanduser("~"), "Desktop")
                    use_ollama = not bool(load_groq_key())

                    def vask(command_to_run):
                        speak(f"Ultron wants to run: {command_to_run}. Say approve or deny.")
                        ans = listen()
                        if ans and any(w in ans.lower() for w in ["approve", "yes", "ok", "okay", "sure", "go ahead", "allow", "do it", "yep"]):
                            return True
                        speak("Command denied.")
                        return False

                    try:
                        result = run_agent(
                            task, workspace,
                            on_log=lambda t: print("[ULTRON AGENT]", t),
                            ask_approval=vask,
                            use_ollama=use_ollama,
                        )
                        summary = (result.get("summary") or "").strip()
                        print("=== ULTRON AGENT RESULT ===", result)
                        if summary:
                            speak(summary[:350])
                    except Exception as e:
                        print("Ultron Agent Error:", e)
                        speak("Ultron agent hit an error, Boss. Check the console.")

                threading.Thread(target=ultron_voice_worker, daemon=True).start()

            # Ultron Automated Macro Commands
            elif any(m in command for m in ["study mode", "study", "workstation mode", "gaming mode", "lockdown mode", "ghost mode"]):
                from ultron import execute_ultron_macro
                self.sig_state.emit("speaking", f"Executing Ultron Macro: '{command}'...")
                execute_ultron_macro(command)

            # Activate F.R.I.D.A.Y. Confidential System
            elif any(phrase in command for phrase in [
                "friday", "activate friday", "open friday", "launch friday",
                "friday system", "start friday", "show friday"
                ]):
                from friday_voice import speak_friday
                self.sig_state.emit("speaking", "F.R.I.D.A.Y. Confidential Operating System Activated.")
                speak_friday("F.R.I.D.A.Y. confidential operating system activated, Boss.")
                if self.parent() and hasattr(self.parent(), 'signal_open_friday'):
                    self.parent().signal_open_friday.emit()

            # Phone Locator & Google Maps Live Tracking
            elif any(p in command for p in [
                "where is my phone", "find my phone", "track my phone",
                "locate my phone", "phone location", "where is phone",
                "where is the phone", "find phone", "my phone location"
                ]):
                self.sig_state.emit("thinking", f"Locating smartphone & fetching Google Maps pin...")
                def phone_locate_worker():
                    from phone_locator import locate_and_map_phone
                    maps_url, speech_msg = locate_and_map_phone()
                    self.sig_state.emit("speaking", speech_msg)
                    self.sig_open_browser.emit(maps_url, "Google Maps Phone Locator")
                    speak(speech_msg)
                threading.Thread(target=phone_locate_worker, daemon=True).start()

            # Storage & Disk Space
            elif any(w in command for w in ["storage", "disk", "disk space", "hard drive"]):
                from storage_scanner import get_storage_breakdown
                data = get_storage_breakdown()
                msg = f"{user_name}, you have {data['free_gb']} gigabytes of free storage out of {data['total_gb']} gigabytes on Drive C."
                self.sig_state.emit("speaking", msg)
                speak(msg)

            # Music & Playlist Manager
            elif command.startswith("play") or "playlist" in command or "my music" in command or "my songs" in command or ("add" in command and "playlist" in command):
                response = play_song(command)
                msg = response if response else f"Sorry {user_name}. I couldn't find that song."
                self.sig_state.emit("speaking", msg)
                speak(msg)

            # Time
            elif "time" in command:
                import datetime
                current = datetime.datetime.now().strftime("%I:%M %p")
                msg = f"{user_name}, the current time is {current}"
                self.sig_state.emit("speaking", msg)
                speak(msg)

            # Secret File Vault Handler
            elif any(w in command for w in ["secret vault", "open vault", "show vault", "file vault", "vault"]):
                self.sig_state.emit("speaking", f"Opening Secret File Vault, {user_name}.")
                speak(f"Opening Secret File Vault, {user_name}.")
                self.sig_open_vault.emit()

            # AI Chatbot Dialog Handler
            elif any(w in command for w in ["open ai chat", "ai chat dialog", "open chat", "chat with ai"]):
                self.sig_state.emit("speaking", f"Opening AI Chat Dialog, {user_name}.")
                speak(f"Opening AI Chat Dialog, {user_name}.")
                self.sig_open_ai_chat.emit()

            # Native WhatsApp Application Handler (Opens Laptop App)
            elif any(w in command for w in ["whatsapp", "watsapp", "watsap"]):
                if any(k in command for k in ["open", "launch", "show", "start"]) or command in ["whatsapp", "watsapp", "watsap"]:
                    self.sig_state.emit("speaking", f"Opening WhatsApp Application, {user_name}.")
                    speak("Opening WhatsApp Application, Boss.")
                    try:
                        os.system("start whatsapp:")
                    except Exception:
                        import webbrowser
                        webbrowser.open("https://web.whatsapp.com")
                else:
                    from whatsapp_engine import send_whatsapp_voice_msg
                    self.sig_state.emit("speaking", f"Processing WhatsApp Voice Message...")
                    send_whatsapp_voice_msg(command, main_window=self.parent() if self.parent() else None)

            # Boss Neural Voice Cloning Engine
            elif any(k in command for k in ["clone my voice", "record voice sample", "train my voice"]):
                from voice_cloning import record_boss_voice_sample
                self.sig_state.emit("speaking", f"Recording Boss Voice Sample...")
                def rec_worker():
                    record_boss_voice_sample(10)
                threading.Thread(target=rec_worker, daemon=True).start()

            elif command.startswith("speak in my voice") or command.startswith("cloned voice"):
                txt_to_speak = command.replace("speak in my voice", "").replace("cloned voice", "").strip()
                if not txt_to_speak:
                    txt_to_speak = f"Hello {user_name}! Neural voice clone online."
                from voice_cloning import speak_cloned_voice
                self.sig_state.emit("speaking", f"Speaking in Cloned Voice: '{txt_to_speak}'...")
                speak_cloned_voice(txt_to_speak, play_audio=False)

            # Google (In-App & External Browser)
            elif "google" in command:
                self.sig_state.emit("speaking", f"Opening Google, {user_name}.")
                speak(f"Opening Google, {user_name}.")
                self.sig_open_browser.emit("https://www.google.com", "Google Search")

            # YouTube (Opens Chrome Web Browser ONLY)
            elif "youtube" in command:
                self.sig_state.emit("speaking", f"Opening YouTube, {user_name}.")
                speak(f"Opening YouTube, {user_name}.")
                import webbrowser
                webbrowser.open("https://www.youtube.com")

            # ChatGPT / OpenAI
            elif "chatgpt" in command or "openai" in command:
                self.sig_state.emit("speaking", f"Opening ChatGPT, {user_name}.")
                speak(f"Opening ChatGPT, {user_name}.")
                self.sig_open_browser.emit("https://chat.openai.com", "ChatGPT Engine")

            # Instagram
            elif "instagram" in command:
                self.sig_state.emit("speaking", f"Opening Instagram, {user_name}.")
                speak(f"Opening Instagram, {user_name}.")
                self.sig_open_browser.emit("https://www.instagram.com", "Instagram Web")

            # GitHub
            elif "github" in command:
                self.sig_state.emit("speaking", f"Opening GitHub, {user_name}.")
                speak(f"Opening GitHub, {user_name}.")
                self.sig_open_browser.emit("https://www.github.com", "GitHub Web")

            # Volume
            elif any(w in command for w in [
                "increase volume", "volume up", "raise volume", "turn volume up",
                "decrease volume", "volume down", "lower volume", "mute", "unmute",
                "maximum volume", "max volume", "full volume", "louder", "quieter"
                ]):
                response = volume_control(command)
                if response:
                    self.sig_state.emit("speaking", response)
                    speak(response)

            # Brightness
            elif any(w in command for w in [
                "increase brightness", "brightness up", "decrease brightness",
                "brightness down", "maximum brightness", "dim screen"
                ]):
                response = brightness_control(command)
                if response:
                    self.sig_state.emit("speaking", response)
                    speak(response)

            # Screenshot
            elif any(w in command for w in [
                "take screenshot", "screenshot", "capture screen"
                ]):
                self.sig_state.emit("speaking", f"Taking screenshot, {user_name}.")
                speak(f"Taking screenshot, {user_name}.")
                response = take_screenshot()
                self.sig_state.emit("speaking", response)
                speak(response)

            # Open Applications
            elif any(w in command for w in ["open", "launch", "start", "run"]):
                response = open_app(command)
                if response:
                    self.sig_state.emit("speaking", response)
                    speak(response)
                else:
                    self.sig_state.emit("speaking", "Couldn't find that application.")
                    speak(f"Sorry {user_name}. I couldn't find that application.")

            # AI (Ollama)
            else:
                self.sig_state.emit("thinking", "Querying Ollama AI...")
                try:
                    answer = ask_ai(command)
                    print("AI Answer:", answer)
                    self.sig_state.emit("speaking", answer)
                    speak(answer)
                except Exception as e:
                    print("AI Error:", e)
                    self.sig_state.emit("speaking", f"Sorry {user_name}, AI error.")
                    speak(f"Sorry {user_name}. I couldn't get an answer.")


def main():
    # Pass High-Speed GPU Hardware Acceleration Flags to Chromium WebEngine
    gpu_speed_flags = [
        "--enable-gpu-rasterization",
        "--enable-zero-copy",
        "--ignore-gpu-blocklist",
        "--enable-accelerated-2d-canvas",
        "--num-raster-threads=4"
    ]
    for flag in gpu_speed_flags:
        if flag not in sys.argv:
            sys.argv.append(flag)

    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    app = QApplication(sys.argv)

    try:
        from PySide6.QtWebEngineCore import QWebEngineSettings
        settings = QWebEngineSettings.globalSettings()
        for attr in ['Accelerated2DCanvas', 'WebGLEnabled', 'AutoLoadImages']:
            if hasattr(QWebEngineSettings.WebAttribute, attr):
                try:
                    settings.setAttribute(getattr(QWebEngineSettings.WebAttribute, attr), True)
                except Exception:
                    pass
    except Exception as e:
        print("WebEngine Settings Note:", e)

    # 1. Show Boot Splash Screen Instantly (< 1 second)
    splash = JarvisSplashScreen()
    main_win = JarvisMainWindow()

    # Store voice_thread persistently on main_win to prevent garbage collection
    voice_thread = JarvisVoiceThread(parent=main_win)
    main_win.voice_thread = voice_thread

    def launch_main():
        # Fullscreen Maximized Stark HUD on desktop screen
        screen_geo = app.primaryScreen().availableGeometry()
        main_win.setGeometry(screen_geo)
        main_win.showMaximized()

        # Connect & Start Voice Thread
        voice_thread.sig_state.connect(main_win.signal_set_state)
        voice_thread.sig_waveform.connect(main_win.signal_set_waveform)
        voice_thread.sig_mouse.connect(main_win.signal_set_mouse)
        voice_thread.sig_user_said.connect(main_win.signal_user_said)
        voice_thread.sig_open_browser.connect(main_win.open_inapp_browser)
        voice_thread.sig_open_friday_whatsapp.connect(main_win.open_friday_page)
        voice_thread.sig_open_vault.connect(main_win.open_vault_page)
        voice_thread.sig_open_ai_chat.connect(main_win.open_ai_chat_page)
        voice_thread.start()

    splash.finished.connect(launch_main)
    splash.show()

    app.aboutToQuit.connect(voice_thread.stop)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

