"""
Gesture Shortcuts: tests for the audio side (US-1.3, US-2.3, US-3, US-4)
using MemoryAudio, the in-memory AudioController.

WindowsAudio talks to real Windows devices, so it is checked by hand
(see 04-testing/bugs.md) rather than here.
"""

import pytest

from gesture_shortcuts.actions import AudioAction
from gesture_shortcuts.audio import MemoryAudio


def test_new_audio_is_on_at_fifty(audio):
    """Starting state from the requirements' assumptions."""
    assert (audio.is_microphone_muted(), audio.is_sound_muted(), audio.get_volume()) == (False, False, 50)


def test_mute_microphone_leaves_sound_on(audio):
    """US-1.3."""
    AudioAction.MUTE_MICROPHONE.perform(audio)
    assert audio.is_microphone_muted() and not audio.is_sound_muted()


def test_mute_sound_leaves_microphone_on(audio):
    """US-2.3."""
    AudioAction.MUTE_SOUND.perform(audio)
    assert audio.is_sound_muted() and not audio.is_microphone_muted()


def test_volume_up_from_fifty(audio):
    """US-3.1: 50 becomes 60."""
    AudioAction.VOLUME_UP.perform(audio)
    assert audio.get_volume() == 60


def test_volume_up_clamps_at_hundred():
    """US-3.2 boundary: 95 becomes 100, not 105."""
    audio = MemoryAudio(95)
    AudioAction.VOLUME_UP.perform(audio)
    assert audio.get_volume() == 100


def test_volume_down_clamps_at_zero():
    """US-3.3 boundary: 5 becomes 0, not -5."""
    audio = MemoryAudio(5)
    AudioAction.VOLUME_DOWN.perform(audio)
    assert audio.get_volume() == 0


def test_unmute_all_restores_both_and_keeps_volume():
    """US-4.1 and US-4.2."""
    audio = MemoryAudio(40)
    audio.mute_microphone()
    audio.mute_sound()
    AudioAction.UNMUTE_ALL.perform(audio)
    assert (audio.is_microphone_muted(), audio.is_sound_muted(), audio.get_volume()) == (False, False, 40)


@pytest.mark.parametrize("the_volume", [-1, 101])
def test_memory_audio_rejects_volume_out_of_range(the_volume):
    """US-5.4: a starting volume must be 0 to 100."""
    with pytest.raises(ValueError):
        MemoryAudio(the_volume)


@pytest.mark.parametrize("the_volume", [0, 100])
def test_memory_audio_accepts_volume_limits(the_volume):
    """Boundary: exactly 0 and exactly 100 are allowed."""
    assert MemoryAudio(the_volume).get_volume() == the_volume


def test_every_action_has_a_description():
    """The overlay prints actions, so none may be blank."""
    assert all(action.description for action in AudioAction)
