"""
Gesture Shortcuts: starts the program from the project root ("python run.py --dry-run").

Design: adds 03-implementation/src to the import path, because the assignment's
folder layout keeps source there rather than at the root.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "03-implementation" / "src"))

from gesture_shortcuts.__main__ import main  # noqa: E402  (path must be set first)

sys.exit(main())
