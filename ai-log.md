# AI Log

## Entry 1
- Stage: Requirements
- Who / Tool: Sir / Claude
- Prompt (summary): Turn our idea (shush to mute, cover ears to mute sound) into user stories with testable acceptance criteria.
- What we kept: 7 user stories, criteria with IDs (US-1.1 and so on), the "measure in shoulder widths" rule, the out-of-scope list.
- What we changed or rejected: The first draft was a Java console program with no camera; we threw it out when we decided to use the real webcam and Python.
- Was it right? Mostly. It first scoped too small (no camera); our scope change fixed that.

## Entry 2
- Stage: Requirements
- Who / Tool: Sir / Claude
- Prompt (summary): Find existing open-source projects like ours and recommend a tech stack for webcam body tracking on Windows.
- What we kept: Python, OpenCV, MediaPipe (pose and gesture recognizer), pycaw, pytest.
- What we changed or rejected: Rejected a browser app, because a web page cannot change Windows volume.
- Was it right? Yes; the repos it found were mostly "pinch to set volume" tutorials, useful only for ideas.

## Entry 3
- Stage: Design
- Who / Tool: Sir / Claude
- Prompt (summary): Design classes so the gesture logic can be tested without a webcam; draw the UML as SVG and Mermaid.
- What we kept: Camera kept at the edge (`BodyFrame`), one rule class per gesture (Strategy), `AudioController` with a Windows and an in-memory version (Adapter).
- What we changed or rejected: The design has 14 types, more than the handout's 3 to 5; we kept it because the instructor allowed our own stack and the camera split is what makes testing possible.
- Was it right? Yes. Later code matched the diagram except for an added `the_audio` parameter on `GestureCamera`.

## Entry 4
- Stage: Testing (written before Implementation)
- Who / Tool: Sir / Claude
- Prompt (summary): Write pytest tests from the acceptance criteria before any code exists, with boundary and exception cases.
- What we kept: 72 tests, including boundaries at 99% and 101% of each radius and exactly at the 0.60 threshold.
- What we changed or rejected: The 2 hand-written tests are left for us to write in `test_hand_written.py`.
- Was it right? Yes; all tests failed first (no code), then passed once the code was written.

## Entry 5
- Stage: Implementation
- Who / Tool: Sir / Claude
- Prompt (summary): Implement the modules until the tests pass, then the webcam loop with MediaPipe 1.3.
- What we kept: All modules. Claude checked the MediaPipe 1.3 and pycaw source to use their current functions and ran the MediaPipe calls on a test image.
- What we changed or rejected: The first loop draft skipped frames where nobody was in view, which broke re-firing (Bug 2 in bugs.md).
- Was it right? Mostly; see bugs.md. Not yet tried on a real Windows webcam.

## Entry 6
- Stage: Testing
- Who / Tool: Sir / Claude
- Prompt (summary): Break the code on purpose and check that the tests catch it.
- What we kept: The six mutations and results in bugs.md.
- What we changed or rejected: Claude's first mutation script gave a false result because of cached `.pyc` files (Bug 1); we reran with caching off.
- Was it right? After the fix, yes.

## Entry 7
- Stage: Release
- Who / Tool: Sir / Claude
- Prompt (summary): Write the README, backlog and this log.
- What we kept: Build steps for PowerShell, known issues, 5 backlog items.
- What we changed or rejected: TODO after we follow the README on the demo laptop.
- Was it right? TODO

## Reflection

TODO (Sir and Maddy, 3 to 5 sentences, in your own words): Where did AI help most?
Where was it wrong or misleading? What would you do without it next time?
