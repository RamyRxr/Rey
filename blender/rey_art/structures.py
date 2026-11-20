"""Built things: houses, plank platforms, fences, lanterns, a windmill, a watchtower, stone
pillars and arches, pedestals, lore tablets, cellar shelves and the trapdoor.

Each adds geometry to a Parts collection, one MeshBuilder per material role ("walls", "roof",
"wood", "glow", "stone"...), so a whole layer's buildings become a few objects. Sizes are in
tiles; z is up. Built objects are simple boxes and prisms: the lighting, haze and painterly
filter do the rest.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

import bpy
from mathutils import Vector

from .geometry import MeshBuilder, add_box, add_prism, add_tube, catmull_rom

WINDOW_SIZE = Vector((0.55, 0.0, 0.7))
FRAME = 0.08              # Thickness of window frames and beams.
ROOF_OVERHANG = 0.4
ROOF_PITCH = 0.42         # Roof height as a fraction of the house's width.
PLANK_THICKNESS = 0.25    # Matches a thin platform's collision (a quarter tile).
PLANK_WIDTH = 0.9
POST_SIZE = 0.16
LANTERN_HEIGHT = 2.4
COLUMN_SIDES = 12
ARCH_STEPS = 16


@dataclass
class Parts:
    """One MeshBuilder per material role; build() turns each into an object."""

    builders: dict[str, MeshBuilder] = field(default_factory=dict)

    def get(self, role: str) -> MeshBuilder:
        if role not in self.builders:
            self.builders[role] = MeshBuilder()
        return self.builders[role]

    def build(self, name: str, collection: bpy.types.Collection,
              materials: dict[str, bpy.types.Material]) -> list[bpy.types.Object]:
        built: list[bpy.types.Object] = []
        for role, builder in self.builders.items():
            if builder.is_empty:
                continue
            if role not in materials:
                raise KeyError(f"No material for the {role} parts of {name}")
            built.append(builder.build(f"{name}{role.title()}", collection, materials[role], smooth=False))
        return built


def _box(builder: MeshBuilder, low: tuple[float, float, float], high: tuple[float, float, float]) -> None:
    add_box(builder, Vector(low), Vector(high))


def _xz_prism(builder: MeshBuilder, points: list[tuple[float, float]], front: float, back: float) -> None:
    """A polygon drawn in x and z (up), pushed back from depth front to depth back."""
    add_prism(builder, tuple((x, -z) for x, z in points), front, back)


def add_house(parts: Parts, left: float, right: float, ground: float, eave: float, depth: float,
              rng: random.Random) -> None:
    """A house: plaster walls up to the eave, a gable roof, a door, lit windows and beams."""
    back = depth + rng.uniform(2.5, 3.5)
    _box(parts.get("walls"), (left, depth, ground - 0.5), (right, back, eave))
    width = right - left
    peak = eave + width * ROOF_PITCH
    _xz_prism(parts.get("roof"), [(left - ROOF_OVERHANG, eave - 0.1), (right + ROOF_OVERHANG, eave - 0.1),
                                  ((left + right) / 2.0, peak)], depth - ROOF_OVERHANG, back + ROOF_OVERHANG)
    wood = parts.get("wood")
    for x in (left, right - FRAME * 2):
        _box(wood, (x, depth - 0.05, ground), (x + FRAME * 2, depth + 0.1, eave))
    _box(wood, (left, depth - 0.05, eave - FRAME * 2), (right, depth + 0.1, eave))
    door_x = left + width * rng.uniform(0.2, 0.7)
    _box(wood, (door_x, depth - 0.08, ground), (door_x + 0.9, depth + 0.1, ground + 1.7))
    _add_windows(parts, left, right, ground, eave, depth, door_x, rng)
    chimney_x = left + width * rng.uniform(0.6, 0.8)
    _box(parts.get("walls"), (chimney_x, depth + 0.8, eave), (chimney_x + 0.5, depth + 1.3, peak + 0.2))


def _add_windows(parts: Parts, left: float, right: float, ground: float, eave: float, depth: float,
                 door_x: float, rng: random.Random) -> None:
    floors = max(1, int((eave - ground) // 3.0))
    for floor in range(floors):
        z = ground + 1.2 + floor * 3.0
        x = left + 0.6
        while x + WINDOW_SIZE.x < right - 0.6:
            if not door_x - 0.8 < x < door_x + 1.0 or floor > 0:
                if rng.random() < 0.7:
                    _box(parts.get("windows"), (x, depth - 0.06, z), (x + WINDOW_SIZE.x, depth - 0.02,
                                                                       z + WINDOW_SIZE.z))
                    _box(parts.get("wood"), (x - FRAME, depth - 0.07, z - FRAME),
                         (x + WINDOW_SIZE.x + FRAME, depth - 0.05, z))
            x += rng.uniform(1.6, 2.4)


def add_planks(parts: Parts, left: float, right: float, top: float, depth: float, rng: random.Random) -> None:
    """A wooden plank platform with its top at top, held up by two brackets."""
    wood = parts.get("wood")
    x = left
    while x < right - 0.05:
        end = min(right, x + PLANK_WIDTH * rng.uniform(0.8, 1.2))
        sag = rng.uniform(0.0, 0.03)
        _box(wood, (x, depth - 0.4, top - PLANK_THICKNESS - sag), (end - 0.04, depth + 1.2, top - sag))
        x = end
    beam = parts.get("beams")
    _box(beam, (left, depth - 0.35, top - PLANK_THICKNESS - 0.18), (right, depth + 0.2, top - PLANK_THICKNESS))
    for x in (left + 0.4, right - 0.6):
        path = [Vector((x, depth, top - PLANK_THICKNESS)), Vector((x + 0.1, depth, top - 1.6))]
        add_tube(beam, path, [0.09, 0.09], 6)


def add_fence(parts: Parts, left: float, right: float, ground: float, depth: float, rng: random.Random) -> None:
    """Posts with two rails."""
    wood = parts.get("wood")
    x = left
    while x <= right:
        height = rng.uniform(0.9, 1.1)
        _box(wood, (x, depth, ground - 0.2), (x + POST_SIZE, depth + POST_SIZE, ground + height))
        x += rng.uniform(1.3, 1.7)
    for z in (0.35, 0.75):
        _box(wood, (left, depth + 0.02, ground + z), (right + POST_SIZE, depth + 0.12, ground + z + 0.09))


def add_lantern(parts: Parts, x: float, ground: float, depth: float) -> Vector:
    """A lantern on a post; returns where its light is, for a point light."""
    wood = parts.get("wood")
    _box(wood, (x, depth, ground - 0.2), (x + 0.14, depth + 0.14, ground + LANTERN_HEIGHT))
    _box(wood, (x, depth, ground + LANTERN_HEIGHT - 0.1), (x + 0.6, depth + 0.1, ground + LANTERN_HEIGHT))
    light = Vector((x + 0.5, depth + 0.05, ground + LANTERN_HEIGHT - 0.45))
    _box(parts.get("glow"), tuple(light - Vector((0.13, 0.13, 0.18))), tuple(light + Vector((0.13, 0.13, 0.18))))
    return light


def add_windmill(parts: Parts, x: float, ground: float, depth: float, height: float, rng: random.Random) -> None:
    """A tapered tower with a cap and four sails, seen from the side."""
    path = [Vector((x, depth, ground - 0.5)), Vector((x, depth, ground + height))]
    add_tube(parts.get("walls"), path, [height * 0.16, height * 0.09], 8)
    hub = Vector((x, depth - height * 0.12, ground + height * 0.9))
    add_tube(parts.get("roof"), [hub + Vector((0.0, height * 0.12, -height * 0.05)),
                                 hub + Vector((0.0, height * 0.12, height * 0.14))], [height * 0.13, 0.05], 8)
    turn = rng.uniform(0.0, math.pi / 2.0)
    for blade in range(4):
        angle = turn + blade * math.pi / 2.0
        tip = hub + Vector((math.cos(angle), 0.0, math.sin(angle))) * height * 0.55
        add_tube(parts.get("wood"), [hub, tip], [0.08, 0.05], 4)
        side = Vector((-math.sin(angle), 0.0, math.cos(angle))) * height * 0.06
        sail_start, sail_end = hub.lerp(tip, 0.25), tip
        add_prism(parts.get("sails"), tuple((p.x, -p.z) for p in (sail_start, sail_end, sail_end + side,
                                                                  sail_start + side)), hub.y - 0.05, hub.y)


def add_tower(parts: Parts, left: float, right: float, ground: float, top: float, depth: float) -> None:
    """A wooden watchtower frame from the ground to top, with a little roof above."""
    wood = parts.get("beams")
    for x in (left, right - POST_SIZE * 2):
        _box(wood, (x, depth, ground - 0.3), (x + POST_SIZE * 2, depth + POST_SIZE * 2, top + 2.0))
    z = ground
    while z < top:
        brace = [Vector((left, depth + 0.1, z)), Vector((right, depth + 0.1, z + 3.0))]
        add_tube(wood, brace, [0.07, 0.07], 4)
        z += 3.0
    _xz_prism(parts.get("roof"), [(left - 0.8, top + 2.0), (right + 0.8, top + 2.0), ((left + right) / 2.0,
                                                                                     top + 4.2)],
              depth - 0.5, depth + 2.0)


def add_column(parts: Parts, x: float, base: float, top: float, depth: float, radius: float,
               rng: random.Random, broken: bool = False) -> None:
    """A stone column with a square base and capital; broken columns end in a jagged stump."""
    stone = parts.get("stone")
    _box(stone, (x - radius * 1.5, depth - radius * 1.5, base - 0.3), (x + radius * 1.5, depth + radius * 1.5,
                                                                       base + 0.4))
    shaft_top = top - (rng.uniform(0.3, 0.6) * (top - base) if broken else 0.5)
    add_tube(stone, [Vector((x, depth, base + 0.3)), Vector((x, depth, shaft_top))], [radius, radius * 0.92],
             COLUMN_SIDES)
    if not broken:
        _box(stone, (x - radius * 1.4, depth - radius * 1.4, top - 0.5), (x + radius * 1.4, depth + radius * 1.4,
                                                                          top))


def add_arch(parts: Parts, left: float, right: float, base: float, spring: float, depth: float,
             thickness: float, rng: random.Random) -> None:
    """Two columns joined by a round arch that starts at the height spring."""
    radius = thickness / 2.0
    for x in (left, right):
        add_column(parts, x, base, spring, depth, radius, rng)
    middle, span = (left + right) / 2.0, (right - left) / 2.0
    curve = [Vector((middle - math.cos(math.pi * i / ARCH_STEPS) * span, depth,
                     spring + math.sin(math.pi * i / ARCH_STEPS) * span)) for i in range(ARCH_STEPS + 1)]
    add_tube(parts.get("stone"), curve, [radius * 1.1] * len(curve), 8, cap_start=True)


def add_pedestal(parts: Parts, x: float, ground: float, depth: float) -> Vector:
    """A stone pedestal; returns the point just above its top, for a relic."""
    stone = parts.get("stone")
    _box(stone, (x - 0.7, depth - 0.7, ground - 0.3), (x + 0.7, depth + 0.7, ground + 0.3))
    _box(stone, (x - 0.4, depth - 0.4, ground + 0.3), (x + 0.4, depth + 0.4, ground + 1.2))
    _box(stone, (x - 0.6, depth - 0.6, ground + 1.2), (x + 0.6, depth + 0.6, ground + 1.45))
    return Vector((x, depth, ground + 1.45))


def add_tablet(parts: Parts, x: float, ground: float, depth: float, rng: random.Random) -> None:
    """A lore tablet: a stone slab half sunk in the ground, with glowing runes."""
    lean = rng.uniform(-0.12, 0.12)
    corners = [(x - 0.6, ground - 0.4), (x + 0.6, ground - 0.4), (x + 0.55 + lean, ground + 1.6),
               (x - 0.55 + lean, ground + 1.7)]
    _xz_prism(parts.get("stone"), corners, depth - 0.15, depth + 0.15)
    for row in range(4):
        z = ground + 0.25 + row * 0.33
        width = rng.uniform(0.35, 0.75)
        _box(parts.get("glow"), (x - width / 2.0 + lean * row * 0.25, depth - 0.19, z),
             (x + width / 2.0 + lean * row * 0.25, depth - 0.16, z + 0.08))


def add_shelf(parts: Parts, left: float, ground: float, depth: float, rng: random.Random) -> None:
    """A cellar shelf with jars and bottles."""
    wood = parts.get("wood")
    width, height = rng.uniform(2.5, 4.0), rng.uniform(2.5, 3.5)
    for x in (left, left + width - 0.15):
        _box(wood, (x, depth, ground), (x + 0.15, depth + 0.8, ground + height))
    for level in range(3):
        z = ground + 0.4 + level * height / 3.0
        _box(wood, (left, depth, z - 0.08), (left + width, depth + 0.8, z))
        x = left + 0.3
        while x < left + width - 0.5:
            jar = rng.uniform(0.18, 0.3)
            tall = rng.uniform(0.3, 0.6)
            add_tube(parts.get("walls"), [Vector((x, depth + 0.4, z)), Vector((x, depth + 0.4, z + tall))],
                     [jar, jar * 0.7], 8)
            x += jar * 2.0 + rng.uniform(0.1, 0.3)


def add_trapdoor(parts: Parts, cells: list[tuple[int, int]], depth: float) -> None:
    """Planks with iron bands across the trapdoor cells (their tops are the floor)."""
    for x, y in cells:
        _box(parts.get("wood"), (x + 0.03, depth - 0.6, -y - 1.0), (x + 0.97, depth + 1.0, -y))
    if cells:
        left, right = min(x for x, _ in cells), max(x for x, _ in cells) + 1
        top = -cells[0][1]
        for z in (top - 0.25, top - 0.75):
            _box(parts.get("beams"), (left, depth - 0.65, z - 0.08), (right, depth - 0.6, z))


def add_lookout(parts: Parts, x: float, ground: float, depth: float) -> None:
    """A little railing and a flag on a pole: the lookout."""
    wood = parts.get("wood")
    for post in (x - 1.2, x + 1.0):
        _box(wood, (post, depth - 0.3, ground), (post + 0.12, depth - 0.18, ground + 1.0))
    _box(wood, (x - 1.2, depth - 0.3, ground + 0.9), (x + 1.12, depth - 0.18, ground + 1.0))
    _box(wood, (x, depth + 0.3, ground), (x + 0.1, depth + 0.4, ground + 3.2))
    flag = catmull_rom([Vector((x + 0.1, depth + 0.35, ground + 3.1)), Vector((x + 0.7, depth + 0.35, ground + 2.95)),
                        Vector((x + 1.3, depth + 0.35, ground + 3.05))], 3)
    for start, end in zip(flag, flag[1:]):
        add_prism(parts.get("sails"), ((start.x, -start.z), (end.x, -end.z), (end.x, -(end.z - 0.5)),
                                       (start.x, -(start.z - 0.55))), depth + 0.33, depth + 0.37)
