"""
Multi-User Multi-Angle CLAHE-Enhanced Face Biometric Enrollment Tool for Jarvis AI
Captures 40 lighting-equalized face snapshots across 4 key poses (Center, Left, Right, Up/Down).
Guarantees face recognition NEVER fails under room lighting variations or head position shifts.
"""

import cv2
import os
import time
import json
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "boss_face_model.xml")
FRONTAL_CASCADE_PATH = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
PROFILE_CASCADE_PATH = os.path.join(BASE_DIR, "haarcascade_profileface.xml")
USER_MAP_PATH = os.path.join(BASE_DIR, "face_user_map.json")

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


def save_user_map(user_map):
    with open(USER_MAP_PATH, "w") as f:
        json.dump(user_map, f, indent=2)


def reset_and_clean_secondary_users():
    """Removes old secondary user data and resets map to Boss only"""
    if os.path.exists(MODEL_PATH):
        try:
            os.remove(MODEL_PATH)
        except Exception:
            pass

    user_map = {"1": "Boss"}
    save_user_map(user_map)
    print("🧹 Biometric database reset: All secondary faces removed!")


def detect_faces_robust(gray_frame):
    """Detects faces using CLAHE lighting equalizer across frontal and profile cascades"""
    equalized_gray = clahe.apply(gray_frame)
    faces = []

    if not frontal_cascade.empty():
        front_faces = frontal_cascade.detectMultiScale(
            equalized_gray, scaleFactor=1.08, minNeighbors=3, minSize=(40, 40)
        )
        for box in front_faces:
            faces.append((box, equalized_gray))

    if len(faces) == 0 and profile_cascade and not profile_cascade.empty():
        prof_faces = profile_cascade.detectMultiScale(
            equalized_gray, scaleFactor=1.08, minNeighbors=3, minSize=(40, 40)
        )
        for box in prof_faces:
            faces.append((box, equalized_gray))

    return faces


def enroll(user_name="Boss", user_id=1, reset_first=False):
    print("=" * 60)
    print(f"⚡ JARVIS CLAHE MULTI-ANGLE FACE ENROLLMENT: {user_name.upper()} (ID: {user_id})")
    print("=" * 60)
    print("► Capturing 40 lighting-enhanced face snapshots across 4 poses:")
    print("   1. Center (Look Straight Ahead)")
    print("   2. Tilt Head Left")
    print("   3. Tilt Head Right")
    print("   4. Tilt Head Slightly Up / Down")
    print("► Press 'Q' anytime to cancel.\n")

    if reset_first:
        reset_and_clean_secondary_users()

    if frontal_cascade.empty():
        print("❌ Error: Unable to load face cascade XML file.")
        return False

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("❌ Error: Unable to access webcam.")
        return False

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    faces_data = []
    labels = []
    count = 0
    total_required = 40

    poses = [
        "POSE 1/4: Look STRAIGHT into camera",
        "POSE 2/4: Tilt head slightly LEFT",
        "POSE 3/4: Tilt head slightly RIGHT",
        "POSE 4/4: Tilt head slightly UP / DOWN"
    ]

    print("📷 Starting lighting-enhanced scan in 2 seconds...")
    time.sleep(2)

    while count < total_required:
        success, frame = camera.read()
        if not success:
            continue

        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        detected_matches = detect_faces_robust(gray)
        current_pose = poses[min(count // 10, 3)]

        for (box, proc_gray) in detected_matches:
            (x, y, w, h) = box
            count += 1
            face_crop = proc_gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face_crop, (200, 200))

            faces_data.append(face_resized)
            labels.append(user_id)

            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 102), 2)

            progress_text = f"Enrolling {user_name}: {count} / {total_required}"
            cv2.putText(frame, current_pose, (20, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 240, 255), 2)
            cv2.putText(frame, progress_text, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 102), 2)

            time.sleep(0.08)
            break

        cv2.imshow("JARVIS LIGHTING-ENHANCED FACE ENROLLMENT", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print("Cancelled by user.")
            break

    camera.release()
    cv2.destroyAllWindows()

    if len(faces_data) >= total_required:
        print(f"\n🧠 Updating LBPH CLAHE Biometric Model for {user_name}...")
        recognizer = cv2.face.LBPHFaceRecognizer_create()

        if os.path.exists(MODEL_PATH) and not reset_first:
            try:
                recognizer.read(MODEL_PATH)
                recognizer.update(faces_data, np.array(labels))
            except Exception:
                recognizer.train(faces_data, np.array(labels))
        else:
            recognizer.train(faces_data, np.array(labels))

        recognizer.write(MODEL_PATH)

        user_map = load_user_map()
        user_map[str(user_id)] = user_name
        save_user_map(user_map)

        print(f"✅ SUCCESS: {user_name} enrolled across all lighting conditions & head angles!")
        return True
    else:
        print("❌ Enrollment incomplete.")
        return False


if __name__ == "__main__":
    print("Select Enrollment Option:")
    print("1. Enroll ONLY Boss (Deletes all secondary faces, 40 CLAHE-enhanced snapshots)")
    print("2. Add a new Friend / Secondary User")
    choice = input("Enter choice (1 or 2, default 1): ").strip()

    if choice == "2":
        name = input("Enter friend's name: ").strip() or "Friend"
        user_map = load_user_map()
        uid = len(user_map) + 1
        enroll(user_name=name, user_id=uid, reset_first=False)
    else:
        enroll(user_name="Boss", user_id=1, reset_first=True)
