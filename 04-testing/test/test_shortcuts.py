"""
Gesture Shortcuts: tests for GestureShortcuts, the threshold, the hold timer
and the bindings (US-1 to US-6 end to end, without a camera).

Design: feed() sends the same frame several times, the way a camera sends
about 30 frames a second while the user holds a pose.
"""

import pytest

from conftest import cover_ears_frame, make_frame, shush_frame, sign_frame
from gesture_shortcuts.actions import AudioAction
from gesture_shortcuts.gestures import Gesture
from gesture_shortcuts.rules import CoverEarsRule, HandSignRule, ShushRule
from gesture_shortcuts.shortcuts import GestureShortcuts


def make_shortcuts(the_audio, the_threshold=0.6, the_hold_frames=5):
    """Builds shortcuts with all three default rules."""
    return GestureShortcuts(the_audio, [ShushRule(), CoverEarsRule(), HandSignRule()],
                            the_threshold, the_hold_frames)


def feed(the_shortcuts, the_frame, the_count):
    """Sends one frame the_count times and returns every result."""
    return [the_shortcuts.process(the_frame) for _ in range(the_count)]


# ----- End to end per story -----

def test_held_shush_mutes_microphone(audio):
    """US-1.3: a held shush mutes the microphone and leaves sound on."""
    feed(make_shortcuts(audio), shush_frame(), 5)
    assert audio.is_microphone_muted() and not audio.is_sound_muted()


def test_held_cover_ears_mutes_sound(audio):
    """US-2.3: a held cover ears mutes the sound and leaves the microphone on."""
    feed(make_shortcuts(audio), cover_ears_frame(), 5)
    assert audio.is_sound_muted() and not audio.is_microphone_muted()


def test_thumbs_up_then_down(audio):
    """US-3.1: up to 60, then a release, then down to 50 again."""
    shortcuts = make_shortcuts(audio)
    feed(shortcuts, sign_frame("Thumb_Up"), 5)
    assert audio.get_volume() == 60
    shortcuts.process(make_frame())
    feed(shortcuts, sign_frame("Thumb_Down"), 5)
    assert audio.get_volume() == 50


def test_open_palm_unmutes(audio):
    """US-4.1."""
    audio.mute_microphone()
    audio.mute_sound()
    feed(make_shortcuts(audio), sign_frame("Open_Palm"), 5)
    assert not audio.is_microphone_muted() and not audio.is_sound_muted()


# ----- US-5: threshold and hold timer -----

def test_confidence_just_below_threshold_is_ignored(audio):
    """US-5.1 boundary: 0.59 against 0.60 does nothing."""
    feed(make_shortcuts(audio), shush_frame(0.59), 10)
    assert not audio.is_microphone_muted()


def test_confidence_exactly_at_threshold_counts(audio):
    """US-5.1 boundary: exactly 0.60 counts."""
    feed(make_shortcuts(audio), shush_frame(0.6), 5)
    assert audio.is_microphone_muted()


def test_four_frames_do_not_fire_fifth_does(audio):
    """US-5.2 boundary: hold 5 means frame 5 fires, not frame 4."""
    results = feed(make_shortcuts(audio), shush_frame(), 5)
    assert results == [None, None, None, None, Gesture.SHUSH]


def test_held_gesture_fires_only_once(audio):
    """US-5.3: holding thumbs up for 3 seconds raises the volume once, not 90 times."""
    feed(make_shortcuts(audio), sign_frame("Thumb_Up"), 90)
    assert audio.get_volume() == 60


def test_release_allows_firing_again(audio):
    """US-5.3: after one frame without the gesture, it can fire again."""
    shortcuts = make_shortcuts(audio)
    feed(shortcuts, sign_frame("Thumb_Up"), 5)
    shortcuts.process(make_frame())
    feed(shortcuts, sign_frame("Thumb_Up"), 5)
    assert audio.get_volume() == 70


def test_switching_gesture_restarts_hold(audio):
    """US-5.2: 4 shush frames then 1 cover-ears frame fires nothing."""
    shortcuts = make_shortcuts(audio)
    results = feed(shortcuts, shush_frame(), 4) + [shortcuts.process(cover_ears_frame())]
    assert results == [None] * 5 and not audio.is_microphone_muted()


def test_hold_of_one_fires_immediately(audio):
    """US-5.2 boundary: the smallest hold, 1 frame."""
    assert make_shortcuts(audio, the_hold_frames=1).process(shush_frame()) is Gesture.SHUSH


@pytest.mark.parametrize("the_threshold", [-0.1, 1.1])
def test_threshold_outside_range_raises(audio, the_threshold):
    """US-5.4."""
    with pytest.raises(ValueError):
        make_shortcuts(audio, the_threshold=the_threshold)


def test_hold_frames_below_one_raises(audio):
    """US-5.4 boundary: 0 frames is invalid."""
    with pytest.raises(ValueError):
        make_shortcuts(audio, the_hold_frames=0)


def test_no_rules_raises(audio):
    """At least one rule is needed, or nothing could ever fire."""
    with pytest.raises(ValueError):
        GestureShortcuts(audio, [])


def test_most_confident_gesture_wins(audio):
    """When two rules match, the more confident one is the gesture."""
    frame = make_frame(the_hand_sign="Thumb_Up", the_hand_score=0.95)
    shortcuts = make_shortcuts(audio, the_hold_frames=1)
    assert shortcuts.process(frame) is Gesture.THUMBS_UP


# ----- US-6: bindings -----

def test_rebind_shush_to_mute_sound(audio):
    """US-6.1."""
    shortcuts = make_shortcuts(audio)
    shortcuts.bind(Gesture.SHUSH, AudioAction.MUTE_SOUND)
    feed(shortcuts, shush_frame(), 5)
    assert audio.is_sound_muted() and not audio.is_microphone_muted()


def test_unbound_gesture_does_nothing(audio):
    """US-6.2: unbind thumbs up, then a thumbs up leaves the volume alone."""
    shortcuts = make_shortcuts(audio)
    shortcuts.unbind(Gesture.THUMBS_UP)
    results = feed(shortcuts, sign_frame("Thumb_Up"), 5)
    assert audio.get_volume() == 50 and results[-1] is None
    assert shortcuts.get_binding(Gesture.THUMBS_UP) is None


def test_default_bindings_cover_every_gesture(audio):
    """Every gesture starts bound, so the program works out of the box."""
    shortcuts = make_shortcuts(audio)
    assert all(shortcuts.get_binding(gesture) is not None for gesture in Gesture)


def test_bind_rejects_wrong_types(audio):
    """US-6: only a Gesture can be bound to an AudioAction."""
    with pytest.raises(TypeError):
        make_shortcuts(audio).bind("SHUSH", AudioAction.MUTE_SOUND)
