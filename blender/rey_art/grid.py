"""Room grids from docs/maps/rooms, read as solid shapes in tile units.

Pure Python with no Blender imports, so it runs in plain unit tests. Coordinates are design
tiles with y pointing down, the same as the grid files and Godot. The Blender scripts flip y
when they place geometry.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

COMMENT_PREFIX = ";"
PLATFORM = "="
# How far up surface_depth() looks for open space before it gives up, in tiles.
MAX_SURFACE_SEARCH = 64

# How full each ground tile is at its left and right edges, as a fraction of the tile measured
# from its bottom. Matches _tile_polygon() in scripts/tools/room_builder.gd.
GROUND_PROFILES: dict[str, tuple[float, float]] = {
    "#": (1.0, 1.0),
    "/": (0.0, 1.0),
    "\\": (1.0, 0.0),
    "a": (0.0, 0.5),
    "b": (0.5, 1.0),
    "c": (1.0, 0.5),
    "d": (0.5, 0.0),
}
FULL_TILE = GROUND_PROFILES["#"]

Point = tuple[float, float]


@dataclass(frozen=True)
class Window:
    """A rectangle of a room in tiles, with y pointing down."""

    left: float
    top: float
    right: float
    bottom: float

    @property
    def width(self) -> float:
        return self.right - self.left

    @property
    def height(self) -> float:
        return self.bottom - self.top

    @property
    def center(self) -> Point:
        return ((self.left + self.right) / 2.0, (self.top + self.bottom) / 2.0)

    def grown(self, margin_x: float, margin_y: float) -> Window:
        return Window(self.left - margin_x, self.top - margin_y, self.right + margin_x, self.bottom + margin_y)

    def columns(self) -> range:
        """Every cell column that overlaps the window."""
        return range(math.floor(self.left), math.ceil(self.right))

    def rows(self) -> range:
        """Every cell row that overlaps the window."""
        return range(math.floor(self.top), math.ceil(self.bottom))


@dataclass(frozen=True)
class Segment:
    """A straight edge between two points, in tiles."""

    start: Point
    end: Point

    @property
    def length(self) -> float:
        return math.dist(self.start, self.end)

    def point_at(self, t: float) -> Point:
        """The point a fraction t of the way from start to end."""
        return (
            self.start[0] + (self.end[0] - self.start[0]) * t,
            self.start[1] + (self.end[1] - self.start[1]) * t,
        )


@dataclass(frozen=True)
class RoomGrid:
    """One room's grid. Every row has the same width (parse_grid checks it)."""

    key: str
    rows: tuple[str, ...]

    @property
    def width(self) -> int:
        return len(self.rows[0])

    @property
    def height(self) -> int:
        return len(self.rows)

    def char_at(self, x: int, y: int) -> str:
        """The character of a cell. Cells outside the grid repeat the nearest edge cell."""
        row = self.rows[min(max(y, 0), self.height - 1)]
        return row[min(max(x, 0), self.width - 1)]

    def is_ground(self, x: int, y: int) -> bool:
        return self.char_at(x, y) in GROUND_PROFILES

    def cell_polygon(self, x: int, y: int) -> tuple[Point, ...]:
        """The ground shape of a cell (a square, a triangle or a trapezoid); empty for others."""
        profile = GROUND_PROFILES.get(self.char_at(x, y))
        if profile is None:
            return ()
        left_fill, right_fill = profile
        bottom = float(y + 1)
        points: list[Point] = [(float(x), bottom), (float(x + 1), bottom)]
        if right_fill > 0.0:
            points.append((float(x + 1), bottom - right_fill))
        if left_fill > 0.0:
            points.append((float(x), bottom - left_fill))
        return tuple(points)

    def top_edges(self, window: Window) -> list[Segment]:
        """Ground tops with open space above: where grass grows and Rey can stand."""
        edges: list[Segment] = []
        for y in window.rows():
            for x in window.columns():
                profile = GROUND_PROFILES.get(self.char_at(x, y))
                if profile is None or (profile == FULL_TILE and self.is_ground(x, y - 1)):
                    continue
                left_fill, right_fill = profile
                edges.append(Segment((float(x), y + 1.0 - left_fill), (x + 1.0, y + 1.0 - right_fill)))
        return edges

    def bottom_edges(self, window: Window) -> list[Segment]:
        """Ground undersides with open space below: where roots and moss hang."""
        return [
            Segment((float(x), y + 1.0), (x + 1.0, y + 1.0))
            for y in window.rows()
            for x in window.columns()
            if self.is_ground(x, y) and not self.is_ground(x, y + 1)
        ]

    def platform_runs(self, window: Window) -> list[Segment]:
        """Each row of thin platforms that touches the window, as one segment along its top."""
        runs: list[Segment] = []
        for y in window.rows():
            if not 0 <= y < self.height:
                continue
            for start, end in _runs_of(self.rows[y], PLATFORM):
                if end > window.left and start < window.right:
                    runs.append(Segment((float(start), float(y)), (float(end), float(y))))
        return runs

    def surface_depth(self, x: float, y: float) -> float:
        """How far a point inside the ground is below the open space above it, in tiles.

        Capped at MAX_SURFACE_SEARCH, for columns that stay solid up to the top of the grid.
        """
        column, row = math.floor(x), math.floor(y)
        if not self.is_ground(column, row):
            return 0.0
        top = row
        while row - top < MAX_SURFACE_SEARCH and self.is_ground(column, top - 1):
            top -= 1
        left_fill, right_fill = GROUND_PROFILES[self.char_at(column, top)]
        fill = left_fill + (right_fill - left_fill) * (x - column)
        return min(float(MAX_SURFACE_SEARCH), max(0.0, y - (top + 1.0 - fill)))

    def ceiling_depth(self, x: float, y: float) -> float:
        """How far a point inside an overhead mass is above the open space under it, in tiles.

        Capped at MAX_SURFACE_SEARCH, like surface_depth().
        """
        column, row = math.floor(x), math.floor(y)
        if not self.is_ground(column, row):
            return 0.0
        bottom = row
        while bottom - row < MAX_SURFACE_SEARCH and self.is_ground(column, bottom + 1):
            bottom += 1
        return min(float(MAX_SURFACE_SEARCH), max(0.0, bottom + 1.0 - y))

    def is_overhead(self, x: int, y: int) -> bool:
        """Whether a solid cell hangs over open space (a ceiling, or a wall's upper part) rather
        than being ground under it: its nearest open cell is below it, not above."""
        return self._open_distance(x, y, 1) < self._open_distance(x, y, -1)

    def _open_distance(self, x: int, y: int, step: int) -> int:
        """Cells from (x, y) to the first open one, going down (step 1) or up (step -1)."""
        for distance in range(1, MAX_SURFACE_SEARCH + 1):
            if not self.is_ground(x, y + step * distance):
                return distance
        return MAX_SURFACE_SEARCH + 1

    def cells(self, characters: str, window: Window | None = None) -> list[tuple[int, int]]:
        """Every cell holding one of the characters, in reading order (in the window, if given)."""
        rows = range(self.height) if window is None else window.rows()
        columns = range(self.width) if window is None else window.columns()
        return [(x, y) for y in rows if 0 <= y < self.height
                for x in columns if 0 <= x < self.width and self.rows[y][x] in characters]

    def surface_below(self, x: float, y: float, include_platforms: bool = False) -> float | None:
        """The y of the first ground surface at or below the point (x, y); None if there is none.

        Thin platforms are skipped unless include_platforms is set (for props that stand on them).
        """
        column = math.floor(x)
        for row in range(max(math.floor(y), 0), self.height):
            if include_platforms and self.char_at(column, row) == PLATFORM:
                return float(row)
            profile = GROUND_PROFILES.get(self.char_at(column, row))
            if profile is None:
                continue
            left_fill, right_fill = profile
            return row + 1.0 - (left_fill + (right_fill - left_fill) * (x - column))
        return None


def _runs_of(row: str, character: str) -> list[tuple[int, int]]:
    """The [start, end) column ranges where a row repeats one character."""
    runs: list[tuple[int, int]] = []
    start = -1
    for index, cell in enumerate(row + " "):
        if cell == character and start < 0:
            start = index
        elif cell != character and start >= 0:
            runs.append((start, index))
            start = -1
    return runs


def parse_grid(text: str) -> tuple[str, ...]:
    """The rows of a grid file, without comments or blank lines."""
    rows = tuple(
        line.rstrip("\r")
        for line in text.splitlines()
        if line.strip() and not line.startswith(COMMENT_PREFIX)
    )
    if not rows:
        raise ValueError("The grid has no rows")
    widths = sorted({len(row) for row in rows})
    if len(widths) != 1:
        raise ValueError(f"Every grid row must have the same width, found widths {widths}")
    return rows


def load_room(rooms_dir: Path, key: str) -> RoomGrid:
    """Reads a room's grid through world.json and checks it has the size world.json gives."""
    world = json.loads((rooms_dir / "world.json").read_text(encoding="utf-8"))
    for room in world.get("rooms", []):
        if room.get("key") != key:
            continue
        rows = parse_grid((rooms_dir / room["file"]).read_text(encoding="utf-8"))
        if (len(rows[0]), len(rows)) != (room["width"], room["height"]):
            raise ValueError(
                f"{room['file']} is {len(rows[0])}x{len(rows)} tiles, "
                f"but world.json says {room['width']}x{room['height']}"
            )
        return RoomGrid(key, rows)
    raise KeyError(f"No room called {key} in {rooms_dir / 'world.json'}")
