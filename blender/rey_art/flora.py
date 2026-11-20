"""Procedural forest pieces: trees, firs, branches, grass, ferns, fungi, moss, leaves, rocks.

Each function adds geometry to a MeshBuilder, so a whole layer's plants can become one object.
Sizes are in tiles (one tile is 48 px in the game). Randomness comes from the rng passed in,
so the same seed always builds the same forest.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from mathutils import Vector, noise

from .geometry import UP, MeshBuilder, add_ribbon, add_tube, catmull_rom, to_blender
from .grid import Segment

TOWARD_CAMERA = Vector((0.0, -1.0, 0.0)).freeze()
SAMPLES_PER_SPAN = 6
TRUNK_SPAN = 3.0          # Tiles of trunk height per control point.
FLARE_FALLOFF = 1.4       # How quickly the base flare shrinks, in trunk radii.
TRUNK_TAPER = 0.45        # How much thinner the trunk is at the top.
MIN_TUBE_RADIUS = 0.025
ROOT_SINK = 0.5           # How far roots dive below the ground, in tiles.
FIR_SKIRT_START = 0.12    # Where a fir's lowest branches start, as a fraction of its height.
CAP_ANGLE = 1.75          # How far a mushroom cap curls down (radians from the top).
CAP_RINGS = 4
CAP_SIDES = 12
ROCK_RINGS = 7
ROCK_SIDES = 12
ROCK_BUMPS = 0.2          # How lumpy rocks are, as a fraction of their size.
BRANCH_KNOT = 0.6         # How much thicker a platform branch is where it joins its trunk.
BRANCH_KNOT_LENGTH = 0.08  # How quickly that knot thins out, as a fraction of the branch.
BRANCH_STEPS = 18         # Rings along a platform branch.
BRANCH_SIDES = 14
FROND_SPANS = 10          # Segments along a fern frond.


@dataclass(frozen=True)
class Branch:
    """A branch of a tree, placed by a fraction of the tree's height."""

    height: float
    direction: float      # -1 grows left, 1 grows right.
    length: float
    rise: float = 0.3     # Tiles up per tile out; negative droops.
    thickness: float = 0.35  # Start radius as a fraction of the trunk radius there.


@dataclass(frozen=True)
class TreeShape:
    height: float
    radius: float
    lean: float = 0.0     # Sideways drift of the top, in tiles.
    wander: float = 0.35  # How much the trunk curves, as a fraction of its radius.
    flare: float = 0.9    # Extra radius at the base, as a fraction of the radius.
    roots: int = 4
    root_reach: float = 3.2  # Root length, in trunk radii.
    sides: int = 16
    branches: tuple[Branch, ...] = ()


def add_tree(builder: MeshBuilder, base: Vector, shape: TreeShape, rng: random.Random) -> list[list[Vector]]:
    """A trunk with a flared, rooted base and optional branches. base is where it meets the ground.

    Returns the path of each branch, for hanging moss or leaves on them.
    """
    trunk = _trunk_path(base, shape, rng)
    radii = [_trunk_radius(shape, point.z - base.z) for point in trunk]
    add_tube(builder, trunk, radii, shape.sides)
    for index in range(shape.roots):
        _add_root(builder, base, shape, index, rng)
    return [_add_branch(builder, trunk, radii, branch, max(6, shape.sides // 2), rng) for branch in shape.branches]


def _trunk_path(base: Vector, shape: TreeShape, rng: random.Random) -> list[Vector]:
    spans = max(3, round(shape.height / TRUNK_SPAN))
    phase = rng.uniform(0.0, math.tau)
    controls: list[Vector] = []
    for index in range(spans + 1):
        t = index / spans
        sway = math.sin(phase + t * math.tau * 0.7) * shape.wander * shape.radius
        controls.append(base + Vector((shape.lean * t + sway, sway * 0.4, shape.height * t)))
    return catmull_rom(controls, SAMPLES_PER_SPAN)


def _trunk_radius(shape: TreeShape, height: float) -> float:
    flare = shape.flare * math.exp(-height / (shape.radius * FLARE_FALLOFF))
    taper = 1.0 - TRUNK_TAPER * min(1.0, height / shape.height)
    return shape.radius * (1.0 + flare) * taper


def _add_root(builder: MeshBuilder, base: Vector, shape: TreeShape, index: int, rng: random.Random) -> None:
    """Roots spread mostly sideways, so the front view shows them; some reach toward the camera."""
    side = -1.0 if index % 2 == 0 else 1.0
    angle = rng.uniform(0.1, 0.75) * rng.choice((-1.0, 1.0))
    direction = Vector((side * math.cos(angle), math.sin(angle), 0.0))
    reach = shape.radius * shape.root_reach * rng.uniform(0.7, 1.25)
    controls = [
        base + direction * shape.radius * 0.4 + UP * shape.radius * 1.1,
        base + direction * reach * 0.45 + UP * shape.radius * 0.3,
        base + direction * reach - UP * ROOT_SINK,
    ]
    path = catmull_rom(controls, SAMPLES_PER_SPAN)
    radii = _tapered(shape.radius * 0.5, len(path), 1.2)
    add_tube(builder, path, radii, max(6, shape.sides // 2))


def _add_branch(builder: MeshBuilder, trunk: list[Vector], radii: list[float], branch: Branch,
                sides: int, rng: random.Random) -> list[Vector]:
    index = round(branch.height * (len(trunk) - 1))
    start = trunk[index]
    out = Vector((branch.direction, rng.uniform(-0.3, 0.3), 0.0)).normalized()
    controls = [
        start,
        start + out * branch.length * 0.5 + UP * branch.rise * branch.length * 0.6,
        start + out * branch.length + UP * branch.rise * branch.length,
    ]
    path = catmull_rom(controls, SAMPLES_PER_SPAN)
    add_tube(builder, path, _tapered(radii[index] * branch.thickness, len(path), 0.9), sides)
    return path


def _tapered(start: float, count: int, power: float) -> list[float]:
    return [max(MIN_TUBE_RADIUS, start * (1.0 - i / (count - 1)) ** power) for i in range(count)]


def add_platform_branch(builder: MeshBuilder, trunk_x: float, tip_x: float, top_z: float, depth: float,
                        radii: tuple[float, float], rng: random.Random) -> None:
    """A branch whose top stays flat at top_z between the trunk and the tip: a walkable platform.

    The thickness wobbles along the branch, and each centre sits one radius below top_z, so only
    the underside changes shape.
    """
    steps = BRANCH_STEPS
    seed = rng.uniform(0.0, 100.0)
    path: list[Vector] = []
    widths: list[float] = []
    for index in range(steps + 1):
        t = index / steps
        wobble = 1.0 + 0.12 * noise.noise(Vector((t * 4.0, seed, 0.0)))
        knot = 1.0 + BRANCH_KNOT * math.exp(-t / BRANCH_KNOT_LENGTH)  # Thicker where it leaves the trunk.
        radius = (radii[0] + (radii[1] - radii[0]) * t) * wobble * knot
        path.append(Vector((trunk_x + (tip_x - trunk_x) * t, depth, top_z - radius)))
        widths.append(radius)
    add_tube(builder, path, widths, BRANCH_SIDES, cap_start=True)


def add_fir(builder: MeshBuilder, base: Vector, height: float, width: float, rng: random.Random) -> None:
    """A fir made of drooping, jagged tiers: the "layered firs" of the far forest."""
    trunk_radius = width * 0.035
    add_tube(builder, [base, base + UP * height * 0.5, base + UP * height], [trunk_radius, trunk_radius * 0.7,
                                                                             MIN_TUBE_RADIUS], 6)
    tiers = rng.randint(9, 13)
    for tier in range(tiers):
        t = tier / tiers
        z = base.z + height * (FIR_SKIRT_START + (1.0 - FIR_SKIRT_START) * t)
        radius = width / 2.0 * (1.0 - t) ** 0.85 * rng.uniform(0.85, 1.1)
        _add_fir_tier(builder, Vector((base.x, base.y, z)), radius, rng)


def _add_fir_tier(builder: MeshBuilder, center: Vector, radius: float, rng: random.Random) -> None:
    """One ragged skirt of branches. Uneven spikes and a shifted centre keep firs from looking drawn."""
    points = rng.randint(12, 18) * 2
    droop = radius * rng.uniform(0.35, 0.7)
    center = center + Vector((rng.uniform(-0.12, 0.12) * radius, 0.0, 0.0))
    top = builder.add_vertex(center + UP * radius * 0.2, tip=0.0)
    ring: list[int] = []
    for index in range(points):
        angle = math.tau * index / points + rng.uniform(-0.12, 0.12)
        is_spike = index % 2 == 0
        reach = radius * (rng.uniform(0.6, 1.25) if is_spike else rng.uniform(0.35, 0.6))
        drop = droop * (rng.uniform(0.8, 1.3) if is_spike else 0.55)
        offset = Vector((math.cos(angle) * reach, math.sin(angle) * reach, -drop))
        ring.append(builder.add_vertex(center + offset, tip=1.0 if is_spike else 0.6))
    for index, vertex in enumerate(ring):
        builder.add_face(top, vertex, ring[(index + 1) % points])


@dataclass(frozen=True)
class GrassStyle:
    height: tuple[float, float]
    depth: tuple[float, float]   # Range of Y positions (negative is toward the camera).
    density: float               # Blades per tile of edge.
    width: float = 0.07
    lean: float = 0.35           # Largest sideways lean, as a fraction of the height.


def add_grass(builder: MeshBuilder, edges: list[Segment], style: GrassStyle, rng: random.Random) -> None:
    """Blades of grass along ground edges (in grid tiles)."""
    for edge in edges:
        for _ in range(max(1, round(edge.length * style.density))):
            base = to_blender(edge.point_at(rng.random()), rng.uniform(*style.depth)) - UP * 0.04
            _add_blade(builder, base, style, rng)


def _add_blade(builder: MeshBuilder, base: Vector, style: GrassStyle, rng: random.Random) -> None:
    height = rng.uniform(*style.height)
    lean = rng.uniform(-style.lean, style.lean) * height
    controls = [base, base + Vector((lean * 0.15, 0.0, height * 0.55)), base + Vector((lean, 0.0, height))]
    path = catmull_rom(controls, 2)
    widths = [style.width * (1.0 - i / (len(path) - 1)) ** 0.8 for i in range(len(path))]
    turn = rng.uniform(-1.0, 1.0)
    facing = Vector((math.sin(turn), -math.cos(turn), 0.0))
    add_ribbon(builder, path, widths, facing, variation=rng.random())


def add_fern(builder: MeshBuilder, base: Vector, size: float, rng: random.Random, fronds: int = 7,
             rise: float = 1.0) -> None:
    """A fern: fronds that rise and arch over from one point, with leaflets along each frond.

    size is a frond's length in tiles; rise makes the fronds stand taller (1 is natural).
    """
    for index in range(fronds):
        turn = math.pi * index / max(1, fronds - 1) + rng.uniform(-0.25, 0.25)
        outward = Vector((math.cos(turn), -math.sin(turn) * 0.6, 0.0)).normalized()
        length = size * rng.uniform(0.7, 1.15)
        lift = rng.uniform(0.8, 1.3) * rise
        spine = [base + outward * length * 0.8 * t + UP * length * lift * (1.6 * t - 1.5 * t * t)
                 for t in (i / FROND_SPANS for i in range(FROND_SPANS + 1))]
        _add_frond(builder, spine, length, rng)


def _add_frond(builder: MeshBuilder, spine: list[Vector], length: float, rng: random.Random) -> None:
    variation = rng.random()
    add_ribbon(builder, spine, [length * 0.03] * len(spine), TOWARD_CAMERA, variation=variation)
    for index in range(2, len(spine) - 1):
        t = index / (len(spine) - 1)
        tangent = (spine[index + 1] - spine[index - 1]).normalized()
        side = tangent.cross(TOWARD_CAMERA).normalized()
        leaf = length * (0.2 * (1.0 - t) ** 0.6 + 0.03)
        for sign in (-1.0, 1.0):
            start = spine[index]
            tip = start + side * sign * leaf + tangent * leaf * 0.45 - UP * leaf * 0.12
            path = [start, start.lerp(tip, 0.5) + tangent * leaf * 0.08, tip]
            add_ribbon(builder, path, [leaf * 0.3, leaf * 0.26, 0.0], TOWARD_CAMERA, variation=variation)


def add_mushrooms(builder: MeshBuilder, base: Vector, size: float, count: int, rng: random.Random) -> None:
    """A cluster of glowing mushrooms. Cap vertices get "cap" = 1 so the material lights them."""
    for _ in range(count):
        foot = base + Vector((rng.uniform(-size, size), rng.uniform(-0.3, 0.6) * size, -0.05))
        height = size * rng.uniform(0.35, 1.0)
        lean = rng.uniform(-0.3, 0.3) * height
        path = catmull_rom([foot, foot + Vector((lean * 0.3, 0.0, height * 0.5)),
                            foot + Vector((lean, 0.0, height))], 3)
        stem = height * 0.07 + 0.015
        add_tube(builder, path, [stem * (1.25 - 0.4 * i / (len(path) - 1)) for i in range(len(path))], 6,
                 cap=0.0)
        _add_cap(builder, path[-1], height * rng.uniform(0.3, 0.5))


def _add_cap(builder: MeshBuilder, top: Vector, radius: float) -> None:
    apex = builder.add_vertex(top + UP * radius * 0.55, cap=1.0)
    rings: list[list[int]] = []
    for ring_index in range(1, CAP_RINGS + 1):
        theta = CAP_ANGLE * ring_index / CAP_RINGS
        reach, lift = radius * math.sin(theta), radius * 0.55 * math.cos(theta)
        rings.append([builder.add_vertex(top + Vector((reach * math.cos(a), reach * math.sin(a), lift)), cap=1.0)
                      for a in (math.tau * s / CAP_SIDES for s in range(CAP_SIDES))])
    for side in range(CAP_SIDES):
        builder.add_face(apex, rings[0][side], rings[0][(side + 1) % CAP_SIDES])
    for ring, lower in zip(rings, rings[1:]):
        for side in range(CAP_SIDES):
            following = (side + 1) % CAP_SIDES
            builder.add_face(ring[side], lower[side], lower[following], ring[following])
    gills = builder.add_vertex(top + UP * radius * 0.05, cap=1.0)
    for side in range(CAP_SIDES):
        builder.add_face(gills, rings[-1][(side + 1) % CAP_SIDES], rings[-1][side])


def add_strands(builder: MeshBuilder, anchors: list[Vector], length: tuple[float, float], width: float,
                rng: random.Random, clump: int = 1) -> None:
    """Hanging moss or roots: thin strips that hang down and sway a little.

    clump > 1 hangs several strands of different lengths from each anchor, like a beard of moss.
    """
    for anchor in anchors:
        drop = rng.uniform(*length)
        for _ in range(rng.randint(max(1, clump - 1), clump + 1) if clump > 1 else 1):
            start = anchor + Vector((rng.uniform(-0.15, 0.15) * (clump - 1), rng.uniform(-0.1, 0.1), 0.0))
            _add_strand(builder, start, drop * rng.uniform(0.35, 1.0), width, rng)


def _add_strand(builder: MeshBuilder, anchor: Vector, drop: float, width: float, rng: random.Random) -> None:
    sway = rng.uniform(-0.2, 0.2) * drop
    curl = rng.uniform(-0.12, 0.12) * drop
    path = catmull_rom([anchor, anchor + Vector((curl, 0.0, -drop * 0.4)), anchor + Vector((sway, 0.0, -drop))], 4)
    widths = [width * (1.0 - 0.8 * i / (len(path) - 1)) for i in range(len(path))]
    add_ribbon(builder, path, widths, TOWARD_CAMERA, variation=rng.random())


def add_leaves(builder: MeshBuilder, center: Vector, spread: Vector, count: int, size: float,
               rng: random.Random) -> None:
    """A clump of leaves around a point, hanging mostly downward."""
    for _ in range(count):
        offset = Vector((rng.gauss(0.0, 0.5) * spread.x, rng.gauss(0.0, 0.5) * spread.y,
                         rng.gauss(0.0, 0.5) * spread.z))
        direction = Vector((rng.uniform(-1.0, 1.0), rng.uniform(-0.4, 0.4), rng.uniform(-1.0, 0.3))).normalized()
        start = center + offset
        leaf = size * rng.uniform(0.7, 1.3)
        path = [start, start + direction * leaf * 0.5, start + direction * leaf]
        add_ribbon(builder, path, [leaf * 0.12, leaf * 0.42, 0.0], TOWARD_CAMERA, variation=rng.random())


def add_rock(builder: MeshBuilder, center: Vector, size: Vector, rng: random.Random) -> None:
    """A lumpy, rounded stone with a flattened bottom, half sunk into the ground by the caller."""
    seed = Vector((rng.uniform(0.0, 100.0), rng.uniform(0.0, 100.0), rng.uniform(0.0, 100.0)))
    top = builder.add_vertex(center + Vector((0.0, 0.0, size.z)))
    rings: list[list[int]] = []
    for ring_index in range(1, ROCK_RINGS):
        theta = math.pi * ring_index / ROCK_RINGS
        ring: list[int] = []
        for side in range(ROCK_SIDES):
            angle = math.tau * side / ROCK_SIDES
            unit = Vector((math.sin(theta) * math.cos(angle), math.sin(theta) * math.sin(angle), math.cos(theta)))
            bump = 1.0 + ROCK_BUMPS * noise.noise(unit * 1.6 + seed)
            point = Vector((unit.x * size.x, unit.y * size.y, max(unit.z, -0.35) * size.z)) * bump
            ring.append(builder.add_vertex(center + point))
        rings.append(ring)
    bottom = builder.add_vertex(center - Vector((0.0, 0.0, size.z * 0.35)))
    _close_sphere(builder, top, rings, bottom)


def _close_sphere(builder: MeshBuilder, top: int, rings: list[list[int]], bottom: int) -> None:
    sides = len(rings[0])
    for side in range(sides):
        following = (side + 1) % sides
        builder.add_face(top, rings[0][side], rings[0][following])
        builder.add_face(bottom, rings[-1][following], rings[-1][side])
    for ring, lower in zip(rings, rings[1:]):
        for side in range(sides):
            following = (side + 1) % sides
            builder.add_face(ring[side], lower[side], lower[following], ring[following])


def add_motes(builder: MeshBuilder, low: Vector, high: Vector, count: int, size: float,
              rng: random.Random) -> None:
    """Tiny glowing specks (fireflies, spores) scattered in a box."""
    for _ in range(count):
        center = Vector((rng.uniform(low.x, high.x), rng.uniform(low.y, high.y), rng.uniform(low.z, high.z)))
        radius = size * rng.uniform(0.5, 1.3)
        corners = [builder.add_vertex(center + axis * radius) for axis in
                   (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, -1, 0)))]
        top = builder.add_vertex(center + UP * radius)
        bottom = builder.add_vertex(center - UP * radius)
        for index in range(4):
            following = corners[(index + 1) % 4]
            builder.add_face(top, corners[index], following)
            builder.add_face(bottom, following, corners[index])


def add_crown(builder: MeshBuilder, center: Vector, size: Vector, clumps: int, rng: random.Random) -> None:
    """A broadleaf crown (or a bush, a hill of leaves): lumpy clumps packed inside an egg shape."""
    for _ in range(clumps):
        offset = Vector((rng.uniform(-1.0, 1.0) * size.x, rng.uniform(-0.6, 0.6) * size.y,
                         rng.uniform(-0.7, 1.0) * size.z)) * 0.55
        clump = size * rng.uniform(0.45, 0.7)
        add_rock(builder, center + offset, clump, rng)


def add_broadleaf(trunk: MeshBuilder, crown: MeshBuilder, base: Vector, height: float, radius: float,
                  rng: random.Random) -> None:
    """A tree with a round leafy crown: a short trunk with two branches into the crown."""
    shape = TreeShape(height=height, radius=radius, lean=rng.uniform(-1.0, 1.0), wander=0.5, roots=4,
                      branches=(Branch(0.62, -1.0, height * 0.3, 0.6), Branch(0.7, 1.0, height * 0.28, 0.7)))
    add_tree(trunk, base, shape, rng)
    top = base + Vector((shape.lean, 0.0, height))
    add_crown(crown, top + Vector((0.0, 0.0, height * 0.05)), Vector((height * 0.42, height * 0.3, height * 0.3)),
              rng.randint(6, 9), rng)


def add_brambles(builder: MeshBuilder, cells: list[tuple[int, int]], depth: float, rng: random.Random) -> None:
    """Thorny vines filling the thorn cells: dark stems ("tip" 0) with red-tipped spikes ("tip" 1)."""
    for x, y in cells:
        for _ in range(2):
            start = Vector((x + rng.uniform(-0.2, 0.4), depth + rng.uniform(-0.4, 0.4), -y - 1.0))
            peak = Vector((x + rng.uniform(0.2, 0.8), start.y, -y - rng.uniform(0.15, 0.45)))
            end = Vector((x + 1.0 + rng.uniform(-0.2, 0.3), start.y, -y - 1.0))
            stem = catmull_rom([start, peak, end], 4)
            add_tube(builder, stem, [0.06] * len(stem), 5, tip=0.0)
            for point in stem[1:-1]:
                spike = Vector((rng.uniform(-1.0, 1.0), rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 1.0))).normalized()
                add_tube(builder, [point, point + spike * rng.uniform(0.12, 0.22)], [0.035, 0.005], 4, tip=1.0)
