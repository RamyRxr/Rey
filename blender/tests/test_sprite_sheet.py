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
                                  in_game, ladder_middle, on_canvas, scaled, soft_cut, steady_shift, still_parts,
                                  with_glow, without_chain, without_props)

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

    def test_a_smaller_gap_is_background_too_where_it_is_said_to_be(self) -> None:
        sheet = blank(60, 60)
        figure(sheet, 5, 5, 50, 50)
        sheet[20:23, 20:23] = GREY   # A small rip in its tabard.
        self.assertFalse(background_mask(sheet)[21, 21])
        self.assertTrue(background_mask(sheet, smallest_hole=9)[21, 21])

    def test_pale_skin_inside_a_figure_is_not_background(self) -> None:
        sheet = blank(60, 60)
        figure(sheet, 5, 5, 50, 50)
        sheet[15:35, 15:35] = (GREY + 0.05, GREY, GREY - 0.03)   # A cheek: as light as the background, but redder.
        self.assertFalse(background_mask(sheet)[25, 25])

    def test_a_painted_spot_as_grey_as_the_background_is_the_figure_s(self) -> None:
        background = background_mask(self.with_a_shine_and_a_gap(), painted=((15, 18),))
        self.assertFalse(background[14, 17])
        self.assertTrue(background[40, 40])

    def test_a_painted_spot_where_no_gap_would_be_cut_is_an_error(self) -> None:
        for point in ((30, 30), (2, 2)):   # On the figure's tunic, and off the figure.
            with self.assertRaises(ValueError):
                background_mask(self.with_a_shine_and_a_gap(), painted=(point,))

    @staticmethod
    def with_a_shine_and_a_gap() -> np.ndarray:
        sheet = blank(60, 60)
        figure(sheet, 5, 5, 50, 50)
        sheet[14:22, 12:20] = GREY   # A shine on its armour...
        sheet[36:46, 36:46] = GREY   # ...and the background through a gap in it.
        return sheet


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

    def test_uneven_rows_and_columns_are_found_from_the_gaps_between_them(self) -> None:
        figures = np.zeros((60, 64), bool)
        figures[20:50, 2:12] = True     # Row 1 sits low: its middle (35) is below the sheet's middle...
        figures[20:50, 20:58] = True    # ...and this one's middle (39) is right of it.
        figures[53:58, 4:12] = True     # Row 2 is a thin strip under it.
        figures[53:58, 54:63] = True
        figures[51:53, 30:31] = True    # A speck in the gap.
        cells = cell_masks(figures, 2, 2, finds_cells=True)
        self.assertTrue(cells[0][30, 5])
        self.assertTrue(cells[1][30, 30])
        self.assertTrue(cells[2][55, 6])
        self.assertTrue(cells[3][55, 58])
        even = cell_masks(figures, 2, 2)
        self.assertTrue(even[3][30, 30])   # An even grid gets it wrong.

    def test_rows_that_touch_cannot_be_told_apart(self) -> None:
        figures = np.zeros((40, 20), bool)
        figures[2:38, 5:15] = True
        with self.assertRaises(ValueError):
            cell_masks(figures, 2, 1, finds_cells=True)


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

    def test_his_own_greys_stay_and_a_ladder_cut_up_by_its_bolts_goes_with_its_rungs(self) -> None:
        image = blank(100, 60)
        figure(image, 20, 5, 60, 30)
        image[40:50, 15:22] = 0.5         # A grey shadow on him, as grey as the rail.
        image[:, 44:50] = INK             # The rail's outline...
        image[:, 45:49] = 0.45            # ...around its grey middle...
        for bolt in (18, 38, 58, 78):     # ...cut into short pieces by its bolts...
            image[bolt:bolt + 2, 44:50] = INK
        for rung in (38, 58):             # ...and the rungs from it to his hands.
            image[rung:rung + 2, 35:44] = INK
        mask = np.zeros((100, 60), bool)
        mask[20:80, 5:35] = True
        mask[:, 44:50] = True
        mask[38:40, 35:44] = mask[58:60, 35:44] = True
        kept = without_props(image, mask, np.full(3, GREY, np.float32))
        self.assertTrue(kept[45, 18])
        self.assertTrue(kept[30, 33])     # His outline next to the ladder stays.
        self.assertFalse(kept[50, 46])
        self.assertFalse(kept[50, 44])
        self.assertFalse(kept[19, 46])
        self.assertFalse(kept[39, 41])
        self.assertFalse(kept[59, 41])

    def test_a_small_drawing_keeps_its_thin_parts(self) -> None:
        image = blank(48, 60)
        figure(image, 10, 5, 30, 20)
        image[24:27, 25:40] = INK         # An arm three px thick, reaching out.
        image[:, 50:56] = INK
        image[:, 51:55] = 0.45
        mask = np.zeros((48, 60), bool)
        mask[10:40, 5:25] = True
        mask[24:27, 25:40] = True
        mask[:, 50:56] = True
        kept = without_props(image, mask, np.full(3, GREY, np.float32))
        self.assertTrue(kept[25, 38])
        self.assertFalse(kept[25, 52])

    def test_a_ladder_he_climbs_in_front_of_goes_rails_and_rungs(self) -> None:
        image = blank(100, 70)
        for left in (40, 60):             # Two rails: grey with an outline, shaded darker lower down...
            image[:, left:left + 6] = INK
            image[:, left + 1:left + 5] = 0.4
            image[60:, left + 1:left + 5] = 0.24
        for rung in (8, 28, 48, 68, 88):  # ...thick rungs between them...
            image[rung:rung + 6, 46:60] = INK
            image[rung + 1:rung + 5, 46:60] = 0.4
        figure(image, 20, 15, 60, 34)     # ...and him in front, hiding most of the near rail.
        image[45:51, 26:34] = (0.47, 0.45, 0.43)   # The wraps on his arm: a grey a little warm...
        image[38:42, 41:45] = 0.4         # ...and a fleck of them as grey as the rail, over its columns.
        mask = np.zeros((100, 70), bool)
        mask[:, 40:46] = mask[:, 60:66] = True
        for rung in (8, 28, 48, 68, 88):
            mask[rung:rung + 6, 46:60] = True
        mask[20:80, 15:49] = True
        kept = without_props(image, mask, np.full(3, GREY, np.float32))
        self.assertTrue(kept[40, 30])
        self.assertTrue(kept[47, 30])     # His wraps stay...
        self.assertTrue(kept[40, 43])     # ...even a grey fleck where the rail is behind him.
        self.assertFalse(kept[10, 42])    # The near rail goes above him...
        self.assertFalse(kept[90, 42])    # ...and below him, where it is shaded.
        self.assertFalse(kept[50, 62])    # The far rail goes...
        self.assertFalse(kept[31, 53])    # ...and so do the rungs between them,
        self.assertFalse(kept[71, 53])    # even those he doesn't touch.

    def test_a_pose_with_no_wall_or_ladder_in_it_is_an_error(self) -> None:
        image = blank(60, 40)
        figure(image, 10, 10, 40, 20)
        image[20:30, 15:20] = 0.5         # Only his own greys.
        mask = np.zeros((60, 40), bool)
        mask[10:50, 10:30] = True
        with self.assertRaises(ValueError):
            without_props(image, mask, np.full(3, GREY, np.float32))


class ChainTest(unittest.TestCase):
    @staticmethod
    def chain_with_him() -> tuple[np.ndarray, np.ndarray]:
        """A grey chain down through a 120 px tall pose (columns 36 to 43), and him on it (rows 40 to 79)."""
        image = blank(120, 80)
        image[:, 36:44] = INK             # The chain's outline...
        image[:, 37:43] = 0.4             # ...round its grey links.
        figure(image, 40, 20, 40, 40)
        image[44:50, 38:42] = (0.9, 0.7, 0.6)   # His hand on it.
        mask = np.zeros((120, 80), bool)
        mask[:, 36:44] = True
        mask[40:80, 20:60] = True
        return image, mask

    def test_the_chain_goes_above_and_below_him_and_he_stays(self) -> None:
        image, mask = self.chain_with_him()
        kept, middle = without_chain(image, mask)
        self.assertFalse(kept[10, 40])    # Above him...
        self.assertFalse(kept[110, 40])   # ...and below him, the chain goes.
        self.assertTrue(kept[60, 40])     # Over him it is his.
        self.assertTrue(kept[41, 25])
        self.assertTrue(kept[79, 55])
        self.assertEqual(middle, 40.0)

    def test_his_hand_up_the_chain_is_his(self) -> None:
        image, mask = self.chain_with_him()
        image[30:36, 37:43] = (0.9, 0.7, 0.6)   # His other hand, up the chain, inside its columns.
        kept, _middle = without_chain(image, mask)
        self.assertTrue(kept[32, 40])
        self.assertFalse(kept[20, 40])

    def test_a_pose_with_no_chain_is_an_error(self) -> None:
        image = blank(60, 60)
        figure(image, 10, 10, 40, 40)
        mask = np.zeros((60, 60), bool)
        mask[10:50, 10:50] = True
        with self.assertRaises(ValueError):
            without_chain(image, mask)

    def test_a_ladder_s_middle_is_halfway_between_its_outer_rails(self) -> None:
        image = blank(100, 70)
        for left in (20, 50):             # Two rails, grey with an outline...
            image[:, left:left + 6] = INK
            image[:, left + 1:left + 5] = 0.4
        figure(image, 30, 25, 40, 30)     # ...and him in front of the right one.
        mask = np.zeros((100, 70), bool)
        mask[:, 20:26] = mask[:, 50:56] = True
        mask[30:70, 25:55] = True
        self.assertEqual(ladder_middle(image, mask), 38.0)


class GlowTest(unittest.TestCase):
    def test_a_glow_round_him_fades_out_as_drawn_and_he_stays_solid(self) -> None:
        image = blank(60, 60)
        glow = np.array([0.45, 0.95, 1.0], np.float32)
        ys, xs = np.indices((60, 60))
        strength = np.clip(1.0 - np.hypot(ys - 30, xs - 30) / 28.0, 0.0, 1.0)[..., None] * 0.8
        image[:] = image * (1.0 - strength) + glow * strength     # A haze, strongest at the middle...
        figure(image, 20, 22, 20, 16)                             # ...round him.
        image[44:46, 10:12] = 0.97                                # A white sparkle in it.
        colour = np.full(3, GREY, np.float32)
        mask = np.abs(image - colour).max(axis=2) > 0.06          # The cut: the haze too, where strong.
        rgba = soft_cut(image, mask, ~mask, colour)
        rgba[..., 3] *= mask
        glowing, seen = with_glow(image, mask, rgba, colour, np.zeros_like(mask))
        self.assertEqual(glowing[30, 30, 3], 1.0)                 # His tunic.
        self.assertEqual(glowing[20, 22, 3], 1.0)                 # His outline.
        self.assertTrue(0.2 < glowing[30, 12, 3] < 0.9)           # The haze in the cut: partly seen...
        self.assertGreater(glowing[30, 12, 2], glowing[30, 12, 0])   # ...and cool.
        self.assertGreater(glowing[30, 12, 3], glowing[30, 7, 3])    # It fades out...
        self.assertFalse(mask[30, 5])
        self.assertTrue(seen[30, 5] and 0.0 < glowing[30, 5, 3] < 0.2)   # ...past the cut too.
        self.assertLess(glowing[44, 10, 3], 0.5)                  # The sparkle glows, not solid.
        self.assertFalse(seen[0, 0])
        self.assertEqual(glowing[0, 0, 3], 0.0)

    def test_another_pose_beside_it_stays_out_of_its_glow(self) -> None:
        image = blank(40, 80)
        figure(image, 10, 10, 20, 14)
        image[5:35, 26:36] = (0.55, 0.9, 0.95)                    # Its glow...
        image[5:35, 36:44] = (0.82, 0.88, 0.9)                    # ...fading out into...
        image[5:35, 44:54] = (0.55, 0.9, 0.95)                    # ...the next pose's.
        figure(image, 10, 56, 20, 14)
        colour = np.full(3, GREY, np.float32)
        everything = np.abs(image - colour).max(axis=2) > 0.06
        mask = everything.copy()
        mask[:, 40:] = False
        rgba = soft_cut(image, mask, ~everything, colour)
        rgba[..., 3] *= mask
        glowing, seen = with_glow(image, mask, rgba, colour, everything & ~mask)
        self.assertGreater(glowing[20, 30, 3], 0.0)
        self.assertTrue(seen[20, 36])                             # Its glow fades out past its cut...
        self.assertFalse(seen[20, 46])                            # ...but not into the next pose.
        self.assertEqual(glowing[20, 46, 3], 0.0)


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

    def test_a_glow_below_his_feet_is_in_his_frame_but_he_stands_on_his_feet(self) -> None:
        sheet = blank(70, 60)
        figure(sheet, 10, 20, 40, 20)
        sheet[50:58, 16:44] = (GREY - 0.02, GREY + 0.02, GREY + 0.05)   # A faint glow round his feet.
        (_pose, image, point), = cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("heal", has_glow=True),)), TUNIC)
        self.assertEqual(image.shape[:2], (48, 28))                 # The frame shows the glow...
        self.assertTrue(0.0 < image[45, 10, 3] < 0.2)
        self.assertAlmostEqual(float(point[2]), 40.0)               # ...but his feet are still his lowest point.

    def test_a_loose_speck_in_a_pose_s_glow_makes_no_hole_in_it(self) -> None:
        sheet = blank(60, 60)
        figure(sheet, 10, 20, 40, 20)
        sheet[50:58, 16:44] = (GREY - 0.02, GREY + 0.02, GREY + 0.05)   # The glow round his feet...
        sheet[54:56, 29:32] = (GREY - 0.1, GREY + 0.1, GREY + 0.1)      # ...and a brighter speck in it.
        (_pose, image, _point), = cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("heal", has_glow=True),)), TUNIC)
        self.assertTrue(0.0 < image[42, 10, 3] < 0.2)

    def test_a_sheet_s_painted_spots_stay_solid_and_a_wrong_one_names_the_sheet(self) -> None:
        sheet = BackgroundTest.with_a_shine_and_a_gap()
        (_pose, image, _point), = cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("roar"),), painted=((15, 18),)), TUNIC)
        self.assertEqual(float(image[9:17, 7:15, 3].min()), 1.0)    # The shine, 5 px in from the sheet's edges.
        self.assertEqual(float(image[36, 36, 3]), 0.0)              # The gap.
        with self.assertRaisesRegex(ValueError, "test.png"):
            cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("roar"),), painted=((30, 30),)), TUNIC)

    def test_a_sheet_s_smallest_hole_is_cut(self) -> None:
        sheet = blank(60, 60)
        figure(sheet, 5, 5, 50, 50)
        sheet[20:23, 20:23] = GREY
        for smallest, alpha in ((9, 0.0), (10, 1.0)):
            layout = Sheet("test.png", 1, 1, (Pose("roar"),), smallest_hole=smallest)
            (_pose, image, _point), = cut_sheet(sheet, layout, TUNIC)
            self.assertEqual(float(image[16, 16, 3]), alpha)


class FromBehindTest(unittest.TestCase):
    def test_a_pose_seen_from_behind_on_a_chain_is_placed_by_the_chain_s_middle(self) -> None:
        sheet = blank(140, 100)
        image, _mask = ChainTest.chain_with_him()
        sheet[10:130, 10:90] = image
        (_pose, cut, point), = cut_sheet(sheet, Sheet("test.png", 1, 1, (
            Pose("chain", is_grounded=False, has_chain=True, is_from_behind=True),)), TUNIC)
        self.assertEqual(cut.shape[:2], (40, 40))       # Only he is left: the chain goes above and below him.
        self.assertAlmostEqual(float(point[0]), 20.0)   # The chain's middle (40 in his drawing), less his left (20)...
        self.assertAlmostEqual(float(point[1]), 19.5)   # ...and his own middle down.

    def test_a_pose_seen_from_behind_with_nothing_to_climb_is_an_error(self) -> None:
        sheet = blank(60, 40)
        figure(sheet, 10, 10, 40, 20)
        with self.assertRaises(ValueError):
            cut_sheet(sheet, Sheet("test.png", 1, 1, (Pose("climb", is_from_behind=True),)), TUNIC)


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

    def test_a_pose_drawn_smaller_stands_on_its_smaller_torso(self) -> None:
        image = np.zeros((10, 10, 4), np.float32)
        cut = [(Pose("jump", is_grounded=False, size=0.5), image, np.array([6.0, 15.0, 30.0], np.float32))]
        self.assertEqual(anchors(cut, 20.0), [(6.0, 25.0)])


class GameSizeTest(unittest.TestCase):
    """Poses at their size in the game: each sheet scaled by its own standing pose."""

    @staticmethod
    def pose(name: str, height: int, **options: object) -> tuple[Pose, np.ndarray, np.ndarray]:
        image = np.ones((height, 10, 4), np.float32)
        return Pose(name, **options), image, np.array([5.0, height * 0.5, float(height)], np.float32)

    def sheets(self) -> list[tuple[Sheet, list[tuple[Pose, np.ndarray, np.ndarray]]]]:
        old = [self.pose("stand", 40), self.pose("crouch", 30)]
        new = [self.pose("stand_new", 20), self.pose("heal", 10, size=0.5),
               self.pose("leap", 16, is_grounded=False), self.pose("bolt", 4, is_alone=True)]
        return [(Sheet("old.png", 1, 2, tuple(pose for pose, _image, _point in old)), old),
                (Sheet("new.png", 1, 4, tuple(pose for pose, _image, _point in new), standing="stand_new"), new)]

    def test_each_sheet_is_scaled_by_its_own_standing_pose(self) -> None:
        placed, _alone = in_game(self.sheets(), "stand", 80.0, {"stand", "crouch", "stand_new", "heal", "leap"})
        heights = {name: image.shape[0] for name, image, _anchor in placed}
        self.assertEqual(heights["stand"], 80)
        self.assertEqual(heights["crouch"], 60)
        self.assertEqual(heights["stand_new"], 80)
        self.assertEqual(heights["heal"], 80)   # Drawn at half size: scaled up twice as much.

    def test_a_pose_in_the_air_stands_on_its_sheets_torso(self) -> None:
        placed, _alone = in_game(self.sheets(), "stand", 80.0, {"leap"})
        (_name, _image, anchor), = placed
        # Its torso's middle (5, 8) plus the standing pose's torso height (20 - 10), all times 4.
        self.assertEqual(anchor, (20.0, 72.0))

    def test_only_the_poses_in_use_are_kept_and_things_drawn_alone(self) -> None:
        placed, alone = in_game(self.sheets(), "stand", 80.0, {"stand"})
        self.assertEqual([name for name, _image, _anchor in placed], ["stand"])
        self.assertEqual([(name, image.shape[0]) for name, image in alone], [("bolt", 16)])

    def test_a_missing_standing_pose_or_a_name_used_twice_is_an_error(self) -> None:
        with self.assertRaises(ValueError):
            in_game(self.sheets(), "nobody", 80.0, {"stand"})
        twice = self.sheets()
        twice.append(twice[0])
        with self.assertRaises(ValueError):
            in_game(twice, "stand", 80.0, {"stand"})


class SteadyTest(unittest.TestCase):
    @staticmethod
    def idle(shift: int, cloak: int) -> np.ndarray:
        """A 60 x 40 pose: a still body (a tunic and a belt) drawn shift px across, and a blue cloak cloak px
        wide behind it."""
        image = np.zeros((60, 40, 4), np.float32)
        image[10:50, 12 + shift:24 + shift] = (*TUNIC, 1.0)
        image[28:32, 12 + shift:24 + shift] = (0.5, 0.3, 0.1, 1.0)
        image[15:45, 12 + shift - cloak:12 + shift] = (0.14, 0.27, 0.43, 1.0)
        return image

    def test_its_still_parts_are_all_but_its_cloak_and_its_darks(self) -> None:
        image = self.idle(0, 6)
        image[10:13, 12:24] = (0.05, 0.06, 0.1, 1.0)   # Dark hair on top.
        still = still_parts(image)
        self.assertTrue(still[20, 15])
        self.assertFalse(still[20, 8])    # The cloak...
        self.assertFalse(still[11, 15])   # ...and the hair move.

    def test_a_steady_pose_moves_to_line_its_body_up_whatever_its_cloak_does(self) -> None:
        self.assertEqual(steady_shift(self.idle(3, 10), (20.0, 50.0), self.idle(0, 4), (20.0, 50.0)), (-3, 0))

    def test_in_the_game_steady_poses_line_up_with_the_first(self) -> None:
        point = np.array([18.0, 30.0, 50.0], np.float32)
        cut = [(Pose("stand"), self.idle(0, 4), point), (Pose("breeze_1", is_steady=True), self.idle(0, 4), point),
               (Pose("breeze_2", is_steady=True), self.idle(3, 10), point)]
        sheets = [(Sheet("idle.png", 1, 3, tuple(pose for pose, _image, _point in cut)), cut)]
        placed, _alone = in_game(sheets, "stand", 50.0, {"breeze_1", "breeze_2"})
        stands = {name: anchor for name, _image, anchor in placed}
        self.assertEqual(stands["breeze_1"], (18.0, 50.0))
        self.assertEqual(stands["breeze_2"], (21.0, 50.0))   # Its body drawn 3 px right: it stands 3 px right.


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
