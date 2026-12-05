"""Unit tests for blender/build_character.py's file handling.

Run from the project folder with Blender's own Python:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from build_character import remove_stale  # noqa: E402


class RemoveStaleTest(unittest.TestCase):
    def test_frames_no_animation_shows_go_with_their_import_files(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            for file in ("run_1.png", "run_1.png.import", "ready.png", "ready.png.import",
                         "fall.png.import", "frames.json"):
                (folder / file).write_text("x")
            remove_stale(folder, {"run_1"})
            self.assertEqual(sorted(path.name for path in folder.iterdir()),
                             ["frames.json", "run_1.png", "run_1.png.import"])


if __name__ == "__main__":
    unittest.main()
