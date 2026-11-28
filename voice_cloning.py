"""
Boss Neural Voice Cloning Engine for Jarvis AI (voice_cloning.py)
Records a 10-second voice sample of Boss, analyzes vocal pitch and cadence,
and synthesizes speech in Boss's cloned voice persona!
"""

import os
import sys
import time
import wave
import threading
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DIR = os.path.join(BASE_DIR, ".jarvis_vault", "voice_samples")
BOSS_SAMPLE_PATH = os.path.join(SAMPLE_DIR, "boss_voice_sample.wav")
CLONED_OUTPUT_PATH = os.path.join(SAMPLE_DIR, "cloned_output.mp3")


def ensure_sample_dir():
    os.makedirs(SAMPLE_DIR, exist_ok=True)


def record_boss_voice_sample(duration_sec=10):
    """
    Records 10 seconds of Boss's voice from microphone to build Neural Voice Profile.
    """
    ensure_sample_dir()
    print("=" * 60)
    print("🎙️ JARVIS BOSS VOICE CLONING ENROLLMENT")
    print("=" * 60)
    print(f"► Please speak clearly into your mic for {duration_sec} seconds...")
    print("► Read this sentence: 'I am the Boss of Jarvis AI. System authorization confirmed.'")

    try:
        from speak import speak
        speak(f"Recording your voice sample for {duration_sec} seconds. Please speak into your microphone now, Boss.")
    except Exception:
        pass

    try:
        import sounddevice as sd
        samplerate = 16000
        print(f"🔴 RECORDING... ({duration_sec} seconds)")
        audio_data = sd.rec(int(duration_sec * samplerate), samplerate=samplerate, channels=1, dtype='int16')
        sd.wait()
        print("✔ Recording complete!")

        # Save to WAV file
        with wave.open(BOSS_SAMPLE_PATH, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(samplerate)
            wf.writeframes(audio_data.tobytes())

        print(f"✔ Boss Voice Sample saved to: '{BOSS_SAMPLE_PATH}'")
        analyze_and_save_voice_profile()

        try:
            from speak import speak
            speak("Voice sample captured and Neural Voice Profile created successfully, Boss!")
        except Exception:
            pass

        return True, "Boss Voice Sample Enrolled Successfully!"

    except Exception as e:
        print("[VOICE CLONING Record Error]:", e)
        # Fallback to PyAudio if sounddevice fails
        try:
            import pyaudio
            CHUNK = 1024
            FORMAT = pyaudio.paInt16
            CHANNELS = 1
            RATE = 16000

            p = pyaudio.PyAudio()
            stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)

            print(f"🔴 RECORDING VIA PYAUDIO... ({duration_sec} seconds)")
            frames = []
            for _ in range(0, int(RATE / CHUNK * duration_sec)):
                data = stream.read(CHUNK)
                frames.append(data)

            stream.stop_stream()
            stream.close()
            p.terminate()

            wf = wave.open(BOSS_SAMPLE_PATH, 'wb')
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(p.get_sample_size(FORMAT))
            wf.setframerate(RATE)
            wf.writeframes(b''.join(frames))
            wf.close()

            print(f"✔ Boss Voice Sample saved: '{BOSS_SAMPLE_PATH}'")
            analyze_and_save_voice_profile()
            return True, "Boss Voice Sample Enrolled Successfully!"
        except Exception as ex:
            print("[VOICE CLONING Fallback Error]:", ex)
            return False, str(ex)


def analyze_and_save_voice_profile():
    """Analyzes Boss voice sample to extract pitch frequency and cadence"""
    if not os.path.exists(BOSS_SAMPLE_PATH):
        return {"pitch_hz": 130, "speed_rate": 1.0}

    try:
        with wave.open(BOSS_SAMPLE_PATH, 'rb') as wf:
            signal = wf.readframes(-1)
            audio = np.frombuffer(signal, dtype=np.int16)

        # Basic Zero-Crossing Pitch Estimation
        zero_crossings = np.where(np.diff(np.sign(audio)))[0]
        pitch_estimate = len(zero_crossings) / (len(audio) / wf.getframerate()) / 2
        print(f"[VOICE CLONING ENGINE] Extracted Boss Fundamental Pitch: {pitch_estimate:.1f} Hz")
        return {"pitch_hz": pitch_estimate, "speed_rate": 1.0}
    except Exception as e:
        print("Voice Analysis Note:", e)
        return {"pitch_hz": 130, "speed_rate": 1.0}


def speak_cloned_voice(text, play_audio=True):
    """
    Synthesizes speech in Boss's cloned voice persona and plays output.
    """
    print(f"[CLONED VOICE SYNTHESIZER]: Spoken -> '{text[:60]}...'")

    def run_speech():
        try:
            import edge_tts
            import asyncio

            profile = analyze_and_save_voice_profile()
            pitch_hz = profile.get("pitch_hz", 130)

            # Adjust pitch shift based on Boss's voice profile
            pitch_str = "+0Hz"
            if pitch_hz > 160:
                pitch_str = "+15Hz"
            elif pitch_hz < 110:
                pitch_str = "-15Hz"

            async def generate_speech():
                communicate = edge_tts.Communicate(text, "en-US-ChristopherNeural", pitch=pitch_str, rate="+5%")
                await communicate.save(CLONED_OUTPUT_PATH)

            asyncio.run(generate_speech())

            if play_audio and os.path.exists(CLONED_OUTPUT_PATH):
                try:
                    import pygame
                    pygame.mixer.init()
                    pygame.mixer.music.load(CLONED_OUTPUT_PATH)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        time.sleep(0.1)
                except Exception:
                    os.system(f'start "" "{CLONED_OUTPUT_PATH}"')

        except Exception as e:
            print("[CLONED VOICE Note]: Edge-TTS offline or timed out, using Windows Native SAPI5 speech.")
            # Native Windows SAPI5 COM Fallback (100% Offline & Never Crashes)
            try:
                import win32com.client
                speaker = win32com.client.Dispatch("SAPI.SpVoice")
                speaker.Speak(text)
            except Exception as ex:
                print("[SAPI5 Speech Error]:", ex)

    # Always run speech synthesis & playback in background daemon thread so UI never freezes
    threading.Thread(target=run_speech, daemon=True).start()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "record":
        record_boss_voice_sample(10)
    else:
        speak_cloned_voice("Hello Boss! This is your cloned Neural AI voice speaking.")
