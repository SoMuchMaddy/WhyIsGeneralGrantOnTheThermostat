# Gesture Shortcuts (version 1.0)

Gesture Shortcuts lets you control your Windows PC's audio without a keyboard. It
watches your upper body through the webcam: hold a finger to your lips to mute the
microphone, cover your ears to mute the sound, give a thumbs up or down to change
the volume by 10, and show an open palm to unmute everything. It is for anyone on a
call, eating, or sitting back from the desk. A pose must be held for about a sixth
of a second and the tracker must be fairly sure, so a passing hand does not trigger it.

## Requirements

- Windows 10 or 11 with a webcam (for real audio control)
- Python 3.12 (3.10 to 3.13 also work)
- Internet on the first run, to download two small MediaPipe model files (about 13 MB)

## How to build and run

1. Open a terminal (PowerShell) in the project folder, the one with `run.py`.
2. Create and turn on a virtual environment:
   `python -m venv .venv` then `.venv\Scripts\Activate.ps1`
3. Install the libraries: `pip install -r requirements.txt`
4. Try it without touching your real audio: `python run.py --dry-run`
5. Run it for real: `python run.py`. Press `q` in the video window to quit.

Options: `--camera 1` picks another webcam, `--threshold 0.7` makes it stricter,
`--hold 10` makes you hold a pose longer.

## How to run the tests

1. With the virtual environment on, run `python -m pytest -v` in the project folder.
2. All 72 tests should pass. They need no webcam and run on any operating system.
   (In PyCharm or VS Code you can also run them from the Testing panel.)

## Known issues and limitations

- Real audio control is Windows only; on macOS or Linux use `--dry-run`.
- Bright light behind you or a dark room lowers tracking confidence, so gestures may be ignored.
- Only one person is tracked. If two people are in view, it may follow either one.
- Bindings cannot be changed from the command line yet, and reset each run.
- The shush and cover-ears distances were tuned on test data, not yet on many real people.

## Team

Maddy (Product Owner), Sir (Architect, Developer, Tester / QA). Built with Claude as an AI teammate.
