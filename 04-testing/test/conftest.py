"""
Gesture Shortcuts: shared pytest fixtures and frame builders.

Design: every test builds body frames with make_frame(), starting from one
neutral pose (hands down, shoulder width 0.2) and moving only the points the
test cares about. That keeps each test short and makes the geometry easy to
check by hand: 0.35 shoulder widths is 0.07 and 0.45 is 0.09.
"""

import pytest

from gesture_shortcuts.audio import MemoryAudio
from gesture_shortcuts.body import BodyFrame, Joint, Point

## Shoulder width of the neutral pose, in normalized image units.
SHOULDER_WIDTH = 0.2

## Centre of the mouth in the neutral pose.
MOUTH_CENTER = (0.5, 0.42)

## The neutral pose: standing straight, hands down, every point fully visible.
NEUTRAL = {
    Joint.NOSE: (0.50, 0.38),
    Joint.MOUTH_LEFT: (0.48, 0.42),
    Joint.MOUTH_RIGHT: (0.52, 0.42),
    Joint.LEFT_EAR: (0.42, 0.35),
    Joint.RIGHT_EAR: (0.58, 0.35),
    Joint.LEFT_SHOULDER: (0.40, 0.60),
    Joint.RIGHT_SHOULDER: (0.60, 0.60),
    Joint.LEFT_WRIST: (0.35, 0.90),
    Joint.RIGHT_WRIST: (0.65, 0.90),
    Joint.LEFT_INDEX: (0.35, 0.95),
    Joint.RIGHT_INDEX: (0.65, 0.95),
}


def make_frame(the_moves=None, the_visibility=1.0, the_hand_sign=None,
               the_hand_score=0.0, the_missing=()):
    """
    Builds a body frame from the neutral pose.

    @param the_moves: dict of Joint to (x, y) that replace neutral points.
    @param the_visibility: visibility given to every point.
    @param the_hand_sign: MediaPipe hand sign label, such as "Thumb_Up".
    @param the_hand_score: confidence of the hand sign.
    @param the_missing: joints to leave out, as if the camera lost them.
    @return: the new BodyFrame.
    """
    positions = dict(NEUTRAL)
    positions.update(the_moves or {})
    joints = {joint: Point(x, y, the_visibility)
              for joint, (x, y) in positions.items() if joint not in the_missing}
    return BodyFrame(joints, the_hand_sign, the_hand_score)


def shush_frame(the_visibility=1.0):
    """Returns a frame with the left index fingertip on the mouth."""
    return make_frame({Joint.LEFT_INDEX: MOUTH_CENTER}, the_visibility)


def cover_ears_frame(the_visibility=1.0):
    """Returns a frame with both wrists over the ears."""
    return make_frame({Joint.LEFT_WRIST: (0.42, 0.38), Joint.RIGHT_WRIST: (0.58, 0.38)},
                      the_visibility)


def sign_frame(the_label, the_score=0.9):
    """Returns a neutral frame carrying a hand sign."""
    return make_frame(the_hand_sign=the_label, the_hand_score=the_score)


@pytest.fixture
def audio():
    """In-memory audio at the default volume 50, microphone and sound on."""
    return MemoryAudio()
