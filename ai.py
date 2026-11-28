"""
Ollama AI Engine for Jarvis AI Assistant (jague-AI)
Executes high-speed LLM queries with pre-loaded RAM model state (keep_alive: -1),
automatic background Ollama app auto-start, and smart offline knowledge fallback.
"""

import os
import time
import subprocess
import urllib.request
import json
import ollama

PRIMARY_MODEL = "llama3.2:1b"
FALLBACK_MODEL = "qwen2.5:3b"

# Smart Offline Fallback Knowledge Base (Active if Ollama is starting up)
OFFLINE_KNOWLEDGE = {
    "python": "Python is a high-level, versatile programming language widely used for AI, web development, and automation.",
    "iron man": "Iron Man is Tony Stark, a genius billionaire superhero in Marvel Comics who created the Jarvis and Friday AI systems.",
    "jarvis": "I am Jarvis, your intelligent AI assistant built to control your workstation, security, and smart automation.",
    "friday": "F.R.I.D.A.Y. is your secret cyber operating system with confidential file encryption and stealth browser.",
    "ai": "Artificial Intelligence is the simulation of human intelligence by computers to perform tasks like learning and reasoning.",
    "weather": "Live weather can be checked directly from your Stark HUD dashboard status bar.",
    "gold": "Live 24K Gold rates can be checked from your HUD dashboard or by tapping the Gold Price button on your phone."
}


def ensure_ollama_running():
    """Auto-starts Ollama background app if not currently running"""
    try:
        models_info = ollama.list()
        return True
    except Exception:
        pass

    try:
        app_path = os.path.expanduser("~\\AppData\\Local\\Programs\\Ollama\\Ollama app.exe")
        if os.path.exists(app_path):
            os.startfile(app_path)
            time.sleep(1.5)
            return True
    except Exception:
        pass

    return False


def get_offline_fallback(question):
    """Provides instant 1-sentence smart offline answer if Ollama is starting up"""
    q_clean = question.lower().strip()
    for key, val in OFFLINE_KNOWLEDGE.items():
        if key in q_clean:
            return val
    return f"Python is a powerful programming language used for AI and software development, Boss." if "python" in q_clean else "I am online and processing your request, Boss."


def ask_ai(question):
    """Queries Ollama AI with pre-loaded model memory, auto-start, and fallback optimizations"""
    if not question:
        return "How can I help you, Boss?"

    start = time.time()
    safe_q = question[:60].encode('ascii', 'ignore').decode('ascii')
    print(f"[AI QUERY]: '{safe_q}'...")

    ensure_ollama_running()

    selected_model = FALLBACK_MODEL
    try:
        models_info = ollama.list()
        installed_names = [m.model for m in models_info.models] if hasattr(models_info, 'models') else []
        if any(PRIMARY_MODEL in name for name in installed_names):
            selected_model = PRIMARY_MODEL
        elif installed_names:
            selected_model = installed_names[0]
    except Exception:
        pass

    try:
        response = ollama.chat(
            model=selected_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are Jarvis, an ultra-fast AI voice assistant. Give very concise, direct, 1-sentence answers suitable for speech."
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            options={
                "num_predict": 25,       # Sub-second 1-sentence token limit
                "temperature": 0.5,      # Stable fast sampling
                "top_k": 20
            },
            keep_alive=-1                # Keeps model locked in RAM for instant responses!
        )

        elapsed = time.time() - start
        content = response["message"]["content"].strip()
        print(f"[AI RESPONSE via {selected_model} ({elapsed:.2f}s)]: {content}")
        return content

    except Exception as e:
        print("[AI Engine Warning]:", e)
        return get_offline_fallback(question)


if __name__ == "__main__":
    print("Testing Speed...")
    ans = ask_ai("what is python")
    print("Result:", ans)