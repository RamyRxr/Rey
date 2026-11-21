"""Unit tests for rey_art.schemes (run with Blender's bundled Python: python -m unittest)."""
from __future__ import annotations

import colorsys
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art.schemes import recolor_hex  # noqa: E402


def _hue_and_value(code: str) -> tuple[float, float]:
    red, green, blue = (int(code[index:index + 2], 16) / 255 for index in (1, 3, 5))
    hue, _, value = colorsys.rgb_to_hsv(red, green, blue)
    return hue * 360.0, value


class RecolorTests(unittest.TestCase):
    def test_golden_keeps_colours(self) -> None:
        self.assertEqual(recolor_hex("#a88458", "golden"), "#A88458")

    def test_teal_turns_amber_haze_teal_blue(self) -> None:
        hue, value = _hue_and_value(recolor_hex("#A88458", "teal"))
        self.assertTrue(190.0 <= hue <= 215.0, hue)
        self.assertAlmostEqual(value, _hue_and_value("#A88458")[1], places=2)

    def test_teal_turns_pale_amber_pale_cyan(self) -> None:
        hue, _ = _hue_and_value(recolor_hex("#E2BE84", "teal"))
        self.assertTrue(180.0 <= hue <= 195.0, hue)

    def test_teal_turns_greens_teal_green(self) -> None:
        hue, _ = _hue_and_value(recolor_hex("#4E7E34", "teal"))
        self.assertTrue(155.0 <= hue <= 175.0, hue)

    def test_teal_keeps_blues(self) -> None:
        self.assertEqual(recolor_hex("#24282C", "teal"), "#24282C")

    def test_rejects_unknown_scheme_and_bad_code(self) -> None:
        with self.assertRaises(ValueError):
            recolor_hex("#FFFFFF", "purple")
        with self.assertRaises(ValueError):
            recolor_hex("#FFF", "teal")


if __name__ == "__main__":
    unittest.main()
