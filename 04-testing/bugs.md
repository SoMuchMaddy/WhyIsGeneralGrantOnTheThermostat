# Bugs found

`test-results.png` shows `python -m pytest -v` with all 72 tests passing (run on
2026-12-08 in a Linux cloud session). Retake it on the demo laptop before submitting.

How we tested (test-driven): every test in `04-testing/test/` was written from the
acceptance criteria in `requirements.md` and committed while the code did not exist
yet (the suite failed with `ModuleNotFoundError`). Then the code was written until
the suite passed.

## Bug 1: A mutation check blamed the wrong test
- **Found by:** the mutation check below. Changing `>=` to `>` in the hold timer was
  reported as caught by `test_confidence_exactly_at_threshold_counts`, a threshold
  test that has nothing to do with the hold timer.
- **What went wrong:** expected about 10 hold-timer tests to fail; the report showed 1
  unrelated failure.
- **Cause:** our mutation script edited and restored the file within the same second.
  Python reused the old compiled `.pyc` file (it checks the file's time and size), so
  pytest ran the previous mutation's code, not the new one.
- **Fix:** run each mutation with `python -m pytest -p no:cacheprovider` and
  `PYTHONDONTWRITEBYTECODE=1`. Rerun alone, the hold-timer mutation broke 10 tests,
  including `test_four_frames_do_not_fire_fifth_does`.
- **Did AI write the buggy code?** Yes. Claude wrote the mutation script.

## Bug 2: A gesture could not fire twice if the user left the camera view
- **Found by:** design review of the camera loop, before it ran.
- **What went wrong:** the hold timer only resets on a frame without the gesture. When
  nobody is in view, the camera adapter returns `None`, and the first draft skipped
  those frames. So a thumbs up, then walking away, then another thumbs up would never
  fire the second time (US-5.3).
- **Cause:** "nothing seen" was treated as "no frame" instead of "a frame with no gesture".
- **Fix:** `GestureCamera.run` sends `frame or BodyFrame()` (an empty frame) to
  `GestureShortcuts.process`, so an empty room resets the timer.
  `test_release_allows_firing_again` covers the reset.
- **Did AI write the buggy code?** Yes, in the first draft of the loop.

## Mutation check

We broke the code on purpose six times. Each break was caught:

| Change made | Test(s) that failed |
| --- | --- |
| Threshold `>=` to `>` in `GestureShortcuts._best_detection` | `test_confidence_exactly_at_threshold_counts` |
| Hold timer `>=` to `>` in `GestureShortcuts._track` | 10 tests, including `test_four_frames_do_not_fire_fifth_does` |
| Never mark a gesture as fired | `test_held_gesture_fires_only_once` |
| Remove the 0 to 100 clamp in `AudioController.change_volume` | `test_volume_up_clamps_at_hundred`, `test_volume_down_clamps_at_zero` |
| Cover ears accepts one ear | `test_cover_ears_needs_both_hands` |
| Double the shush and cover-ears radius | `test_shush_not_detected_just_outside_radius`, `test_cover_ears_not_detected_just_outside_radius` |

## Checked by hand (cannot be unit-tested)

Run `python run.py` on Windows and tick each one:

- [ ] US-7.1 The webcam window opens, green dots follow the face, shoulders and hands, and a fired gesture's name shows at the bottom.
- [ ] US-1 Shush for half a second: the Windows microphone shows muted in Sound settings.
- [ ] US-2 Cover both ears: the speaker icon in the taskbar shows muted.
- [ ] US-3 Thumbs up and thumbs down: the Windows volume moves by 10.
- [ ] US-4 Open palm: microphone and speakers unmute.
- [ ] US-7.2 Pressing `q` closes the window and the webcam light goes off.
