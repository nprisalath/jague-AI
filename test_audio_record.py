"""
PyAudio & SpeechRecognition Hardware Test Tool (test_audio_record.py)
Records 3 seconds of raw microphone audio and computes audio RMS volume.
"""

import sys
import time
import math
import pyaudio
import wave
import speech_recognition as sr

print("=== JARVIS MICROPHONE HARDWARE AUDIO TEST ===")

# Test 1: Record 3 seconds with raw PyAudio
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000

p = pyaudio.PyAudio()

print("\n--- 1. Testing Default Audio Input Device ---")
try:
    default_info = p.get_default_input_device_info()
    print(f"Default Input Device: Index {default_info['index']} - {default_info['name']}")
except Exception as e:
    print("Default Input Device Error:", e)

print("\n--- 2. Recording 3 Seconds of Microphone Audio ---")
print(">>> PLEASE SPEAK LOUDLY INTO YOUR MIC NOW (e.g. 'HELLO JARVIS') <<<")

try:
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)

    frames = []
    max_rms = 0

    for i in range(0, int(RATE / CHUNK * 3)):
        data = stream.read(CHUNK, exception_on_overflow=False)
        frames.append(data)
        
        # Calculate RMS Volume Level
        count = len(data) // 2
        shorts = [int.from_bytes(data[j:j+2], 'little', signed=True) for j in range(0, len(data), 2)]
        sum_squares = sum(s*s for s in shorts)
        rms = math.sqrt(sum_squares / count) if count > 0 else 0
        if rms > max_rms:
            max_rms = rms

    stream.stop_stream()
    stream.close()
    p.terminate()

    print(f"\n[RESULT] Max Peak Audio Volume Captured: {int(max_rms)}")
    if max_rms > 100:
        print("✅ MICROPHONE HARDWARE IS WORKING & RECEIVING AUDIO!")
    else:
        print("⚠️ MICROPHONE VOLUME IS VERY LOW (< 100). Check Windows Microphone Mute / Gain settings!")

except Exception as ex:
    print("[RECORDING ERROR]:", ex)

# Test 3: SpeechRecognition Google STT
print("\n--- 3. Testing SpeechRecognition Google API ---")
r = sr.Recognizer()
r.energy_threshold = 200
r.dynamic_energy_threshold = False

try:
    with sr.Microphone() as source:
        print(">>> Speak again now for SpeechRecognition test...")
        audio = r.listen(source, timeout=4, phrase_time_limit=4)
        print("Audio captured! Recognizing...")
        text = r.recognize_google(audio)
        print(f"✅ GOOGLE STT SUCCESS! Recognized: '{text}'")
except sr.WaitTimeoutError:
    print("❌ SpeechRecognition timeout (no speech detected above threshold 200)")
except sr.UnknownValueError:
    print("❌ Speech captured, but Google could not parse speech words")
except Exception as ex:
    print("❌ SpeechRecognition Error:", ex)
