"""
Gesture Shortcuts: one rule per gesture (Strategy pattern).

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

from abc import ABC, abstractmethod
from typing import Optional

from gesture_shortcuts.body import BodyFrame, Joint, Point
from gesture_shortcuts.gestures import Detection, Gesture

## Default shush radius: index fingertip within this many shoulder widths of the mouth (US-1.1).
SHUSH_RADIUS = 0.35

## Default cover-ears radius: each hand within this many shoulder widths of its ear (US-2.1).
EARS_RADIUS = 0.45


class GestureRule(ABC):
    """
    Decides whether one gesture appears in a body frame.

    Design: the Strategy interface. GestureShortcuts holds a list of rules and
    asks each one, so a new gesture is a new subclass and nothing else changes
    (Open/Closed). Each rule returns a Detection or None; it never acts.
    """

    @abstractmethod
    def detect(self, the_frame: BodyFrame) -> Optional[Detection]:
        """
        Looks for this rule's gesture.

        @param the_frame: what the camera saw.
        @return: a Detection, or None if the gesture is not there.
        """


class _RadiusRule(GestureRule, ABC):
    """
    Shared base for rules that test "is a hand within a radius of a target".

    Design: pulled up to remove the duplicated radius validation and
    hand-to-target search from ShushRule and CoverEarsRule (Duplicated Code,
    Pull Up Method). Not in the class diagram's public API.
    """

    def __init__(self, the_radius: float):
        """
        @param the_radius: the radius in shoulder widths; must be above 0.
        @raise ValueError: if the_radius is not above 0.
        """
        if not the_radius > 0:
            raise ValueError(f"Radius must be above 0, got {the_radius}")
        ## The radius in shoulder widths.
        self._my_radius = the_radius

    def _closest_within(self, the_frame: BodyFrame, the_target: Point,
                        the_hands: tuple) -> Optional[Point]:
        """
        Returns the hand point nearest the target if it is inside the radius.

        @param the_frame: the frame to search.
        @param the_target: the point the hand must reach.
        @param the_hands: the joints to try, such as both index fingertips.
        @return: the nearest hand point inside the radius, or None.
        """
        limit = self._my_radius * the_frame.shoulder_width()
        points = [the_frame.get(joint) for joint in the_hands]
        inside = [point for point in points
                  if point is not None and point.distance_to(the_target) <= limit]
        return min(inside, key=lambda point: point.distance_to(the_target), default=None)

    @staticmethod
    def _has_scale(the_frame: BodyFrame) -> bool:
        """Reports whether the frame has a usable shoulder width."""
        width = the_frame.shoulder_width()
        return width is not None and width > 0


class ShushRule(_RadiusRule):
    """
    Detects an index fingertip held to the lips (US-1).

    Design: uses the pose model's index fingertips and mouth corners, measured
    in shoulder widths so it works near and far from the camera. Confidence is
    the lowest visibility of the points used.
    """

    def __init__(self, the_radius: float = SHUSH_RADIUS):
        """@param the_radius: shush radius in shoulder widths."""
        super().__init__(the_radius)

    def detect(self, the_frame: BodyFrame) -> Optional[Detection]:
        """Returns a SHUSH detection when a fingertip is on the mouth, else None."""
        left = the_frame.get(Joint.MOUTH_LEFT)
        right = the_frame.get(Joint.MOUTH_RIGHT)
        detection = None
        if left is not None and right is not None and self._has_scale(the_frame):
            mouth = left.midpoint(right)
            finger = self._closest_within(the_frame, mouth, (Joint.LEFT_INDEX, Joint.RIGHT_INDEX))
            if finger is not None:
                detection = Detection(Gesture.SHUSH, min(finger.visibility, mouth.visibility))
        return detection


class CoverEarsRule(_RadiusRule):
    """
    Detects both hands over the ears (US-2).

    Design: a hand counts if its wrist or index fingertip is near the ear,
    since people cover their ears with flat or cupped hands. Both sides must
    match, so one hand scratching an ear does not mute the sound (US-2.2).
    """

    ## Each ear and the hand points that may cover it.
    _SIDES = ((Joint.LEFT_EAR, (Joint.LEFT_WRIST, Joint.LEFT_INDEX)),
              (Joint.RIGHT_EAR, (Joint.RIGHT_WRIST, Joint.RIGHT_INDEX)))

    def __init__(self, the_radius: float = EARS_RADIUS):
        """@param the_radius: cover-ears radius in shoulder widths."""
        super().__init__(the_radius)

    def detect(self, the_frame: BodyFrame) -> Optional[Detection]:
        """Returns a COVER_EARS detection when both ears are covered, else None."""
        detection = None
        if self._has_scale(the_frame):
            visibilities = []
            for ear_joint, hand_joints in self._SIDES:
                ear = the_frame.get(ear_joint)
                hand = None if ear is None else self._closest_within(the_frame, ear, hand_joints)
                if hand is not None:
                    visibilities += [ear.visibility, hand.visibility]
            # Two points per covered side; four means both sides matched.
            if len(visibilities) == 2 * len(self._SIDES):
                detection = Detection(Gesture.COVER_EARS, min(visibilities))
        return detection


class HandSignRule(GestureRule):
    """
    Turns MediaPipe's hand sign labels into gestures (US-3, US-4).

    Design: MediaPipe's Gesture Recognizer already classifies thumbs up, thumbs
    down and open palm well, so this rule only translates its labels. Any
    label not in the table is ignored.
    """

    def __init__(self):
        """Creates the rule with the label table."""
        ## MediaPipe label to our gesture.
        self._my_signs = {
            "Thumb_Up": Gesture.THUMBS_UP,
            "Thumb_Down": Gesture.THUMBS_DOWN,
            "Open_Palm": Gesture.OPEN_PALM,
        }

    def detect(self, the_frame: BodyFrame) -> Optional[Detection]:
        """Returns the matching hand-sign detection, or None."""
        gesture = self._my_signs.get(the_frame.hand_sign)
        detection = None
        if gesture is not None:
            detection = Detection(gesture, the_frame.hand_score)
        return detection
