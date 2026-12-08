"""
Gesture Shortcuts: command-line entry point. Run "python run.py" from the project root.

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

import argparse
import sys

from gesture_shortcuts import __version__
from gesture_shortcuts.audio import MemoryAudio
from gesture_shortcuts.camera import GestureCamera
from gesture_shortcuts.rules import CoverEarsRule, HandSignRule, ShushRule
from gesture_shortcuts.shortcuts import DEFAULT_HOLD_FRAMES, DEFAULT_THRESHOLD, GestureShortcuts

## Exit code when Windows audio is not available.
EXIT_NO_AUDIO = 2


def make_audio(the_dry_run: bool):
    """
    Chooses the audio: real Windows audio, or in memory for --dry-run.

    Design: the one place that picks the AudioController, so the rest of the
    program never checks the operating system.

    @param the_dry_run: True to change nothing on the computer.
    @return: the AudioController, or None if Windows audio is not available.
    """
    audio = MemoryAudio() if the_dry_run else None
    if audio is None:
        try:
            from gesture_shortcuts.audio import WindowsAudio
            audio = WindowsAudio()
        except (ImportError, OSError) as error:
            print(f"Windows audio is not available ({error}). Try --dry-run.", file=sys.stderr)
    return audio


def main(the_args=None) -> int:
    """
    Parses the options, then runs the webcam loop.

    @param the_args: command-line words, or None for sys.argv.
    @return: the process exit code.
    """
    parser = argparse.ArgumentParser(description=f"Gesture Shortcuts {__version__}")
    parser.add_argument("--dry-run", action="store_true", help="show gestures but change no real audio")
    parser.add_argument("--camera", type=int, default=0, help="webcam number (default 0)")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD, help="confidence needed, 0 to 1")
    parser.add_argument("--hold", type=int, default=DEFAULT_HOLD_FRAMES, help="frames to hold a gesture")
    options = parser.parse_args(the_args)
    audio = make_audio(options.dry_run)
    code = EXIT_NO_AUDIO
    if audio is not None:
        shortcuts = GestureShortcuts(audio, [ShushRule(), CoverEarsRule(), HandSignRule()],
                                     options.threshold, options.hold)
        GestureCamera(shortcuts, audio, options.camera).run()
        code = 0
    return code


if __name__ == "__main__":
    sys.exit(main())
