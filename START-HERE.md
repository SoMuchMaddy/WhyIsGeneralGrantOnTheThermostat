# START HERE: SDLC Exercise Starter Project

This project is already set up for the exercise: the folder layout matches the
submission, JUnit 5 is configured, and there are templates for every artifact.

## Setup (do this first, about 3 minutes)

1. **Rename this folder** from `TeamName_SDLC` to your team name, for example
   `RedPandas_SDLC`.
2. In IntelliJ choose **File > Open** and select this folder (the one containing
   `SDLC.iml`). Choose **Trust Project** if asked.
3. **Wait for the JUnit download.** On first open IntelliJ fetches JUnit 5 from
   Maven Central (needs internet). Watch the progress bar at the bottom.
4. If IntelliJ says **"Project JDK is not defined"**, click **Setup SDK** and
   pick any JDK 21 (or newer).
5. Run **All Tests** from the run configuration menu (top right). The six example
   tests in `TemperatureTest` should pass (green).
6. Run **Main**. It should print "SDLC starter project is set up correctly."

If steps 5 and 6 work, you're ready. Delete the `example` package (in both
`src` and `test`) once you've added your own classes.

### If JUnit shows red

Open **File > Project Structure > Libraries**, select `junit.jupiter`, and
click the refresh/download icon. Or hover over a red `@Test` and choose
**Add 'JUnit5' to classpath**.

## Where everything goes

| Stage | Folder | Files you fill in |
| --- | --- | --- |
| Kickoff | (root) | `team.md` |
| 1. Requirements | `01-requirements/` | `requirements.md` |
| 2. Design | `02-design/` | `class-diagram.mmd`, `class-diagram.png` (you add), `design-notes.md` |
| 3. Implementation | `03-implementation/src/` | Your `.java` files, in `edu.uw.tcss305.model` |
| 4. Testing | `04-testing/` | Tests in `test/`, `test-results.png` (you add), `bugs.md` |
| 5. Release | `05-release/` | `README.md`, `backlog.md` |
| Throughout | (root) | `ai-log.md` |

Source code lives in `03-implementation/src` and tests in `04-testing/test`.
IntelliJ already knows this, so **New > Java Class** in those folders just works.
Put each test class in the **same package** as the class it tests.

## Submitting

Zip this whole folder as `YourTeamName_SDLC.zip`. Before zipping, delete the
`out/` folder if it exists. Delete `START-HERE.md` too, or leave it; either is fine.
