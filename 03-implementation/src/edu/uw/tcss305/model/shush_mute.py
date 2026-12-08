
import cv2
import mediapipe as mp
import urllib.request
import os
import time
import math

from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL


# ---------------- SETTINGS ----------------

CAMERA_INDEX = 0
TRIGGER_FRAMES = 3
REARM_FRAMES = 8

HAND_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)

FACE_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "face_landmarker/face_landmarker/float16/1/face_landmarker.task"
)

HAND_MODEL = "hand_landmarker.task"
FACE_MODEL = "face_landmarker.task"


# ---------------- DOWNLOAD MODELS ----------------

def download_model(url, filename):
    if not os.path.exists(filename):
        print(f"Downloading {filename}...")
        urllib.request.urlretrieve(url, filename)
        print("Download complete.")


# ---------------- MICROPHONE ----------------

def get_microphone():
    device = AudioUtilities.GetMicrophone()

    if device is None:
        raise RuntimeError("No default microphone was found.")

    interface = device.Activate(
        IAudioEndpointVolume._iid_,
        CLSCTX_ALL,
        None
    )

    volume = interface.QueryInterface(IAudioEndpointVolume)

    print("Microphone connected successfully!")
    print("Initially muted:", bool(volume.GetMute()))

    return volume


def toggle_mute(microphone):
    currently_muted = bool(microphone.GetMute())
    new_state = not currently_muted

    microphone.SetMute(new_state, None)

    print("MICROPHONE MUTED" if new_state else "MICROPHONE UNMUTED")


# ---------------- GESTURE DETECTION ----------------

def detect_shush(hand_result, face_result):
    if not hand_result.hand_landmarks:
        return False

    if not face_result.face_landmarks:
        return False

    hand = hand_result.hand_landmarks[0]
    face = face_result.face_landmarks[0]

    # Index finger landmarks.
    tip = hand[8]
    pip = hand[6]

    # Check that the index finger is pointing upward.
    finger_height = pip.y - tip.y
    finger_width = abs(tip.x - pip.x)

    if finger_height < 0.035:
        return False

    if finger_width > finger_height * 0.45:
        return False

    # Estimate face width.
    left_side = face[234]
    right_side = face[454]

    face_width = abs(right_side.x - left_side.x)

    if face_width < 0.01:
        return False

    # Approximate center of the lips.
    upper_lip = face[13]
    lower_lip = face[14]

    mouth_x = (upper_lip.x + lower_lip.x) / 2
    mouth_y = (upper_lip.y + lower_lip.y) / 2

    dx = tip.x - mouth_x
    dy = tip.y - mouth_y

    distance = math.sqrt(dx * dx + dy * dy)

    # Finger must be close to the mouth.
    if distance > face_width * 0.16:
        return False

    if abs(dx) > face_width * 0.12:
        return False

    return True


# ---------------- MAIN PROGRAM ----------------

def main():
    print("Preparing models...")

    download_model(HAND_MODEL_URL, HAND_MODEL)
    download_model(FACE_MODEL_URL, FACE_MODEL)

    print("Connecting to microphone...")
    microphone = get_microphone()

    print("Opening webcam...")
    camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():
        raise RuntimeError("Could not open webcam.")

    hand_options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(
            model_asset_path=HAND_MODEL
        ),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1
    )

    face_options = vision.FaceLandmarkerOptions(
        base_options=python.BaseOptions(
            model_asset_path=FACE_MODEL
        ),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1
    )

    trigger_count = 0
    release_count = 0
    armed = True

    start_time = time.monotonic()

    with vision.HandLandmarker.create_from_options(
        hand_options
    ) as hands, vision.FaceLandmarker.create_from_options(
        face_options
    ) as faces:

        print("\nReady! Hold your index finger against your lips.")
        print("Press ESC in the camera window to exit.\n")

        while True:
            success, frame = camera.read()

            if not success:
                print("Could not read webcam.")
                break

            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            timestamp = int(
                (time.monotonic() - start_time) * 1000
            )

            hand_result = hands.detect_for_video(
                mp_image, timestamp
            )

            face_result = faces.detect_for_video(
                mp_image, timestamp
            )

            shushing = detect_shush(
                hand_result, face_result
            )

            if shushing:
                trigger_count += 1
                release_count = 0
            else:
                trigger_count = 0
                release_count += 1

            # Toggle once per gesture.
            if armed and trigger_count >= TRIGGER_FRAMES:
                toggle_mute(microphone)
                armed = False
                trigger_count = 0

            # Re-arm after the finger leaves the gesture.
            if not armed and release_count >= REARM_FRAMES:
                armed = True

            status = "SHUSH DETECTED" if shushing else "Watching..."
            color = (0, 255, 0) if shushing else (255, 255, 255)

            if not armed:
                status += " - Triggered"

            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )

            cv2.imshow("Shush to Mute", frame)

            if cv2.waitKey(1) & 0xFF == 27:
                break

    camera.release()
    cv2.destroyAllWindows()

    print("Program closed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"\nERROR: {error}")
        input("Press Enter to close...")
