"""
Autonomous Web Research Engine for Jarvis AI (web_research_engine.py)
Scrapes live web search data, synthesizes structured Markdown comparison reports,
and automatically saves them directly into your Secret Vault!
"""

import os
import re
import sys
import time
import json
import datetime
import urllib.parse
import threading
import requests
from bs4 import BeautifulSoup

from ai import ask_ai

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE_DIR, ".jarvis_vault", "confidential")


def ensure_vault_dir():
    os.makedirs(VAULT_DIR, exist_ok=True)


def scrape_web_search(topic, num_results=5):
    """
    Scrapes live web search results from DuckDuckGo HTML endpoint.
    Returns list of {"title": str, "snippet": str, "url": str}
    """
    print(f"[RESEARCH ENGINE] Scraping live web search results for: '{topic}'...")
    encoded_query = urllib.parse.quote(topic)
    url = f"https://html.duckduckgo.com/html/?q={encoded_query}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }

    results = []
    try:
        resp = requests.get(url, headers=headers, timeout=8)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            for result in soup.find_all("div", class_="result"):
                title_elem = result.find("a", class_="result__a")
                snippet_elem = result.find("a", class_="result__snippet")

                if title_elem and snippet_elem:
                    title = title_elem.get_text(strip=True)
                    snippet = snippet_elem.get_text(strip=True)
                    link = title_elem.get("href", "")
                    results.append({"title": title, "snippet": snippet, "url": link})

                if len(results) >= num_results:
                    break
    except Exception as e:
        print("[RESEARCH ENGINE] Web Scrape Note:", e)

    return results


def build_research_prompt(topic, search_results):
    """Constructs prompt for AI with live web search snippets"""
    snippets_text = ""
    for idx, res in enumerate(search_results, 1):
        snippets_text += f"\n[{idx}] {res['title']}\n    Snippet: {res['snippet']}\n"

    prompt = f"""You are Jarvis Autonomous Research Engine.
Generate a comprehensive, professional Markdown research report on the topic: '{topic}'.

Live Web Data Context:
{snippets_text if snippets_text else 'Perform general analytical knowledge synthesis.'}

Format the report strictly using GitHub Flavored Markdown:
1. # [Topic Title]
2. ## 📌 Executive Summary
3. ## 📊 Detailed Comparison Table (Columns: Model/Item | Key Specs/Features | Price / Value | Pros | Cons)
4. ## 💡 Top Recommendations & Analysis
5. ## 🎯 Key Takeaways & Conclusion

Be detailed, accurate, and structured with clean markdown tables and bullet points."""
    return prompt


def run_autonomous_research(topic, speak_status=True):
    """
    Full autonomous research pipeline:
    1. Scrapes live web search data
    2. Synthesizes Markdown report via Ollama / AI
    3. Saves to Secret Vault (.jarvis_vault/confidential/)
    4. Pushes Ntfy phone notification
    5. Speaks out loud confirmation
    """
    ensure_vault_dir()

    if speak_status:
        try:
            from speak import speak
            speak(f"Starting web research on '{topic}', Boss. Gathering live data...")
        except Exception:
            pass

    # 1. Scrape Live Web Search
    results = scrape_web_search(topic, num_results=6)

    # 2. Synthesize via AI
    print(f"[RESEARCH ENGINE] Synthesizing research report with AI...")
    prompt = build_research_prompt(topic, results)
    doc_markdown = ask_ai(prompt)

    if not doc_markdown or len(doc_markdown) < 50:
        doc_markdown = f"# Research Report: {topic}\n\nUnable to fetch detailed analysis. Please retry."

    # 3. Save to Secret Vault
    clean_topic = re.sub(r'[^a-zA-Z0-9_\-]', '_', topic)[:35].strip('_')
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"Research_{clean_topic}_{timestamp}.md"
    file_path = os.path.join(VAULT_DIR, file_name)

    # Append Header Metadata
    final_content = f"""<!--
JARVIS AUTONOMOUS RESEARCH ENGINE REPORT
Topic: {topic}
Date: {datetime.datetime.now().strftime("%A, %d %B %Y | %I:%M %p")}
-->

{doc_markdown}

---
*Generated autonomously by Jarvis Web Research Engine for Secret Vault.*
"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(final_content)

    print(f"[RESEARCH ENGINE] Saved report to Secret Vault: '{file_path}'")

    # 4. Push Phone Notification
    try:
        from iphone_alert import send_push_text
        send_push_text(f"Research Saved: '{file_name}' into Secret Vault!", "Jarvis Research Engine")
    except Exception as e:
        print("[RESEARCH ENGINE] Phone Push Note:", e)

    # 5. Speak Confirmation
    msg = f"Boss, I have completed the web research on '{topic}' and saved the comparison report to your secret vault!"
    if speak_status:
        try:
            from speak import speak
            speak(msg)
        except Exception:
            pass

    return file_path, file_name, msg


if __name__ == "__main__":
    if len(sys.argv) > 1:
        t = " ".join(sys.argv[1:])
    else:
        t = "top 5 laptops under 60k"
    run_autonomous_research(t)
