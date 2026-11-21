"""Unit tests for rey_art.lines (run with Blender's bundled Python: python -m unittest)."""
from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art.grid import RoomGrid, parse_grid  # noqa: E402
from rey_art.lines import floor_runs, floor_tops, height_at, spread, taper, wavy_line  # noqa: E402


class TaperTests(unittest.TestCase):
    def test_goes_evenly_from_first_to_last(self) -> None:
        self.assertEqual(taper(1.0, 0.0, 5), [1.0, 0.75, 0.5, 0.25, 0.0])

    def test_single_value_is_the_first(self) -> None:
        self.assertEqual(taper(2.0, 9.0, 1), [2.0])

    def test_rejects_an_empty_count(self) -> None:
        with self.assertRaises(ValueError):
            taper(1.0, 0.0, 0)


class WavyLineTests(unittest.TestCase):
    def test_spans_the_range_with_the_asked_samples(self) -> None:
        line = wavy_line(random.Random(1), 10.0, ((0.5, 0.3),), (0.0, 20.0), 41)
        self.assertEqual(len(line), 41)
        self.assertEqual(line[0][0], 0.0)
        self.assertEqual(line[-1][0], 20.0)

    def test_stays_within_the_wave_amplitudes(self) -> None:
        line = wavy_line(random.Random(2), 10.0, ((0.5, 0.3), (0.25, 1.1)), (0.0, 30.0), 200)
        self.assertTrue(all(9.25 - 1e-9 <= y <= 10.75 + 1e-9 for _, y in line))

    def test_adds_the_extra_shape(self) -> None:
        line = wavy_line(random.Random(3), 5.0, (), (0.0, 4.0), 5, lambda x: x)
        self.assertEqual([y for _, y in line], [5.0, 6.0, 7.0, 8.0, 9.0])

    def test_rejects_a_single_sample(self) -> None:
        with self.assertRaises(ValueError):
            wavy_line(random.Random(4), 0.0, (), (0.0, 1.0), 1)


class HeightAtTests(unittest.TestCase):
    LINE = [(0.0, 10.0), (4.0, 14.0), (8.0, 14.0)]

    def test_interpolates_between_points(self) -> None:
        self.assertAlmostEqual(height_at(self.LINE, 1.0), 11.0)

    def test_is_flat_beyond_the_ends(self) -> None:
        self.assertEqual(height_at(self.LINE, -5.0), 10.0)
        self.assertEqual(height_at(self.LINE, 50.0), 14.0)

    def test_rejects_an_empty_line(self) -> None:
        with self.assertRaises(ValueError):
            height_at([], 1.0)


class FloorTests(unittest.TestCase):
    GRID = RoomGrid("test", parse_grid("#.....#\n#.....#\n#......\n#~~####\n#######\n"))

    def test_floor_is_the_lowest_surface_with_open_space_above(self) -> None:
        self.assertEqual(floor_tops(self.GRID), [0.0, 4.0, 4.0, 3.0, 3.0, 3.0, 3.0])

    def test_runs_group_equal_heights(self) -> None:
        self.assertEqual(floor_runs([0.0, 4.0, 4.0, 3.0, 3.0]), [(0, 1, 0.0), (1, 3, 4.0), (3, 5, 3.0)])


class SpreadTests(unittest.TestCase):
    def test_positions_stay_in_the_span_and_skip_ranges(self) -> None:
        positions = spread(random.Random(5), (0.0, 50.0), (1.0, 2.0), skip=((10.0, 20.0),))
        self.assertTrue(positions)
        self.assertTrue(all(0.0 <= x < 50.0 and not 10.0 <= x <= 20.0 for x in positions))

    def test_rejects_a_zero_gap(self) -> None:
        with self.assertRaises(ValueError):
            spread(random.Random(6), (0.0, 5.0), (0.0, 1.0))


if __name__ == "__main__":
    unittest.main()
