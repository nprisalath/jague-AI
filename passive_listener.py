"""
24/7 Passive Background Listener Engine for Jarvis AI (passive_listener.py)
Monitors room audio silently in 24/7 passive mode with < 1% CPU overhead.
When 'Jarvis' or 'Hey Jarvis' is spoken, activates instantly, responds out loud,
executes commands, and automatically returns to passive background listening!
"""

import time
import threading
from PySide6.QtCore import QThread, Signal, Slot

from listen import listen
from speak import speak

WAKE_WORDS = [
    "jarvis", "hey jarvis", "hello jarvis", "hi jarvis",
    "okay jarvis", "ok jarvis", "jarvis online", "service", "travis"
]


class JarvisPassiveListenerThread(QThread):
    """24/7 Passive Background Listener Thread"""
    sig_state = Signal(str, str)     # (state_name, sub_text)
    sig_user_said = Signal(str)     # (text)
    sig_command_executed = Signal(str, str) # (cmd, result)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.running = True
        self.is_active_mode = False
        self.last_active_time = 0
        self.active_timeout_sec = 12

    def stop(self):
        self.running = False
        self.quit()
        self.wait(1000)

    def run(self):
        print("🔊 [PASSIVE LISTENER 24/7]: Engine started in background mode.")
        self.sig_state.emit("idle", "PASSIVE 24/7 MODE: Listening silently for 'Jarvis'...")

        while self.running:
            try:
                # --------------------------------------------------
                # MODE 1: PASSIVE SILENT BACKGROUND LISTENING MODE
                # --------------------------------------------------
                if not self.is_active_mode:
                    self.sig_state.emit("idle", "PASSIVE 24/7 MODE: Listening silently for 'Jarvis'...")
                    audio_text = listen()

                    if not audio_text:
                        time.sleep(0.1)
                        continue

                    audio_text = audio_text.lower().strip()
                    print(f"[PASSIVE HEARD]: '{audio_text}'")

                    # Check for Wake Word Trigger
                    if any(w in audio_text for w in WAKE_WORDS):
                        print("⚡ [24/7 PASSIVE LISTENER]: WAKE WORD DETECTED! SWITCHING TO ACTIVE MODE.")
                        self.is_active_mode = True
                        self.last_active_time = time.time()

                        greeting = "Yes Boss, I am listening. How can I help you?"
                        self.sig_state.emit("speaking", greeting)
                        speak(greeting)
                        continue

                # --------------------------------------------------
                # MODE 2: ACTIVE COMMAND PROCESSING MODE (12s Timeout)
                # --------------------------------------------------
                else:
                    # Check for Active Timeout -> Return to Passive Mode
                    if time.time() - self.last_active_time > self.active_timeout_sec:
                        print("💤 [24/7 PASSIVE LISTENER]: Active timeout reached. Returning to 24/7 Passive Mode.")
                        self.is_active_mode = False
                        self.sig_state.emit("idle", "PASSIVE 24/7 MODE: Listening silently for 'Jarvis'...")
                        continue

                    self.sig_state.emit("listening", "ACTIVE MODE: Listening for your command...")
                    command = listen()

                    if not command:
                        time.sleep(0.1)
                        continue

                    command = command.lower().strip()
                    print(f"⚡ [ACTIVE COMMAND]: '{command}'")
                    self.sig_user_said.emit(command)
                    self.last_active_time = time.time()  # Refresh active timer

                    # Sleep / Return to Passive Mode immediately
                    if command in ["bye", "goodbye", "go to sleep", "sleep", "passive mode", "stop listening"]:
                        self.sig_state.emit("speaking", "Returning to 24/7 Passive Mode, Boss.")
                        speak("Returning to 24/7 Passive Mode, Boss.")
                        self.is_active_mode = False
                        time.sleep(1.0)
                        continue

                    # Execute Voice Command (delegated via signal or direct handler)
                    self.execute_voice_command(command)

            except Exception as e:
                print("[PASSIVE LISTENER Error]:", e)
                time.sleep(1.0)

    def execute_voice_command(self, command):
        """Processes active voice commands in background thread"""
        try:
            from launcher import open_app
            from ai import ask_ai

            # Wake word callout while already active
            if any(w in command for w in WAKE_WORDS):
                speak("Yes Boss, I am here. Tell me your command.")
                return

            # Web Research
            elif "research" in command:
                topic = command.replace("research", "").replace("and create a doc in my vault", "").replace("and save to vault", "").strip(" ,.:;")
                if not topic:
                    topic = "top 5 laptops under 60k"
                from web_research_engine import run_autonomous_research
                run_autonomous_research(topic, speak_status=True)

            # Open Apps
            elif any(w in command for w in ["open", "launch", "start", "run"]):
                resp = open_app(command)
                if resp:
                    speak(resp)
                else:
                    speak("Couldn't find that application, Boss.")

            # General AI Query
            else:
                answer = ask_ai(command)
                speak(answer)

        except Exception as ex:
            print("[COMMAND EXECUTION ERROR]:", ex)


if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    thread = JarvisPassiveListenerThread()
    thread.start()
    print("Press Ctrl+C in terminal to stop test...")
    sys.exit(app.exec())
