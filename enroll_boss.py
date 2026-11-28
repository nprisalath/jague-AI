"""
Boss Face Biometric Enrollment Tool for Jarvis AI (jague-AI)
Captures 30 facial feature snapshots of the Boss and trains an LBPH Face Recognizer model (boss_face_model.xml).
"""

import cv2
import os
import time
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "boss_face_model.xml")
CASCADE_PATH = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")

face_cascade = cv2.CascadeClassifier(CASCADE_PATH)


def enroll():
    print("=" * 60)
    print("⚡ JARVIS BOSS FACE BIOMETRIC ENROLLMENT")
    print("=" * 60)
    print("► Please sit in front of your camera.")
    print("► Turn your head slowly (center, slightly left, slightly right).")
    print("► Press 'Q' anytime to cancel.\n")

    if face_cascade.empty():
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
    total_required = 30

    print("📷 Starting webcam scan in 2 seconds...")
    time.sleep(2)

    while count < total_required:
        success, frame = camera.read()
        if not success:
            continue

        # Flip horizontally for natural mirror feel
        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        detected_faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(100, 100)
        )

        for (x, y, w, h) in detected_faces:
            count += 1
            face_crop = gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face_crop, (200, 200))

            faces_data.append(face_resized)
            labels.append(1)  # Label 1 = Boss

            # Draw green bounding box & progress text
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 102), 2)
            progress_text = f"Enrolling Boss Face: {count} / {total_required}"
            cv2.putText(frame, progress_text, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 102), 2)

            time.sleep(0.08)
            break

        # Show HUD window
        cv2.imshow("JARVIS BOSS FACE ENROLLMENT", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print("Cancelled by user.")
            break

    camera.release()
    cv2.destroyAllWindows()

    if len(faces_data) >= total_required:
        print("\n🧠 Training LBPH Biometric Model on Boss Face...")
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(faces_data, np.array(labels))
        recognizer.write(MODEL_PATH)
        print(f"✅ SUCCESS: Boss Face Biometric Model trained and saved to:\n'{MODEL_PATH}'!")
        return True
    else:
        print("❌ Enrollment incomplete. Not enough face snapshots captured.")
        return False


if __name__ == "__main__":
    enroll()
