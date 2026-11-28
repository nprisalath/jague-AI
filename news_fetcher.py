"""
Live RSS News Fetcher for Jarvis AI (jague-AI)
Fetches 10 Top Indian News Headlines (via Times of India / NDTV RSS)
and 10 Top Global World News Headlines (via BBC News RSS).
"""

import urllib.request
import xml.etree.ElementTree as ET
import html
import re


def clean_headline_text(raw_text):
    """Cleans HTML tags, unescapes entities, and replaces non-ASCII quotes for clean TTS reading"""
    if not raw_text:
        return ""

    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', raw_text)
    text = html.unescape(text)

    # Replace special curly quotes and dashes with plain characters
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-")

    # Keep ASCII printable characters only
    text = "".join([c for c in text if ord(c) < 128 or c in "₹"])

    # Remove source suffix like "- Times of India"
    if " - " in text:
        text = text.rsplit(" - ", 1)[0]

    return text.strip()


def get_indian_news(count=10):
    """Fetch top 10 Indian news headlines from Times of India & NDTV RSS feeds"""
    urls = [
        "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
        "https://feeds.feedburner.com/ndtvnews-top-stories",
        "https://economictimes.indiatimes.com/rssfeedstopstories.cms"
    ]

    headlines = []

    for url in urls:
        try:
            req = urllib.request.Request(
                url,
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                xml_data = response.read()
                root = ET.fromstring(xml_data)

                for item in root.findall('.//item'):
                    title_elem = item.find('title')
                    if title_elem is not None and title_elem.text:
                        title = clean_headline_text(title_elem.text)
                        if title and len(title) > 15 and "feed is not available" not in title.lower():
                            if title not in headlines:
                                headlines.append(title)
                            if len(headlines) >= count:
                                break
            if len(headlines) >= count:
                break
        except Exception as e:
            print("Indian News Fetch Warning:", e)

    # Fallback headlines if offline
    if not headlines:
        headlines = [
            "India advances in national AI and technology infrastructure development.",
            "ISRO prepares for next-generation satellite launch mission.",
            "Indian economy shows strong quarterly growth in manufacturing sector.",
            "New renewable energy solar parks inaugurated across multiple states.",
            "National digital highway connectivity project reaches key milestone.",
            "Indian tech startups report increased international venture investment.",
            "New educational initiatives launched for digital skill training nationwide.",
            "Major infrastructure corridor project completed ahead of schedule.",
            "Indian healthcare network expands AI-driven diagnostic coverage.",
            "National sports federation announces new training academy expansion."
        ]

    return headlines[:count]


def get_global_news(count=10):
    """Fetch top 10 Global World news headlines from BBC News & NYT RSS feeds"""
    urls = [
        "http://feeds.bbci.co.uk/news/rss.xml",
        "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml"
    ]

    headlines = []

    for url in urls:
        try:
            req = urllib.request.Request(
                url,
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                xml_data = response.read()
                root = ET.fromstring(xml_data)

                for item in root.findall('.//item'):
                    title_elem = item.find('title')
                    if title_elem is not None and title_elem.text:
                        title = clean_headline_text(title_elem.text)
                        if title and len(title) > 15 and "feed is not available" not in title.lower():
                            if title not in headlines:
                                headlines.append(title)
                            if len(headlines) >= count:
                                break
            if len(headlines) >= count:
                break
        except Exception as e:
            print("Global News Fetch Warning:", e)

    if not headlines:
        headlines = [
            "Global tech summit highlights breakthroughs in quantum computing.",
            "International space station crew successfully completes orbital experiment.",
            "World renewable energy adoption reaches record high percentage.",
            "Global trade alliance announces new agreement on digital commerce.",
            "Scientists report major breakthrough in fusion energy research.",
            "International climate initiative secures new conservation funding.",
            "Global electric vehicle production surpasses annual target metrics.",
            "Deep space telescope transmits high-resolution images of distant galaxies.",
            "Global cybersecurity coalition launches proactive threat defence framework.",
            "New medical research discovers targeted therapeutic treatment pathway."
        ]

    return headlines[:count]


if __name__ == "__main__":
    print("--- TOP 10 INDIAN NEWS ---")
    for i, h in enumerate(get_indian_news(), 1):
        print(f"{i}. {h}")

    print("\n--- TOP 10 GLOBAL NEWS ---")
    for i, h in enumerate(get_global_news(), 1):
        print(f"{i}. {h}")
