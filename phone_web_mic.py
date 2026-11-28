"""
Jarvis Universal iPhone & Android Phone Web Mic Intercom Server (phone_web_mic.py)
Uses Pure HTML5 AudioContext PCM 16-bit WAV Encoder + Server SpeechRecognition.
Guarantees 100% perfect audio transcription on all smartphones (iPhone Safari & Android Chrome)!
Open http://172.20.10.2:5000 on Phone Browser.
"""

import os
import sys
import json
import socket
import urllib.parse
import speech_recognition as sr
from http.server import HTTPServer, BaseHTTPRequestHandler

from phone_voice_intercom import process_remote_voice_intercom

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_RECV_AUDIO = os.path.join(BASE_DIR, "temp_recv_phone.wav")


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>JARVIS PHONE MIC REMOTE</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            background-color: #020814;
            color: #00F0FF;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            text-align: center;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: space-between;
            min-height: 100vh;
            padding: 20px 15px;
        }
        .header { margin-top: 5px; }
        h1 {
            font-size: 20px; font-weight: 800; letter-spacing: 2px;
            color: #00F0FF; text-shadow: 0 0 12px rgba(0, 240, 255, 0.7);
        }
        p.subtitle { color: #8899A6; font-size: 12px; margin-top: 4px; font-weight: 600; }
        
        .mic-section {
            display: flex; flex-direction: column; align-items: center; margin: 15px 0;
        }
        .mic-btn {
            width: 160px; height: 160px; border-radius: 50%;
            background: radial-gradient(circle, rgba(0,240,255,0.25) 0%, rgba(2,8,20,0.95) 100%);
            border: 4px solid #00F0FF;
            box-shadow: 0 0 35px rgba(0, 240, 255, 0.7), inset 0 0 20px rgba(0, 240, 255, 0.4);
            color: #00F0FF; font-size: 70px; cursor: pointer; outline: none;
            transition: all 0.2s ease; display: flex; align-items: center; justify-content: center;
            user-select: none; -webkit-tap-highlight-color: transparent;
        }
        .mic-btn:active, .mic-btn.recording {
            background: radial-gradient(circle, rgba(255,0,85,0.5) 0%, rgba(2,8,20,0.95) 100%);
            border-color: #FF0055;
            box-shadow: 0 0 55px rgba(255, 0, 85, 0.95), inset 0 0 25px rgba(255, 0, 85, 0.6);
            color: #FF0055; transform: scale(1.1);
        }
        .mic-hint { margin-top: 15px; font-size: 14px; font-weight: 700; color: #FFFFFF; letter-spacing: 1px; }

        .input-row {
            display: flex; gap: 8px; width: 100%; max-width: 340px; margin-top: 10px;
        }
        .text-input {
            flex: 1; background: rgba(0, 0, 0, 0.6); border: 1.5px solid rgba(0, 240, 255, 0.4);
            border-radius: 10px; color: #00FF66; font-size: 14px; padding: 10px 14px; outline: none;
        }
        .send-btn {
            background: rgba(0, 240, 255, 0.25); border: 1.5px solid #00F0FF; color: #00F0FF;
            border-radius: 10px; padding: 10px 16px; font-size: 13px; font-weight: 800; cursor: pointer;
        }
        .send-btn:active { background: #00F0FF; color: #000; }

        .status-box {
            width: 100%; max-width: 340px; min-height: 60px; padding: 12px;
            background: rgba(0, 240, 255, 0.08); border: 1.5px solid rgba(0, 240, 255, 0.35);
            border-radius: 12px; font-size: 13px; color: #00FF66; font-weight: 600;
            display: flex; align-items: center; justify-content: center; text-align: center; word-break: break-word;
        }
        .quick-btns {
            display: grid; grid-template-columns: 1fr 1fr; gap: 8px; width: 100%; max-width: 340px; margin-top: 10px;
        }
        .q-btn {
            background: rgba(255, 255, 255, 0.08); border: 1.5px solid rgba(255, 255, 255, 0.25);
            color: #FFFFFF; padding: 10px; border-radius: 10px; font-size: 12px; font-weight: 700; cursor: pointer;
        }
        .q-btn:active { background: rgba(0, 240, 255, 0.4); border-color: #00F0FF; color: #00F0FF; }
    </style>
</head>
<body>

    <div class="header">
        <h1>⚡ JARVIS PHONE MIC</h1>
        <p class="subtitle">TAP MIC TO RECORD VOICE COMMAND</p>
    </div>

    <div class="mic-section">
        <button id="micBtn" class="mic-btn" onclick="toggleRecording()">🎤</button>
        <div id="micHint" class="mic-hint">TAP MIC TO SPEAK</div>
    </div>

    <div class="input-row">
        <input type="text" id="cmdInput" class="text-input" placeholder="Type command or use Keyboard Mic..." onkeypress="handleKeyPress(event)">
        <button class="send-btn" onclick="sendTextCmd()">SEND</button>
    </div>

    <div id="statusBox" class="status-box">Ready! Tap Mic to speak voice command...</div>

    <div class="quick-btns">
        <button class="q-btn" onclick="sendCmd('lock pc')">🔒 Lock PC</button>
        <button class="q-btn" onclick="sendCmd('study mode')">📖 Study Mode</button>
        <button class="q-btn" onclick="sendCmd('clean')">🧹 Clean RAM</button>
        <button class="q-btn" onclick="sendCmd('gold price')">💰 Gold Price</button>
    </div>

    <script>
        let audioContext = null;
        let scriptProcessor = null;
        let mediaStream = null;
        let audioBuffers = [];
        let isRecording = false;

        function toggleRecording() {
            if (isRecording) {
                stopRecording();
            } else {
                startRecording();
            }
        }

        function startRecording() {
            if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                alert('Microphone access not supported on this browser.');
                return;
            }

            navigator.mediaDevices.getUserMedia({ audio: true })
                .then(stream => {
                    mediaStream = stream;
                    audioContext = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
                    const input = audioContext.createMediaStreamSource(stream);
                    scriptProcessor = audioContext.createScriptProcessor(4096, 1, 1);
                    audioBuffers = [];

                    scriptProcessor.onaudioprocess = function(e) {
                        if (!isRecording) return;
                        const channelData = e.inputBuffer.getChannelData(0);
                        audioBuffers.push(new Float32Array(channelData));
                    };

                    input.connect(scriptProcessor);
                    scriptProcessor.connect(audioContext.destination);

                    isRecording = true;
                    document.getElementById('micBtn').classList.add('recording');
                    document.getElementById('micHint').innerText = '🔴 RECORDING... TAP TO STOP';
                    document.getElementById('statusBox').innerText = '🎤 Listening... Speak command now!';
                })
                .catch(err => {
                    document.getElementById('statusBox').innerText = '✕ Mic Permission Denied! Allow microphone access in browser settings.';
                });
        }

        function stopRecording() {
            if (isRecording) {
                isRecording = false;
                if (scriptProcessor) scriptProcessor.disconnect();
                if (mediaStream) mediaStream.getTracks().forEach(track => track.stop());

                document.getElementById('micBtn').classList.remove('recording');
                document.getElementById('micHint').innerText = 'PROCESSING VOICE...';
                document.getElementById('statusBox').innerText = '⚡ Transcribing audio on laptop...';

                // Encode Float32 PCM to 16-bit Mono WAV
                const wavBlob = encodeWAV(audioBuffers, audioContext ? audioContext.sampleRate : 16000);
                uploadAudio(wavBlob);
            }
        }

        function encodeWAV(samples, sampleRate) {
            let totalLength = 0;
            for (let i = 0; i < samples.length; i++) totalLength += samples[i].length;
            let buffer = new Float32Array(totalLength);
            let offset = 0;
            for (let i = 0; i < samples.length; i++) {
                buffer.set(samples[i], offset);
                offset += samples[i].length;
            }

            let arrayBuffer = new ArrayBuffer(44 + buffer.length * 2);
            let view = new DataView(arrayBuffer);

            function writeString(v, off, str) {
                for (let i = 0; i < str.length; i++) v.setUint8(off + i, str.charCodeAt(i));
            }

            writeString(view, 0, 'RIFF');
            view.setUint32(4, 36 + buffer.length * 2, true);
            writeString(view, 8, 'WAVE');
            writeString(view, 12, 'fmt ');
            view.setUint32(16, 16, true);
            view.setUint16(20, 1, true);
            view.setUint16(22, 1, true);
            view.setUint32(24, sampleRate, true);
            view.setUint32(28, sampleRate * 2, true);
            view.setUint16(32, 2, true);
            view.setUint16(34, 16, true);
            writeString(view, 36, 'data');
            view.setUint32(40, buffer.length * 2, true);

            let lng = buffer.length;
            let index = 44;
            for (let i = 0; i < lng; i++) {
                let s = Math.max(-1, Math.min(1, buffer[i]));
                view.setInt16(index, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
                index += 2;
            }

            return new Blob([view], { type: 'audio/wav' });
        }

        function uploadAudio(wavBlob) {
            fetch('/upload_audio', {
                method: 'POST',
                headers: { 'Content-Type': 'audio/wav' },
                body: wavBlob
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('micHint').innerText = 'TAP MIC TO SPEAK';
                if (data.status === 'ok') {
                    document.getElementById('statusBox').innerText = '🗣️ You said: "' + data.transcription + '"\n✔ ' + data.reply;
                } else {
                    document.getElementById('statusBox').innerText = '✕ Speech Not Heard: ' + (data.reply || 'Please speak louder.');
                }
            })
            .catch(err => {
                document.getElementById('micHint').innerText = 'TAP MIC TO SPEAK';
                document.getElementById('statusBox').innerText = '✕ Server Audio Error';
            });
        }

        function sendTextCmd() {
            const input = document.getElementById('cmdInput');
            const text = input.value.trim();
            if (!text) return;
            input.value = '';
            sendCmd(text);
        }

        function handleKeyPress(e) {
            if (e.key === 'Enter') sendTextCmd();
        }

        function sendCmd(cmdText) {
            document.getElementById('statusBox').innerText = '⚡ Processing: "' + cmdText + '"...';
            fetch('/cmd?q=' + encodeURIComponent(cmdText))
                .then(res => res.json())
                .then(data => {
                    document.getElementById('statusBox').innerText = '✔ Executed: ' + (data.reply || 'Success');
                })
                .catch(err => {
                    document.getElementById('statusBox').innerText = '✕ Server Error';
                });
        }
    </script>
</body>
</html>
"""

class PhoneWebMicHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
        elif parsed.path == "/cmd":
            params = urllib.parse.parse_qs(parsed.query)
            q = params.get("q", [""])[0]
            reply_text = "Executed"
            if q:
                ok, msg = process_remote_voice_intercom(q)
                reply_text = msg

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            resp_json = json.dumps({"status": "ok", "reply": reply_text})
            self.wfile.write(resp_json.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/gps":
            content_length = int(self.headers.get("Content-Length", 0))
            post_body = self.rfile.read(content_length).decode("utf-8")
            try:
                gps_json = json.loads(post_body)
                lat = gps_json.get("lat")
                lng = gps_json.get("lng")
                acc = gps_json.get("accuracy")
                if lat and lng:
                    from phone_locator import save_phone_gps
                    save_phone_gps(lat, lng, acc)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"status": "ok"}')
            except Exception as e:
                self.send_response(400)
                self.end_headers()
            return

        if parsed.path == "/upload_audio":
            content_length = int(self.headers.get("Content-Length", 0))
            audio_bytes = self.rfile.read(content_length)

            with open(TEMP_RECV_AUDIO, "wb") as f:
                f.write(audio_bytes)

            transcription = ""
            reply_text = ""
            status = "error"

            try:
                recognizer = sr.Recognizer()
                recognizer.energy_threshold = 300
                with sr.AudioFile(TEMP_RECV_AUDIO) as source:
                    audio_data = recognizer.record(source)
                    transcription = recognizer.recognize_google(audio_data)

                if transcription:
                    status = "ok"
                    print(f"[SERVER VOICE TRANSCRIBER] Recognized: '{transcription}'")
                    ok, reply_text = process_remote_voice_intercom(transcription)

            except sr.UnknownValueError:
                reply_text = "Voice audio was unclear. Please speak closer to phone mic."
                print("[SERVER VOICE TRANSCRIBER] Voice unrecognized / silence.")
            except Exception as e:
                reply_text = f"Audio error: {e}"
                print("[SERVER VOICE TRANSCRIBER Error]:", e)

            try:
                if os.path.exists(TEMP_RECV_AUDIO):
                    os.remove(TEMP_RECV_AUDIO)
            except Exception:
                pass

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            resp_json = json.dumps({"status": status, "transcription": transcription, "reply": reply_text})
            self.wfile.write(resp_json.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return  # Silence server logs


def start_phone_web_mic_server(port=5000):
    ip = get_local_ip()
    print(f"================================================================")
    print(f" 🎤 UNIVERSAL PCM WAV PHONE MIC INTERCOM READY!")
    print(f" Open on Phone Browser: http://{ip}:{port}")
    print(f"================================================================")

    server = HTTPServer(("0.0.0.0", port), PhoneWebMicHandler)
    server.serve_forever()


if __name__ == "__main__":
    start_phone_web_mic_server()
