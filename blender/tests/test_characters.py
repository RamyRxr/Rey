"""Unit tests for rey_art.characters: every character's sheets and animations fit together.

Run from the project folder with Blender's own Python:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from rey_art.characters import CHARACTERS, REY  # noqa: E402
from rey_art.raster import Array, load_image, region_labels  # noqa: E402

FRAMES = Path(__file__).resolve().parents[2] / "assets" / "art" / "characters"
REY_FACES = {   # A pale spot on his face (x, y px) in frames where it is as light as the sheet's background.
    "heal_2": (276, 137), "heal_3": (274, 134), "jump_4": (312, 203), "jump_6": (324, 183),
    "run_1": (303, 198), "run_2": (318, 216), "run_3": (315, 199), "run_4": (301, 222),
    "run_5": (312, 206), "run_6": (310, 204), "run_7": (310, 187), "run_8": (320, 200),
}
SPECK = 40   # A loose part of a frame smaller than this (px) is a speck.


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

    def test_his_idle_is_sixteen_drawings_lined_up_by_what_stays_still(self) -> None:
        self.assertEqual(self.animation("idle"), [f"breeze_{step}" for step in range(1, 17)])
        steady = {pose.name for sheet in REY.sheets for pose in sheet.poses if pose.is_steady}
        self.assertEqual(steady, set(self.animation("idle")))

    def test_he_climbs_ladders_and_chains_seen_from_behind(self) -> None:
        poses = {pose.name: pose for sheet in REY.sheets for pose in sheet.poses}
        self.assertEqual(self.animation("climb"), [f"climb_{step}" for step in range(1, 5)])
        self.assertEqual(self.animation("climb_chain"), [f"chain_{step}" for step in range(1, 5)])
        for name in self.animation("climb") + self.animation("climb_chain"):
            self.assertTrue(poses[name].is_from_behind and not poses[name].is_grounded, name)
        self.assertTrue(all(poses[name].has_props for name in self.animation("climb")))
        self.assertTrue(all(poses[name].has_chain for name in self.animation("climb_chain")))

    def test_his_run_and_jump_have_eight_drawings(self) -> None:
        self.assertEqual(len(self.animation("run")), 8)
        self.assertEqual(self.animation("takeoff") + self.animation("jump") + self.animation("land"),
                         [f"jump_{step}" for step in range(1, 9)])

    def test_his_side_and_up_strikes_have_four_drawings(self) -> None:
        for strike in ("strike_1", "strike_2", "strike_3", "strike_up"):
            self.assertEqual(self.animation(strike), [f"{strike}_{step}" for step in range(1, 5)], strike)

    def test_none_of_his_drawings_is_turned_round(self) -> None:
        turned = [pose.name for sheet in REY.sheets for pose in sheet.poses if pose.is_mirrored]
        self.assertEqual(turned, [])

    def test_getting_hit_down_strike_and_kick_off_a_wall_have_their_own_drawings(self) -> None:
        self.assertEqual(self.animation("hurt"), [f"hurt_{step}" for step in range(1, 5)])
        self.assertEqual(self.animation("strike_down"), ["strike_down_1", "strike_down_2"])
        self.assertEqual(self.animation("bounce"), ["bounce_1", "bounce_2"])
        self.assertEqual(self.animation("wall_kick"), ["wall_push", "wall_leap"])

    def test_his_throw_and_parry_borrow_strike_3_s_thrust_and_strike_1_s_wind_up(self) -> None:
        self.assertEqual(self.animation("throw"), ["strike_3_2", "strike_3_3"])
        self.assertEqual(self.animation("parry"), ["strike_1_1"])

    def test_every_row_of_a_picture_draws_its_poses_at_one_size(self) -> None:
        for sheet in REY.sheets:
            for row in range(sheet.rows):
                poses = sheet.poses[row * sheet.columns:(row + 1) * sheet.columns]
                self.assertEqual(len({pose.size for pose in poses}), 1, f"{sheet.file}, row {row + 1}")

    def test_his_frames_are_twice_his_size_in_the_game(self) -> None:
        self.assertEqual((REY.height, REY.detail), (160.0, 2.0))


class FramesTest(unittest.TestCase):
    """The frames in the game, as blender/build_character.py wrote them."""

    def frame(self, character: str, name: str) -> Array:
        return load_image(FRAMES / character / f"{name}.png", channels=4)

    def test_rey_s_pale_face_has_no_holes(self) -> None:
        for name, (x, y) in REY_FACES.items():
            with self.subTest(name):
                self.assertEqual(float(self.frame("rey", name)[y - 2:y + 3, x - 2:x + 3, 3].min()), 1.0)

    def test_no_hook_is_drawn_with_kobo_as_he_pulls_the_games_own_back(self) -> None:
        sizes = np.bincount(region_labels(self.frame("kobo", "hook_pull")[..., 3] > 0.5).ravel())
        sizes[0] = 0
        self.assertLess(int(np.sort(sizes)[-2]), SPECK, "something is drawn beside him")


if __name__ == "__main__":
    unittest.main()
