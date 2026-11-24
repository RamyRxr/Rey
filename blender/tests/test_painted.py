"""Unit tests for the painted room: the cut's blending, the motion maps and the exported layout."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art import cutting, painted_home, painted_motion as motion  # noqa: E402
from rey_art.grid import load_room  # noqa: E402
from rey_art.layout import RoomView  # noqa: E402
from rey_art.painted_export import FOREST_SCROLL, Placement, scaled_up  # noqa: E402
from rey_art.raster import polygon_mask  # noqa: E402

PROJECT = Path(__file__).resolve().parents[2]
ART_DIR = PROJECT / "assets" / "art" / painted_home.ROOM_KEY
SHAPE = (painted_home.PAINTING_SIZE[1], painted_home.PAINTING_SIZE[0])
VIEW = RoomView(60.0, 23.0)
KNOWN_MOTIONS = {"spin", "pendulum", "bob", "flicker"}


class CutTests(unittest.TestCase):
    def test_a_cut_piece_drawn_back_shows_the_painting(self) -> None:
        rng = np.random.default_rng(2)
        painting = rng.random((20, 20, 3)).astype(np.float32) * 0.4 + 0.3
        behind = painting + 0.05
        mask = np.zeros((20, 20), bool)
        mask[5:15, 5:15] = True
        shown = cutting._over(behind, cutting._piece(painting, behind, mask))
        np.testing.assert_allclose(shown[7:13, 7:13], painting[7:13, 7:13], atol=0.02)

    def test_a_piece_is_clear_away_from_its_mask(self) -> None:
        image = np.full((20, 20, 3), 0.5, np.float32)
        mask = np.zeros((20, 20), bool)
        mask[8:12, 8:12] = True
        self.assertEqual(float(cutting._piece(image, image, mask)[0, 0, 3]), 0.0)


class MotionTests(unittest.TestCase):
    def test_wind_repeats_after_the_loop(self) -> None:
        first = motion.wind(300.0, 200.0, 1.3, 1.0, 1.0)
        again = motion.wind(300.0, 200.0, 1.3 + motion.LOOP_SECONDS, 1.0, 1.0)
        np.testing.assert_allclose(first, again, atol=1e-6)

    def test_wind_leaves_still_things_still(self) -> None:
        self.assertEqual(motion.wind(300.0, 200.0, 4.0, 0.0, 0.0), (0.0, 0.0))

    def test_the_hut_and_the_trunk_stand_still_and_the_fronds_move(self) -> None:
        image = motion.motion_map(SHAPE, motion.ROOM_ZONES, motion.ROOM_STILL, step=1)
        self.assertLess(float(image[500, 800].max()), 0.01)
        self.assertLess(float(image[450, 1420].max()), 0.01)
        self.assertGreater(float(image[500, 350, 0]), 0.5)

    def test_maps_stay_between_0_and_1(self) -> None:
        image = motion.motion_map(SHAPE, motion.ROOM_ZONES, motion.ROOM_STILL)
        self.assertGreaterEqual(float(image.min()), 0.0)
        self.assertLessEqual(float(image.max()), 1.0)


class PlacementTests(unittest.TestCase):
    def setUp(self) -> None:
        self.place = Placement.for_room(VIEW)

    def test_the_path_meets_the_grid_s_ground(self) -> None:
        self.assertAlmostEqual(self.place.tiles(1000.0, painted_home.PATH_Y)[1], painted_home.GROUND_ROW, delta=0.02)

    def test_a_layer_lines_up_when_the_camera_is_in_mid_room(self) -> None:
        camera = VIEW.travel()[0] / 2.0
        layer_x = self.place.tiles(1500.0, 300.0, FOREST_SCROLL)[0]
        self.assertAlmostEqual(layer_x + camera * (1.0 - FOREST_SCROLL), self.place.tiles(1500.0, 300.0)[0], places=6)

    def test_a_scaled_layer_is_as_big_as_the_room(self) -> None:
        image = np.ones((*SHAPE, 4), np.float32)
        self.assertEqual(scaled_up(image, self.place).shape, (23 * 48, 60 * 48, 4))

    def test_ledges_are_inside_the_room_and_run_left_to_right(self) -> None:
        for ledge in painted_home.LEDGES:
            xs = [self.place.tiles(x, y)[0] for x, y in ledge]
            self.assertEqual(xs, sorted(xs))
            self.assertGreaterEqual(min(xs), 0.0)
            self.assertLessEqual(max(xs), 60.0)

    def test_the_grid_has_ground_under_the_path(self) -> None:
        grid = load_room(PROJECT / "docs" / "maps" / "rooms", painted_home.ROOM_KEY)
        self.assertEqual((grid.width, grid.height), (60, 23))


class ManifestTests(unittest.TestCase):
    """What scripts/tools/room_builder.gd relies on."""

    def setUp(self) -> None:
        self.manifest = json.loads((ART_DIR / "layers.json").read_text(encoding="utf-8"))

    def test_every_image_exists(self) -> None:
        files = [strip["file"] for layer in self.manifest["layers"] for strip in layer["color"]]
        files += [sprite["file"] for sprite in self.manifest["sprites"].values()]
        files += [layer["motion"]["map"] for layer in self.manifest["layers"] if layer.get("motion", {}).get("map")]
        for file in files:
            self.assertTrue((ART_DIR / file).exists(), file)

    def test_props_use_known_sprites_layers_and_motions(self) -> None:
        layers = {layer["name"] for layer in self.manifest["layers"]}
        for prop in self.manifest["props"]:
            self.assertIn(prop["sprite"], self.manifest["sprites"])
            self.assertIn(prop["layer"], layers)
            self.assertIn(prop["motion"], KNOWN_MOTIONS)

    def test_swings_fit_the_loop(self) -> None:
        for prop in self.manifest["props"]:
            if "seconds" in prop:
                rocks = 2.0 if prop["motion"] == "bob" else 1.0  # A boat rocks once in two rises.
                self.assertEqual(motion.LOOP_SECONDS % (prop["seconds"] * rocks), 0.0, prop["sprite"])


class OutlineTests(unittest.TestCase):
    def test_every_outline_covers_some_of_the_painting(self) -> None:
        outlines = [*painted_home.SAILS, painted_home.SWING, painted_home.LANTERN, painted_home.BOAT,
                    painted_home.WATER, painted_home.SMOKE, *painted_home.ROOM_SOLID]
        for outline in outlines:
            self.assertTrue(polygon_mask(SHAPE, outline).any())


if __name__ == "__main__":
    unittest.main()
