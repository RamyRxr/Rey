"""Unit tests for rey_art.raster and rey_art.patch_fill (run with Blender's bundled Python)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art import raster  # noqa: E402
from rey_art.patch_fill import FillOptions, fill_hidden, smooth_fill  # noqa: E402


class MaskTests(unittest.TestCase):
    def test_polygon_covers_the_pixels_whose_centres_are_inside(self) -> None:
        mask = raster.polygon_mask((6, 6), ((1, 2), (4, 2), (4, 5), (1, 5)))
        self.assertEqual(int(mask.sum()), 9)
        self.assertTrue(mask[2:5, 1:4].all())

    def test_polygon_may_reach_outside_the_image(self) -> None:
        self.assertTrue(raster.polygon_mask((4, 4), ((-9, -9), (9, -9), (9, 9), (-9, 9))).all())

    def test_polygon_needs_three_points(self) -> None:
        with self.assertRaises(ValueError):
            raster.polygon_mask((4, 4), ((0, 0), (1, 1)))

    def test_regions_join_diagonally_and_stay_apart_otherwise(self) -> None:
        mask = np.array([[1, 0, 0, 1], [0, 1, 0, 1], [0, 0, 0, 0], [1, 1, 0, 0]], bool)
        labels = raster.region_labels(mask)
        self.assertEqual(labels[0, 0], labels[1, 1])
        self.assertEqual(len(set(labels[mask])), 3)
        self.assertTrue((labels[~mask] == 0).all())

    def test_small_regions_are_dropped(self) -> None:
        mask = np.zeros((5, 9), bool)
        mask[1:4, 1:4] = True
        mask[2, 7] = True
        kept = raster.without_small_regions(mask, 5)
        self.assertEqual(int(kept.sum()), 9)

    def test_touching_keeps_the_regions_with_a_seed(self) -> None:
        mask = np.zeros((3, 7), bool)
        mask[1, :3], mask[1, 5:] = True, True
        seeds = np.zeros_like(mask)
        seeds[1, 6] = True
        np.testing.assert_array_equal(raster.touching(mask, seeds)[1], [0, 0, 0, 0, 0, 1, 1])

    def test_erode_undoes_dilate_on_a_block(self) -> None:
        mask = np.zeros((12, 12), bool)
        mask[4:8, 4:8] = True
        np.testing.assert_array_equal(raster.erode(raster.dilate(mask, 2), 2)[4:8, 4:8], mask[4:8, 4:8])


class ImageTests(unittest.TestCase):
    def test_blur_keeps_a_flat_image(self) -> None:
        np.testing.assert_allclose(raster.blur(np.full((9, 9), 0.4, np.float32), 2.0), 0.4, atol=1e-5)

    def test_linear_light_goes_back_to_srgb(self) -> None:
        values = np.linspace(0.0, 1.0, 11, dtype=np.float32)
        np.testing.assert_allclose(raster.to_srgb(raster.to_linear(values)), values, atol=1e-5)

    def test_resized_has_the_new_size(self) -> None:
        self.assertEqual(raster.resized(np.ones((10, 20, 4), np.float32), 30, 15).shape, (15, 30, 4))

    def test_saved_image_comes_back(self) -> None:
        image = np.zeros((4, 4, 3), np.float32)
        image[1, 2] = (1.0, 0.0, 1.0)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "image.png"
            raster.save_image(path, image)
            np.testing.assert_allclose(raster.load_image(path), image, atol=1e-2)

    def test_missing_image_is_an_error(self) -> None:
        with self.assertRaises(FileNotFoundError):
            raster.load_image(Path("no_such_image.png"))


class PatchFillTests(unittest.TestCase):
    def test_visible_pixels_are_kept(self) -> None:
        image = np.random.default_rng(1).random((90, 100, 3)).astype(np.float32)
        known = np.ones((90, 100), bool)
        known[40:50, 40:60] = False
        np.testing.assert_array_equal(fill_hidden(image, known)[known], image[known])

    def test_hidden_part_of_stripes_continues_them(self) -> None:
        columns = np.arange(120) // 6 % 2
        image = np.repeat(np.repeat(columns[None, :], 100, 0)[..., None], 3, 2).astype(np.float32)
        known = np.ones((100, 120), bool)
        known[40:60, 45:70] = False
        filled = fill_hidden(image, known, FillOptions(height_weight=0.0))
        self.assertLess(float(np.abs(filled - image)[~known].mean()), 0.15)

    def test_patches_only_come_from_usable_places(self) -> None:
        image = np.zeros((90, 120, 3), np.float32)
        image[:, 60:] = 1.0
        known = np.ones((90, 120), bool)
        known[30:60, 50:60] = False
        usable = np.zeros_like(known)
        usable[:, :60] = True
        self.assertLess(float(fill_hidden(image, known, usable=usable)[~known].mean()), 0.2)

    def test_nothing_known_is_an_error(self) -> None:
        with self.assertRaises(ValueError):
            fill_hidden(np.zeros((9, 9, 3), np.float32), np.zeros((9, 9), bool))

    def test_smooth_fill_of_a_flat_image_is_flat(self) -> None:
        known = np.zeros((32, 32), bool)
        known[:4] = True
        filled = smooth_fill(np.where(known[..., None], 0.5, 0.0).astype(np.float32), known)
        np.testing.assert_allclose(filled, 0.5, atol=1e-4)


if __name__ == "__main__":
    unittest.main()
