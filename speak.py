"""
Fast, Loud & Crystal-Clear Speech Engine for Jarvis AI (speak.py)
Uses Direct Windows SAPI5 Native COM Engine with Max Volume (100) & Background Threading Queue.
Includes speech status tracking to synchronize microphone listener with audio playback.
"""

import os
import sys
import time
import queue
import threading
import win32com.client

_speech_queue = queue.Queue()
_speech_lock = threading.Lock()
_speaker_thread = None
_currently_speaking = False


def _speech_worker():
    """Dedicated background worker thread for sequential, crystal-clear SAPI5 speech playback"""
    global _currently_speaking
    import pythoncom
    pythoncom.CoInitialize()
    try:
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        speaker.Volume = 100  # Max Volume
        speaker.Rate = 1      # Natural Clear Speed
    except Exception as e:
        print("[SPEECH INIT ERROR]:", e)
        speaker = None

    while True:
        text = _speech_queue.get()
        if text is None:
            break

        if not text:
            _speech_queue.task_done()
            continue

        print("Jarvis:", text)
        _currently_speaking = True

        if speaker:
            try:
                # Flag 0 = SVSFDefault (synchronous inside worker thread so audio plays completely)
                speaker.Speak(str(text), 0)
            except Exception as e:
                print("[SPEECH PLAYBACK ERROR]:", e)
                try:
                    speaker = win32com.client.Dispatch("SAPI.SpVoice")
                    speaker.Volume = 100
                    speaker.Rate = 1
                    speaker.Speak(str(text), 0)
                except Exception:
                    pass

        _currently_speaking = False
        _speech_queue.task_done()

    _currently_speaking = False
    try:
        pythoncom.CoUninitialize()
    except Exception:
        pass


def is_speaking():
    """Returns True if Jarvis is currently speaking or has queued speech"""
    global _currently_speaking, _speech_queue
    return _currently_speaking or not _speech_queue.empty()


def wait_until_speaking_done(timeout=15):
    """Blocks until Jarvis finishes speaking all queued audio"""
    start = time.time()
    while is_speaking():
        if time.time() - start > timeout:
            break
        time.sleep(0.08)


def _ensure_worker_running():
    global _speaker_thread
    with _speech_lock:
        if _speaker_thread is None or not _speaker_thread.is_alive():
            _speaker_thread = threading.Thread(target=_speech_worker, daemon=True)
            _speaker_thread.start()


def speak(text):
    """Speaks text out loud instantly and clearly using Windows Native SAPI5 Speech Engine"""
    if not text:
        return

    _ensure_worker_running()
    _speech_queue.put(str(text))


def stop_speaking():
    """Stops current speech output if needed"""
    global _speech_queue, _currently_speaking
    _currently_speaking = False
    with _speech_lock:
        with _speech_queue.mutex:
            _speech_queue.queue.clear()


if __name__ == "__main__":
    speak("Maximum volume set, Boss.")
    time.sleep(3)