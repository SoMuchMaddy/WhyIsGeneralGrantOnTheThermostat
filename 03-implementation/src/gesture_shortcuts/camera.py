"""
Gesture Shortcuts: the webcam loop, the only code that touches OpenCV and MediaPipe.

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

import time
import urllib.request
from pathlib import Path
from typing import Optional

from gesture_shortcuts.audio import AudioController
from gesture_shortcuts.body import BodyFrame, Joint, Point
from gesture_shortcuts.shortcuts import GestureShortcuts

## Where MediaPipe's model files are kept, next to the folder the program runs from.
DEFAULT_MODEL_DIR = Path("models")

## Google's published model files: (local name, download address).
MODELS = {
    "pose": ("pose_landmarker_lite.task",
             "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
             "pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"),
    "hands": ("gesture_recognizer.task",
              "https://storage.googleapis.com/mediapipe-models/gesture_recognizer/"
              "gesture_recognizer/float16/latest/gesture_recognizer.task"),
}

## MediaPipe pose landmark number for each joint we use (from MediaPipe's PoseLandmark).
POSE_INDEX = {
    Joint.NOSE: 0, Joint.LEFT_EAR: 7, Joint.RIGHT_EAR: 8,
    Joint.MOUTH_LEFT: 9, Joint.MOUTH_RIGHT: 10,
    Joint.LEFT_SHOULDER: 11, Joint.RIGHT_SHOULDER: 12,
    Joint.LEFT_WRIST: 15, Joint.RIGHT_WRIST: 16,
    Joint.LEFT_INDEX: 19, Joint.RIGHT_INDEX: 20,
}

## Name of the preview window.
WINDOW_TITLE = "Gesture Shortcuts (press q to quit)"

## Key that closes the window (US-7.2).
QUIT_KEY = ord("q")

## Seconds a fired gesture's name stays on screen (US-7.1).
BANNER_SECONDS = 2.0

## Overlay colours in OpenCV's blue-green-red order.
GREEN, WHITE, YELLOW = (60, 200, 60), (255, 255, 255), (0, 220, 255)

## Milliseconds per second, for MediaPipe timestamps.
MS_PER_SECOND = 1000


class GestureCamera:
    """
    Reads the webcam, runs MediaPipe, and feeds each frame to GestureShortcuts.

    Design: the Adapter between MediaPipe's result objects and our BodyFrame.
    OpenCV and MediaPipe are imported inside run(), so the conversion
    (to_body_frame) is a static method that tests can call with fake results
    on any computer. All decisions stay in GestureShortcuts; this class only
    moves data and draws the overlay (US-7).
    """

    def __init__(self, the_shortcuts: GestureShortcuts, the_audio: AudioController,
                 the_camera_index: int = 0, the_model_dir: Path = DEFAULT_MODEL_DIR):
        """
        @param the_shortcuts: receives every frame.
        @param the_audio: read only, to show its state on screen.
        @param the_camera_index: which webcam, 0 for the default.
        @param the_model_dir: folder for MediaPipe's model files.
        """
        ## Receives every frame.
        self._my_shortcuts = the_shortcuts
        ## Shown on screen.
        self._my_audio = the_audio
        ## Which webcam to open.
        self._my_camera_index = the_camera_index
        ## Folder for the model files.
        self._my_model_dir = Path(the_model_dir)

    @staticmethod
    def to_body_frame(the_pose, the_hands) -> Optional[BodyFrame]:
        """
        Converts MediaPipe's results for one frame into a BodyFrame.

        Design: only the first person and first hand are used (one user is in
        scope). A missing visibility counts as fully visible.

        @param the_pose: a PoseLandmarkerResult (or anything with pose_landmarks).
        @param the_hands: a GestureRecognizerResult (or anything with gestures).
        @return: the frame, or None if neither a body nor a hand sign was seen.
        """
        joints = {}
        if the_pose.pose_landmarks:
            landmarks = the_pose.pose_landmarks[0]
            for joint, index in POSE_INDEX.items():
                mark = landmarks[index]
                visibility = 1.0 if mark.visibility is None else min(1.0, max(0.0, mark.visibility))
                joints[joint] = Point(mark.x, mark.y, visibility)
        sign, score = None, 0.0
        if the_hands.gestures and the_hands.gestures[0]:
            best = the_hands.gestures[0][0]
            sign, score = best.category_name, best.score
        frame = None
        if joints or sign is not None:
            frame = BodyFrame(joints, sign, score)
        return frame

    def run(self) -> None:
        """
        Opens the webcam and window and runs until the user presses q (US-7).

        @raise RuntimeError: if the webcam cannot be opened.
        """
        import cv2  # Imported here so tests never need OpenCV; see class design note.
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision

        pose_path, hands_path = self._ensure_models()
        video = vision.RunningMode.VIDEO
        pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(pose_path)), running_mode=video))
        hands = vision.GestureRecognizer.create_from_options(vision.GestureRecognizerOptions(
            base_options=BaseOptions(model_asset_path=str(hands_path)), running_mode=video))
        capture = cv2.VideoCapture(self._my_camera_index)
        if not capture.isOpened():
            raise RuntimeError(f"Could not open webcam {self._my_camera_index}")
        banner, banner_until, last_ms = "", 0.0, -1
        try:
            while True:
                ok, image = capture.read()
                if not ok:
                    break
                # Mirror the picture so moving your right hand moves the right side of the screen.
                image = cv2.flip(image, 1)
                rgb = mp.Image(image_format=mp.ImageFormat.SRGB,
                               data=cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                # MediaPipe's video mode needs strictly increasing timestamps.
                last_ms = max(last_ms + 1, int(time.monotonic() * MS_PER_SECOND))
                frame = self.to_body_frame(pose.detect_for_video(rgb, last_ms),
                                           hands.recognize_for_video(rgb, last_ms))
                # An empty frame still counts: it is what resets the hold timer (US-5.3).
                fired = self._my_shortcuts.process(frame or BodyFrame())
                if fired is not None:
                    banner = f"{fired.value} -> {self._my_shortcuts.get_binding(fired).description}"
                    banner_until = time.monotonic() + BANNER_SECONDS
                self._draw(cv2, image, frame, banner if time.monotonic() < banner_until else "")
                cv2.imshow(WINDOW_TITLE, image)
                if cv2.waitKey(1) & 0xFF == QUIT_KEY:
                    break
        finally:
            capture.release()
            cv2.destroyAllWindows()
            pose.close()
            hands.close()

    def _draw(self, the_cv2, the_image, the_frame: Optional[BodyFrame], the_banner: str) -> None:
        """
        Draws the tracked points, the audio state and the last fired gesture.

        @param the_cv2: the OpenCV module.
        @param the_image: the BGR picture to draw on.
        @param the_frame: what was seen, or None.
        @param the_banner: text of the last fired gesture, or "".
        """
        height, width = the_image.shape[:2]
        for point in (the_frame.joints.values() if the_frame else ()):
            the_cv2.circle(the_image, (int(point.x * width), int(point.y * height)), 5, GREEN, -1)
        audio = self._my_audio
        state = (f"mic {'MUTED' if audio.is_microphone_muted() else 'on'} | "
                 f"sound {'MUTED' if audio.is_sound_muted() else 'on'} | volume {audio.get_volume()}")
        the_cv2.putText(the_image, state, (10, 30), the_cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 2)
        if the_frame and the_frame.hand_sign:
            the_cv2.putText(the_image, f"hand: {the_frame.hand_sign} {the_frame.hand_score:.2f}",
                            (10, 60), the_cv2.FONT_HERSHEY_SIMPLEX, 0.6, WHITE, 1)
        if the_banner:
            the_cv2.putText(the_image, the_banner, (10, height - 20),
                            the_cv2.FONT_HERSHEY_SIMPLEX, 1.0, YELLOW, 2)

    def _ensure_models(self) -> tuple:
        """
        Downloads MediaPipe's two model files the first time the program runs.

        @return: (pose model path, gesture model path).
        """
        self._my_model_dir.mkdir(parents=True, exist_ok=True)
        paths = []
        for name, url in MODELS.values():
            path = self._my_model_dir / name
            if not path.exists():
                print(f"Downloading {name} (first run only)...")
                urllib.request.urlretrieve(url, path)
            paths.append(path)
        return tuple(paths)
