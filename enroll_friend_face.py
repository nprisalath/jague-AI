"""
Friend Face Biometric Enrollment Tool for Jarvis AI (enroll_friend_face.py)
Enrolls your friend's face (ID: 2, Name: 'Gandu Shasha') into Jarvis Biometric Database!
When your friend sits in front of the camera, Jarvis says: "Welcome Gandu Shasha! Access granted."
When you sit in front of the camera, Jarvis says: "Hello Boss! I am Jarvis. I am now online."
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
FACES_DIR = os.path.join(BASE_DIR, ".jarvis_vault", "face_dataset")

frontal_cascade = cv2.CascadeClassifier(FRONTAL_CASCADE_PATH)
profile_cascade = cv2.CascadeClassifier(PROFILE_CASCADE_PATH) if os.path.exists(PROFILE_CASCADE_PATH) else None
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


def detect_faces_robust(gray_frame):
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


def enroll_friend(friend_name="Gandu Shasha", user_id=2):
    os.makedirs(FACES_DIR, exist_ok=True)

    print("=" * 60)
    print(f"⚡ ENROLLING FRIEND FACE: {friend_name.upper()} (ID: {user_id})")
    print("=" * 60)
    print("► Please ask your friend to sit in front of the camera.")
    print("► 40 snapshots will be captured across different angles.")
    print("Press ENTER in console or 'c' on video feed to start...")
    input("Press Enter to start face scan...")

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("✕ Error: Could not open webcam.")
        return False

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    count = 0
    target_count = 40
    user_folder = os.path.join(FACES_DIR, f"user_{user_id}")
    os.makedirs(user_folder, exist_ok=True)

    poses = [
        ("LOOK DIRECTLY AT CAMERA", 10),
        ("TURN HEAD SLIGHTLY LEFT", 10),
        ("TURN HEAD SLIGHTLY RIGHT", 10),
        ("TILT HEAD SLIGHTLY UP/DOWN", 10)
    ]

    pose_idx = 0
    pose_name, pose_target = poses[pose_idx]
    pose_captured = 0

    while count < target_count:
        ret, frame = camera.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        face_matches = detect_faces_robust(gray)

        display_frame = frame.copy()

        cv2.putText(display_frame, f"ENROLLING: {friend_name.upper()}", (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 240, 255), 2)
        cv2.putText(display_frame, f"POSE: {pose_name}", (20, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 102), 2)
        cv2.putText(display_frame, f"Captured: {count}/{target_count}", (20, 95),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        if len(face_matches) > 0:
            box, proc_gray = face_matches[0]
            (x, y, w, h) = box

            cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 102), 2)

            face_crop = proc_gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face_crop, (200, 200))

            count += 1
            pose_captured += 1

            img_path = os.path.join(user_folder, f"face_{user_id}_{count}.jpg")
            cv2.imwrite(img_path, face_resized)
            print(f"Saved snapshot {count}/{target_count} ({pose_name})")

            if pose_captured >= pose_target and pose_idx < len(poses) - 1:
                pose_idx += 1
                pose_name, pose_target = poses[pose_idx]
                pose_captured = 0
                time.sleep(0.5)

            time.sleep(0.12)
        else:
            cv2.putText(display_frame, "No Face Detected! Look at camera...", (20, 130),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        cv2.imshow("JARVIS FACE ENROLLMENT - FRIEND SCAN", display_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Enrollment cancelled.")
            break

    camera.release()
    cv2.destroyAllWindows()

    if count >= target_count:
        print("\n✔ Face Snapshots Captured! Training Biometric LBPH Model...")

        # Train combined model (Boss + Friend)
        train_combined_model()

        user_map = load_user_map()
        user_map[str(user_id)] = friend_name
        save_user_map(user_map)

        print("=" * 60)
        print(f"🎉 FRIEND FACE ENROLLED SUCCESSFULLY: {friend_name}!")
        print("When your friend logs in, Jarvis will say: 'Welcome Gandu Shasha! Access granted.'")
        print("=" * 60)
        try:
            from speak import speak
            speak(f"Friend {friend_name} enrolled successfully in biometric security database, Boss.")
        except Exception:
            pass
        return True

    return False


def train_combined_model():
    """Trains LBPHFaceRecognizer on all enrolled face folders (Boss + Friend)"""
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    face_samples = []
    ids = []

    if not os.path.exists(FACES_DIR):
        return

    for folder_name in os.listdir(FACES_DIR):
        if folder_name.startswith("user_"):
            try:
                user_id = int(folder_name.split("_")[1])
            except Exception:
                continue

            user_dir = os.path.join(FACES_DIR, folder_name)
            for fname in os.listdir(user_dir):
                if fname.endswith(".jpg"):
                    fpath = os.path.join(user_dir, fname)
                    img = cv2.imread(fpath, cv2.IMREAD_GRAYSCALE)
                    if img is not None:
                        face_samples.append(img)
                        ids.append(user_id)

    if face_samples and ids:
        recognizer.train(face_samples, np.array(ids))
        recognizer.write(MODEL_PATH)
        print(f"✔ Biometric LBPH Model retrained with {len(face_samples)} face samples across {len(set(ids))} user IDs.")


if __name__ == "__main__":
    enroll_friend("Gandu Shasha", 2)
