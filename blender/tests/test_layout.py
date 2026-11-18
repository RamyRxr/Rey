"""Unit tests for rey_art.layout and rey_art.palette. They need no Blender.

Run from the project folder with Blender's own Python:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art.grid import Window  # noqa: E402
from rey_art.layout import PIXELS_PER_TILE, LayerSpec, ScreenView  # noqa: E402
from rey_art.palette import hex_color, mix, scaled  # noqa: E402

# The Deep Elderwood test screen: 40 x 22.5 tiles, so exactly 1920 x 1080 px.
SCREEN = Window(7.5, 23.5, 47.5, 46.0)


def view() -> ScreenView:
    return ScreenView(SCREEN, 192, 96)


class ScreenViewTest(unittest.TestCase):
    def test_gameplay_layer_is_the_screen_plus_its_margin(self) -> None:
        self.assertEqual(view().size_px(1.0), (1920 + 2 * 192, 1080 + 2 * 96))

    def test_margin_shrinks_with_the_scroll_speed(self) -> None:
        self.assertEqual(view().margin_px(0.5), (96, 48))
        self.assertEqual(view().size_px(0.5), (1920 + 2 * 96, 1080 + 2 * 48))

    def test_a_still_layer_is_exactly_the_screen(self) -> None:
        self.assertEqual(view().size_px(0.0), (1920, 1080))

    def test_top_left_sits_one_margin_before_the_screen(self) -> None:
        self.assertEqual(view().top_left_px(1.0), (7.5 * PIXELS_PER_TILE - 192, 23.5 * PIXELS_PER_TILE - 96))

    def test_reach_covers_the_same_area_as_the_image(self) -> None:
        reach = view().reach(1.3)
        width, height = view().size_px(1.3)
        self.assertAlmostEqual(reach.width * PIXELS_PER_TILE, width)
        self.assertAlmostEqual(reach.height * PIXELS_PER_TILE, height)
        self.assertEqual(reach.center, SCREEN.center)

    def test_layer_spec_defaults_to_a_plain_transparent_layer(self) -> None:
        spec = LayerSpec("mid", 0.6)
        self.assertFalse(spec.has_glow or spec.is_opaque or spec.is_additive or spec.is_front)
        self.assertIsNone(spec.volume_depth)


class PaletteTest(unittest.TestCase):
    def test_black_and_white_stay_put(self) -> None:
        self.assertEqual(hex_color("#000000"), (0.0, 0.0, 0.0, 1.0))
        self.assertEqual(hex_color("#FFFFFF", 0.5), (1.0, 1.0, 1.0, 0.5))

    def test_mid_grey_becomes_linear(self) -> None:
        self.assertAlmostEqual(hex_color("#808080")[0], 0.2158605, places=6)

    def test_rejects_a_bad_hex_value(self) -> None:
        with self.assertRaises(ValueError):
            hex_color("#FFF")

    def test_mix_and_scaled(self) -> None:
        self.assertEqual(mix((0.0, 0.0, 0.0, 1.0), (1.0, 0.5, 0.0, 1.0), 0.5), (0.5, 0.25, 0.0, 1.0))
        self.assertEqual(scaled((0.5, 0.25, 0.1, 0.8), 2.0), (1.0, 0.5, 0.2, 0.8))


if __name__ == "__main__":
    unittest.main()
