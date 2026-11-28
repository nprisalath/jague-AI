import cv2
import ctypes
import threading
import math
import time
import pyautogui

from cvzone.HandTrackingModule import HandDetector

# -----------------------------
# Set High-DPI Awareness for Windows
# (Fixes cursor getting stuck/blocked outside VS Code on scaled displays)
# -----------------------------
try:
    # Only set if not already set by Qt/PySide6
    if hasattr(ctypes.windll.shcore, 'GetProcessDpiAwareness'):
        awareness = ctypes.c_int()
        ctypes.windll.shcore.GetProcessDpiAwareness(0, ctypes.byref(awareness))
        if awareness.value == 0:  # Unaware
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

# -----------------------------
# Global Variables
# -----------------------------

running = False
camera = None

# Get system screen width and height directly via Windows User32 API
user32 = ctypes.windll.user32
screen_w = user32.GetSystemMetrics(0)
screen_h = user32.GetSystemMetrics(1)

detector = HandDetector(
    detectionCon=0.8,
    maxHands=1
)

pyautogui.FAILSAFE = False

# Smooth Cursor
smoothening = 5

prev_x, prev_y = 0, 0
curr_x, curr_y = 0, 0

# Cooldown timers to prevent multi-click spamming
last_left_click = 0
last_right_click = 0
click_cooldown = 0.35  # seconds between clicks


# -----------------------------
# OS-Level Mouse Controller (Windows Win32 API)
# -----------------------------

def win_move(x, y):
    user32.SetCursorPos(int(x), int(y))

def win_left_click():
    user32.mouse_event(0x0002, 0, 0, 0, 0) # MOUSEEVENTF_LEFTDOWN
    user32.mouse_event(0x0004, 0, 0, 0, 0) # MOUSEEVENTF_LEFTUP

def win_right_click():
    user32.mouse_event(0x0008, 0, 0, 0, 0) # MOUSEEVENTF_RIGHTDOWN
    user32.mouse_event(0x0010, 0, 0, 0, 0) # MOUSEEVENTF_RIGHTUP

def win_scroll(amount):
    user32.mouse_event(0x0800, 0, 0, int(amount), 0) # MOUSEEVENTF_WHEEL


# -----------------------------
# Start / Stop Control
# -----------------------------

def start_mouse():
    global running
    if running:
        return
    running = True
    threading.Thread(target=run_mouse, daemon=True).start()


def stop_mouse():
    global running
    running = False


# -----------------------------
# Main Loop Function
# -----------------------------

def run_mouse():
    global running, camera
    global prev_x, prev_y, curr_x, curr_y
    global last_left_click, last_right_click

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("Camera Error: Unable to open webcam.")
        running = False
        return

    camera.set(3, 640)
    camera.set(4, 480)

    frame_margin = 80

    while running:
        success, img = camera.read()
        if not success:
            time.sleep(0.01)
            continue

        img = cv2.flip(img, 1)
        hands, img = detector.findHands(img, draw=False)

        if hands:
            hand = hands[0]
            lm = hand["lmList"]
            fingers = detector.fingersUp(hand)

            # Landmarks:
            # 4: Thumb Tip | 8: Index Tip | 12: Middle Tip
            x0, y0 = lm[4][0], lm[4][1]   # Thumb
            x1, y1 = lm[8][0], lm[8][1]   # Index
            x2, y2 = lm[12][0], lm[12][1] # Middle

            # Convert Camera → Screen coordinates
            mouse_x = int((x1 - frame_margin) * screen_w / (640 - 2 * frame_margin))
            mouse_y = int((y1 - frame_margin) * screen_h / (480 - 2 * frame_margin))

            # Limit Area to screen boundaries
            mouse_x = max(0, min(screen_w, mouse_x))
            mouse_y = max(0, min(screen_h, mouse_y))

            # Smooth Cursor
            curr_x = prev_x + (mouse_x - prev_x) / smoothening
            curr_y = prev_y + (mouse_y - prev_y) / smoothening

            # -------------------------------------------------------------
            # 1. CURSOR MOVEMENT (Index finger UP, Middle finger DOWN)
            # -------------------------------------------------------------
            if fingers[1] == 1 and fingers[2] == 0:
                win_move(curr_x, curr_y)

            # -------------------------------------------------------------
            # 2. LEFT CLICK (Index Tip + Thumb Tip Pinch)
            # -------------------------------------------------------------
            left_dist = math.hypot(x1 - x0, y1 - y0)
            if left_dist < 30:
                curr_time = time.time()
                if curr_time - last_left_click > click_cooldown:
                    win_left_click()
                    last_left_click = curr_time

            # -------------------------------------------------------------
            # 3. RIGHT CLICK (Middle Tip + Thumb Tip Pinch)
            # -------------------------------------------------------------
            right_dist = math.hypot(x2 - x0, y2 - y0)
            if right_dist < 30:
                curr_time = time.time()
                if curr_time - last_right_click > click_cooldown:
                    win_right_click()
                    last_right_click = curr_time

            # -------------------------------------------------------------
            # 4. SCROLLING (Both Index and Middle fingers UP)
            # -------------------------------------------------------------
            if fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0:
                y_diff = prev_y - curr_y
                if abs(y_diff) > 8:
                    win_scroll(y_diff * 15)

            prev_x = curr_x
            prev_y = curr_y

        time.sleep(0.005)

    camera.release()


if __name__ == "__main__":
    start_mouse()
    print("Hand mouse running... Press Enter to stop.")
    input()
    stop_mouse()