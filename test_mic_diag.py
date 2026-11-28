"""
Microphone & Audio Input Diagnostic Tool for Jarvis AI (test_mic_diag.py)
Scans PyAudio input devices, tests active microphone energy level,
and verifies SpeechRecognition Google STT engine.
"""

import time
import speech_recognition as sr

print("==========================================================")
print(" JARVIS MICROPHONE DIAGNOSTIC TOOL")
print("==========================================================")

# 1. List Microphone Devices
try:
    import pyaudio
    p = pyaudio.PyAudio()
    info = p.get_host_api_info_by_index(0)
    numdevices = info.get('deviceCount')
    print(f"\n[AUDIO DEVICES FOUND]: {numdevices}")
    for i in range(0, numdevices):
        dev = p.get_device_info_by_host_api_device_index(0, i)
        if dev.get('maxInputChannels') > 0:
            print(f"  --> Mic Index {i}: {dev.get('name')}")
    p.terminate()
except Exception as e:
    print("[PYAUDIO ERROR]:", e)

# 2. Test SpeechRecognition Microphone
print("\n[TESTING SPEECH RECOGNITION MICROPHONE]...")
recognizer = sr.Recognizer()
recognizer.energy_threshold = 200  # Extra sensitive for diagnostic
recognizer.dynamic_energy_threshold = False

try:
    with sr.Microphone() as source:
        print(f"--> Using Microphone: '{source.device_index}'")
        print("--> SAY SOMETHING NOW (e.g. 'Jarvis', 'Testing')... Listening for 4 seconds...")
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=4)
        print("--> Audio captured! Testing Google Speech-to-Text API...")
        text = recognizer.recognize_google(audio)
        print(f"\n🎉 [SUCCESS! RECOGNIZED TEXT]: '{text}'")
except sr.WaitTimeoutError:
    print("\n❌ [TIMEOUT]: No sound/speech detected. Microphone received no audio above threshold.")
except sr.UnknownValueError:
    print("\n❌ [UNKNOWN VALUE]: Sound/Audio was captured, but speech could not be understood.")
except Exception as ex:
    print("\n❌ [ERROR]:", ex)
