# Design notes

Also add `class-diagram.png` to this folder (exported from mermaid.live, or a
clear photo of a whiteboard sketch).

Explain 3 to 5 key decisions. Examples of good questions to answer: Why does
this interface exist? Where does input validation happen? Which classes are
immutable, and why? Which user story does each class support?

- The AudioControl interface separates audio control operations from gesture processing, allowing 
different implementations without modifying the gesture controller.
- The SimulatedAudioControl class maintains the microphone and speaker mute states using private 
boolean fields to ensure encapsulation.
- The GestureController class handles incoming gestures and determines which audio operation to 
perform.
- The Gesture enum defines supported gestures as fixed constants, preventing unsupported gesture 
values. Unknown gestures do not change either audio state.
- Constructor and method arguments are validated to prevent null inputs. Gesture recognition and 
audio controls are simulated to allow testing without a webcam or operating system integration.

## Story-to-class map

| User story | Class(es) and method(s) |
| --- | --- |
| US-1: Toggle microphone mute using a shushing gesture | GestureController.handleGesture(), AudioControl.toggleMicrophoneMute() |
| US-2: Toggle speaker mute by covering ears | GestureController.handleGesture(), AudioControl.toggleSpeakerMute() |
| US-3: View current microphone and speaker states | AudioControl.isMicrophoneMuted(), AudioControl.isSpeakerMuted() |
| US-4: Ignore unrecognized gestures | GestureController.handleGesture() |
