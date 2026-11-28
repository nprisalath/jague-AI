from listen import listen

# Include the wake word and common Vosk mishearings for "Jarvis"
WAKE_WORDS = [
    "jarvis",
    "hey jarvis",
    "hello jarvis",
    "hi jarvis",
    "service",   # Common Vosk mishearing
    "travis"
]


def wait_for_wake_word():
    print("Waiting for wake word...")
    while True:
        text = listen()

        if not text:
            continue

        text = text.lower().strip()

        # Wake up if ANY wake word is contained in what you said
        if any(wake in text for wake in WAKE_WORDS):
            print("⚡ Wake word detected!")
            return True