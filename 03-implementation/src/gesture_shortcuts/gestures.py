"""
Gesture Shortcuts: the gestures and a detection of one.

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

from dataclasses import dataclass
from enum import Enum

## Lowest possible confidence.
MIN_CONFIDENCE = 0.0

## Highest possible confidence.
MAX_CONFIDENCE = 1.0


class Gesture(Enum):
    """
    A pose the program recognizes. The value is the readable name.

    Design: an enum because the set is fixed in version 1.0 (new gestures are
    out of scope), and enum members make safe dictionary keys for the bindings.
    """

    SHUSH = "shush"
    COVER_EARS = "cover ears"
    THUMBS_UP = "thumbs up"
    THUMBS_DOWN = "thumbs down"
    OPEN_PALM = "open palm"


@dataclass(frozen=True)
class Detection:
    """
    One rule's finding: which gesture it saw and how sure it is.

    Design: validation happens here, where a detection is born, so the
    threshold check in GestureShortcuts can trust every confidence (US-5.4).
    """

    ## The gesture seen.
    gesture: Gesture

    ## How sure the rule is, 0.0 to 1.0.
    confidence: float

    def __post_init__(self):
        """
        Validates the detection.

        @raise TypeError: if gesture is not a Gesture.
        @raise ValueError: if confidence is NaN or outside 0.0 to 1.0.
        """
        if not isinstance(self.gesture, Gesture):
            raise TypeError(f"gesture must be a Gesture, got {self.gesture!r}")
        # Written as "not inside" so NaN is rejected too.
        if not MIN_CONFIDENCE <= self.confidence <= MAX_CONFIDENCE:
            raise ValueError(f"Confidence must be 0.0 to 1.0, got {self.confidence}")
