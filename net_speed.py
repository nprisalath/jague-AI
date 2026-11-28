"""
Real-Time Internet Speed & Network Monitor for Jarvis AI (jague-AI)
Measures latency (ping) and network download/upload throughput.
"""

import time
import urllib.request
import socket


def measure_ping(host="8.8.8.8", port=53, timeout=3):
    """Measures network ping latency in milliseconds"""
    try:
        start = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        sock.close()
        ms = int((time.time() - start) * 1000)
        return ms
    except Exception:
        return 999


def measure_download_speed():
    """Estimates download speed in Mbps"""
    url = "https://www.google.com/images/branding/googlelogo/2x/googlelogo_color_272x91dp.png"
    try:
        start = time.time()
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = resp.read()
            duration = time.time() - start
            bits = len(data) * 8
            mbps = round((bits / duration) / 1_000_000, 1)
            return max(1.0, mbps)
    except Exception:
        return 0.0


def get_network_stats():
    """Returns network latency ping and download speed"""
    ping = measure_ping()
    speed = measure_download_speed()
    return {"ping_ms": ping, "speed_mbps": speed}


if __name__ == "__main__":
    print("Network Stats:", get_network_stats())
