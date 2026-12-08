# Design notes

Diagrams: `uml-v1.0-wip.svg` is the full class diagram with every member, and
`class-diagram.png` is a picture of it. `class-diagram.mmd` is the same design in
Mermaid (the assignment's text format; paste it into mermaid.live to render it).
Both are a **work-in-progress snapshot** of the planned design; the final diagram
is redrawn from the code at release.

Language: Python 3.12 on Windows 10/11 (approved by the instructor as long as the
work is test-driven). Webcam: OpenCV. Body and hand tracking: Google MediaPipe
(Pose Landmarker and Gesture Recognizer). Windows audio: pycaw. Tests: pytest.

## Key decisions

- **The camera is kept at the edge, so the logic can be tested without one.**
  `GestureCamera` is the only class that touches OpenCV or MediaPipe. It turns each
  MediaPipe result into our own `BodyFrame` (plain points with a visibility score).
  Every rule, the threshold, the hold timer and the bindings only see `BodyFrame`,
  so pytest feeds them hand-made frames. This is what makes test-driven work possible
  for a webcam app. (US-1 to US-6)
- **Each gesture is its own rule class (Strategy pattern).** `GestureRule` is
  abstract with one method, `detect(frame)`. `ShushRule`, `CoverEarsRule` and
  `HandSignRule` each hold one rule, so adding a gesture means adding a class, not
  editing a long if/else. `GestureShortcuts` asks every rule and keeps the most
  confident detection. (US-1, US-2, US-3, US-4)
- **Audio goes through an abstract `AudioController` (Adapter pattern).**
  `WindowsAudio` adapts pycaw's COM calls to five simple methods; `MemoryAudio`
  keeps the same state in memory for tests and for `--dry-run`. The 0 to 100
  clamp lives once, in the base class's `change_volume`, so neither subclass can
  get it wrong. (US-3, US-4)
- **Validation happens where values are created.** `Detection` rejects a
  confidence outside 0.0 to 1.0 when it is built; `GestureShortcuts` rejects a bad
  threshold or hold count in its constructor. After that, the rest of the code can
  trust the values. (US-5.4)
- **Immutable data, one mutable owner.** `Point`, `BodyFrame` and `Detection` are
  frozen dataclasses: a frame never changes after the camera makes it. The only
  state that changes is the hold timer inside `GestureShortcuts` and the audio
  state inside the `AudioController`. (US-5.2, US-5.3)

## Story-to-class map

| User story | Class(es) and method(s) |
| --- | --- |
| US-1 shush mutes mic | `ShushRule.detect`, `AudioAction.MUTE_MICROPHONE`, `AudioController.mute_microphone` |
| US-2 cover ears mutes sound | `CoverEarsRule.detect`, `AudioAction.MUTE_SOUND`, `AudioController.mute_sound` |
| US-3 thumbs up/down volume | `HandSignRule.detect`, `AudioAction.VOLUME_UP` / `VOLUME_DOWN`, `AudioController.change_volume` |
| US-4 open palm unmutes | `HandSignRule.detect`, `AudioAction.UNMUTE_ALL` |
| US-5 ignore unsure/brief | `Detection` (validation), `GestureShortcuts.process`, `_track` |
| US-6 rebind | `GestureShortcuts.bind`, `unbind`, `get_binding` |
| US-7 see the camera | `GestureCamera.run` |
