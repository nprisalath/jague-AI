"""
Live 24K Gold Price Fetcher & Historical Chart Data Engine for Jarvis AI (jague-AI)
Fetches real-time live market 24K Gold prices and historical chart data for 1D, 1M, 1Y, 5Y in INR (₹) per Tola.
Includes weekend market closure speech greeting.
"""

import urllib.request
import json
import datetime


def get_gold_price():
    """
    Fetches real-time live 24K Gold price data directly from web APIs.
    Returns dict with 1 Gram and 1 Tola prices in INR (₹) and USD ($).
    (1 Tola = 11.6638 grams)
    """
    data = {
        "inr_per_gram": 8450,
        "inr_per_tola": 98560,
        "usd_per_gram": 88.5,
        "usd_per_tola": 1032.2,
        "usd_per_ounce": 2750,
        "is_weekend": False
    }

    # Check if today is Saturday (5) or Sunday (6)
    today_weekday = datetime.datetime.now().weekday()
    data["is_weekend"] = today_weekday in [5, 6]

    try:
        # 1. Fetch Live Spot Gold Price in USD per Troy Ounce (31.1035g)
        gold_url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F"
        req_gold = urllib.request.Request(gold_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req_gold, timeout=5) as resp:
            gold_json = json.loads(resp.read().decode())
            usd_oz = gold_json['chart']['result'][0]['meta']['regularMarketPrice']

        # 2. Fetch Live USD to INR Exchange Rate
        ex_url = "https://open.er-api.com/v6/latest/USD"
        req_ex = urllib.request.Request(ex_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req_ex, timeout=5) as resp:
            ex_json = json.loads(resp.read().decode())
            inr_rate = ex_json.get("rates", {}).get("INR", 83.5)

        # 3. Calculate 1 Gram and 1 Tola (11.6638g) Spot and Retail Rates
        usd_gram = round(usd_oz / 31.1035, 1)
        usd_tola = round(usd_gram * 11.6638, 1)

        # Indian domestic gold includes tariff/duty adjustment (~1.09 factor)
        inr_gram = int((usd_gram * inr_rate) * 1.09)
        inr_tola = int(inr_gram * 11.6638)

        data["usd_per_ounce"] = int(usd_oz)
        data["usd_per_gram"] = usd_gram
        data["usd_per_tola"] = usd_tola
        data["inr_per_gram"] = inr_gram
        data["inr_per_tola"] = inr_tola

    except Exception as e:
        print("Gold Web Fetch Warning:", e)

    return data


def fetch_gold_chart_history(period="1mo"):
    """
    Fetches historical chart data points for 1d, 1mo, 1y, 5y.
    Returns list of tuples: [(date_str, price_inr_tola), ...]
    """
    interval_map = {
        "1d": ("1d", "5m"),
        "1mo": ("1mo", "1d"),
        "1y": ("1y", "1wk"),
        "5y": ("5y", "1mo")
    }

    range_param, interval_param = interval_map.get(period, ("1mo", "1d"))
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range={range_param}&interval={interval_param}"

    points = []
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=6) as resp:
            d = json.loads(resp.read().decode())
            timestamps = d['chart']['result'][0]['timestamp']
            quotes = d['chart']['result'][0]['indicators']['quote'][0]['close']

        # Get current USD/INR rate (~83.5)
        inr_rate = 83.5
        try:
            ex_url = "https://open.er-api.com/v6/latest/USD"
            req_ex = urllib.request.Request(ex_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req_ex, timeout=3) as resp_ex:
                inr_rate = json.loads(resp_ex.read().decode()).get("rates", {}).get("INR", 83.5)
        except Exception:
            pass

        for ts, q in zip(timestamps, quotes):
            if q is not None:
                dt = datetime.datetime.fromtimestamp(ts)
                if period == "1d":
                    label = dt.strftime("%I:%M %p")
                elif period == "5y":
                    label = dt.strftime("%b %Y")
                else:
                    label = dt.strftime("%b %d")

                # Convert USD oz to INR Tola (11.6638g) with duty factor
                usd_gram = q / 31.1035
                inr_tola = int(((usd_gram * inr_rate) * 1.09) * 11.6638)
                points.append((label, inr_tola))

    except Exception as e:
        print("Gold History Fetch Error:", e)

    return points


def format_gold_speech(data):
    """Formats 1 Gram and 1 Tola gold prices for Jarvis voice speech with weekend closure check"""
    inr_gram = data["inr_per_gram"]
    inr_tola = data["inr_per_tola"]
    is_weekend = data.get("is_weekend", False)

    if is_weekend:
        return (
            f"Boss, today the gold market is closed. Up to now, 24 karat gold is {inr_tola:,} Indian Rupees per tola, "
            f"or {inr_gram:,} Rupees per gram. The market will open on Monday. Don't worry Boss, this Monday you will be more profitable than last week!"
        )
    else:
        return (
            f"Boss, the live 24 karat gold price for 1 tola is {inr_tola:,} Indian Rupees, "
            f"and 1 gram is {inr_gram:,} Rupees."
        )


if __name__ == "__main__":
    prices = get_gold_price()
    print("Gold Price Data:", prices)
    print("Speech Summary:", format_gold_speech(prices))
    hist = fetch_gold_chart_history("1mo")
    print(f"Chart Points ({len(hist)}):", hist[:3])
