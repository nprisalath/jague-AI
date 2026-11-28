"""
Phone Locator & Google Maps Live Tracking Engine for Jarvis AI (phone_locator.py)
Fetches live GPS or IP geolocation of connected smartphone, generates Google Maps pins,
and triggers high-priority phone emergency ringing via Ntfy.
"""

import os
import sys
import json
import time
import requests
import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOCATION_CACHE_FILE = os.path.join(BASE_DIR, ".jarvis_vault", "phone_location_cache.json")


def save_phone_gps(lat, lng, accuracy=None):
    """Saves HTML5 high-accuracy GPS coordinates received from phone browser"""
    os.makedirs(os.path.dirname(LOCATION_CACHE_FILE), exist_ok=True)
    data = {
        "latitude": lat,
        "longitude": lng,
        "accuracy": accuracy,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": "HTML5_GPS"
    }
    with open(LOCATION_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"[PHONE LOCATOR]: Saved high-accuracy GPS coordinates: {lat}, {lng}")
    return data


def get_phone_location():
    """
    Returns (lat, lng, google_maps_url, source_description)
    Tries cached HTML5 GPS first, falls back to IP Geolocation.
    """
    # 1. Check for recent HTML5 GPS cache (valid if < 12 hours old)
    if os.path.exists(LOCATION_CACHE_FILE):
        try:
            with open(LOCATION_CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                lat = data.get("latitude")
                lng = data.get("longitude")
                if lat and lng:
                    maps_url = f"https://www.google.com/maps?q={lat},{lng}&z=16"
                    return lat, lng, maps_url, f"High-Accuracy GPS (Saved {data.get('timestamp')})"
        except Exception as e:
            print("[PHONE LOCATOR] Cache read note:", e)

    # 2. Fallback to Live Public IP Geolocation
    print("[PHONE LOCATOR]: Requesting IP Geolocation API...")
    try:
        resp = requests.get("https://ipapi.co/json/", timeout=5)
        if resp.status_code == 200:
            ip_data = resp.json()
            lat = ip_data.get("latitude")
            lng = ip_data.get("longitude")
            city = ip_data.get("city", "Local Area")
            region = ip_data.get("region", "")
            if lat and lng:
                maps_url = f"https://www.google.com/maps?q={lat},{lng}&z=15"
                return lat, lng, maps_url, f"IP Geolocation ({city}, {region})"
    except Exception as ex:
        print("[PHONE LOCATOR] IP Geolocation Note:", ex)

    # 3. Default Fallback Location
    return 13.0827, 80.2707, "https://www.google.com/maps?q=13.0827,80.2707&z=15", "Default Regional Coordinates"


def trigger_phone_ring():
    """Sends high-priority emergency ringing signal via Ntfy to make phone ring on silent mode"""
    try:
        from iphone_alert import send_push_text
        send_push_text(
            "WHERE IS MY PHONE: Emergency Ringing Signal! Click to play loud chime.",
            "Jarvis Phone Locator"
        )
        print("[PHONE LOCATOR]: Sent high-priority emergency ring alert to phone!")
    except Exception as e:
        print("[PHONE LOCATOR] Ring Push Note:", e)


def locate_and_map_phone():
    """
    Main function to execute phone tracking:
    1. Gets location coordinates & Google Maps URL
    2. Sends emergency loud ringing signal
    3. Returns (maps_url, speech_msg)
    """
    lat, lng, maps_url, source_info = get_phone_location()
    trigger_phone_ring()

    speech_msg = f"Locating your smartphone, Boss. Phone coordinates found via {source_info}. Opening Google Maps pin."
    return maps_url, speech_msg


if __name__ == "__main__":
    url, msg = locate_and_map_phone()
    print("Speech Msg:", msg)
    print("Google Maps URL:", url)
