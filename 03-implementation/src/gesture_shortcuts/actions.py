"""
Gesture Shortcuts: the audio actions a gesture can be bound to.

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

from enum import Enum

from gesture_shortcuts.audio import AudioController

## How much one thumbs up or thumbs down changes the volume (US-3).
VOLUME_STEP = 10


class AudioAction(Enum):
    """
    One thing a gesture can do. The value is the readable description.

    Design: an enum so actions are fixed, comparable and printable, with the
    behaviour in a table of small functions instead of an if/elif chain
    (Replace Conditional with a lookup). Each function only calls
    AudioController methods, so every rule about audio lives there.
    """

    MUTE_MICROPHONE = "mute microphone"
    MUTE_SOUND = "mute sound"
    VOLUME_UP = "volume up"
    VOLUME_DOWN = "volume down"
    UNMUTE_ALL = "unmute all"

    @property
    def description(self) -> str:
        """@return: the readable description, such as "volume up"."""
        return self.value

    def perform(self, the_audio: AudioController) -> None:
        """
        Applies this action.

        @param the_audio: the audio to change.
        """
        _PERFORMERS[self](the_audio)


def _unmute_all(the_audio: AudioController) -> None:
    """Unmutes the microphone and the speakers (US-4)."""
    the_audio.unmute_microphone()
    the_audio.unmute_sound()


## What each action does. Defined after the enum because it uses its members.
_PERFORMERS = {
    AudioAction.MUTE_MICROPHONE: lambda the_audio: the_audio.mute_microphone(),
    AudioAction.MUTE_SOUND: lambda the_audio: the_audio.mute_sound(),
    AudioAction.VOLUME_UP: lambda the_audio: the_audio.change_volume(VOLUME_STEP),
    AudioAction.VOLUME_DOWN: lambda the_audio: the_audio.change_volume(-VOLUME_STEP),
    AudioAction.UNMUTE_ALL: _unmute_all,
}
