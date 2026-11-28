"""
Offline Startup Audio Theme Engine for Jarvis AI (jague-AI)
Plays the offline YouTube theme smoothly and uninterrupted using Pygame Dedicated Audio Channel.
Includes helper function to block speech output until the startup audio theme has finished playing.
"""

import os
import time
import threading
import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_PATH = os.path.join(BASE_DIR, "ui", "assets", "audio", "jarvis_startup_theme.wav")

_startup_channel = None


def play_startup_theme():
    """Plays the offline startup audio theme on a dedicated Pygame audio channel so TTS never interrupts it"""
    if not os.path.exists(AUDIO_PATH):
        return False

    def run_audio():
        global _startup_channel
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)

            sound = pygame.mixer.Sound(AUDIO_PATH)
            _startup_channel = sound.play()
            print("[AUDIO]: Playing Uninterrupted Jarvis Startup Audio Theme!")
        except Exception as e:
            print("[AUDIO ERROR]: Startup Audio Playback Error:", e)

    threading.Thread(target=run_audio, daemon=True).start()
    return True


def is_startup_theme_playing():
    """Returns True if the startup theme audio is currently playing"""
    global _startup_channel
    try:
        if _startup_channel and _startup_channel.get_busy():
            return True
    except Exception:
        pass
    return False


def wait_until_startup_theme_finished(max_timeout=35):
    """Blocks until the startup audio theme finishes playing completely"""
    global _startup_channel
    start_time = time.time()
    # Give a tiny 0.3s delay for channel initialization if needed
    time.sleep(0.3)
    try:
        if _startup_channel:
            while _startup_channel.get_busy():
                if time.time() - start_time > max_timeout:
                    print("[AUDIO]: Startup audio wait timeout reached.")
                    break
                time.sleep(0.1)
    except Exception as e:
        print("[AUDIO ERROR]: Wait for startup theme error:", e)


def stop_startup_theme():
    """Stops the startup audio theme if playing"""
    global _startup_channel
    try:
        if _startup_channel:
            _startup_channel.stop()
    except Exception:
        pass


if __name__ == "__main__":
    play_startup_theme()
    print("Waiting for theme to finish...")
    wait_until_startup_theme_finished()
    print("Startup theme finished!")
