"""
Clean, High-Accuracy & Reliable Speech Recognition Engine for Jarvis AI (listen.py)
Discovers and binds to physical hardware microphone array with dynamic energy calibration.
"""

import time
import speech_recognition as sr
from speak import is_speaking, wait_until_speaking_done

recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.dynamic_energy_adjustment_damping = 0.15
recognizer.dynamic_energy_ratio = 1.5
recognizer.pause_threshold = 0.8
recognizer.non_speaking_duration = 0.5

_cached_mic = None
_calibrated = False


def get_physical_mic_index():
    """Auto-discovers the physical hardware microphone array on Windows"""
    try:
        names = sr.Microphone.list_microphone_names()
        for idx, name in enumerate(names):
            nl = name.lower()
            if 'intel' in nl and 'array' in nl:
                return idx
        for idx, name in enumerate(names):
            if 'microphone array' in name.lower():
                return idx
        for idx, name in enumerate(names):
            if 'realtek' in name.lower() and 'mic' in name.lower():
                return idx
    except Exception as e:
        print("[MIC DISCOVERY Error]:", e)
    return None


def get_physical_mic():
    global _cached_mic
    if _cached_mic is None:
        idx = get_physical_mic_index()
        try:
            if idx is not None:
                _cached_mic = sr.Microphone(device_index=idx)
                print(f"[MIC DISCOVERY]: Bound to Physical Microphone Array Hardware: Index {idx}")
            else:
                _cached_mic = sr.Microphone()
        except Exception as e:
            print("[MIC INIT Error]:", e)
            _cached_mic = sr.Microphone()
    return _cached_mic


def listen(timeout=7, phrase_time_limit=10):
    """
    Listens for speech and converts to text using Google Speech Recognition.
    Automatically ensures Jarvis has finished speaking before opening mic.
    """
    global _calibrated

    # Ensure Jarvis is not currently speaking through speakers before listening
    if is_speaking():
        wait_until_speaking_done(timeout=15)
        time.sleep(0.25)  # Let speaker audio echo completely dissipate

    mic = get_physical_mic()

    try:
        with mic as source:
            if not _calibrated:
                print("🎤 [MIC]: Calibrating microphone for room ambient noise...")
                recognizer.adjust_for_ambient_noise(source, duration=0.6)
                _calibrated = True
                print(f"🎤 [MIC]: Energy threshold set to: {recognizer.energy_threshold:.1f}")

            print("🎤 Listening...")
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            text = recognizer.recognize_google(audio)
            if text:
                print("✅ You said:", text)
                return text.lower().strip()
            return None
    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print("Speech API Error:", e)
        return None
    except Exception as ex:
        print("Microphone Listener Note:", ex)
        return None


if __name__ == "__main__":
    print("Testing Speech Recognition...")
    while True:
        cmd = listen(timeout=7, phrase_time_limit=10)
        if cmd:
            print("Heard Command:", cmd)