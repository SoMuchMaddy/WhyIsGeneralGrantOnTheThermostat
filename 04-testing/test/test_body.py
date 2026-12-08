"""
Gesture Shortcuts: tests for Point and BodyFrame, the camera-free body data.
"""

import math

import pytest

from conftest import SHOULDER_WIDTH, make_frame
from gesture_shortcuts.body import Joint, Point


def test_distance_is_euclidean():
    """A 3-4-5 triangle: the distance is 5."""
    assert Point(0.0, 0.0).distance_to(Point(3.0, 4.0)) == pytest.approx(5.0)


def test_midpoint_takes_lowest_visibility():
    """The midpoint is only as trustworthy as its least visible end."""
    middle = Point(0.0, 0.0, 0.9).midpoint(Point(1.0, 2.0, 0.5))
    assert (middle.x, middle.y, middle.visibility) == (0.5, 1.0, 0.5)


def test_point_rejects_visibility_outside_zero_to_one():
    """US-5.4: visibility is a confidence, so it must be 0.0 to 1.0."""
    with pytest.raises(ValueError):
        Point(0.0, 0.0, 1.5)


def test_point_rejects_nan_coordinates():
    """A NaN position would make every distance NaN and silently pass checks."""
    with pytest.raises(ValueError):
        Point(math.nan, 0.0)


def test_shoulder_width_of_neutral_pose():
    """Distances are measured in shoulder widths; the neutral pose has 0.2."""
    assert make_frame().shoulder_width() == pytest.approx(SHOULDER_WIDTH)


def test_shoulder_width_missing_when_a_shoulder_is_lost():
    """Boundary: no shoulder means no scale, so the width is None."""
    assert make_frame(the_missing=(Joint.LEFT_SHOULDER,)).shoulder_width() is None


def test_get_missing_joint_returns_none():
    """A joint the camera lost is None, not an error."""
    assert make_frame(the_missing=(Joint.NOSE,)).get(Joint.NOSE) is None


def test_frame_is_immutable():
    """Frames are frozen so no rule can change what the camera saw."""
    frame = make_frame()
    with pytest.raises(AttributeError):
        frame.hand_sign = "Thumb_Up"
