"""
Gesture Shortcuts: turns a stream of body frames into audio actions.

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

from typing import Iterable, Optional

from gesture_shortcuts.actions import AudioAction
from gesture_shortcuts.audio import AudioController
from gesture_shortcuts.body import BodyFrame
from gesture_shortcuts.gestures import MAX_CONFIDENCE, MIN_CONFIDENCE, Detection, Gesture
from gesture_shortcuts.rules import GestureRule

## Default confidence a detection needs to count (US-5.1).
DEFAULT_THRESHOLD = 0.6

## Default number of frames in a row a gesture must be held before it fires (US-5.2).
DEFAULT_HOLD_FRAMES = 5

## Smallest allowed hold.
MIN_HOLD_FRAMES = 1

## The bindings every new GestureShortcuts starts with.
DEFAULT_BINDINGS = {
    Gesture.SHUSH: AudioAction.MUTE_MICROPHONE,
    Gesture.COVER_EARS: AudioAction.MUTE_SOUND,
    Gesture.THUMBS_UP: AudioAction.VOLUME_UP,
    Gesture.THUMBS_DOWN: AudioAction.VOLUME_DOWN,
    Gesture.OPEN_PALM: AudioAction.UNMUTE_ALL,
}


class GestureShortcuts:
    """
    The heart of the program: asks the rules, applies the threshold and the
    hold timer, and runs the bound action once per held gesture.

    Design: the context of the Strategy pattern; it knows rules only through
    GestureRule and audio only through AudioController (Dependency Inversion),
    which is what lets pytest drive it with MemoryAudio and fake frames. The
    hold timer is a small state machine in three fields: the candidate
    gesture, how many frames in a row it has been seen, and whether it has
    already fired. A full State pattern was rejected as too heavy for three
    fields.
    """

    def __init__(self, the_audio: AudioController, the_rules: Iterable[GestureRule],
                 the_threshold: float = DEFAULT_THRESHOLD,
                 the_hold_frames: int = DEFAULT_HOLD_FRAMES):
        """
        @param the_audio: the audio the actions change.
        @param the_rules: the gesture rules to ask, at least one.
        @param the_threshold: confidence needed, 0.0 to 1.0 (US-5.1).
        @param the_hold_frames: frames in a row before firing, at least 1 (US-5.2).
        @raise ValueError: if a value is out of range or there are no rules.
        """
        rules = list(the_rules)
        if not rules:
            raise ValueError("At least one gesture rule is needed")
        if not MIN_CONFIDENCE <= the_threshold <= MAX_CONFIDENCE:
            raise ValueError(f"Threshold must be 0.0 to 1.0, got {the_threshold}")
        if the_hold_frames < MIN_HOLD_FRAMES:
            raise ValueError(f"Hold frames must be at least {MIN_HOLD_FRAMES}, got {the_hold_frames}")
        ## The audio the actions change.
        self._my_audio = the_audio
        ## The rules, asked in order.
        self._my_rules = rules
        ## Which action each gesture runs; unbound gestures are absent.
        self._my_bindings = dict(DEFAULT_BINDINGS)
        ## Confidence a detection needs.
        self._my_threshold = the_threshold
        ## Frames in a row before a gesture fires.
        self._my_hold_frames = the_hold_frames
        ## The gesture currently being held, or None.
        self._my_candidate = None
        ## How many frames in a row the candidate has been seen.
        self._my_streak = 0
        ## Whether the candidate has already fired during this hold.
        self._my_fired = False

    def bind(self, the_gesture: Gesture, the_action: AudioAction) -> None:
        """
        Makes a gesture run an action, replacing its old one (US-6.1).

        @param the_gesture: the gesture.
        @param the_action: the action it will run.
        @raise TypeError: if either argument has the wrong type.
        """
        if not isinstance(the_gesture, Gesture) or not isinstance(the_action, AudioAction):
            raise TypeError(f"bind needs a Gesture and an AudioAction, got {the_gesture!r}, {the_action!r}")
        self._my_bindings[the_gesture] = the_action

    def unbind(self, the_gesture: Gesture) -> None:
        """
        Makes a gesture do nothing (US-6.2).

        @param the_gesture: the gesture to unbind.
        """
        self._my_bindings.pop(the_gesture, None)

    def get_binding(self, the_gesture: Gesture) -> Optional[AudioAction]:
        """
        @param the_gesture: the gesture to look up.
        @return: its action, or None if it is unbound.
        """
        return self._my_bindings.get(the_gesture)

    def process(self, the_frame: BodyFrame) -> Optional[Gesture]:
        """
        Handles one video frame.

        @param the_frame: what the camera saw.
        @return: the gesture whose action ran on this frame, or None.
        """
        detection = self._best_detection(the_frame)
        gesture = None if detection is None else detection.gesture
        action = self._my_bindings.get(gesture)
        acted = None
        if self._track(gesture) and action is not None:
            action.perform(self._my_audio)
            acted = gesture
        return acted

    def _best_detection(self, the_frame: BodyFrame) -> Optional[Detection]:
        """
        Asks every rule and keeps the most confident detection at or above
        the threshold (US-5.1). Ties go to the earlier rule.

        @param the_frame: what the camera saw.
        @return: the winning detection, or None.
        """
        found = [rule.detect(the_frame) for rule in self._my_rules]
        sure = [detection for detection in found
                if detection is not None and detection.confidence >= self._my_threshold]
        return max(sure, key=lambda detection: detection.confidence, default=None)

    def _track(self, the_gesture: Optional[Gesture]) -> bool:
        """
        Updates the hold timer with this frame's gesture.

        Design: a gesture fires once when its streak reaches the hold count
        (US-5.2) and not again until a frame without it resets the timer
        (US-5.3). A different gesture restarts the streak.

        @param the_gesture: this frame's gesture, or None.
        @return: True exactly on the frame the gesture should fire.
        """
        if the_gesture != self._my_candidate:
            self._my_candidate = the_gesture
            self._my_streak = 0
            self._my_fired = False
        self._my_streak += 1
        fire = (the_gesture is not None and not self._my_fired
                and self._my_streak >= self._my_hold_frames)
        if fire:
            self._my_fired = True
        return fire
