# Requirements: Gesture Shortcuts

Version 1.0 | Last updated 2026-12-08 | Status: draft for the Product Owner (Maddy) to approve

## Problem statement

People at a Windows PC often need to mute or change their audio fast with no
keyboard in reach: eating, holding a controller, or sitting back from a video call.
Gesture Shortcuts watches the user's upper body through the PC webcam and turns a
few simple poses (the shush pose, covering the ears, a thumbs up) into system audio
actions, while ignoring poses it is not sure about so it never acts by accident.

## How a gesture is judged

- The camera reports body points (mouth, ears, shoulders, wrists, index fingers)
  and a hand sign, each with a confidence from 0.0 to 1.0.
- Distances are measured in **shoulder widths**, so the rules work whether the
  user sits close to the camera or far from it.
- A gesture **fires once** when it has been seen in a row for a set number of
  frames (default 5), and cannot fire again until the user drops the pose. This
  stops one held pose from firing 30 times a second.

## User stories

Each acceptance criterion has an ID (`US-n.m`). The pytest test for it names the
same ID in its docstring.

### US-1: Shush to mute the microphone
As a person on a call, I want to hold my index finger to my lips so that my
microphone mutes without touching the keyboard.

Acceptance criteria:
- US-1.1 Given an index fingertip within 0.35 shoulder widths of the mouth, when the frame is checked, then a shush is detected.
- US-1.2 Given both index fingertips farther than 0.35 shoulder widths from the mouth, when the frame is checked, then no shush is detected.
- US-1.3 Given the microphone is on, when a shush fires, then the microphone is muted and the speaker sound stays on.

### US-2: Cover ears to mute the sound
As a person watching a loud video, I want to cover both ears with my hands so that
the PC sound mutes.

Acceptance criteria:
- US-2.1 Given both hands within 0.45 shoulder widths of their ears, when the frame is checked, then cover ears is detected.
- US-2.2 Given only one hand at an ear, when the frame is checked, then cover ears is not detected.
- US-2.3 Given the sound is on, when cover ears fires, then the sound is muted and the microphone stays on.

### US-3: Thumbs up or down to change the volume
As a listener, I want a thumbs up or thumbs down so that the volume goes up or down by 10.

Acceptance criteria:
- US-3.1 Given the volume is 50, when a thumbs up fires, then the volume is 60.
- US-3.2 Given the volume is 95, when a thumbs up fires, then the volume is 100 (never above 100).
- US-3.3 Given the volume is 5, when a thumbs down fires, then the volume is 0 (never below 0).

### US-4: Open palm to unmute everything
As a person coming back to my desk, I want to show an open palm so that my
microphone and sound both come back on.

Acceptance criteria:
- US-4.1 Given the microphone and sound are muted, when an open palm fires, then both are unmuted.
- US-4.2 Given the volume is 40, when an open palm fires, then the volume is still 40.

### US-5: Ignore unsure or brief gestures
As a user, I want unsure or passing poses ignored so that scratching my face does
not mute me.

Acceptance criteria:
- US-5.1 Given the threshold is 0.60, when a gesture has confidence 0.59, then it does not count; at exactly 0.60 it counts.
- US-5.2 Given hold frames is 5, when a gesture is seen in 4 frames in a row, then nothing fires; on the 5th frame it fires.
- US-5.3 Given a gesture has fired, when the user keeps holding it, then it does not fire again until a frame without it.
- US-5.4 When a confidence below 0.0 or above 1.0, a threshold outside 0.0 to 1.0, or hold frames below 1 is given, then a ValueError is raised.

### US-6: Change what a gesture does
As a user, I want to bind a gesture to a different action so that the shortcuts fit how I work.

Acceptance criteria:
- US-6.1 Given shush is bound to "mute microphone", when I bind shush to "mute sound" and a shush fires, then the sound is muted and the microphone stays on.
- US-6.2 Given I unbind thumbs up, when a thumbs up fires, then the volume does not change.

### US-7: See what the camera sees
As a user, I want a window showing my webcam with the detected gesture and the
audio state so that I know the program is working.

Acceptance criteria (checked by hand, see `04-testing/bugs.md`):
- US-7.1 Given the program is running, when I make a gesture, then its name appears on the video.
- US-7.2 When I press `q`, then the window closes and the camera is released.

## Out of scope

Version 1.0 will NOT:

- Control real audio on macOS or Linux. Windows 10 and 11 only; a `--dry-run` mode works anywhere and changes nothing.
- Track more than one person, or track the lower body.
- Let the user record new gestures. The five built in are fixed.
- Save gesture bindings to a file; they reset each run.
- Control anything other than audio (no media keys, no app switching, no mouse).

## Assumptions

- Volume is a whole number from 0 to 100; the step is 10.
- The default confidence threshold is 0.60 and the default hold is 5 frames (about
  a sixth of a second at 30 frames per second). Both can be changed on the command line.
