"""Unit tests for blender/rey_art/title.py: the title's outlines, facets and pictures.

Run from the project folder with Blender's own Python:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from rey_art import title  # noqa: E402
from rey_art.raster import Array  # noqa: E402

SCALE = 1.0          # px to a unit: small, so the tests are quick.
SQUARE_WITH_HOLE = "M 0 0 L 10 0 L 10 10 L 0 10 Z M 4 4 L 6 4 L 6 6 L 4 6 Z"


def points(*places: tuple[float, float]) -> tuple[Array, Array]:
    """The places as a grid of one row."""
    return np.array([[x for x, _y in places]]), np.array([[y for _x, y in places]])


class OutlineTest(unittest.TestCase):
    def test_a_path_becomes_its_lines(self) -> None:
        square, hole = title.contours(SQUARE_WITH_HOLE)
        self.assertEqual(square.tolist(), [[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]])
        self.assertEqual(hole[0].tolist(), hole[-1].tolist())

    def test_a_curve_ends_where_it_says(self) -> None:
        line = title.contours("M 0 0 C 0 5 5 10 10 10")[0]
        self.assertEqual(len(line), title.CURVE_STEPS + 1)
        np.testing.assert_allclose(line[-1], (10.0, 10.0))

    def test_a_line_inside_another_is_a_hole(self) -> None:
        x, y = points((2.0, 2.0), (5.0, 5.0), (12.0, 5.0))
        self.assertEqual(title.inside(x, y, title.contours(SQUARE_WITH_HOLE)).tolist(), [[True, False, False]])

    def test_points_far_from_the_lines_are_infinitely_far(self) -> None:
        x, y = points((5.0, -3.0), (5.0, -3.0 - title.REACH))
        near = title.distance_to_lines(x[:, :1], y[:, :1], title.contours(SQUARE_WITH_HOLE))[0]
        far = title.distance_to_lines(x[:, 1:], y[:, 1:], title.contours(SQUARE_WITH_HOLE))[0]
        self.assertAlmostEqual(float(near[0, 0]), 3.0)
        self.assertEqual(float(far[0, 0]), np.inf)


class WordsTest(unittest.TestCase):
    def test_every_letter_is_drawn(self) -> None:
        self.assertEqual(set(title.WORDS) - {" "} - set(title.LETTERS), set())
        self.assertEqual(len(title.word_lines()), len(title.WORDS.replace(" ", "")))

    def test_they_stop_before_the_blade(self) -> None:
        blade = np.concatenate(title.contours(title.BLADE)) + title.TITLE[2].at
        words = np.concatenate([line for letter in title.word_lines() for line in letter])
        self.assertLess(words[:, 0].max() + title.WORDS_LINE + title.THIN_OUTLINE, blade[:, 0].min())


class PictureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.picture = title.draw_title(SCALE)

    def at(self, x: float, y: float) -> Array:
        """The title's pixel at a place in its letters' units (the first starts 2 left of 0 at its serif)."""
        return self.picture[round((y + title.MARGIN) * SCALE), round((x + title.MARGIN) * SCALE)]

    def test_the_letters_are_ivory_and_the_blade_blue(self) -> None:
        stem, blade = self.at(19.0, 50.0), self.at(175.0 + 41.0, 105.0)
        self.assertGreater(float(stem[3]), 0.99)
        self.assertGreater(float(stem[0]), float(stem[2]) * 0.9)
        self.assertGreater(float(blade[2]), float(blade[0]) + 0.3)

    def test_its_facets_are_lit_from_the_top_left(self) -> None:
        left, right = self.at(13.0, 50.0), self.at(25.0, 50.0)   # The two sides of the R's stem.
        self.assertGreater(float(left[:3].sum()), float(right[:3].sum()) + 0.3)

    def test_its_corners_are_empty(self) -> None:
        self.assertLess(float(self.picture[-1, 0, 3]), 0.02)
        self.assertLess(float(self.picture[-1, -1, 3]), 0.02)

    def test_the_menus_dagger_points_right(self) -> None:
        marker = title.draw_marker(2.0)
        self.assertGreater(marker.shape[1], marker.shape[0] * 2)
        blues = np.nonzero((marker[..., 3] > 0.9) & (marker[..., 2] > marker[..., 0] + 0.3))[1]
        self.assertGreater(blues.mean(), marker.shape[1] / 2.0)


if __name__ == "__main__":
    unittest.main()
