"""
Live Weather & Temperature Fetcher for Jarvis AI (jague-AI)
Fetches live local temperature in °C and weather condition using IP Geolocation.
"""

import urllib.request
import json


def get_live_weather():
    """
    Fetches live weather for current location via wttr.in.
    Returns dict with 'temp_c', 'condition', and 'city'.
    """
    data = {
        "temp_c": 32,
        "condition": "CLEAR",
        "city": "LOCAL"
    }

    try:
        url = "https://wttr.in/?format=j1"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            res_data = json.loads(response.read().decode())

            curr = res_data.get('current_condition', [{}])[0]
            temp = curr.get('temp_C', '32')
            desc = curr.get('weatherDesc', [{}])[0].get('value', 'CLEAR').upper()
            area = res_data.get('nearest_area', [{}])[0].get('areaName', [{}])[0].get('value', 'LOCAL').upper()

            # Shorten long condition text for sci-fi dial fit
            if "RAIN" in desc:
                cond_text = "RAIN"
            elif "CLOUD" in desc or "OVERCAST" in desc:
                cond_text = "CLOUDY"
            elif "CLEAR" in desc or "SUN" in desc:
                cond_text = "CLEAR"
            elif "MIST" in desc or "FOG" in desc or "HAZE" in desc:
                cond_text = "HAZE"
            else:
                cond_text = desc.split()[0]

            data["temp_c"] = int(temp)
            data["condition"] = cond_text[:8]
            data["city"] = area[:10]

            print(f"Live Weather Fetched: {temp}°C | {cond_text} ({area})")

    except Exception as e:
        print("Weather Fetch Warning:", e)

    return data


if __name__ == "__main__":
    print("Live Weather Data:", get_live_weather())
