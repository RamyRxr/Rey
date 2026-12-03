"""Unit tests for rey_art.sprite_sheet. They need no Blender.

Run from the project folder with Blender's own Python:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art.sprite_sheet import (Pose, Sheet, anchors, background_mask, cell_masks, cut_sheet,  # noqa: E402
                                  on_canvas, scaled, soft_cut, without_props)

GREY = 0.85
INK = 0.05
TUNIC = (0.8, 0.75, 0.7)


def blank(height: int, width: int) -> np.ndarray:
    return np.full((height, width, 3), GREY, np.float32)


def figure(sheet: np.ndarray, top: int, left: int, height: int, width: int) -> None:
    """Draws (in place, on a test sheet) a box with an ink outline and a light tunic inside."""
    sheet[top:top + height, left:left + width] = INK
    sheet[top + 3:top + height - 3, left + 3:left + width - 3] = TUNIC


class SheetTest(unittest.TestCase):
    def test_needs_a_pose_per_cell(self) -> None:
        with self.assertRaises(ValueError):
            Sheet("x.png", 2, 2, (Pose("a"),))


class BackgroundTest(unittest.TestCase):
    def test_a_light_shirt_inside_an_outline_is_not_background(self) -> None:
        sheet = blank(40, 40)
        figure(sheet, 10, 10, 20, 20)
        background = background_mask(sheet)
        self.assertTrue(background[0, 0])
        self.assertFalse(background[20, 20])
        self.assertFalse(background[10, 10])

    def test_background_seen_through_a_gap_in_the_figure_is_background(self) -> None:
        sheet = blank(60, 60)
        figure(sheet, 5, 5, 50, 50)
        sheet[15:35, 15:35] = GREY   # A hole through the figure (between an arm and the body)...
        sheet[45:47, 45:47] = GREY   # ...but a tiny highlight of the same colour stays.
        background = background_mask(sheet)
        self.assertTrue(background[25, 25])
        self.assertFalse(background[45, 45])


class CellTest(unittest.TestCase):
    def test_parts_go_to_the_cell_their_middle_is_in(self) -> None:
        figures = np.zeros((40, 80), bool)
        figures[5:35, 30:45] = True    # Middle in the left cell, though it reaches into the right one.
        figures[5:35, 55:70] = True
        figures[1:3, 1:3] = True       # A speck.
        left, right = cell_masks(figures, 1, 2)
        self.assertTrue(left[20, 42])
        self.assertTrue(right[20, 60])
        self.assertFalse(left[2, 2])
        self.assertFalse(right[20, 42])


class PropTest(unittest.TestCase):
    def test_a_grey_bar_and_its_outline_go(self) -> None:
        image = blank(60, 60)
        figure(image, 10, 10, 40, 24)
        image[0:60, 36:42] = INK          # The bar's outline...
        image[0:60, 37:41] = 0.45         # ...around its grey middle.
        mask = np.zeros((60, 60), bool)
        mask[10:50, 10:34] = True
        mask[:, 36:42] = True
        image[20:40, 34:36] = GREY        # Background trapped between him and the bar...
        image[40:50, 34:36] = (0.62, 0.65, 0.69)   # ...the bar's pale blue shadow...
        image[20:30, 15:20] = 0.75        # ...and a light grey patch on him.
        mask[:, 34:36] = True
        kept = without_props(image, mask, np.full(3, GREY, np.float32))
        self.assertTrue(kept[30, 20])
        self.assertTrue(kept[10, 10])     # The figure's own outline stays.
        self.assertTrue(kept[25, 17])
        self.assertFalse(kept[30, 39])
        self.assertFalse(kept[5, 36])
        self.assertFalse(kept[30, 35])
        self.assertFalse(kept[45, 35])

    def test_a_body_split_by_a_rung_keeps_both_pieces(self) -> None:
        image = blank(80, 40)
        figure(image, 5, 10, 30, 20)      # His top...
        figure(image, 45, 10, 30, 20)     # ...and his legs, below a rung.
        image[37:43, 0:40] = INK
        image[38:42, 0:40] = 0.45
        mask = np.zeros((80, 40), bool)
        mask[5:75, 10:30] = True
        mask[37:43, :] = True
        kept = without_props(image, mask, np.full(3, GREY, np.float32))
        self.assertTrue(kept[20, 20])
        self.assertTrue(kept[60, 20])
        self.assertFalse(kept[40, 2])


class SoftCutTest(unittest.TestCase):
    def test_an_edge_half_blended_into_the_background_is_half_seen_ink(self) -> None:
        image = blank(10, 10)
        image[:, 5:] = INK
        image[:, 4] = (GREY + INK) / 2.0
        mask = np.zeros((10, 10), bool)
        mask[:, 4:] = True
        cut = soft_cut(image, mask, ~mask, np.full(3, GREY, np.float32))
        self.assertAlmostEqual(float(cut[5, 4, 3]), 1.0, places=5)   # Far enough from grey to be solid...
        self.assertLess(float(cut[5, 4, 0]), 0.5)
        image[:, 4] = GREY - 0.1                                      # ...but a faint one is see-through.
        faint = soft_cut(image, mask, ~mask, np.full(3, GREY, np.float32))
        self.assertLess(float(faint[5, 4, 3]), 0.5)
        self.assertEqual(float(faint[5, 0, 3]), 0.0)


class CutSheetTest(unittest.TestCase):
    def test_cuts_each_pose_with_its_torso_and_feet(self) -> None:
        sheet = blank(60, 80)
        figure(sheet, 10, 5, 40, 20)
        figure(sheet, 5, 50, 30, 20)
        layout = Sheet("test.png", 1, 2, (Pose("stand"), Pose("jump", is_grounded=False)))
        cut = cut_sheet(sheet, layout, TUNIC)
        self.assertEqual([pose.name for pose, _image, _point in cut], ["stand", "jump"])
        stand = cut[0]
        self.assertEqual(stand[1].shape[:2], (40, 20))
        self.assertAlmostEqual(float(stand[2][0]), 9.5, places=3)   # The torso's middle across...
        self.assertAlmostEqual(float(stand[2][2]), 40.0)            # ...and its lowest point.


class MirrorTest(unittest.TestCase):
    def test_a_pose_drawn_facing_left_is_turned_to_face_right(self) -> None:
        sheet = blank(60, 40)
        figure(sheet, 10, 5, 40, 20)
        sheet[20:40, 8:12] = 0.2          # Something dark on its left side.
        (_pose, image, point), = cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("hurt", is_mirrored=True),)), TUNIC)
        (_pose, _image, unmirrored), = cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("hurt"),)), TUNIC)
        self.assertLess(float(image[25, 16, 0]), 0.3)   # Now on its right side...
        self.assertGreater(float(image[25, 4, 0]), 0.5)
        self.assertAlmostEqual(float(point[0]), image.shape[1] - 1 - float(unmirrored[0]), places=3)   # ...its torso too.
        self.assertEqual(float(point[2]), float(unmirrored[2]))


class MarksTest(unittest.TestCase):
    def test_a_pose_with_marks_keeps_only_its_big_parts(self) -> None:
        sheet = blank(80, 60)
        figure(sheet, 25, 10, 50, 30)
        sheet[5:15, 45:49] = INK   # A small "!" drawn above it, apart from it.
        (_pose, image, point), = cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("alert", has_marks=True),)), TUNIC)
        (_pose, kept, _point), = cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("alert"),)), TUNIC)
        self.assertEqual(image.shape[:2], (50, 30))   # Cropped to the figure alone...
        self.assertEqual(float(point[2]), 50.0)
        self.assertGreater(kept.shape[0], 50)          # ...where without has_marks the mark stays.


class AnchorTest(unittest.TestCase):
    def test_grounded_poses_stand_on_their_feet_and_others_on_their_torso(self) -> None:
        image = np.zeros((10, 10, 4), np.float32)
        cut = [(Pose("stand"), image, np.array([4.0, 20.0, 40.0], np.float32)),
               (Pose("jump", is_grounded=False), image, np.array([6.0, 15.0, 30.0], np.float32))]
        self.assertEqual(anchors(cut, 20.0), [(4.0, 40.0), (6.0, 35.0)])


class CanvasTest(unittest.TestCase):
    def test_every_frame_stands_on_the_same_point_in_the_middle(self) -> None:
        wide = np.ones((10, 30, 4), np.float32)
        tall = np.ones((20, 6, 4), np.float32)
        frames = on_canvas([("wide", wide, (5.0, 10.0)), ("tall", tall, (3.0, 20.0))], margin=2)
        width, height = frames.size
        self.assertEqual(frames.feet[0], width // 2)
        self.assertEqual(width % 2, 0)
        for _name, image in frames.images:
            self.assertEqual(image.shape[:2], (height, width))
            self.assertEqual(float(image[frames.feet[1] - 1, frames.feet[0], 3]), 1.0)
            self.assertEqual(float(image[frames.feet[1], frames.feet[0], 3]), 0.0)

    def test_scaling_keeps_colours_clean_at_the_edges(self) -> None:
        image = np.zeros((20, 20, 4), np.float32)
        image[5:15, 5:15] = (1.0, 1.0, 1.0, 1.0)
        small = scaled(image, 0.5)
        self.assertEqual(small.shape, (10, 10, 4))
        seen = small[..., 3] > 0.05
        self.assertGreater(float(small[..., 0][seen].min()), 0.95)


if __name__ == "__main__":
    unittest.main()
