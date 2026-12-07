"""Unit tests for blender/rey_art/hud.py: cutting the HUD's pieces and lining them up.

Run from the project folder with Blender's own Python:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from rey_art.hud import DETAIL, GROUPS, Group, Piece, build_group, glass_of  # noqa: E402
from rey_art.raster import Array  # noqa: E402

BACKGROUND = 0.85   # The pictures' plain light grey.
NEAR = 1.0          # px: lined up this closely.


def picture(width: int, height: int) -> Array:
    return np.full((height, width, 3), BACKGROUND, np.float32)


def disc(image: Array, middle: tuple[float, float], radius: float, colour: tuple[float, float, float]) -> Array:
    """The image with a disc painted on it."""
    ys, xs = np.indices(image.shape[:2])
    inside = (xs + 0.5 - middle[0]) ** 2 + (ys + 0.5 - middle[1]) ** 2 <= radius ** 2
    return np.where(inside[..., None], np.asarray(colour, np.float32), image)


def drawn(image: Array) -> tuple[float, float, float, float]:
    """The middle (x, y), width and height of what is drawn on a canvas."""
    ys, xs = np.nonzero(image[..., 3] > 0.5)
    return ((xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2,
            float(xs.max() - xs.min() + 1), float(ys.max() - ys.min() + 1))


class GroupTest(unittest.TestCase):
    def setUp(self) -> None:
        sheet = picture(200, 100)
        sheet[20:80, 20:60] = (0.2, 0.3, 0.4)     # The first piece: 60 px tall.
        sheet[35:65, 130:170] = (0.6, 0.2, 0.1)   # The second: smaller, and lower.
        self.group = Group("test.png", 2, 20.0, (Piece("first", 0), Piece("second", 1)))
        self.pieces = dict(build_group(self.group, sheet))

    def test_a_picture_in_rows_is_cut_across_each_row_then_down(self) -> None:
        sheet = picture(200, 200)
        sheet[20:80, 20:60] = (0.2, 0.3, 0.4)       # Top left: 60 px tall...
        sheet[30:70, 130:170] = (0.6, 0.2, 0.1)     # ...top right: 40...
        sheet[120:150, 20:60] = (0.1, 0.5, 0.2)     # ...bottom left: 30...
        sheet[110:190, 130:170] = (0.5, 0.5, 0.1)   # ...bottom right: 80.
        group = Group("test.png", 2, 60.0 / DETAIL, tuple(Piece(f"piece_{cell}", cell) for cell in range(4)), rows=2)
        heights = [drawn(image)[3] for _name, image in build_group(group, sheet)]
        for height, expected in zip(heights, (60.0, 40.0, 30.0, 80.0)):
            self.assertLessEqual(abs(height - expected), NEAR)

    def test_a_group_s_pieces_line_up_on_canvases_of_one_size(self) -> None:
        first, second = self.pieces["first"], self.pieces["second"]
        self.assertEqual(first.shape, second.shape)
        self.assertLessEqual(abs(drawn(first)[0] - drawn(second)[0]), NEAR)
        self.assertLessEqual(abs(drawn(first)[1] - drawn(second)[1]), NEAR)

    def test_its_first_piece_is_its_height_in_the_game_times_the_detail(self) -> None:
        self.assertAlmostEqual(drawn(self.pieces["first"])[3], 20.0 * DETAIL, delta=NEAR)

    def test_its_other_pieces_keep_their_size_against_the_first(self) -> None:
        self.assertAlmostEqual(drawn(self.pieces["second"])[3], 20.0 * DETAIL / 2.0, delta=NEAR)


class PaleInsideTest(unittest.TestCase):
    def test_a_pale_part_inside_a_piece_stays(self) -> None:
        sheet = disc(picture(120, 120), (60.0, 60.0), 50.0, (0.15, 0.17, 0.2))   # A gem's dark frame...
        sheet = disc(sheet, (60.0, 60.0), 30.0, (0.9, 0.87, 0.82))               # ...round its cream gem.
        pieces = dict(build_group(Group("test.png", 1, 50.0, (Piece("gem", 0),)), sheet))
        gem = pieces["gem"]
        middle = (gem.shape[0] // 2, gem.shape[1] // 2)
        self.assertGreater(gem[middle][3], 0.99)
        self.assertGreater(gem[middle][0], 0.85)


class GlassTest(unittest.TestCase):
    def setUp(self) -> None:
        sheet = picture(240, 120)
        sheet = disc(sheet, (60.0, 60.0), 50.0, (0.25, 0.27, 0.3))   # The vessel's frame...
        sheet = disc(sheet, (64.0, 56.0), 30.0, (0.05, 0.08, 0.1))   # ...its dark glass, off its middle...
        sheet = disc(sheet, (180.0, 60.0), 40.0, (0.4, 0.8, 1.0))    # ...and the light, drawn bigger.
        self.sheet = sheet
        self.group = Group("test.png", 2, 50.0, (Piece("empty", 0), Piece("light", 1, is_glass=True)))

    def test_the_glass_is_the_vessel_s_biggest_dark_part(self) -> None:
        middle_x, middle_y, width = glass_of(self.sheet[10:110, 10:110], np.ones((100, 100), bool))
        self.assertAlmostEqual(middle_x, 54.0, delta=NEAR)
        self.assertAlmostEqual(middle_y, 46.0, delta=NEAR)
        self.assertAlmostEqual(width, 60.0, delta=NEAR)

    def test_the_light_fills_the_empty_vessel_s_glass(self) -> None:
        pieces = dict(build_group(self.group, self.sheet))
        empty, light = pieces["empty"], pieces["light"]
        glass = empty[..., 3] > 0.5
        glass &= empty[..., :3].max(axis=2) < 0.16
        ys, xs = np.nonzero(glass)
        scale = 50.0 * DETAIL / 100.0
        middle_x, middle_y, width, _height = drawn(light)
        self.assertAlmostEqual(width, 60.0 * scale, delta=NEAR)
        self.assertAlmostEqual(middle_x, (xs.min() + xs.max() + 1) / 2, delta=NEAR)
        self.assertAlmostEqual(middle_y, (ys.min() + ys.max() + 1) / 2, delta=NEAR)

    def test_a_vessel_without_a_dark_glass_is_refused(self) -> None:
        lit = disc(picture(100, 100), (50.0, 50.0), 40.0, (0.4, 0.8, 1.0))
        with self.assertRaises(ValueError):
            glass_of(lit, np.ones((100, 100), bool))


class GroupsTest(unittest.TestCase):
    def test_each_state_of_the_hud_has_its_own_file(self) -> None:
        names = [piece.name for group in GROUPS for piece in group.pieces]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(names), {"vessel_empty", "vessel_light", "vessel_full", "gem_full", "gem_cracking",
                                      "gem_breaking", "gem_empty", "dagger_glowing", "dagger_gone",
                                      "found_map_piece", "found_kobo_key", "found_secret_key", "found_heart_key",
                                      "kobo_key", "secret_key", "heart_key", "map_piece"})

    def test_the_things_rey_picks_up_go_with_the_pickups_and_their_icons_with_the_hud(self) -> None:
        folders = {piece.name: group.folder for group in GROUPS for piece in group.pieces}
        self.assertEqual({name for name, folder in folders.items() if folder == "pickups"},
                         {"kobo_key", "secret_key", "heart_key", "map_piece"})
        self.assertEqual(folders["found_kobo_key"], "ui")

    def test_only_the_vessel_s_light_is_set_in_a_glass(self) -> None:
        glass = [(group.pieces.index(piece), piece.name) for group in GROUPS for piece in group.pieces
                 if piece.is_glass]
        self.assertEqual(glass, [(1, "vessel_light")])

    def test_every_piece_is_in_its_picture(self) -> None:
        for group in GROUPS:
            for piece in group.pieces:
                self.assertTrue(0 <= piece.cell < group.cells * group.rows, piece.name)


if __name__ == "__main__":
    unittest.main()
