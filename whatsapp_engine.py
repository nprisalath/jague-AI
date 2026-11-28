"""
Hands-Free Voice WhatsApp Communicator Engine for Jarvis AI (jague-AI)
Supports voice-directed WhatsApp texting, contact management (whatsapp_contacts.json),
in-app embedded WhatsApp Web browser window launching, and automated message dispatch.
"""

import os
import json
import urllib.parse
import threading
import time

from speak import speak

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONTACTS_PATH = os.path.join(BASE_DIR, "whatsapp_contacts.json")


def load_whatsapp_contacts():
    """Loads saved contacts map from whatsapp_contacts.json"""
    if os.path.exists(CONTACTS_PATH):
        try:
            with open(CONTACTS_PATH, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"mom": "+919000000001", "rahul": "+919000000002"}


def save_whatsapp_contacts(data):
    """Saves updated contacts map to whatsapp_contacts.json"""
    with open(CONTACTS_PATH, "w") as f:
        json.dump(data, f, indent=2)


def add_whatsapp_contact(name, phone_number):
    """Adds a new contact to whatsapp_contacts.json"""
    contacts = load_whatsapp_contacts()
    clean_name = name.lower().strip()
    contacts[clean_name] = phone_number.strip()
    save_whatsapp_contacts(contacts)
    speak(f"Saved {name.title()} with number {phone_number} to your WhatsApp contacts, Boss.")
    return True, f"Saved contact '{clean_name}': {phone_number}"


def parse_whatsapp_voice_command(command):
    """
    Parses spoken command like:
    - 'send whatsapp message to mom: I am coming home'
    - 'whatsapp to rahul meeting at 5'
    - 'send whatsapp mom I am on my way'
    Returns (contact_name, message_text)
    """
    cmd = command.lower().strip()

    # Clean prefixes
    for prefix in ["send whatsapp message to ", "send whatsapp to ", "whatsapp message to ", "whatsapp to ", "send whatsapp ", "whatsapp "]:
        if cmd.startswith(prefix):
            cmd = cmd[len(prefix):].strip()
            break

    contact_name = ""
    message_text = ""

    if ":" in cmd:
        parts = cmd.split(":", 1)
        contact_name = parts[0].strip()
        message_text = parts[1].strip()
    else:
        # Split first word as contact name, remaining as message text
        words = cmd.split(" ")
        if len(words) >= 2:
            contact_name = words[0].strip()
            message_text = " ".join(words[1:]).strip()

    return contact_name, message_text


def send_whatsapp_voice_msg(command, main_window=None):
    """
    Executes voice WhatsApp message command:
    Finds contact number, opens WhatsApp Web in-app subwindow with pre-populated message,
    speaks confirmation, and sends Ntfy phone notification.
    """
    contact_name, message_text = parse_whatsapp_voice_command(command)

    if not contact_name or not message_text:
        speak("Boss, please specify the contact name and message for WhatsApp.")
        return False, "Missing contact name or message."

    contacts = load_whatsapp_contacts()
    phone = contacts.get(contact_name.lower())

    print(f"[WHATSAPP ENGINE] Target Contact: '{contact_name}' | Phone: '{phone}' | Message: '{message_text}'")

    target_url = ""
    if phone:
        clean_phone = phone.replace("+", "").replace(" ", "").replace("-", "")
        encoded_msg = urllib.parse.quote(message_text)
        target_url = f"https://web.whatsapp.com/send?phone={clean_phone}&text={encoded_msg}"
    else:
        encoded_msg = urllib.parse.quote(message_text)
        target_url = f"https://web.whatsapp.com"

    # Open WhatsApp Web in-app floating subwindow directly on Jarvis Dashboard
    if main_window and hasattr(main_window, 'open_inapp_browser'):
        main_window.open_inapp_browser(target_url, f"WhatsApp - {contact_name.title()}")
    else:
        try:
            import pywhatkit
            if phone:
                def run_pywhatkit():
                    try:
                        pywhatkit.sendwhatmsg_instantly(phone, message_text, wait_time=10, tab_close=False)
                    except Exception as e:
                        print("pywhatkit Error:", e)
                threading.Thread(target=run_pywhatkit, daemon=True).start()
        except Exception:
            pass

    confirm_msg = f"Sending WhatsApp message to {contact_name.title()}: '{message_text}', Boss."
    speak(confirm_msg)

    # Push notification record to phone Ntfy feed
    try:
        from iphone_alert import send_push_text
        send_push_text(f"💬 WhatsApp Sent to {contact_name.title()}: '{message_text}'", "WhatsApp Delivered", "speech_balloon")
    except Exception:
        pass

    return True, confirm_msg


if __name__ == "__main__":
    contacts = load_whatsapp_contacts()
    print("WhatsApp Contacts:", contacts)
    print("Parsed Command Test:", parse_whatsapp_voice_command("send whatsapp message to mom: I will be home in 10 minutes"))
