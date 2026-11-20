"""Cave pieces: crystal clusters, stalactites and stalagmites, rock columns, the bug nest's pod
and eggs, and the breakable wall's cracked stone.

Sizes are in tiles; z is up. Each function adds geometry to a MeshBuilder.
"""
from __future__ import annotations

import math
import random

from mathutils import Vector, noise

from .flora import add_rock
from .geometry import UP, MeshBuilder, add_box, add_tube

CRYSTAL_SIDES = 6
CRYSTAL_TIP = 0.35       # Length of a crystal's point, as a fraction of its length.
SPIKE_RINGS = 6
COLUMN_RINGS = 14
COLUMN_LUMPS = 0.45      # How lumpy rock columns are, as a fraction of their radius.


def add_crystals(builder: MeshBuilder, base: Vector, size: float, count: int, rng: random.Random,
                 up: Vector = UP) -> None:
    """A cluster of six-sided crystals growing from base, fanned around the up direction."""
    for _ in range(count):
        tilt = Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.3), rng.uniform(-0.6, 0.6)))
        direction = (up + tilt).normalized()
        length = size * rng.uniform(0.4, 1.0)
        radius = length * rng.uniform(0.12, 0.2)
        foot = base + Vector((rng.uniform(-0.3, 0.3) * size, rng.uniform(-0.2, 0.2) * size, 0.0)) - up * 0.1
        _add_crystal(builder, foot, direction, length, radius)


def _add_crystal(builder: MeshBuilder, foot: Vector, direction: Vector, length: float, radius: float) -> None:
    body_end = foot + direction * length * (1.0 - CRYSTAL_TIP)
    tip = foot + direction * length
    side = direction.orthogonal().normalized()
    other = direction.cross(side)
    rings: list[list[int]] = []
    for center in (foot, body_end):
        rings.append([builder.add_vertex(center + (side * math.cos(a) + other * math.sin(a)) * radius)
                      for a in (math.tau * i / CRYSTAL_SIDES for i in range(CRYSTAL_SIDES))])
    point = builder.add_vertex(tip)
    for i in range(CRYSTAL_SIDES):
        j = (i + 1) % CRYSTAL_SIDES
        builder.add_face(rings[0][i], rings[0][j], rings[1][j], rings[1][i])
        builder.add_face(rings[1][i], rings[1][j], point)


def add_spike(builder: MeshBuilder, anchor: Vector, length: float, radius: float, rng: random.Random,
              hanging: bool = True) -> None:
    """A stalactite (hanging) or stalagmite (standing): a lumpy cone."""
    direction = -1.0 if hanging else 1.0
    sway = rng.uniform(-0.15, 0.15) * length
    path = [anchor + Vector((sway * (i / SPIKE_RINGS) ** 2, 0.0, direction * length * i / SPIKE_RINGS))
            for i in range(SPIKE_RINGS + 1)]
    radii = [radius * (1.0 - i / SPIKE_RINGS) ** 1.2 + 0.02 for i in range(SPIKE_RINGS + 1)]
    add_tube(builder, path, radii, 7)


def add_rock_column(builder: MeshBuilder, x: float, bottom: float, top: float, depth: float, radius: float,
               rng: random.Random) -> None:
    """A lumpy rock column from floor to ceiling, pinched in the middle."""
    seed = rng.uniform(0.0, 100.0)
    path, radii = [], []
    for ring in range(COLUMN_RINGS + 1):
        t = ring / COLUMN_RINGS
        lump = 1.0 + COLUMN_LUMPS * noise.noise(Vector((t * 3.0, seed, 0.0)))
        pinch = 1.0 - 0.5 * math.sin(math.pi * t)
        path.append(Vector((x + noise.noise(Vector((t * 2.0, seed, 5.0))) * radius * 0.3, depth,
                            bottom + (top - bottom) * t)))
        radii.append(radius * lump * pinch)
    add_tube(builder, path, radii, 10)


def add_pod(builder: MeshBuilder, center: Vector, size: Vector, rng: random.Random) -> None:
    """The bug nest: a big lumpy pod (its material draws the glowing veins)."""
    add_rock(builder, center, size, rng)


def add_eggs(builder: MeshBuilder, center: Vector, count: int, size: float, rng: random.Random) -> None:
    """A heap of round eggs."""
    for _ in range(count):
        offset = Vector((rng.uniform(-1.0, 1.0) * size * 2.0, rng.uniform(-0.5, 0.5) * size, 0.0))
        egg = size * rng.uniform(0.7, 1.1)
        add_rock(builder, center + offset + Vector((0.0, 0.0, egg * 0.6)), Vector((egg * 0.8, egg * 0.8, egg)), rng)


def add_cracked_wall(builder: MeshBuilder, cells: list[tuple[int, int]], depth: float) -> None:
    """Stone blocks filling the breakable-wall cells (their material draws the cracks)."""
    for x, y in cells:
        add_box(builder, Vector((x, depth - 0.6, -y - 1.0)), Vector((x + 1.0, depth + 1.6, -y)))
