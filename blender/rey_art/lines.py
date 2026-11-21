"""Pure 2D helpers for lines and floor profiles, in tiles with y pointing down.

No Blender imports, so they can be unit tested with Blender's bundled Python.
"""
from __future__ import annotations

import math
import random
from collections.abc import Callable
from typing import Protocol

Line = list[tuple[float, float]]
Wave = tuple[float, float]  # (amplitude in tiles, frequency in radians per tile)


class Ground(Protocol):
    """What floor_tops() needs from a room grid (grid.RoomGrid has it)."""

    width: int
    height: int

    def is_ground(self, x: int, y: int) -> bool: ...


def taper(first: float, last: float, count: int) -> list[float]:
    """count values going evenly from first to last (a tube's radii, a blade's widths)."""
    if count < 1:
        raise ValueError(f"taper needs a count of at least 1, got {count}")
    if count == 1:
        return [first]
    return [first + (last - first) * index / (count - 1) for index in range(count)]


def wavy_line(rng: random.Random, base: float, waves: tuple[Wave, ...], span: tuple[float, float],
              samples: int, extra: Callable[[float], float] | None = None) -> Line:
    """samples points across span whose height wobbles around base: a sum of sine waves with
    random phases, plus extra(x) if given (a hill, a dip)."""
    if samples < 2:
        raise ValueError(f"A line needs at least 2 samples, got {samples}")
    left, right = span
    phases = [rng.uniform(0.0, math.tau) for _ in waves]
    line: Line = []
    for index in range(samples):
        x = left + (right - left) * index / (samples - 1)
        y = base + sum(amplitude * math.sin(x * frequency + phase)
                       for (amplitude, frequency), phase in zip(waves, phases))
        line.append((x, y + (extra(x) if extra is not None else 0.0)))
    return line


def height_at(line: Line, x: float) -> float:
    """The line's height at x: straight between its points, flat beyond its ends."""
    if not line:
        raise ValueError("height_at needs a line with at least one point")
    if x <= line[0][0]:
        return line[0][1]
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        if x <= x1:
            return y0 if x1 <= x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return line[-1][1]


def floor_tops(grid: Ground) -> list[float]:
    """Per column, the y of the lowest ground surface with open space above it: the floor Rey walks
    on, under any ledges or overhangs. 0 for a column that is solid all the way up (a wall).

    Slopes count as whole cells here.
    """
    tops: list[float] = []
    for x in range(grid.width):
        surfaces = [y for y in range(grid.height) if grid.is_ground(x, y) and (y == 0 or not grid.is_ground(x, y - 1))]
        tops.append(float(max(surfaces)) if surfaces and max(surfaces) > 0 else 0.0)
    return tops


def floor_runs(tops: list[float]) -> list[tuple[int, int, float]]:
    """Columns of equal floor height grouped into runs: (first column, column after the last, top)."""
    runs: list[tuple[int, int, float]] = []
    start = 0
    for x in range(1, len(tops) + 1):
        if x == len(tops) or tops[x] != tops[start]:
            runs.append((start, x, tops[start]))
            start = x
    return runs


def spread(rng: random.Random, span: tuple[float, float], gap: tuple[float, float],
           skip: tuple[tuple[float, float], ...] = ()) -> list[float]:
    """x positions across span, a random gap apart, leaving out the ranges in skip."""
    if gap[0] <= 0.0 or gap[1] < gap[0]:
        raise ValueError(f"The gap needs 0 < low <= high, got {gap}")
    positions: list[float] = []
    x = span[0] + rng.uniform(0.0, gap[0])
    while x < span[1]:
        if not any(low <= x <= high for low, high in skip):
            positions.append(x)
        x += rng.uniform(*gap)
    return positions
