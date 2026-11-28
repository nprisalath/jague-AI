import os
import datetime
import pyautogui


def take_screenshot():

    try:

        base_dir = os.path.dirname(os.path.abspath(__file__))

        screenshot_folder = os.path.join(base_dir, "Screenshots")

        os.makedirs(screenshot_folder, exist_ok=True)

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

        filename = f"Screenshot_{timestamp}.png"

        filepath = os.path.join(screenshot_folder, filename)

        screenshot = pyautogui.screenshot()

        screenshot.save(filepath)

        return f"Screenshot saved successfully, Boss."

    except Exception as e:

        print(e)

        return "Sorry Boss. I couldn't take the screenshot."