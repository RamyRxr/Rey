"""Shapes for the ink look: smooth ellipsoids and turned shapes, rough rocks, flat pieces set on
round walls, pointed blades, hanging fronds, leafy clumps and ground faces.

Sizes are in tiles. at() turns a layer point (y pointing down) and a depth (growing away from the
camera) into a Blender position.
"""
from __future__ import annotations

import math
import random
from collections.abc import Callable

from mathutils import Vector

from .geometry import MeshBuilder, add_ribbon, add_tube, catmull_rom
from .lines import Line, taper

TOWARD_CAMERA = Vector((0.0, -1.0, 0.0)).freeze()
Shape2D = list[tuple[float, float]]
GROUND_ROWS = (0.0, 0.08, 0.2, 0.45, 1.0, 2.2)  # Depths under the surface where a ground face has rows.
GROUND_STEP = 0.25                              # Width of a ground face's columns, in tiles.
LEAF_PACKING = 0.5       # Share of a leaf's square that one leaf covers, for counting a mass's leaves.
MASS_BACK = 0.25         # How far behind a leaf mass's centre its dark backing sits.
SPARKLE_SHARE = 0.05     # Share of a mass's leaves that get a glowing speck of pollen.
HUE_WEIGHTS = (0.5, 0.35, 0.15)  # How often leaves take each of the three hues.


def at(x: float, y: float, depth: float) -> Vector:
    return Vector((x, depth, -y))


def add_puff(builder: MeshBuilder, center: Vector, radii: Vector, rings: int | None = None,
             sides: int | None = None) -> None:
    """A smooth ellipsoid. Big ones get more rings, so their shading stays smooth."""
    rings = rings or max(8, min(26, round(6 + max(radii) * 6)))
    sides = sides or rings * 2
    top = builder.add_vertex(center + Vector((0.0, 0.0, radii.z)))
    bands: list[list[int]] = []
    for ring in range(1, rings):
        polar = math.pi * ring / rings
        bands.append([builder.add_vertex(center + Vector((math.sin(polar) * math.cos(turn) * radii.x,
                                                          math.sin(polar) * math.sin(turn) * radii.y,
                                                          math.cos(polar) * radii.z)))
                      for turn in (math.tau * side / sides for side in range(sides))])
    bottom = builder.add_vertex(center - Vector((0.0, 0.0, radii.z)))
    for side in range(sides):
        following = (side + 1) % sides
        builder.add_face(top, bands[0][side], bands[0][following])
        builder.add_face(bottom, bands[-1][following], bands[-1][side])
        for upper, lower in zip(bands, bands[1:]):
            builder.add_face(upper[side], lower[side], lower[following], upper[following])


def add_rock(builder: MeshBuilder, center: Vector, radii: Vector, rng: random.Random, roughness: float = 0.14,
             rings: int = 7, sides: int = 11) -> None:
    """A rough stone: a coarse ellipsoid with every point pushed in or out a little."""
    jitter = [1.0 + rng.uniform(-roughness, roughness) for _ in range(rings * sides)]
    start = len(builder.vertices)
    add_puff(builder, center, radii, rings, sides)
    for index in range(start, len(builder.vertices)):
        offset = builder.vertices[index] - center
        builder.vertices[index] = center + offset * jitter[(index - start) % len(jitter)]


def add_lathe(builder: MeshBuilder, base: Vector, profile: list[tuple[float, float]], sides: int,
              wobble: Callable[[float, int], float] | None = None, lean: float = 0.0,
              apex: float | None = None, cap_bottom: bool = True) -> None:
    """A round shape turned around a vertical axis; profile is (radius, height) from bottom to top.

    "around" runs 0..1 from the back all the way round, "along" 0..1 from the first profile point to
    the last. lean bends the top sideways; apex closes the top with a point at that height.
    """
    top_height = max(abs(height) for _, height in profile) or 1.0
    last = len(profile) - 1
    rings: list[list[int]] = []
    for index, (radius, height) in enumerate(profile):
        shift = Vector((lean * (height / top_height) ** 2, 0.0, 0.0))
        ring: list[int] = []
        for side in range(sides + 1):
            turn = math.tau * side / sides
            lift = wobble(turn, index) if wobble is not None else 0.0
            point = base + shift + Vector((math.sin(turn) * radius, math.cos(turn) * radius, height + lift))
            ring.append(builder.add_vertex(point, around=side / sides, along=index / last))
        rings.append(ring)
    for lower, upper in zip(rings, rings[1:]):
        for side in range(sides):
            builder.add_face(lower[side], upper[side], upper[side + 1], lower[side + 1])
    if apex is not None:
        tip = builder.add_vertex(base + Vector((lean * (apex / top_height) ** 2, 0.0, apex)), around=0.5, along=1.0)
        for side in range(sides):
            builder.add_face(tip, rings[-1][side + 1], rings[-1][side])
    if cap_bottom:
        bottom = builder.add_vertex(base + Vector((0.0, 0.0, profile[0][1])), around=0.5, along=0.0)
        for side in range(sides):
            builder.add_face(bottom, rings[0][side], rings[0][side + 1])


def wall_frame(turn: float) -> tuple[Vector, Vector]:
    """Outward normal and rightward direction on a round wall, at an angle measured from the back."""
    return Vector((math.sin(turn), math.cos(turn), 0.0)), Vector((-math.cos(turn), math.sin(turn), 0.0))


def wall_point(base: Vector, turn: float, radius: float, height: float, offset: float = 0.0) -> Vector:
    normal, across = wall_frame(turn)
    return base + normal * radius + across * offset + Vector((0.0, 0.0, height))


def add_on_wall(builder: MeshBuilder, base: Vector, turn: float, radius: float, height: float,
                shape: Shape2D, back: float, front: float) -> None:
    """A flat shape (u to the right, v up) set on a round wall, sticking out from back to front."""
    normal, across = wall_frame(turn)
    origin = base + normal * radius + Vector((0.0, 0.0, height))
    layers = [[builder.add_vertex(origin + across * u + Vector((0.0, 0.0, v)) + normal * offset) for u, v in shape]
              for offset in (back, front)]
    builder.add_face(*reversed(layers[0]))
    builder.add_face(*layers[1])
    for index in range(len(shape)):
        following = (index + 1) % len(shape)
        builder.add_face(layers[0][index], layers[0][following], layers[1][following], layers[1][index])


def arch_shape(half_width: float, straight: float, steps: int = 10) -> Shape2D:
    """A door shape: straight sides up to straight, then a round top."""
    points = [(-half_width, 0.0), (half_width, 0.0), (half_width, straight)]
    for step in range(1, steps):
        angle = math.pi * step / steps
        points.append((half_width * math.cos(angle), straight + half_width * math.sin(angle)))
    return points + [(-half_width, straight)]


def circle_shape(radius: float, steps: int = 20) -> Shape2D:
    return [(radius * math.cos(a), radius * math.sin(a)) for a in (math.tau * i / steps for i in range(steps))]


def rect_shape(half_u: float, half_v: float) -> Shape2D:
    return [(-half_u, -half_v), (half_u, -half_v), (half_u, half_v), (-half_u, half_v)]


def scaled_shape(shape: Shape2D, factor: float) -> Shape2D:
    return [(u * factor, v * factor) for u, v in shape]


def add_flat(builder: MeshBuilder, corners: list[Vector], thickness: float) -> None:
    """A thin slab from four corners in the screen plane (a sail, a plank seen face on)."""
    front = [builder.add_vertex(corner) for corner in corners]
    back = [builder.add_vertex(corner + Vector((0.0, thickness, 0.0))) for corner in corners]
    builder.add_face(*front)
    builder.add_face(*reversed(back))
    for index in range(4):
        following = (index + 1) % 4
        builder.add_face(front[index], back[index], back[following], front[following])


def add_beam(builder: MeshBuilder, start: Vector, end: Vector, size: tuple[float, float]) -> None:
    """A square wooden beam (a plank, a post) from start to end; size is (width, thickness)."""
    along = (end - start).normalized()
    across = along.cross(TOWARD_CAMERA).normalized() * (size[0] / 2.0)
    depth = Vector((0.0, size[1] / 2.0, 0.0))
    corners = [start - across - depth, start + across - depth, end + across - depth, end - across - depth]
    add_flat(builder, corners, size[1])


def add_blade(builder: MeshBuilder, base: Vector, height: float, width: float, lean: float) -> None:
    """A pointed blade (grass, a reed leaf) facing the camera, bending over by lean (+ is right).
    Its "tip" attribute runs from 0 at the base to 1 at the point."""
    controls = [base, base + Vector((lean * 0.15, 0.0, height * 0.55)), base + Vector((lean, 0.0, height))]
    path = catmull_rom(controls, 4)
    count = len(path)
    widths = [width * (1.0 - index / (count - 1)) ** 0.7 for index in range(count)]
    add_ribbon(builder, path, widths, TOWARD_CAMERA)


def add_clump(builder: MeshBuilder, base: Vector, count: int, height: tuple[float, float], width: float,
              spread: float, rng: random.Random) -> None:
    """A tuft of blades fanning out from around one point."""
    for _ in range(count):
        offset = rng.uniform(-spread, spread)
        tall = rng.uniform(*height)
        lean = (offset / max(spread, 1e-6)) * tall * 0.4 + rng.uniform(-0.12, 0.12) * tall
        add_blade(builder, base + Vector((offset, rng.uniform(-0.15, 0.15), 0.0)), tall,
                  width * rng.uniform(0.8, 1.2), lean)


def add_frond(builder: MeshBuilder, top: Vector, length: float, rng: random.Random) -> None:
    """A hanging willow frond: a thin stem from top with narrow pointed leaves down both sides."""
    drift = rng.uniform(-0.25, 0.25) * length
    path = catmull_rom([top, top + Vector((drift * 0.3, 0.0, -length * 0.5)), top + Vector((drift, 0.0, -length))], 6)
    add_ribbon(builder, path, taper(0.08, 0.03, len(path)), TOWARD_CAMERA)
    count = max(4, round(length * 7))
    for index in range(1, count + 1):
        t = index / (count + 1)
        point = path[round(t * (len(path) - 1))]
        side = 1.0 if index % 2 else -1.0
        leaf = rng.uniform(0.42, 0.62) * (1.0 - 0.3 * t)
        tip = point + Vector((side * leaf * 0.4, -0.02, -leaf * 0.95))
        add_ribbon(builder, [point, point.lerp(tip, 0.5) + Vector((side * 0.05, 0.0, 0.0)), tip],
                   [0.02, leaf * 0.3, 0.0], TOWARD_CAMERA)


def add_leafy_clump(builder: MeshBuilder, center: Vector, radius: float, rng: random.Random, leaves: int = 26,
                    squash: float = 0.72) -> None:
    """A clump of foliage: a round core with pointed leaves sticking out of its upper half, so its
    outline is ragged like drawn leaves instead of a smooth ball."""
    add_puff(builder, center, Vector((radius, radius * 0.7, radius * squash)))
    for _ in range(leaves):
        angle = rng.uniform(-0.35, math.pi + 0.35)
        direction = Vector((math.cos(angle), 0.0, math.sin(angle)))
        start = center + Vector((direction.x * radius * 0.78, -radius * 0.3 + rng.uniform(-0.15, 0.15),
                                 direction.z * radius * squash * 0.78))
        length = radius * rng.uniform(0.32, 0.55)
        tip = start + direction * length + Vector((0.0, 0.0, -length * 0.3))
        add_ribbon(builder, [start, start.lerp(tip, 0.5), tip], [length * 0.3, length * 0.32, 0.0], TOWARD_CAMERA)


def add_leaf(builder: MeshBuilder, base: Vector, angle: float, length: float, width: float, tilt: float,
             thickness: float = 0.04, shade: float = 0.5, hue: float = 0.0) -> None:
    """One big pointed leaf, flat, pointing at angle (radians: 0 right, pi/2 up) in the screen
    plane and turned by tilt round its own axis, so each leaf catches the light its own way.
    shade (0..1) and hue (0, 0.5 or 1) are stored on its vertices: ink.foliage() lightens leaves
    by shade, and ink.leaf_mass() picks their colour by hue.
    Its faces need recalc_normals (ink.Painter's fix_normals) and flat shading."""
    along = Vector((math.cos(angle), 0.0, math.sin(angle)))
    across = Vector((-math.sin(angle), 0.0, math.cos(angle))) * math.cos(tilt) + TOWARD_CAMERA * math.sin(tilt)
    normal = across.cross(along).normalized() * (thickness / 2.0)
    steps = (0.0, 0.12, 0.3, 0.5, 0.7, 0.86, 1.0)
    half = [width * math.sin(math.pi * t) ** 0.75 * (1.0 - 0.3 * t) for t in steps]
    outline = [(half[i], steps[i] * length) for i in range(len(steps))]
    outline += [(-half[i], steps[i] * length) for i in range(len(steps) - 2, 0, -1)]
    points = [base + across * u + along * v for u, v in outline]
    front = [builder.add_vertex(point - normal, shade=shade, hue=hue) for point in points]
    back = [builder.add_vertex(point + normal, shade=shade, hue=hue) for point in points]
    builder.add_face(*front)
    builder.add_face(*reversed(back))
    for index in range(len(points)):
        following = (index + 1) % len(points)
        builder.add_face(front[index], back[index], back[following], front[following])


def add_leaf_fan(builder: MeshBuilder, center: Vector, radius: float, rng: random.Random, count: int = 10,
                 angles: tuple[float, float] = (0.0, math.tau), shades: tuple[float, float] = (0.0, 1.0)) -> None:
    """A clump of big leaves fanning out from round a point, pointing between angles[0] and
    angles[1]: a full circle for a crown's clump, the upper half for a cabbage or a bush. Each
    leaf gets a shade between shades[0] and shades[1] (darker at the back of a crown)."""
    for _ in range(count):
        length = radius * rng.uniform(0.75, 1.15)
        offset = Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.35, 0.35), rng.uniform(-0.2, 0.1))) * radius
        add_leaf(builder, center + offset, rng.uniform(*angles), length, length * rng.uniform(0.3, 0.4),
                 rng.uniform(-0.7, 0.7), shade=rng.uniform(*shades))


def add_branch(builder: MeshBuilder, controls: list[Vector], radii: tuple[float, float], sides: int = 10,
               cap_start: bool = False, bulge: float = 0.0, rng: random.Random | None = None) -> list[Vector]:
    """A smooth tapering tube through the control points; returns its path.

    bulge (0..0.2) swells and pinches the radius along the way, as on old wood. Each vertex's
    "grain" attribute is the branch's direction in the screen plane, so bark lines run along it.
    """
    path = catmull_rom(controls, 5)
    radii_along = taper(radii[0], radii[1], len(path))
    if bulge > 0.0:
        phase = rng.uniform(0.0, math.tau) if rng is not None else 0.0
        radii_along = [radius * (1.0 + bulge * math.sin(index * 1.3 + phase)) for index, radius in enumerate(radii_along)]
    direction = controls[-1] - controls[0]
    add_tube(builder, path, radii_along, sides, cap_start=cap_start, grain=math.atan2(direction.z, direction.x))
    return path


def add_strands(builder: MeshBuilder, top: Vector, count: int, length: tuple[float, float], spread: float,
                rng: random.Random) -> None:
    """Thin strands hanging from round a point (moss, hair roots), each narrowing to a point."""
    for _ in range(count):
        start = top + Vector((rng.uniform(-spread, spread), rng.uniform(-0.1, 0.1), 0.0))
        drop = rng.uniform(*length)
        drift = rng.uniform(-0.2, 0.2) * drop
        path = catmull_rom([start, start + Vector((drift * 0.3, 0.0, -drop * 0.55)),
                            start + Vector((drift, 0.0, -drop))], 4)
        add_ribbon(builder, path, taper(0.07, 0.0, len(path)), TOWARD_CAMERA)


def add_ivy(stem: MeshBuilder, leaves: MeshBuilder, path: list[Vector], rng: random.Random,
            leaf_size: float = 0.34) -> None:
    """A thin vine along path (climbing or hanging) with small leaves on alternate sides."""
    add_tube(stem, path, [0.035] * len(path), 5)
    for index in range(1, len(path), 2):
        direction = (path[index] - path[index - 1]).normalized()
        side = 1.0 if index % 4 == 1 else -1.0
        size = leaf_size * rng.uniform(0.7, 1.2)
        add_leaf(leaves, path[index] + Vector((0.0, -0.05, 0.0)),
                 math.atan2(direction.z, direction.x) + side * rng.uniform(0.8, 1.4), size, size * 0.62,
                 rng.uniform(-0.5, 0.5), shade=rng.uniform(0.2, 0.9))


def add_fungus(builder: MeshBuilder, centre: Vector, size: float, side: float) -> None:
    """A shelf fungus sticking out of bark: a flattened half disc (side -1 sticks out to the left)."""
    add_puff(builder, centre + Vector((side * size * 0.4, -0.15, 0.0)), Vector((size, size * 0.55, size * 0.3)), 8, 16)


def add_toadstools(stems: MeshBuilder, caps: MeshBuilder, base: Vector, count: int, rng: random.Random) -> None:
    """A few small mushrooms round a point on the ground."""
    for _ in range(count):
        foot = base + Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.1, 0.1), 0.0))
        top = foot + Vector((rng.uniform(-0.08, 0.08), 0.0, rng.uniform(0.2, 0.45)))
        add_tube(stems, [foot, top], [0.045, 0.035], 5)
        cap = rng.uniform(0.11, 0.2)
        add_puff(caps, top + Vector((0.0, 0.0, cap * 0.2)), Vector((cap, cap * 0.8, cap * 0.55)), 6, 12)


def add_ground_run(builder: MeshBuilder, span: tuple[float, float], top: float, bottom: float, depth: float,
                   rng: random.Random, wobble: float = 0.05) -> Line:
    """The front face of a stretch of floor whose surface is at top (layer y), slightly uneven.

    Each vertex's "below" attribute is its distance under the surface, for the ground gradient.
    Returns the surface line, for edge lines and grass.
    """
    left, right = span
    steps = max(1, round((right - left) / GROUND_STEP))
    phase = rng.uniform(0.0, math.tau)
    line: Line = []
    for index in range(steps + 1):
        x = left + (right - left) * index / steps
        edge = min(x - left, right - x)
        line.append((x, top + wobble * math.sin(x * 2.3 + phase) * min(1.0, edge * 2.0)))
    add_ground_line(builder, line, bottom, depth)
    return line


def add_ground_line(builder: MeshBuilder, line: Line, bottom: float, depth: float) -> None:
    """The front face of the ground under a surface line, down to bottom (layer y), with "below"
    holding each vertex's distance under the surface."""
    columns = [[builder.add_vertex(at(x, y + below, depth), below=below) for below in GROUND_ROWS]
               + [builder.add_vertex(at(x, max(bottom, y + GROUND_ROWS[-1] + 0.1), depth), below=bottom - y)]
               for x, y in line]
    for left_column, right_column in zip(columns, columns[1:]):
        for row in range(len(left_column) - 1):
            builder.add_face(left_column[row], left_column[row + 1], right_column[row + 1], right_column[row])


def add_edge_line(builder: MeshBuilder, line: Line, depth: float, width: float) -> None:
    """A thin strip along the top of a surface line (an edge stroke, drawn by its material)."""
    previous: tuple[int, int] | None = None
    for x, y in line:
        pair = (builder.add_vertex(at(x, y - width, depth)), builder.add_vertex(at(x, y + 0.01, depth)))
        if previous is not None:
            builder.add_face(previous[0], previous[1], pair[1], pair[0])
        previous = pair


def add_side_line(builder: MeshBuilder, x: float, span: tuple[float, float], depth: float, width: float) -> None:
    """A thin upright strip on the left of x, from span[0] down to span[1] (a lit cliff side)."""
    corners = [at(x - width, span[0], depth), at(x, span[0], depth), at(x, span[1], depth),
               at(x - width, span[1], depth)]
    builder.add_face(*(builder.add_vertex(corner) for corner in corners))


def _hue(rng: random.Random, weights: tuple[float, float, float] = HUE_WEIGHTS) -> float:
    return rng.choices((0.0, 0.5, 1.0), weights=weights)[0]


def add_leaf_mass(leaves: MeshBuilder, backing: MeshBuilder, centre: Vector, radii: tuple[float, float],
                  rng: random.Random, leaf_size: float = 0.3, density: float = 1.0, lift: float = 0.0) -> list[Vector]:
    """A mass of foliage: a dark backing blob covered on its camera side by many small leaves that
    point outward (so the outline is leafy), in three hues and lighter toward the top (lift makes
    the whole mass lighter). radii are its half width and half height in tiles. Returns a few spots
    on it for glowing specks of pollen. Leaves need flat shading and rebuilt normals."""
    half_width, half_height = radii
    depth = min(half_width, half_height) * 0.6
    add_puff(backing, centre + Vector((0.0, MASS_BACK, 0.0)), Vector((half_width * 0.9, depth, half_height * 0.9)))
    count = max(6, round(math.pi * half_width * half_height / (leaf_size * leaf_size * LEAF_PACKING) * density))
    spots: list[Vector] = []
    for _ in range(count):
        angle = rng.uniform(0.0, math.tau)
        reach = rng.uniform(0.0, 1.0) ** 0.45
        across, up = math.cos(angle) * reach, math.sin(angle) * reach
        dome = math.sqrt(max(0.0, 1.0 - reach * reach))
        position = centre + Vector((across * half_width, MASS_BACK - depth * dome * 0.9 - rng.uniform(0.06, 0.14),
                                    up * half_height))
        pointing = angle + rng.uniform(-0.7, 0.7) if reach > 0.3 else rng.uniform(0.0, math.tau)
        size = leaf_size * rng.uniform(0.75, 1.3)
        shade = min(1.0, max(0.0, 0.08 + lift + 0.85 * ((up + 1.0) / 2.0) ** 1.3 + rng.uniform(-0.12, 0.12)))
        add_leaf(leaves, position, pointing, size, size * 0.62, rng.uniform(-0.6, 0.6), 0.02, shade, _hue(rng))
        if rng.random() < SPARKLE_SHARE:
            spots.append(position + Vector((0.0, -0.06, 0.0)))
    return spots


def add_leaf_fringe(leaves: MeshBuilder, line: Line, depth: float, rng: random.Random, leaf_size: float = 0.26,
                    per_tile: float = 7.0) -> list[Vector]:
    """Small leaves along a ground edge, on it and spilling just over it, darker as they go down.
    Returns a few spots for glowing specks."""
    spots: list[Vector] = []
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        for _ in range(max(1, round(math.hypot(x1 - x0, y1 - y0) * per_tile * rng.uniform(0.7, 1.3)))):
            t = rng.random()
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            drop = rng.uniform(-0.15, 0.45)
            pointing = math.pi / 2.0 + rng.uniform(-1.3, 1.3) if drop < 0.15 else rng.uniform(0.0, math.tau)
            size = leaf_size * rng.uniform(0.7, 1.3)
            shade = min(1.0, max(0.0, 0.75 - drop * 1.2 + rng.uniform(-0.15, 0.15)))
            add_leaf(leaves, at(x, y + drop, depth - rng.uniform(0.0, 0.08)), pointing, size, size * 0.62,
                     rng.uniform(-0.6, 0.6), 0.02, shade, _hue(rng, (0.45, 0.4, 0.15)))
            if rng.random() < SPARKLE_SHARE * 1.2:
                spots.append(at(x, y + drop - 0.05, depth - 0.12))
    return spots


def add_sparkles(builder: MeshBuilder, spots: list[Vector], rng: random.Random, size: tuple[float, float] = (0.03, 0.06)) -> None:
    """Tiny glowing specks (pollen, spores) at the spots."""
    for spot in spots:
        radius = rng.uniform(*size)
        add_puff(builder, spot, Vector((radius, radius, radius)), 4, 6)

