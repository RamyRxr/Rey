"""Unit tests for rey_art.grid. They need no Blender.

Run from the project folder with Blender's own Python:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -m unittest discover blender/tests
"""
from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rey_art.grid import GROUND_PROFILES, RoomGrid, Segment, Window, load_room, parse_grid  # noqa: E402

# A small hill: a slope up, a flat top, a step down, a platform and an overhang.
HILL_ROWS = (
    "##......",
    "#....===",
    "...a#c..",
    "..######",
    "########",
)


def hill() -> RoomGrid:
    return RoomGrid("hill", HILL_ROWS)


def everything() -> Window:
    return Window(0.0, 0.0, 8.0, 5.0)


class ParseGridTest(unittest.TestCase):
    def test_skips_comments_and_blank_lines(self) -> None:
        rows = parse_grid("; a comment\n##..\n\n#...\n")
        self.assertEqual(rows, ("##..", "#..."))

    def test_rejects_rows_of_different_widths(self) -> None:
        with self.assertRaises(ValueError):
            parse_grid("##..\n#..\n")

    def test_rejects_an_empty_grid(self) -> None:
        with self.assertRaises(ValueError):
            parse_grid("; only a comment\n")

    def test_keeps_rows_with_windows_line_endings_equal(self) -> None:
        self.assertEqual(parse_grid("#.\r\n.#\r\n"), ("#.", ".#"))


class LoadRoomTest(unittest.TestCase):
    def test_loads_the_room_named_in_world_json(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            rooms = Path(folder)
            (rooms / "01_hill.txt").write_text("; hill\n" + "\n".join(HILL_ROWS), encoding="utf-8")
            world = '{"rooms": [{"key": "hill", "file": "01_hill.txt", "width": 8, "height": 5}]}'
            (rooms / "world.json").write_text(world, encoding="utf-8")
            room = load_room(rooms, "hill")
        self.assertEqual((room.width, room.height), (8, 5))

    def test_rejects_a_grid_that_does_not_match_its_size(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            rooms = Path(folder)
            (rooms / "01_hill.txt").write_text("\n".join(HILL_ROWS), encoding="utf-8")
            world = '{"rooms": [{"key": "hill", "file": "01_hill.txt", "width": 9, "height": 5}]}'
            (rooms / "world.json").write_text(world, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_room(rooms, "hill")

    def test_rejects_an_unknown_room(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            rooms = Path(folder)
            (rooms / "world.json").write_text('{"rooms": []}', encoding="utf-8")
            with self.assertRaises(KeyError):
                load_room(rooms, "hill")


class CellTest(unittest.TestCase):
    def test_outside_cells_repeat_the_nearest_edge(self) -> None:
        room = hill()
        self.assertEqual(room.char_at(-3, 2), ".")
        self.assertEqual(room.char_at(3, 99), "#")

    def test_full_tile_polygon(self) -> None:
        self.assertEqual(hill().cell_polygon(4, 2), ((4.0, 3.0), (5.0, 3.0), (5.0, 2.0), (4.0, 2.0)))

    def test_gentle_slope_polygon_matches_room_builder(self) -> None:
        # "a" rises to the right over the low half of the tile: a triangle.
        self.assertEqual(hill().cell_polygon(3, 2), ((3.0, 3.0), (4.0, 3.0), (4.0, 2.5)))

    def test_air_and_platforms_have_no_ground_polygon(self) -> None:
        self.assertEqual(hill().cell_polygon(0, 2), ())
        self.assertEqual(hill().cell_polygon(6, 1), ())


class EdgeTest(unittest.TestCase):
    def test_top_edges_follow_slopes_and_skip_covered_tiles(self) -> None:
        tops = hill().top_edges(Window(2.0, 2.0, 6.0, 4.0))
        self.assertIn(Segment((3.0, 3.0), (4.0, 2.5)), tops)  # the "a" slope
        self.assertIn(Segment((4.0, 2.0), (5.0, 2.0)), tops)  # the flat top
        self.assertIn(Segment((5.0, 2.0), (6.0, 2.5)), tops)  # the "c" slope down
        self.assertNotIn(Segment((4.0, 3.0), (5.0, 3.0)), tops)  # under the top tile

    def test_bottom_edges_find_the_overhang(self) -> None:
        bottoms = hill().bottom_edges(Window(0.0, 0.0, 2.0, 2.0))
        self.assertEqual(bottoms, [Segment((1.0, 1.0), (2.0, 1.0)), Segment((0.0, 2.0), (1.0, 2.0))])

    def test_platform_runs_join_neighbouring_tiles(self) -> None:
        self.assertEqual(hill().platform_runs(everything()), [Segment((5.0, 1.0), (8.0, 1.0))])

    def test_platform_runs_outside_the_window_are_skipped(self) -> None:
        self.assertEqual(hill().platform_runs(Window(0.0, 0.0, 4.0, 5.0)), [])


class SurfaceDepthTest(unittest.TestCase):
    def test_depth_below_a_flat_top(self) -> None:
        self.assertAlmostEqual(hill().surface_depth(4.5, 3.5), 1.5)

    def test_depth_below_a_slope_follows_the_slope(self) -> None:
        self.assertAlmostEqual(hill().surface_depth(3.5, 3.5), 0.75)

    def test_points_in_open_space_have_no_depth(self) -> None:
        self.assertEqual(hill().surface_depth(1.5, 2.5), 0.0)

    def test_search_stops_in_solid_columns(self) -> None:
        # Column 0 is solid up to the top row, which repeats upward, so the search hits its cap.
        self.assertEqual(hill().surface_depth(0.5, 0.5), 64.0)


class SurfaceBelowTest(unittest.TestCase):
    def test_finds_a_flat_top(self) -> None:
        self.assertEqual(hill().surface_below(4.5, 0.0), 2.0)

    def test_follows_a_slope(self) -> None:
        self.assertAlmostEqual(hill().surface_below(3.5, 0.0), 2.75)

    def test_skips_platforms(self) -> None:
        # Column 6 has a thin platform in row 1 and solid ground from row 3.
        self.assertEqual(hill().surface_below(6.5, 0.0), 3.0)

    def test_can_stand_on_platforms(self) -> None:
        # Column 6 has a thin platform in row 1: its top is the row's top.
        self.assertEqual(hill().surface_below(6.5, 0.0, include_platforms=True), 1.0)

    def test_none_when_there_is_no_ground_below(self) -> None:
        self.assertIsNone(RoomGrid("air", ("..", "..")).surface_below(0.5, 0.0))


class OverheadTest(unittest.TestCase):
    def test_ceiling_cells_hang_over_open_space(self) -> None:
        self.assertTrue(hill().is_overhead(0, 0))  # Two rows down to open space, none above.
        self.assertTrue(hill().is_overhead(1, 0))

    def test_ground_cells_have_open_space_above(self) -> None:
        self.assertFalse(hill().is_overhead(4, 3))
        self.assertFalse(hill().is_overhead(3, 4))

    def test_a_wall_from_top_to_bottom_counts_as_ground(self) -> None:
        self.assertFalse(RoomGrid("wall", ("#.", "#.", "#.")).is_overhead(0, 1))


class CeilingDepthTest(unittest.TestCase):
    def test_depth_above_the_open_space_below(self) -> None:
        self.assertAlmostEqual(hill().ceiling_depth(0.5, 0.5), 1.5)  # Column 0 opens at row 2.

    def test_open_space_has_no_ceiling_depth(self) -> None:
        self.assertEqual(hill().ceiling_depth(2.5, 1.5), 0.0)


class CellsTest(unittest.TestCase):
    def test_finds_markers_in_reading_order(self) -> None:
        room = RoomGrid("marks", ("L..", ".SL"))
        self.assertEqual(room.cells("L"), [(0, 0), (2, 1)])
        self.assertEqual(room.cells("LS", Window(1.0, 0.0, 3.0, 2.0)), [(1, 1), (2, 1)])


class RoomBuilderMatchTest(unittest.TestCase):
    """GROUND_PROFILES copies the slope shapes of scripts/tools/room_builder.gd; this keeps them equal."""

    BUILDER = Path(__file__).resolve().parents[2] / "scripts" / "tools" / "room_builder.gd"
    TILE_CASE = re.compile(r'^\t\t"(\\\\|.)":\n\t\t\treturn PackedVector2Array\(\[(.*)\]\)', re.MULTILINE)
    POINT = re.compile(r"Vector2\((-?h|0), (-?h|0)\)")
    HALF_TILES = {"-h": -1.0, "0": 0.0, "h": 1.0}

    def test_slope_shapes_match_the_room_builder(self) -> None:
        shapes = self._builder_shapes()
        for character, profile in GROUND_PROFILES.items():
            if character != "#":
                self.assertEqual(self._fills(shapes[character]), profile, character)

    def _builder_shapes(self) -> dict[str, list[tuple[float, float]]]:
        source = self.BUILDER.read_text(encoding="utf-8")
        shapes: dict[str, list[tuple[float, float]]] = {}
        for character, points in self.TILE_CASE.findall(source):
            shapes["\\" if character == "\\\\" else character] = [
                (self.HALF_TILES[x], self.HALF_TILES[y]) for x, y in self.POINT.findall(points)]
        return shapes

    @staticmethod
    def _fills(points: list[tuple[float, float]]) -> tuple[float, float]:
        """How full the tile is at its left and right edges (y points down, in half tiles)."""
        def fill(edge: float) -> float:
            return (1.0 - min(y for x, y in points if x == edge)) / 2.0
        return fill(-1.0), fill(1.0)


class SegmentTest(unittest.TestCase):
    def test_point_at_and_length(self) -> None:
        segment = Segment((0.0, 0.0), (3.0, 4.0))
        self.assertEqual(segment.length, 5.0)
        self.assertEqual(segment.point_at(0.5), (1.5, 2.0))


class WindowTest(unittest.TestCase):
    def test_grown_window_and_cells(self) -> None:
        window = Window(7.5, 23.5, 47.5, 46.0).grown(1.0, 0.5)
        self.assertEqual((window.left, window.top, window.right, window.bottom), (6.5, 23.0, 48.5, 46.5))
        self.assertEqual(window.columns(), range(6, 49))
        self.assertEqual(window.rows(), range(23, 47))
        self.assertEqual(Window(0.0, 0.0, 4.0, 2.0).center, (2.0, 1.0))


if __name__ == "__main__":
    unittest.main()
