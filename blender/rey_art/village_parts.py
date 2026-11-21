"""The West Village's pieces in the ink look: huts, lantern poles, fences, a jetty, an old boat,
firewood, barrels, garden plants, reeds, a swing, a signpost and the windmill (trees are in
rey_art/trees.py). Rooms place them (rey_art/home_layers.py for Rey's Home).

Every builder takes a dict of MeshBuilders by role (Parts) and fills the roles it needs; the
room gives each role a material. Positions are layer tiles (y down) plus a depth.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from mathutils import Vector

from .geometry import MeshBuilder, add_tube, catmull_rom
from .lines import taper
from .shapes import (add_beam, add_blade, add_branch, add_clump, add_flat, add_lathe, add_on_wall,
                     add_puff, add_rock, arch_shape, at, circle_shape, rect_shape, scaled_shape, wall_point)


@dataclass
class Parts:
    """Mesh builders by role (walls, roof, glow...), created when first asked for."""

    builders: dict[str, MeshBuilder] = field(default_factory=dict)

    def get(self, role: str) -> MeshBuilder:
        return self.builders.setdefault(role, MeshBuilder())


@dataclass(frozen=True)
class HutSpots:
    """Where a hut's lights, smoke and perches are, in layer tiles (y down)."""

    windows: tuple[tuple[float, float], ...]
    chimney_top: tuple[float, float]
    perches: tuple[tuple[float, float], ...]


def _layer_point(point: Vector) -> tuple[float, float]:
    return point.x, -point.z


def add_tall_hut(parts: Parts, x: float, ground_y: float, depth: float, s: float, rng: random.Random) -> HutSpots:
    """A tall, narrow plank hut on a stone footing, under a steep roof whose tip droops into a hook."""
    base = at(x, ground_y, depth)
    radius = 2.0 * s
    add_lathe(parts.get("walls"), base, [(1.95 * s, -0.6 * s), (radius, 0.0), (2.05 * s, 1.6 * s), (1.95 * s, 3.4 * s),
                                         (1.8 * s, 4.6 * s)], 40)
    phase = rng.uniform(0.0, math.tau)

    def eave(turn: float, ring: int) -> float:
        return (0.0, 0.12, 0.18, 0.1, 0.0)[min(ring, 4)] * s * math.sin(turn * 11.0 + phase)

    roof = [(1.6, 4.3), (2.6, 3.95), (2.95, 3.85), (3.1, 4.15), (2.75, 4.9), (2.0, 6.0), (1.3, 7.3), (0.75, 8.5),
            (0.38, 9.4), (0.15, 10.0)]
    lean = 0.6 * s
    add_lathe(parts.get("roof"), base, [(r * s, z * s) for r, z in roof], 48, wobble=eave, lean=lean, apex=10.15 * s)
    tip = base + Vector((lean, 0.0, 10.1 * s))
    hook = [tip + Vector(offset) * s for offset in ((0, 0, 0), (0.15, 0, 0.5), (0.6, 0, 0.95), (1.2, 0, 0.85),
                                                     (1.45, 0, 0.4), (1.3, 0, 0.05))]
    add_branch(parts.get("roof"), hook, (0.17 * s, 0.04 * s), 10)
    windows = _add_hut_front(parts, base, radius, s)
    for index in range(9):
        turn = math.pi - 1.25 + 2.5 * index / 8 + rng.uniform(-0.08, 0.08)
        size = rng.uniform(0.85, 1.15) * s
        add_rock(parts.get("stone"), wall_point(base, turn, radius + 0.05 * s, 0.08 * s),
                 Vector((0.42, 0.32, 0.28)) * size, rng)
    pipe = [base + Vector(offset) * s for offset in ((1.2, -0.7, 5.0), (1.5, -0.7, 7.0), (1.3, -0.7, 8.1))]
    add_branch(parts.get("pipe"), pipe, (0.22 * s, 0.2 * s), 12)
    add_lathe(parts.get("pipe"), pipe[-1], [(r * s, z * s) for r, z in ((0.22, -0.1), (0.36, 0.0), (0.34, 0.22),
                                                                         (0.2, 0.3))], 14, apex=0.32 * s)
    ridge = tip + Vector((1.3 * s, 0.0, 0.05 * s))
    return HutSpots(windows, _layer_point(pipe[-1] + Vector((0.0, 0.0, 0.35 * s))),
                    (_layer_point(ridge), _layer_point(base + Vector((-2.9 * s, 0.0, 3.95 * s)))))


def _add_hut_front(parts: Parts, base: Vector, radius: float, s: float) -> tuple[tuple[float, float], ...]:
    """The tall arched door, a round window with a cross and a small square window; returns the
    windows' centres."""
    door_turn = math.pi - 0.25
    arch = arch_shape(0.5 * s, 1.5 * s)
    add_on_wall(parts.get("frame"), base, door_turn, radius, 0.0, scaled_shape(arch, 1.18), -0.25 * s, 0.06 * s)
    add_on_wall(parts.get("door"), base, door_turn, radius, 0.0, arch, -0.25 * s, 0.14 * s)
    add_puff(parts.get("frame"), wall_point(base, door_turn, radius + 0.2 * s, 1.0 * s, 0.3 * s),
             Vector((0.07, 0.07, 0.07)) * s, 6, 10)
    centres: list[tuple[float, float]] = []
    for turn, height, shape, bars in ((math.pi + 0.55, 2.4, circle_shape(0.42 * s), 0.42),
                                      (math.pi - 0.75, 3.3, rect_shape(0.22 * s, 0.3 * s), 0.0)):
        add_on_wall(parts.get("frame"), base, turn, radius, height * s, scaled_shape(shape, 1.3), -0.25 * s, 0.1 * s)
        add_on_wall(parts.get("glow"), base, turn, radius, height * s, shape, -0.25 * s, 0.16 * s)
        if bars > 0.0:
            for half_u, half_v in ((bars, 0.04), (0.04, bars)):
                add_on_wall(parts.get("frame"), base, turn, radius, height * s,
                            rect_shape(half_u * s, half_v * s), 0.08 * s, 0.24 * s)
        centres.append(_layer_point(wall_point(base, turn, radius, height * s)))
    return tuple(centres)


def add_lantern_pole(parts: Parts, x: float, ground_y: float, depth: float) -> tuple[float, float]:
    """A crooked pole bent into a hook, with a caged lantern hanging from it; returns the light's
    centre (layer tiles)."""
    base = at(x, ground_y + 0.4, depth)
    controls = [base + Vector(offset) for offset in ((0, 0, 0), (0.1, 0, 2.6), (-0.05, 0, 3.9), (0.3, 0, 4.6),
                                                     (0.85, 0, 4.75), (1.15, 0, 4.45))]
    add_branch(parts.get("frame"), controls, (0.13, 0.06), 8)
    hook = controls[-1]
    lamp = hook + Vector((0.0, 0.0, -1.0))
    add_tube(parts.get("string"), [hook, lamp + Vector((0.0, 0.0, 0.5))], [0.025, 0.025], 5)
    add_lathe(parts.get("glow"), lamp, [(0.14, -0.3), (0.22, -0.18), (0.24, 0.0), (0.2, 0.2), (0.12, 0.3)], 16,
              apex=0.32)
    add_lathe(parts.get("metal"), lamp, [(0.32, 0.26), (0.26, 0.36), (0.1, 0.55), (0.03, 0.65)], 16, apex=0.68)
    add_lathe(parts.get("metal"), lamp, [(0.1, -0.44), (0.19, -0.38), (0.19, -0.3), (0.1, -0.27)], 16, apex=-0.25)
    for turn in (0.6, 1.6, 2.6):
        bar = [lamp + Vector((math.cos(turn) * 0.23, -0.3, height)) for height in (-0.3, 0.0, 0.28)]
        add_tube(parts.get("metal"), bar, [0.02, 0.025, 0.02], 4)
    return _layer_point(lamp)


def add_fence(builder: MeshBuilder, ground_y: float, span: tuple[float, float], depth: float,
              rng: random.Random) -> list[tuple[float, float]]:
    """Thin crooked posts with sagging rails; returns the post tops (perches)."""
    posts: list[tuple[Vector, Vector]] = []
    x = span[0]
    while x <= span[1]:
        bottom = at(x, ground_y + 0.5, depth)
        top = bottom + Vector((rng.uniform(-0.18, 0.18), 0.0, rng.uniform(1.9, 2.3)))
        add_branch(builder, [bottom, bottom.lerp(top, 0.5) + Vector((rng.uniform(-0.06, 0.06), 0, 0)), top],
                   (0.1, 0.07), 6)
        posts.append((bottom, top))
        x += rng.uniform(1.6, 2.1)
    for level in (0.42, 0.78):
        for (b0, t0), (b1, t1) in zip(posts, posts[1:]):
            p0 = b0.lerp(t0, level) + Vector((0.0, -0.12, 0.0))
            p1 = b1.lerp(t1, level) + Vector((0.0, -0.12, 0.0))
            add_tube(builder, [p0, p0.lerp(p1, 0.5) + Vector((0.0, 0.0, -0.1)), p1], [0.06, 0.055, 0.06], 6)
    return [_layer_point(top + Vector((0.0, 0.0, 0.05))) for _, top in posts]


def add_jetty(parts: Parts, span: tuple[float, float], top_y: float, bed_y: float, depth: float,
              rng: random.Random) -> tuple[float, float]:
    """A plank jetty whose deck top is at top_y, on posts down into the riverbed; returns the top
    of its mooring post (a perch)."""
    left, right = span
    add_beam(parts.get("deck"), at(left - 0.2, top_y + 0.12, depth), at(right, top_y + 0.12, depth), (0.24, 1.6))
    x = left + 0.3
    while x < right:
        add_beam(parts.get("posts"), at(x, bed_y + 0.6, depth - 0.7), at(x + rng.uniform(-0.1, 0.1), top_y + 0.2,
                                                                         depth - 0.7), (0.24, 0.24))
        x += rng.uniform(1.7, 2.2)
    mooring = at(left + 0.2, top_y - 1.3, depth - 0.85)
    add_branch(parts.get("posts"), [at(left + 0.25, bed_y + 0.6, depth - 0.85), mooring], (0.2, 0.17), 8)
    rope = [mooring + Vector((0.0, -0.1, -0.35)), at(left - 0.6, top_y + 0.4, depth - 0.9),
            at(left - 1.4, top_y + 0.75, depth - 0.9)]
    add_tube(parts.get("rope"), catmull_rom(rope, 4), taper(0.04, 0.035, 9), 5)
    return _layer_point(mooring + Vector((0.0, 0.0, 0.1)))


def add_boat(builder: MeshBuilder, x: float, water_y: float, depth: float, tilt: float) -> None:
    """An old rowing boat, half sunk and tilted, seen from the side."""
    length, height = 4.6, 1.1
    outline: list[tuple[float, float]] = []  # u to the right, v up, going round anticlockwise.
    for index in range(17):
        t = index / 16
        outline.append((-length / 2 + length * t, -height * 0.15 - 0.85 * height * math.sin(math.pi * t) ** 0.7))
    outline.append((length / 2 + 0.25, -height * 0.05))
    outline.append((-length / 2 - 0.3, 0.05))
    cos, sin = math.cos(tilt), math.sin(tilt)
    turned = [(u * cos - v * sin, u * sin + v * cos) for u, v in outline]
    add_on_wall(builder, at(x, water_y, depth), math.pi, 0.0, 0.0, turned, -0.4, 0.4)


def add_firewood(builder: MeshBuilder, x: float, ground_y: float, depth: float, rng: random.Random) -> None:
    """A small pyramid of logs seen end on."""
    for row, count in enumerate((4, 3, 2)):
        for index in range(count):
            u = (index - (count - 1) / 2.0) * 0.56 + rng.uniform(-0.04, 0.04)
            add_puff(builder, at(x + u, ground_y - 0.28 - row * 0.5, depth), Vector((0.27, 0.9, 0.27)), 8, 16)


def add_barrel(builder: MeshBuilder, x: float, ground_y: float, depth: float) -> None:
    add_lathe(builder, at(x, ground_y + 0.1, depth), [(0.48, 0.0), (0.58, 0.55), (0.6, 0.9), (0.56, 1.3), (0.46, 1.65)],
              20, apex=1.68)


def add_reeds(stems: MeshBuilder, heads: MeshBuilder, base: Vector, count: int, height: tuple[float, float],
              rng: random.Random) -> None:
    """Reeds: thin stems with seed heads, among long pointed leaves."""
    for _ in range(count):
        foot = base + Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.2, 0.2), 0.0))
        tall = rng.uniform(*height)
        lean = rng.uniform(-0.25, 0.25) * tall
        top = foot + Vector((lean, 0.0, tall))
        add_tube(stems, [foot, foot.lerp(top, 0.5) + Vector((lean * 0.15, 0.0, 0.0)), top], [0.04, 0.035, 0.025], 5)
        if rng.random() < 0.7:
            add_puff(heads, top + Vector((lean * 0.05, -0.02, -0.35)), Vector((0.09, 0.09, 0.32)), 6, 10)
    add_clump(stems, base, max(2, count // 2), (height[0] * 0.6, height[1] * 0.8), 0.14, 0.35, rng)


def add_droop_flower(stems: MeshBuilder, heads: MeshBuilder, base: Vector, height: float, rng: random.Random) -> None:
    """A tall flower whose heavy head hangs to one side."""
    side = rng.choice((-1.0, 1.0))
    top = base + Vector((side * 0.35, 0.0, height))
    path = add_branch(stems, [base, base + Vector((side * 0.05, 0.0, height * 0.6)), top,
                              top + Vector((side * 0.35, 0.0, -0.3))], (0.06, 0.035), 6)
    head = path[-1] + Vector((side * 0.1, -0.1, -0.15))
    add_puff(heads, head, Vector((0.28, 0.16, 0.24)), 8, 14)
    for index in range(9):
        angle = math.tau * index / 9
        direction = Vector((math.cos(angle), 0.0, math.sin(angle) * 0.8 - 0.35))
        add_blade(heads, head + direction * 0.18 + Vector((0.0, -0.05, 0.0)), 0.32, 0.12, direction.x * 0.15)


def add_windmill_tower(parts: Parts, x: float, ground_y: float, depth: float, s: float) -> tuple[float, float]:
    """A windmill's tower and cap (its sails turn in Godot); returns the hub (layer tiles)."""
    base = at(x, ground_y + 0.2, depth)
    add_lathe(parts.get("walls"), base, [(r * s, z * s) for r, z in ((1.6, -0.8), (1.55, 0.0), (1.3, 3.8),
                                                                      (1.0, 7.0), (0.95, 7.4))], 28)
    add_lathe(parts.get("roof"), base, [(r * s, z * s) for r, z in ((0.85, 7.2), (1.25, 7.25), (1.2, 7.7), (0.7, 8.8),
                                                                     (0.15, 9.5))], 28, apex=9.7 * s)
    add_on_wall(parts.get("door"), base, math.pi, 1.55 * s, 0.0, arch_shape(0.42 * s, 0.75 * s), -0.2 * s, 0.1 * s)
    add_on_wall(parts.get("glow"), base, math.pi + 0.3, 1.2 * s, 4.8 * s, circle_shape(0.3 * s, 14), -0.2 * s, 0.1 * s)
    hub = base + Vector((0.0, -1.5 * s, 7.8 * s))
    add_puff(parts.get("frame"), hub, Vector((0.32, 0.32, 0.32)) * s, 8, 12)
    return _layer_point(hub)


def add_windmill_sails(builder: MeshBuilder, hub: Vector, s: float) -> None:
    """Four lattice sails round the hub, flat to the camera (drawn as one turning sprite)."""
    for blade in range(4):
        angle = math.radians(20.0) + blade * math.pi / 2.0
        direction = Vector((math.cos(angle), 0.0, math.sin(angle)))
        side = Vector((-math.sin(angle), 0.0, math.cos(angle)))
        tip = hub + direction * 5.0 * s
        add_beam(builder, hub, tip, (0.18 * s, 0.1 * s))
        corners = [hub + direction * 1.1 * s + side * 0.12 * s, tip + side * 0.12 * s, tip + side * 1.05 * s,
                   hub + direction * 1.3 * s + side * 0.8 * s]
        add_flat(builder, corners, 0.05 * s)


def add_swing(ropes: MeshBuilder, seat: MeshBuilder, top: Vector, length: float) -> None:
    """A rope swing hanging from top (two ropes and a plank seat), drawn as one swinging sprite."""
    for side in (-0.45, 0.45):
        add_tube(ropes, [top + Vector((side, 0.0, 0.0)), top + Vector((side * 1.05, 0.0, -length))], [0.035, 0.035], 5)
    add_beam(seat, top + Vector((-0.75, 0.0, -length - 0.08)), top + Vector((0.75, 0.0, -length - 0.08)), (0.16, 0.6))


def add_signpost(post: MeshBuilder, boards: MeshBuilder, x: float, ground_y: float, depth: float) -> None:
    """A crooked post with two arrow boards, one pointing on to the village and one back to the river."""
    base = at(x, ground_y + 0.4, depth)
    add_branch(post, [base, base + Vector((0.08, 0.0, 2.0)), base + Vector((-0.04, 0.0, 3.4))], (0.12, 0.09), 8)
    arrow = [(-0.95, -0.22), (0.7, -0.22), (0.98, 0.0), (0.7, 0.22), (-0.95, 0.22)]
    for height, direction, tilt in ((2.75, 1.0, 0.06), (2.15, -1.0, -0.08)):
        shape = [(u * direction * math.cos(tilt) - v * math.sin(tilt), u * direction * math.sin(tilt) + v * math.cos(tilt))
                 for u, v in arrow]
        if direction < 0.0:
            shape.reverse()  # Mirroring flips the outline's winding; keep it anticlockwise.
        add_on_wall(boards, base + Vector((0.0, -0.15, 0.0)), math.pi, 0.0, height, shape, -0.08, 0.08)

