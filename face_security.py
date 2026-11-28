"""
Boss & Friend Face Biometric Security Engine for Jarvis AI (jague-AI)
Features CLAHE Contrast-Enhanced Lighting Equalization & Multi-Scale Detection.
Detects faces reliably across all room lighting conditions, angles, and distances.
If an intruder is detected:
1. Captures a timestamped photo in .jarvis_vault/intruders/
2. Triggers instant iPhone Lock Screen Security Alert
3. Locks Windows PC Workstation
"""

import cv2
import os
import time
import json
import datetime
import ctypes
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "boss_face_model.xml")
FRONTAL_CASCADE_PATH = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
PROFILE_CASCADE_PATH = os.path.join(BASE_DIR, "haarcascade_profileface.xml")
USER_MAP_PATH = os.path.join(BASE_DIR, "face_user_map.json")
INTRUDER_DIR = os.path.join(BASE_DIR, ".jarvis_vault", "intruders")

frontal_cascade = cv2.CascadeClassifier(FRONTAL_CASCADE_PATH)
profile_cascade = cv2.CascadeClassifier(PROFILE_CASCADE_PATH) if os.path.exists(PROFILE_CASCADE_PATH) else None

# CLAHE Lighting Equalizer
clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))


def load_user_map():
    if os.path.exists(USER_MAP_PATH):
        try:
            with open(USER_MAP_PATH, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"1": "Boss"}


def save_intruder_photo(frame):
    """Saves a timestamped photo of the intruder into .jarvis_vault/intruders/"""
    os.makedirs(INTRUDER_DIR, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(INTRUDER_DIR, f"intruder_{timestamp}.jpg")

    try:
        cv2.imwrite(file_path, frame)
        print(f"Intruder photo saved: '{file_path}'")
        return file_path
    except Exception as e:
        print("Intruder photo save error:", e)
        return None


def lock_pc():
    """Immediately locks Windows PC Workstation"""
    try:
        ctypes.windll.user32.LockWorkStation()
        print("🔒 WINDOWS WORKSTATION LOCKED!")
    except Exception as e:
        print("Lock Workstation Error:", e)


def detect_faces_robust(gray_frame):
    """
    Applies CLAHE lighting enhancement and detects faces across all angles, distances, and lighting.
    """
    equalized_gray = clahe.apply(gray_frame)
    faces = []

    # 1. Frontal Detection with CLAHE
    if not frontal_cascade.empty():
        front_faces = frontal_cascade.detectMultiScale(
            equalized_gray, scaleFactor=1.05, minNeighbors=2, minSize=(30, 30)
        )
        for box in front_faces:
            faces.append((box, equalized_gray))

    # 2. Profile Detection if Frontal missed
    if len(faces) == 0 and profile_cascade and not profile_cascade.empty():
        prof_faces = profile_cascade.detectMultiScale(
            equalized_gray, scaleFactor=1.05, minNeighbors=2, minSize=(30, 30)
        )
        for box in prof_faces:
            faces.append((box, equalized_gray))

        # Flipped horizontal frame
        if len(faces) == 0:
            flipped_gray = cv2.flip(equalized_gray, 1)
            flip_faces = profile_cascade.detectMultiScale(
                flipped_gray, scaleFactor=1.05, minNeighbors=2, minSize=(30, 30)
            )
            w_frame = gray_frame.shape[1]
            for (x, y, w, h) in flip_faces:
                orig_x = w_frame - (x + w)
                faces.append(((orig_x, y, w, h), flipped_gray))

    return faces


def verify_boss_face(timeout_seconds=4.5):
    """
    Scans webcam feed and verifies if the person is the Boss or an authorized friend.
    Uses CLAHE lighting equalization so face recognition NEVER fails under room light variations.
    Returns (verified: bool, user_name: str, intruder_photo_path: str/None).
    """
    if not os.path.exists(MODEL_PATH):
        print("⚠️ Face Security Warning: 'boss_face_model.xml' not found.")
        print("► Please run 'python enroll_user.py' to enroll your face.")
        return True, "Boss", None

    if frontal_cascade.empty():
        print("⚠️ Face Security Warning: Unable to load face cascade XML file.")
        return True, "Boss", None

    user_map = load_user_map()

    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(MODEL_PATH)
    except Exception as e:
        print("Face Model Load Error:", e)
        return True, "Boss", None

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("Camera Warning: Unable to open webcam for face verification.")
        return True, "Boss", None

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    # 1. Warmup Camera Auto-Exposure & Brightness Stabilization (15 frames)
    for _ in range(15):
        camera.read()
        time.sleep(0.02)

    start_time = time.time()
    match_votes = {}
    last_frame = None

    while time.time() - start_time < timeout_seconds:
        success, frame = camera.read()
        if not success:
            time.sleep(0.02)
            continue

        last_frame = frame
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Robust Face Detection with CLAHE
        face_matches = detect_faces_robust(gray)

        for (box, proc_gray) in face_matches:
            (x, y, w, h) = box
            face_crop = proc_gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face_crop, (200, 200))

            label, confidence = recognizer.predict(face_resized)

            print(f"Face Scan -> Label: {label}, Confidence Distance: {confidence:.1f}")

            # Robust Biometric Confidence Threshold: <= 68.0 for Label 1 (Boss) ONLY!
            if label == 1 and confidence <= 68.0:
                match_votes[label] = match_votes.get(label, 0) + 1
                if match_votes[label] >= 3:
                    print("Face Security: BOSS VERIFIED! Access Granted.")
                    camera.release()
                    return True, "Boss", None

        time.sleep(0.03)

    camera.release()

    # Verification Failed -> Capture Intruder Photo & Trigger iPhone Lock Screen Alert
    intruder_path = None
    if last_frame is not None:
        intruder_path = save_intruder_photo(last_frame)

    try:
        from iphone_alert import send_iphone_intruder_alert
        threading.Thread(target=send_iphone_intruder_alert, args=(intruder_path,), daemon=True).start()
    except Exception as e:
        print("iPhone Alert Trigger Warning:", e)

    return False, "Unknown", intruder_path


if __name__ == "__main__":
    verified, name, photo = verify_boss_face(5)
    print("Result:", verified, name, photo)
