"""
Gesture Shortcuts: control Windows audio with upper-body gestures seen by a webcam.

Design: the package is split so that only camera.py knows about OpenCV and
MediaPipe and only audio.WindowsAudio knows about pycaw. Everything else is
plain Python that pytest can drive with hand-made frames.

@author Sir (Koolaidafro), with Claude
@version 1.0
"""

## Version of the program, major.minor.
__version__ = "1.0"
