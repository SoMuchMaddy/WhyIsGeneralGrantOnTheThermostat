"""
Gesture Shortcuts: body data as the rules see it, with no camera types.

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

import math
from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Mapping, Optional

## Lowest allowed visibility (the camera is sure the point is hidden).
MIN_VISIBILITY = 0.0

## Highest allowed visibility (the camera is sure the point is seen).
MAX_VISIBILITY = 1.0


class Joint(Enum):
    """
    The upper-body points the gesture rules use.

    Design: our own enum instead of MediaPipe's PoseLandmark, so the rules and
    tests never import MediaPipe. camera.py holds the one mapping between the
    two. Only the 11 points a rule needs are listed (YAGNI).
    """

    NOSE = "nose"
    MOUTH_LEFT = "mouth left"
    MOUTH_RIGHT = "mouth right"
    LEFT_EAR = "left ear"
    RIGHT_EAR = "right ear"
    LEFT_SHOULDER = "left shoulder"
    RIGHT_SHOULDER = "right shoulder"
    LEFT_WRIST = "left wrist"
    RIGHT_WRIST = "right wrist"
    LEFT_INDEX = "left index"
    RIGHT_INDEX = "right index"


@dataclass(frozen=True)
class Point:
    """
    One body point in normalized image coordinates (0 to 1 across and down).

    Design: a frozen dataclass, because a point never changes after the camera
    reports it and frozen objects can be shared safely between rules. The
    constructor rejects NaN and a visibility outside 0 to 1, so every later
    distance and confidence can be trusted (US-5.4).
    """

    ## Horizontal position, 0 at the left edge of the image.
    x: float

    ## Vertical position, 0 at the top edge of the image.
    y: float

    ## How sure the camera is that this point is visible, 0.0 to 1.0.
    visibility: float = MAX_VISIBILITY

    def __post_init__(self):
        """Validates the point. @raise ValueError: on NaN or a bad visibility."""
        if math.isnan(self.x) or math.isnan(self.y):
            raise ValueError(f"Point coordinates must be numbers, got ({self.x}, {self.y})")
        # Written as "not inside" so NaN, which fails every comparison, is rejected.
        if not MIN_VISIBILITY <= self.visibility <= MAX_VISIBILITY:
            raise ValueError(f"Visibility must be 0.0 to 1.0, got {self.visibility}")

    def distance_to(self, the_other: "Point") -> float:
        """
        Returns the straight-line distance to another point.

        @param the_other: the other point.
        @return: the distance in normalized units.
        """
        return math.hypot(self.x - the_other.x, self.y - the_other.y)

    def midpoint(self, the_other: "Point") -> "Point":
        """
        Returns the point halfway to another point.

        Design: the midpoint takes the lower visibility of the two, because it
        is only as trustworthy as its least certain end.

        @param the_other: the other point.
        @return: the midpoint.
        """
        return Point((self.x + the_other.x) / 2, (self.y + the_other.y) / 2,
                     min(self.visibility, the_other.visibility))


@dataclass(frozen=True)
class BodyFrame:
    """
    Everything the camera saw in one video frame: body points and a hand sign.

    Design: the boundary object between the camera and the logic. GestureCamera
    builds one per frame; rules only read it. Frozen, and the joint map is
    wrapped read-only, so no rule can change what another rule sees.
    """

    ## The visible joints; a joint the camera lost is simply absent.
    joints: Mapping[Joint, Point] = field(default_factory=dict)

    ## MediaPipe's hand sign label, such as "Thumb_Up", or None.
    hand_sign: Optional[str] = None

    ## Confidence of the hand sign, 0.0 to 1.0.
    hand_score: float = 0.0

    def __post_init__(self):
        """Freezes the joint map so the frame is truly immutable."""
        # object.__setattr__ is the documented way to set a field in a frozen dataclass.
        object.__setattr__(self, "joints", MappingProxyType(dict(self.joints)))

    def get(self, the_joint: Joint) -> Optional[Point]:
        """
        Returns one joint.

        @param the_joint: the joint to look up.
        @return: the point, or None if the camera lost it.
        """
        return self.joints.get(the_joint)

    def shoulder_width(self) -> Optional[float]:
        """
        Returns the distance between the shoulders, the unit every rule measures in.

        Design: measuring in shoulder widths makes the rules work at any distance
        from the camera, since everything shrinks by the same amount.

        @return: the width, or None if a shoulder is missing.
        """
        left = self.get(Joint.LEFT_SHOULDER)
        right = self.get(Joint.RIGHT_SHOULDER)
        width = None
        if left is not None and right is not None:
            width = left.distance_to(right)
        return width
