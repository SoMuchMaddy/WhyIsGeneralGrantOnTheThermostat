"""
Gesture Shortcuts: tests for GestureCamera.to_body_frame, the adapter from
MediaPipe results to BodyFrame.

Design: MediaPipe results are faked with SimpleNamespace objects that have the
same attribute names (pose_landmarks, gestures, category_name, score), so this
runs without a camera, OpenCV or MediaPipe installed.
"""

from types import SimpleNamespace

import pytest

from gesture_shortcuts.body import Joint
from gesture_shortcuts.camera import GestureCamera

## Number of landmarks MediaPipe's pose model returns per person.
POSE_LANDMARK_COUNT = 33


def fake_pose(the_visibility=0.8):
    """Returns a fake pose result whose landmark i sits at (i/100, i/100)."""
    landmarks = [SimpleNamespace(x=i / 100, y=i / 100, visibility=the_visibility)
                 for i in range(POSE_LANDMARK_COUNT)]
    return SimpleNamespace(pose_landmarks=[landmarks])


def fake_hands(the_label="Thumb_Up", the_score=0.9):
    """Returns a fake gesture recognizer result with one hand."""
    return SimpleNamespace(gestures=[[SimpleNamespace(category_name=the_label, score=the_score)]])


NO_POSE = SimpleNamespace(pose_landmarks=[])
NO_HANDS = SimpleNamespace(gestures=[])


def test_pose_landmarks_map_to_joints():
    """MediaPipe numbers its landmarks; left ear is 7 and right index is 20."""
    frame = GestureCamera.to_body_frame(fake_pose(), NO_HANDS)
    assert frame.get(Joint.LEFT_EAR).x == pytest.approx(0.07)
    assert frame.get(Joint.RIGHT_INDEX).y == pytest.approx(0.20)


def test_visibility_is_copied():
    """Visibility becomes our confidence (US-5)."""
    assert GestureCamera.to_body_frame(fake_pose(0.3), NO_HANDS).get(Joint.NOSE).visibility == pytest.approx(0.3)


def test_missing_visibility_counts_as_fully_visible():
    """Some models leave visibility unset (None)."""
    assert GestureCamera.to_body_frame(fake_pose(None), NO_HANDS).get(Joint.NOSE).visibility == 1.0


def test_top_hand_sign_is_copied():
    """US-3, US-4: the best hand sign and its score go into the frame."""
    frame = GestureCamera.to_body_frame(fake_pose(), fake_hands("Open_Palm", 0.7))
    assert (frame.hand_sign, frame.hand_score) == ("Open_Palm", pytest.approx(0.7))


def test_hand_sign_without_body_still_makes_a_frame():
    """A hand held close to the camera may hide the body; signs still work."""
    frame = GestureCamera.to_body_frame(NO_POSE, fake_hands())
    assert frame.hand_sign == "Thumb_Up" and frame.get(Joint.NOSE) is None


def test_nothing_seen_gives_none():
    """Boundary: an empty room gives no frame at all."""
    assert GestureCamera.to_body_frame(NO_POSE, NO_HANDS) is None
