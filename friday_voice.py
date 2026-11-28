"""
F.R.I.D.A.Y. Authentic Female Voice Engine for Jarvis AI (jague-AI)
Uses Edge-TTS Neural Female Voice ('en-GB-SoniaNeural' / 'en-US-AvaNeural') with PyTT SX3 Microsoft Zira offline fallback.
"""

import os
import time
import threading
import pygame
import pyttsx3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRATCH_DIR = os.path.join(BASE_DIR, "scratch")
os.makedirs(SCRATCH_DIR, exist_ok=True)

_lock = threading.Lock()


def speak_friday(text):
    """Speaks text using F.R.I.D.A.Y. authentic female voice"""
    if not text:
        return

    def run_speech():
        with _lock:
            print(f"[FRIDAY VOICE]: '{text}'")

            # 1. Try High-Quality Neural Female Voice via Edge-TTS
            try:
                import asyncio
                import edge_tts

                temp_mp3 = os.path.join(SCRATCH_DIR, f"friday_{int(time.time()*1000)}.mp3")

                async def generate():
                    communicate = edge_tts.Communicate(text, "en-GB-SoniaNeural", rate="+5%")
                    await communicate.save(temp_mp3)

                asyncio.run(generate())

                if os.path.exists(temp_mp3):
                    try:
                        pygame.mixer.init()
                        pygame.mixer.music.load(temp_mp3)
                        pygame.mixer.music.play()
                        while pygame.mixer.music.get_busy():
                            time.sleep(0.05)
                        pygame.mixer.music.unload()
                    except Exception:
                        pass

                    try:
                        os.remove(temp_mp3)
                    except Exception:
                        pass
                    return
            except Exception as e:
                print("Edge-TTS Female Voice Warning:", e)

            # 2. Offline Fallback: PyTT SX3 Microsoft Zira Female Voice
            try:
                engine = pyttsx3.init()
                voices = engine.getProperty('voices')
                for v in voices:
                    if "zira" in v.name.lower() or "female" in v.name.lower() or "eva" in v.name.lower():
                        engine.setProperty('voice', v.id)
                        break

                engine.setProperty('rate', 170)
                engine.setProperty('volume', 1.0)
                engine.say(text)
                engine.runAndWait()
            except Exception as ex:
                print("PyTTSX3 Female Voice Error:", ex)

    threading.Thread(target=run_speech, daemon=True).start()


if __name__ == "__main__":
    speak_friday("Hello Boss! F.R.I.D.A.Y. female voice engine test.")
    time.sleep(3)
