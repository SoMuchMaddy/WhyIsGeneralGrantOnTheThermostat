"""
Gesture Shortcuts: the audio controls that gestures change.

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

from abc import ABC, abstractmethod

## Lowest volume.
MIN_VOLUME = 0

## Highest volume.
MAX_VOLUME = 100

## Starting volume of MemoryAudio.
DEFAULT_VOLUME = 50


class AudioController(ABC):
    """
    The microphone, speaker mute and volume of one computer.

    Design: the target interface of the Adapter pattern. WindowsAudio adapts
    pycaw to it; MemoryAudio is an in-memory stand-in for tests and --dry-run.
    change_volume is written once here and calls the _apply_volume hook
    (Template Method), so the 0 to 100 clamp (US-3.2, US-3.3) cannot be
    forgotten by a subclass.
    """

    @abstractmethod
    def is_microphone_muted(self) -> bool:
        """@return: True if the microphone is muted."""

    @abstractmethod
    def is_sound_muted(self) -> bool:
        """@return: True if the speakers are muted."""

    @abstractmethod
    def get_volume(self) -> int:
        """@return: the speaker volume, 0 to 100."""

    @abstractmethod
    def mute_microphone(self) -> None:
        """Mutes the microphone. Muting twice is harmless (US-1)."""

    @abstractmethod
    def unmute_microphone(self) -> None:
        """Unmutes the microphone."""

    @abstractmethod
    def mute_sound(self) -> None:
        """Mutes the speakers without changing the volume level (US-4.2)."""

    @abstractmethod
    def unmute_sound(self) -> None:
        """Unmutes the speakers."""

    @abstractmethod
    def _apply_volume(self, the_volume: int) -> None:
        """
        Sets the volume. Only change_volume calls this, with a clamped value.

        @param the_volume: the new volume, already 0 to 100.
        """

    def change_volume(self, the_delta: int) -> None:
        """
        Changes the volume by an amount, kept within 0 to 100.

        Design: clamps instead of raising, because a thumbs up at 95 should
        give 100, not an error (US-3.2).

        @param the_delta: the amount to add; negative to lower.
        """
        self._apply_volume(max(MIN_VOLUME, min(MAX_VOLUME, self.get_volume() + the_delta)))


class MemoryAudio(AudioController):
    """
    Audio state kept in memory; changes nothing on the computer.

    Design: a real, simple implementation rather than a mock, so the same class
    serves the tests and the --dry-run demo on any operating system.
    """

    def __init__(self, the_volume: int = DEFAULT_VOLUME):
        """
        @param the_volume: the starting volume, 0 to 100.
        @raise ValueError: if the_volume is outside 0 to 100.
        """
        if not MIN_VOLUME <= the_volume <= MAX_VOLUME:
            raise ValueError(f"Volume must be {MIN_VOLUME} to {MAX_VOLUME}, got {the_volume}")
        ## Whether the microphone is muted.
        self._my_mic_muted = False
        ## Whether the speakers are muted.
        self._my_sound_muted = False
        ## The speaker volume.
        self._my_volume = the_volume

    def is_microphone_muted(self) -> bool:
        """@return: True if the microphone is muted."""
        return self._my_mic_muted

    def is_sound_muted(self) -> bool:
        """@return: True if the speakers are muted."""
        return self._my_sound_muted

    def get_volume(self) -> int:
        """@return: the speaker volume."""
        return self._my_volume

    def mute_microphone(self) -> None:
        """Mutes the microphone."""
        self._my_mic_muted = True

    def unmute_microphone(self) -> None:
        """Unmutes the microphone."""
        self._my_mic_muted = False

    def mute_sound(self) -> None:
        """Mutes the speakers."""
        self._my_sound_muted = True

    def unmute_sound(self) -> None:
        """Unmutes the speakers."""
        self._my_sound_muted = False

    def _apply_volume(self, the_volume: int) -> None:
        """Stores the clamped volume."""
        self._my_volume = the_volume


class WindowsAudio(AudioController):
    """
    The real Windows default microphone and speakers, through pycaw.

    Design: the adapter. pycaw speaks COM (SetMute(1, None), volume as 0.0 to
    1.0); this class turns that into the five plain calls above. pycaw is
    imported inside the constructor so the rest of the package, and every test,
    runs on computers without it. Checked by hand on Windows (see bugs.md).
    """

    def __init__(self):
        """
        Connects to the default speakers and microphone.

        @raise ImportError: if pycaw is not installed (not on Windows).
        """
        from pycaw.pycaw import AudioUtilities  # Windows-only, see class design note.
        ## The default speakers (pycaw AudioDevice).
        self._my_speakers = AudioUtilities.GetSpeakers()
        ## The default microphone (pycaw AudioDevice).
        self._my_microphone = AudioUtilities.CreateDevice(AudioUtilities.GetMicrophone())

    def is_microphone_muted(self) -> bool:
        """@return: True if the Windows microphone is muted."""
        return bool(self._my_microphone.EndpointVolume.GetMute())

    def is_sound_muted(self) -> bool:
        """@return: True if the Windows speakers are muted."""
        return bool(self._my_speakers.EndpointVolume.GetMute())

    def get_volume(self) -> int:
        """@return: the Windows speaker volume, rounded to a whole number."""
        return round(self._my_speakers.volume_percent)

    def mute_microphone(self) -> None:
        """Mutes the Windows microphone."""
        self._my_microphone.EndpointVolume.SetMute(1, None)

    def unmute_microphone(self) -> None:
        """Unmutes the Windows microphone."""
        self._my_microphone.EndpointVolume.SetMute(0, None)

    def mute_sound(self) -> None:
        """Mutes the Windows speakers."""
        self._my_speakers.EndpointVolume.SetMute(1, None)

    def unmute_sound(self) -> None:
        """Unmutes the Windows speakers."""
        self._my_speakers.EndpointVolume.SetMute(0, None)

    def _apply_volume(self, the_volume: int) -> None:
        """Sets the Windows speaker volume, the same scale as the volume mixer."""
        self._my_speakers.volume_percent = the_volume
