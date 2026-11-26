"""Unit tests for blender/complete_house.py (run with Blender's bundled Python)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import complete_house  # noqa: E402

PAINTED_WIDTH = 2017       # The painting as it came.
HEIGHT = 780


def _symmetric(axis2: int, height: int) -> np.ndarray:
    """A painting that is the same either side of axis2 / 2: each column is its distance from it."""
    distance = np.abs(np.arange(PAINTED_WIDTH) * 2 - axis2) / 2000.0
    return np.broadcast_to(distance[None, :, None], (height, PAINTED_WIDTH, 3)).astype(np.float32)


class MirroredTests(unittest.TestCase):
    def test_a_symmetric_band_is_carried_on_as_its_mirror(self) -> None:
        axis2 = 3758
        painting = _symmetric(axis2, 12)
        image = np.zeros((12, complete_house.WIDTH, 3), np.float32)
        image[:, :PAINTED_WIDTH] = painting
        complete_house._add_mirrored(image, painting, 0, 12, axis2)
        np.testing.assert_array_equal(image[:, :PAINTED_WIDTH], painting)
        expected = painting[:, axis2 - np.arange(PAINTED_WIDTH, complete_house.WIDTH)]
        np.testing.assert_array_equal(image[:, PAINTED_WIDTH:], expected)

    def test_the_join_stays_between_seam_from_and_the_old_edge(self) -> None:
        rng = np.random.default_rng(3)
        painting = rng.random((20, PAINTED_WIDTH, 3)).astype(np.float32)
        image = np.zeros((20, complete_house.WIDTH, 3), np.float32)
        image[:, :PAINTED_WIDTH] = painting
        complete_house._add_mirrored(image, painting, 0, 20, 3758)
        np.testing.assert_array_equal(image[:, :complete_house.SEAM_FROM], painting[:, :complete_house.SEAM_FROM])
        self.assertTrue(image[:, PAINTED_WIDTH:].any(2).all())


class CompletedTests(unittest.TestCase):
    def test_the_painting_is_widened_and_its_left_part_kept(self) -> None:
        rng = np.random.default_rng(5)
        painting = rng.random((HEIGHT, PAINTED_WIDTH, 3)).astype(np.float32)
        image = complete_house.completed(painting)
        self.assertEqual(image.shape, (HEIGHT, complete_house.WIDTH, 3))
        np.testing.assert_array_equal(image[:, :complete_house.SEAM_FROM], painting[:, :complete_house.SEAM_FROM])
        np.testing.assert_array_equal(image[:complete_house.BEAM_Y, :PAINTED_WIDTH],
                                      painting[:complete_house.BEAM_Y])
        self.assertTrue(np.isfinite(image).all())
        self.assertGreaterEqual(float(image.min()), 0.0)
        self.assertLessEqual(float(image.max()), 1.0)


if __name__ == "__main__":
    unittest.main()
