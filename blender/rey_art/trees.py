"""Trees in the ink look: a gnarled climbing tree whose branches carry platforms, a weeping
willow, small broadleaf trees, and feathery conifers for the distant forest.

Branches fork the way real ones do, and the big trees carry details worth a closer look:
flared roots (some crossing the ground's edge), knots, shelf fungi, climbing ivy, and spots
where moss and vines hang. Positions are layer tiles (y down) plus a depth.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from mathutils import Vector

from .geometry import MeshBuilder, add_tube, catmull_rom, path_frames
from .lines import taper
from .shapes import add_branch, add_fungus, add_ivy, add_leaf, add_leaf_mass, add_puff, at
from .village_parts import Parts

Clump = tuple[Vector, float]   # A leaf clump's centre and size, in tiles.
UP = Vector((0.0, 0.0, 1.0))
FORK_RISE = 0.3                # How much each fork turns upward, as a share of its direction.
HANG_MIN_RADIUS = 0.18         # Branches thinner than this get no moss or vines.
STRAND_OFFSET = 0.42           # How far a trunk's strands sit from its middle, as a share of its radius.
STRAND_RADIUS = 0.6            # Each strand's radius, as a share of the trunk's.


@dataclass
class TreeSpots:
    """Where a tree's leaf clumps go, and where moss and vines hang under its branches."""

    clumps: list[Clump] = field(default_factory=list)
    hangs: list[Vector] = field(default_factory=list)


def turned(direction: Vector, angle: float) -> Vector:
    """direction turned by angle (radians, anticlockwise as the camera sees it) in the screen plane."""
    cos, sin = math.cos(angle), math.sin(angle)
    return Vector((direction.x * cos - direction.z * sin, direction.y, direction.x * sin + direction.z * cos))


def add_twisted_trunk(bark: MeshBuilder, controls: list[Vector], radii: tuple[float, float], strands: int,
                      turns: float, rng: random.Random, sides: int = 12) -> list[Vector]:
    """A trunk of strands twisting round each other, as in very old trees: each strand winds turns
    times round the trunk's middle line from foot to top. Returns that middle line."""
    path = catmull_rom(controls, 6)
    frames = path_frames(path)
    last = len(path) - 1
    direction = controls[-1] - controls[0]
    for strand in range(strands):
        phase = math.tau * strand / strands + rng.uniform(-0.3, 0.3)
        wobble = rng.uniform(0.0, math.tau)
        points: list[Vector] = []
        widths: list[float] = []
        for index, (point, (_, normal, binormal)) in enumerate(zip(path, frames)):
            t = index / last
            radius = radii[0] + (radii[1] - radii[0]) * t
            angle = phase + turns * math.tau * t
            points.append(point + (normal * math.cos(angle) + binormal * math.sin(angle)) * radius * STRAND_OFFSET)
            widths.append(radius * STRAND_RADIUS * (1.0 + 0.08 * math.sin(index * 1.1 + wobble)))
        add_tube(bark, points, widths, sides, grain=math.atan2(direction.z, direction.x))
    return path


def add_branches(bark: MeshBuilder, start: Vector, direction: Vector, length: float, radius: float, forks: int,
                 rng: random.Random, spots: TreeSpots) -> None:
    """A branch that bends a little, then splits into two or three thinner ones, forks times over.
    Twig ends become leaf clumps in spots, and the undersides of thick branches hanging spots."""
    direction = direction.normalized()
    side = Vector((-direction.z, 0.0, direction.x))
    bend = side * rng.uniform(-0.22, 0.22) * length
    end = start + direction * length + bend + Vector((0.0, rng.uniform(-0.4, 0.4), 0.0))
    middle = start.lerp(end, 0.5) - bend * 0.4 + UP * (length * 0.05)
    path = add_branch(bark, [start, middle, end], (radius, radius * 0.6), 12 if radius > 0.25 else 7, bulge=0.06,
                      rng=rng)
    if radius >= HANG_MIN_RADIUS:
        spots.hangs.append(path[len(path) // 2] - UP * radius)
    if forks <= 0:
        spots.clumps.append((end, max(0.9, length * 0.5)))
        return
    count = 3 if rng.random() < 0.35 else 2
    for index in range(count):
        swing = (index - (count - 1) / 2.0) * rng.uniform(0.5, 0.8)
        child = turned(direction, swing) + UP * FORK_RISE
        add_branches(bark, end - direction * radius * 0.4, child, length * rng.uniform(0.6, 0.78), radius * 0.6,
                     forks - 1, rng, spots)


def add_gnarled_tree(parts: Parts, x: float, ground_y: float, depth: float, height: float,
                     platforms: tuple[tuple[float, float, float], ...], rng: random.Random,
                     front_depth: float) -> TreeSpots:
    """An old twisted tree with a flared, rooted foot and forking limbs, and branches flat on top
    where Rey can stand: platforms are (left, right, top) in layer tiles, and each gets a branch
    from the trunk to its far end with its top surface there. front_depth is where the roots that
    cross the ground's edge go (in front of the ground face).

    Roles: bark, front_roots, knots, fungi, ivy_stem, ivy_leaves.
    """
    bark = parts.get("bark")
    base = at(x, ground_y + 0.6, depth)
    controls = [base, base + Vector((-0.55, 0.0, height * 0.25)), base + Vector((0.5, 0.0, height * 0.5)),
                base + Vector((-0.15, 0.0, height * 0.74))]
    trunk = add_twisted_trunk(bark, controls, (1.3, 0.72), 4, 0.55, rng)
    add_branch(bark, [base + Vector((0.0, 0.1, -0.5)), base + Vector((0.1, 0.0, 1.5))], (1.95, 1.25), 22)
    _add_roots(parts, base, x, ground_y, front_depth, rng)
    spots = TreeSpots()
    for direction, length, radius in (((-0.85, 0.0, 0.55), 3.4, 0.55), ((0.05, 0.0, 1.0), 3.0, 0.5),
                                      ((0.85, 0.0, 0.5), 3.6, 0.5)):
        add_branches(bark, controls[-1], Vector(direction), length, radius, 2, rng, spots)
    for platform in platforms:
        path = _add_platform_branch(bark, trunk, x, platform, depth)
        side = 1.0 if path[-1].x > x else -1.0
        add_branches(bark, path[-1] + UP * 0.1, Vector((side * 0.5, 0.0, 1.0)), 1.6, 0.14, 1, rng, spots)
        spots.hangs.extend(point - UP * 0.35 for point in path[2::3])
    _add_bark_details(parts, trunk, (1.3, 0.72), rng)
    return spots


def _add_roots(parts: Parts, base: Vector, x: float, ground_y: float, front_depth: float, rng: random.Random) -> None:
    """Roots flaring from the foot into the ground, and two crossing the ground's edge in front."""
    bark = parts.get("bark")
    for side, reach, drop, lift in ((-1, 2.9, 0.35, 1.6), (1, 3.2, 0.4, 1.7), (-1, 1.6, 0.8, 1.0), (1, 1.7, 0.7, 0.9),
                                    (-1, 4.0, 0.2, 0.6)):
        curl = rng.uniform(-0.2, 0.2)
        add_branch(bark, [base + Vector((side * 0.25, -0.3, lift)),
                          base + Vector((side * reach * 0.4, -0.5, lift * 0.35 + curl)),
                          base + Vector((side * reach, -0.6, -drop))], (0.62, 0.08), 10, bulge=0.05, rng=rng)
    front = parts.get("front_roots")
    for side, length in ((-1.0, 2.6), (1.0, 2.2)):
        start = at(x + side * 0.7, ground_y + 0.1, front_depth)
        add_branch(front, [start, start + Vector((side * length * 0.4, 0.0, 0.12)),
                           start + Vector((side * length, 0.0, -0.4))], (0.3, 0.06), 8)


def _on_trunk(trunk: list[Vector], radii: tuple[float, float], t: float, offset: float) -> Vector:
    """The point on the trunk's camera-facing surface at t (0 foot, 1 top), offset sideways."""
    point = trunk[round(t * (len(trunk) - 1))]
    radius = radii[0] + (radii[1] - radii[0]) * t
    return point + Vector((offset, -math.sqrt(max(radius * radius - offset * offset, 0.0)), 0.0))


def _add_bark_details(parts: Parts, trunk: list[Vector], radii: tuple[float, float], rng: random.Random) -> None:
    """Knots, shelf fungi on the sunny side, and ivy climbing the trunk's front."""
    for t, offset in ((0.32, 0.25), (0.58, -0.3)):
        add_puff(parts.get("knots"), _on_trunk(trunk, radii, t, offset), Vector((0.2, 0.12, 0.28)), 8, 14)
    for t, offset, size in ((0.05, -0.95, 0.34), (0.08, -0.9, 0.26), (0.11, -0.85, 0.2), (0.4, 0.7, 0.24),
                            (0.43, 0.68, 0.18)):
        add_fungus(parts.get("fungi"), _on_trunk(trunk, radii, t, offset), size, -1.0 if offset < 0.0 else 1.0)
    climb = [_on_trunk(trunk, radii, t, math.sin(t * 25.0) * 0.4) + Vector((0.0, -0.03, 0.0))
             for t in (step / 40.0 for step in range(1, 23))]
    add_ivy(parts.get("ivy_stem"), parts.get("ivy_leaves"), climb, rng, 0.3)


def _add_platform_branch(bark: MeshBuilder, trunk: list[Vector], x: float, platform: tuple[float, float, float],
                         depth: float) -> list[Vector]:
    """A branch from the trunk out to the far end of a platform, flat on top at the platform's
    top, swelling where it joins the trunk; returns its path (trunk end first)."""
    left, right, top = platform
    far = left if abs(left - x) > abs(right - x) else right
    joint = min(trunk, key=lambda point: abs(-point.z - (top + 0.4)))
    samples = 9
    radii = taper(0.46, 0.15, samples)
    path = [Vector((joint.x + (far - joint.x) * index / (samples - 1), depth - 0.3, -(top + radii[index])))
            for index in range(samples)]
    add_tube(bark, path, radii, 12, grain=0.0)
    add_puff(bark, path[0] - UP * 0.1, Vector((0.6, 0.55, 0.55)), 10, 18)
    return path


def add_willow(trunk: MeshBuilder, x: float, ground_y: float, depth: float, height: float,
               rng: random.Random) -> list[Vector]:
    """A leaning willow with a flared, rooted foot and branches arching out over the water;
    returns the points along its branches that fronds hang from."""
    base = at(x, ground_y + 0.5, depth)
    controls = [base, base + Vector((0.5, 0.0, height * 0.3)), base + Vector((1.5, 0.0, height * 0.62)),
                base + Vector((2.1, 0.0, height * 0.88)), base + Vector((1.8, 0.0, height))]
    path = add_twisted_trunk(trunk, controls, (1.5, 0.5), 3, 0.7, rng)
    add_branch(trunk, [base + Vector((0.0, 0.1, -0.6)), base + Vector((0.25, 0.0, 1.6))], (2.0, 1.4), 18)
    for side, reach, drop in ((-1, 2.4, 0.6), (1, 2.8, 0.9), (1, 1.6, 1.4)):
        add_branch(trunk, [base + Vector((side * 0.3, -0.2, 1.3)), base + Vector((side * reach * 0.5, -0.45, 0.4)),
                           base + Vector((side * reach, -0.6, -drop))], (0.6, 0.1), 10, bulge=0.05, rng=rng)
    anchors: list[Vector] = []
    for start_at, reach, rise in ((0.45, 6.5, 2.6), (0.6, 8.0, 3.4), (0.72, 9.8, 4.2), (0.85, 7.0, 3.0),
                                  (0.95, 5.0, 2.2), (1.0, 3.2, 1.4)):
        start = path[round(start_at * (len(path) - 1))]
        branch = add_branch(trunk, [start, start + Vector((reach * 0.3, -0.3, rise * 0.85)),
                                    start + Vector((reach * 0.62, -0.35, rise)),
                                    start + Vector((reach, -0.4, rise * 0.3))], (0.36, 0.06), 8, bulge=0.05, rng=rng)
        anchors.extend(branch[3::2])
        middle = branch[len(branch) // 2]
        twig = add_branch(trunk, [middle, middle + Vector((reach * 0.18, -0.25, rise * 0.3)),
                                  middle + Vector((reach * 0.36, -0.3, -rise * 0.05))], (0.13, 0.04), 6)
        anchors.extend(twig[2::2])
    return anchors


def add_round_tree(trunk: MeshBuilder, crown: MeshBuilder, backing: MeshBuilder, x: float, ground_y: float,
                   depth: float, height: float, rng: random.Random, leaf_size: float = 0.3) -> list[Vector]:
    """A smaller broadleaf tree: a trunk forking into three limbs, with a mass of small leaves on
    every twig (backing gets their dark blobs). Returns spots for glowing specks. Its leaves are
    flat: give crown flat shading and rebuilt normals."""
    base = at(x, ground_y + 0.4, depth)
    path = add_branch(trunk, [base, base + Vector((rng.uniform(-0.3, 0.3), 0.0, height * 0.3)),
                              base + Vector((rng.uniform(-0.4, 0.4), 0.0, height * 0.5))],
                      (height * 0.075, height * 0.045), 10, bulge=0.06, rng=rng)
    spots = TreeSpots()
    for swing in (-0.6, 0.1, 0.7):
        add_branches(trunk, path[-1], turned(UP, swing + rng.uniform(-0.15, 0.15)), height * 0.22, height * 0.04, 1,
                     rng, spots)
    specks: list[Vector] = []
    for centre, _ in spots.clumps:
        size = height * rng.uniform(0.15, 0.19)
        specks += add_leaf_mass(crown, backing, centre, (size, size * 0.85), rng, leaf_size)
    size = height * 0.21
    specks += add_leaf_mass(crown, backing, path[-1] + Vector((0.0, -0.2, height * 0.12)), (size, size * 0.8), rng,
                            leaf_size)
    return specks


def add_feather_spire(trunk: MeshBuilder, needles: MeshBuilder, x: float, ground_y: float, depth: float,
                      height: float, rng: random.Random) -> None:
    """A tall conifer of drooping, needle-like leaves in tiers, for distant forest edges. Its
    needles are flat: give them flat shading and rebuilt normals."""
    base = at(x, ground_y + 0.3, depth)
    top = base + Vector((rng.uniform(-0.12, 0.12) * height, 0.0, height))
    add_branch(trunk, [base, base.lerp(top, 0.5), top], (height * 0.035, height * 0.012), 6)
    tiers = rng.randint(8, 11)
    for tier in range(tiers):
        t = (tier + 0.5) / tiers
        centre = base.lerp(top, 0.14 + 0.8 * t)
        reach = height * 0.3 * (1.0 - t * 0.78)
        for side in (-1.0, 1.0):
            for _ in range(5):
                angle = (0.0 if side > 0.0 else math.pi) - side * rng.uniform(0.35, 1.05)
                length = reach * rng.uniform(0.6, 1.0)
                add_leaf(needles, centre + Vector((0.0, rng.uniform(-0.2, 0.2), rng.uniform(0.0, 0.25) * reach)), angle,
                         length, length * 0.26, rng.uniform(-0.4, 0.4), shade=rng.uniform(0.0, 0.7))
    add_leaf(needles, top - UP * (height * 0.06), math.pi / 2.0, height * 0.13, height * 0.03, 0.0, shade=0.5)
