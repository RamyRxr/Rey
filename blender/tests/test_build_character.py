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

import json  # noqa: E402

import numpy as np  # noqa: E402

from build_character import remove_stale, write  # noqa: E402
from rey_art.characters import Animation, Character  # noqa: E402
from rey_art.sprite_sheet import Frames  # noqa: E402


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


class WriteTest(unittest.TestCase):
    def test_frames_drawn_bigger_than_the_game_says_how_much_to_shrink_them(self) -> None:
        character = Character("hero", (), (0.5, 0.5, 0.5), "idle", 160.0,
                              (Animation("idle", (("idle", 1.0),), 1.0),), detail=2.0)
        frames = Frames((("idle", np.zeros((8, 6, 4), np.float32)),), (3, 7))
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            write(character, frames, folder)
            data = json.loads((folder / "frames.json").read_text())
        self.assertEqual(data["scale"], 0.5)
        self.assertEqual((data["canvas"], data["feet"]), ([6, 8], [3, 7]))


if __name__ == "__main__":
    unittest.main()
