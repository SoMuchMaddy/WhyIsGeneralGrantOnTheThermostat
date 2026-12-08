"""
Gesture Shortcuts: tests for the gesture rules (US-1, US-2, US-3, US-4) and
Detection validation (US-5.4).

Design: written from the acceptance criteria before the rules existed. The
radius tests sit just inside and just outside the limit, because "within
0.35 shoulder widths" is the promise most likely to be off by a little.
"""

import math

import pytest

from conftest import MOUTH_CENTER, SHOULDER_WIDTH, cover_ears_frame, make_frame, shush_frame, sign_frame
from gesture_shortcuts.body import Joint
from gesture_shortcuts.gestures import Detection, Gesture
from gesture_shortcuts.rules import CoverEarsRule, HandSignRule, ShushRule

## Shush radius in normalized units for the neutral pose (0.35 x 0.2).
SHUSH_LIMIT = 0.35 * SHOULDER_WIDTH

## Cover-ears radius in normalized units for the neutral pose (0.45 x 0.2).
EARS_LIMIT = 0.45 * SHOULDER_WIDTH


def _index_below_mouth(the_distance):
    """Returns a frame with the left index fingertip the_distance below the mouth."""
    return make_frame({Joint.LEFT_INDEX: (MOUTH_CENTER[0], MOUTH_CENTER[1] + the_distance)})


# ----- US-1: shush -----

def test_shush_detected_with_finger_on_mouth():
    """US-1.1: index fingertip on the mouth is a shush."""
    detection = ShushRule().detect(shush_frame())
    assert detection.gesture is Gesture.SHUSH


def test_shush_detected_just_inside_radius():
    """US-1.1 boundary: 99% of the radius still counts."""
    assert ShushRule().detect(_index_below_mouth(SHUSH_LIMIT * 0.99)) is not None


def test_shush_not_detected_just_outside_radius():
    """US-1.2 boundary: 101% of the radius does not count."""
    assert ShushRule().detect(_index_below_mouth(SHUSH_LIMIT * 1.01)) is None


def test_shush_not_detected_with_hands_down():
    """US-1.2: the neutral pose is not a shush."""
    assert ShushRule().detect(make_frame()) is None


def test_shush_works_with_right_hand():
    """US-1.1: either index finger can shush."""
    assert ShushRule().detect(make_frame({Joint.RIGHT_INDEX: MOUTH_CENTER})) is not None


def test_shush_confidence_is_lowest_visibility():
    """US-5: the rule is only as sure as the camera was about the points it used."""
    assert ShushRule().detect(shush_frame(0.7)).confidence == pytest.approx(0.7)


def test_shush_scales_with_distance_from_camera():
    """Sitting twice as far away halves every distance; the shush still counts."""
    far = make_frame({joint: (0.5 + (x - 0.5) / 2, 0.5 + (y - 0.5) / 2)
                      for joint, (x, y) in {
                          Joint.MOUTH_LEFT: (0.48, 0.42), Joint.MOUTH_RIGHT: (0.52, 0.42),
                          Joint.LEFT_SHOULDER: (0.40, 0.60), Joint.RIGHT_SHOULDER: (0.60, 0.60),
                          Joint.LEFT_INDEX: (0.5, 0.42 + SHUSH_LIMIT * 0.9)}.items()})
    assert ShushRule().detect(far) is not None


def test_shush_none_when_mouth_lost():
    """No mouth, no shush, and no error."""
    assert ShushRule().detect(make_frame({Joint.LEFT_INDEX: MOUTH_CENTER},
                                         the_missing=(Joint.MOUTH_LEFT,))) is None


def test_shush_rule_rejects_non_positive_radius():
    """US-5.4: a radius of 0 could never match, so it is a programming error."""
    with pytest.raises(ValueError):
        ShushRule(0.0)


# ----- US-2: cover ears -----

def test_cover_ears_detected_with_both_hands_on_ears():
    """US-2.1: both wrists at the ears."""
    assert CoverEarsRule().detect(cover_ears_frame()).gesture is Gesture.COVER_EARS


def test_cover_ears_needs_both_hands():
    """US-2.2: one hand at one ear is not cover ears."""
    one_hand = make_frame({Joint.LEFT_WRIST: (0.42, 0.38)})
    assert CoverEarsRule().detect(one_hand) is None


def test_cover_ears_accepts_index_finger_at_ear():
    """US-2.1: a hand cupped so the fingertip, not the wrist, is at the ear still counts."""
    cupped = make_frame({Joint.LEFT_INDEX: (0.42, 0.36), Joint.RIGHT_INDEX: (0.58, 0.36)})
    assert CoverEarsRule().detect(cupped) is not None


def test_cover_ears_not_detected_just_outside_radius():
    """US-2.2 boundary: both wrists at 101% of the radius do not count."""
    gap = EARS_LIMIT * 1.01
    frame = make_frame({Joint.LEFT_WRIST: (0.42, 0.35 + gap), Joint.RIGHT_WRIST: (0.58, 0.35 + gap)})
    assert CoverEarsRule().detect(frame) is None


# ----- US-3 and US-4: hand signs -----

@pytest.mark.parametrize("the_label, the_gesture", [
    ("Thumb_Up", Gesture.THUMBS_UP),
    ("Thumb_Down", Gesture.THUMBS_DOWN),
    ("Open_Palm", Gesture.OPEN_PALM),
])
def test_hand_sign_maps_labels(the_label, the_gesture):
    """US-3, US-4: MediaPipe's labels become our gestures with the same score."""
    detection = HandSignRule().detect(sign_frame(the_label, 0.85))
    assert (detection.gesture, detection.confidence) == (the_gesture, pytest.approx(0.85))


@pytest.mark.parametrize("the_label", [None, "None", "Victory", "Closed_Fist"])
def test_hand_sign_ignores_other_labels(the_label):
    """Signs we do not use are not gestures."""
    assert HandSignRule().detect(sign_frame(the_label)) is None


# ----- US-5.4: Detection validation -----

@pytest.mark.parametrize("the_confidence", [-0.01, 1.01, math.nan])
def test_detection_rejects_bad_confidence(the_confidence):
    """US-5.4: confidence must be 0.0 to 1.0."""
    with pytest.raises(ValueError):
        Detection(Gesture.SHUSH, the_confidence)


@pytest.mark.parametrize("the_confidence", [0.0, 1.0])
def test_detection_accepts_confidence_limits(the_confidence):
    """US-5.4 boundary: exactly 0.0 and exactly 1.0 are valid."""
    assert Detection(Gesture.SHUSH, the_confidence).confidence == the_confidence


def test_detection_rejects_non_gesture():
    """A string is not a Gesture."""
    with pytest.raises(TypeError):
        Detection("SHUSH", 0.9)
