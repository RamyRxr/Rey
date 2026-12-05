"""Unit tests for rey_art.characters: every character's sheets and animations fit together.

Run from the project folder with Blender's own Python:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art.characters import CHARACTERS, REY  # noqa: E402


class CharactersTest(unittest.TestCase):
    def test_no_two_poses_of_a_character_share_a_name(self) -> None:
        for character in CHARACTERS.values():
            names = [pose.name for sheet in character.sheets for pose in sheet.poses]
            self.assertEqual(len(names), len(set(names)), character.key)

    def test_every_animation_shows_poses_that_are_drawn(self) -> None:
        for character in CHARACTERS.values():
            drawn = {pose.name for sheet in character.sheets for pose in sheet.poses}
            for animation in character.animations:
                for pose, _beats in animation.frames:
                    self.assertIn(pose, drawn, f"{character.key}: {animation.name}")

    def test_every_sheet_has_its_standing_pose(self) -> None:
        for character in CHARACTERS.values():
            drawn = {pose.name for sheet in character.sheets for pose in sheet.poses}
            for sheet in character.sheets:
                self.assertIn(sheet.standing or character.standing, drawn, sheet.file)


class ReyTest(unittest.TestCase):
    def animation(self, name: str) -> list[str]:
        return [pose for animation in REY.animations if animation.name == name for pose, _beats in animation.frames]

    def test_his_idle_breathes_in_and_back_out(self) -> None:
        self.assertEqual(self.animation("idle"), ["idle_1", "idle_2", "idle_3", "idle_4", "idle_3", "idle_2"])

    def test_his_run_and_jump_have_eight_drawings(self) -> None:
        self.assertEqual(len(self.animation("run")), 8)
        self.assertEqual(self.animation("takeoff") + self.animation("jump") + self.animation("land"),
                         [f"jump_{step}" for step in range(1, 9)])

    def test_his_side_and_up_strikes_have_four_drawings(self) -> None:
        for strike in ("strike_1", "strike_2", "strike_3", "strike_up"):
            self.assertEqual(self.animation(strike), [f"{strike}_{step}" for step in range(1, 5)], strike)

    def test_his_second_strike_slashes_in_front_of_him(self) -> None:
        turned = [pose.name for pose in REY.sheets[0].poses if pose.is_mirrored]
        self.assertEqual(turned, ["strike_2_2", "strike_2_3"])


if __name__ == "__main__":
    unittest.main()
