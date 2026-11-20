"""The background layers of a place: sky or cave wall, far, mid-far, light shafts, mid and near.

Each builder fills its layer's whole width, standing things on the room's main floor as seen in
that layer (Context.floor_line), and dispatches on the place's family: forest, canopy, open
(village and farm), cave, hall or cellar.
"""
from __future__ import annotations

import math
from collections.abc import Callable

from mathutils import Vector

from . import flora, materials, minerals, render, structures, surfaces
from .compose import SHAFT_DEPTH, Context, at
from .flora import Branch, GrassStyle, TreeShape
from .geometry import MeshBuilder, add_box, add_prism, add_tube, catmull_rom
from .grid import Segment

SKY_DEPTH = 600.0
FAR_DEPTH = (150.0, 190.0)
MID_FAR_DEPTH = (90.0, 110.0)
MID_DEPTH = 43.0
NEAR_DEPTH = 22.0
STRIP_STEPS = 80          # Points along a layer's rolling ground line.
CANOPY_SLAB = 0.3         # Thickness of the hidden canopy that shapes the light shafts.


def build_sky(ctx: Context) -> None:
    """A plane behind everything: the sky outdoors, the far wall in caves and halls."""
    reach = ctx.reach().grown(1.0, 1.0)
    half_width, half_height = reach.width / 2.0, reach.height / 2.0
    plane = MeshBuilder()
    corners = [(-half_width, -half_height), (half_width, -half_height), (half_width, half_height),
               (-half_width, half_height)]
    plane.add_face(*(plane.add_vertex(Vector((x, 0.0, z))) for x, z in corners))
    sky, wall = ctx.style.sky, ctx.style.wall
    if sky is not None:
        look = materials.SkyLook(half_height, sky.stops, (sky.sun[0] * half_width, sky.sun[1] * half_height),
                                 sky.sun_radius, sky.sun_color, sky.stars)
        material = materials.sky("Sky", look)
    elif wall is not None:
        material = surfaces.backdrop("Wall", surfaces.BackdropLook(half_height, wall.low, wall.high, wall.vein,
                                                                   wall.glow))
    else:
        raise ValueError(f"{ctx.style.key} needs a sky or a wall")
    plane.build("Sky", ctx.collection, material).location = Vector((reach.center[0], SKY_DEPTH, -reach.center[1]))


def _dispatch(ctx: Context, builders: dict[str, Callable[[Context], None]]) -> None:
    family = ctx.style.family
    builders.get(family, builders.get("hall" if family == "cellar" else "forest"))(ctx)


def build_far(ctx: Context) -> None:
    _dispatch(ctx, {"forest": _far_forest, "canopy": _far_canopy, "open": _far_open, "cave": _far_cave,
                    "hall": _far_hall})


def _far_forest(ctx: Context) -> None:
    rng = ctx.rng
    firs, trunks = MeshBuilder(), MeshBuilder()
    for x in ctx.spread((1.6, 3.0) if not ctx.style.far_crowns else (2.5, 5.0)):
        base = at(x, ctx.floor_at(x) + rng.uniform(0.5, 2.5), rng.uniform(*FAR_DEPTH))
        if ctx.style.far_crowns:  # A forest by day: soft round crowns rather than cut-out firs.
            size = Vector((rng.uniform(2.0, 4.0), 1.5, rng.uniform(1.5, 3.0)))
            flora.add_crown(firs, base + Vector((0.0, 0.0, rng.uniform(4.0, 9.0))), size, 5, rng)
        else:
            flora.add_fir(firs, base, rng.uniform(11.0, 21.0), rng.uniform(3.0, 5.5), rng)
    for x in ctx.spread((9.0, 14.0)):
        shape = TreeShape(height=40.0, radius=rng.uniform(0.55, 0.85), lean=rng.uniform(-1.0, 1.0), roots=2)
        flora.add_tree(trunks, at(x, ctx.floor_at(x) + 1.0, 140.0), shape, rng)
    needles = materials.foliage("Needles", materials.FoliageLook(ctx.style.bark.darkest, ctx.style.leaves.mid,
                                                                  translucency=0.2))
    firs.build("FarTrees", ctx.collection, ctx.kit.leaves if ctx.style.far_crowns else needles)
    trunks.build("FarTrunks", ctx.collection, ctx.kit.bark)


def _far_canopy(ctx: Context) -> None:
    rng = ctx.rng
    crowns = MeshBuilder()
    for x in ctx.spread((3.0, 6.0)):
        size = Vector((rng.uniform(3.0, 6.0), 2.0, rng.uniform(2.0, 3.5)))
        flora.add_crown(crowns, at(x, ctx.floor_at(x) - rng.uniform(0.0, 4.0), rng.uniform(*FAR_DEPTH)), size, 6, rng)
    crowns.build("FarCanopy", ctx.collection, ctx.kit.leaves)


def _far_open(ctx: Context) -> None:
    rng = ctx.rng
    hills, trees = MeshBuilder(), MeshBuilder()
    for x in ctx.spread((10.0, 18.0)):
        size = Vector((rng.uniform(8.0, 14.0), 3.0, rng.uniform(3.0, 6.0)))
        flora.add_crown(hills, at(x, ctx.floor_at(x) + 2.0, rng.uniform(*FAR_DEPTH)), size, 5, rng)
    for x in ctx.spread((3.0, 7.0)):
        size = Vector((rng.uniform(1.2, 2.4), 1.2, rng.uniform(1.2, 2.2)))
        flora.add_crown(trees, at(x, ctx.floor_at(x) - rng.uniform(0.5, 2.0), 140.0), size, 4, rng)
    hills.build("FarHills", ctx.collection, ctx.kit.ground)
    trees.build("FarTrees", ctx.collection, ctx.kit.leaves)


def _far_cave(ctx: Context) -> None:
    rng = ctx.rng
    rocks = MeshBuilder()
    for x in ctx.spread((5.0, 9.0)):
        minerals.add_rock_column(rocks, x, -(ctx.floor_at(x) + 3.0), 2.0, rng.uniform(*FAR_DEPTH), rng.uniform(1.0, 2.2), rng)
    for x in ctx.spread((2.0, 4.0)):
        minerals.add_spike(rocks, at(x, -1.0, 140.0), rng.uniform(2.0, 6.0), rng.uniform(0.4, 0.9), rng)
    rocks.build("FarRocks", ctx.collection, ctx.kit.rock)


def _far_hall(ctx: Context) -> None:
    rng = ctx.rng
    parts = structures.Parts()
    for x in ctx.spread((10.0, 14.0)):
        structures.add_arch(parts, x, x + 8.0, -(ctx.floor_at(x) + 1.0), -(ctx.floor_at(x) - 9.0), rng.uniform(*FAR_DEPTH), 1.4, rng)
    parts.build("FarArches", ctx.collection, ctx.kit.built)


def build_mid_far(ctx: Context) -> None:
    _dispatch(ctx, {"forest": _mid_far_forest, "canopy": _mid_far_canopy, "open": _mid_far_open,
                    "cave": _mid_far_cave, "hall": _mid_far_hall})


def _mid_far_forest(ctx: Context) -> None:
    rng = ctx.rng
    trunks, moss = MeshBuilder(), MeshBuilder()
    for x in ctx.spread((7.0, 11.0)):
        side = rng.choice((-1.0, 1.0))
        shape = TreeShape(height=44.0, radius=rng.uniform(1.3, 2.2), lean=rng.uniform(-2.0, 2.0), wander=0.6,
                          flare=1.2, roots=6, root_reach=2.8,
                          branches=(Branch(rng.uniform(0.5, 0.62), side, rng.uniform(6.0, 9.0), 0.22),
                                    Branch(rng.uniform(0.66, 0.75), -side, rng.uniform(4.0, 6.0), 0.4, 0.25)))
        for branch in flora.add_tree(trunks, at(x, ctx.floor_at(x) + 1.5, rng.uniform(*MID_FAR_DEPTH)), shape, rng):
            flora.add_strands(moss, branch[5::4], (2.0, 5.0), 0.12, rng, clump=4)
    trunks.build("MidFarTrunks", ctx.collection, ctx.kit.bark)
    moss.build("MidFarMoss", ctx.collection, ctx.kit.moss)


def _mid_far_canopy(ctx: Context) -> None:
    rng = ctx.rng
    trunks, crowns = MeshBuilder(), MeshBuilder()
    for x in ctx.spread((9.0, 14.0)):
        base = at(x, ctx.floor_at(x) + 6.0, rng.uniform(*MID_FAR_DEPTH))
        flora.add_tree(trunks, base, TreeShape(height=10.0, radius=rng.uniform(1.0, 1.6), roots=0), rng)
        size = Vector((rng.uniform(5.0, 8.0), 3.0, rng.uniform(3.0, 4.5)))
        flora.add_crown(crowns, base + Vector((0.0, 0.0, 10.0)), size, 8, rng)
    trunks.build("MidFarTrunks", ctx.collection, ctx.kit.bark)
    crowns.build("MidFarCrowns", ctx.collection, ctx.kit.leaves)


def _mid_far_open(ctx: Context) -> None:
    rng = ctx.rng
    trunks, crowns = MeshBuilder(), MeshBuilder()
    for x in ctx.spread((6.0, 12.0)):
        flora.add_broadleaf(trunks, crowns, at(x, ctx.floor_at(x) + 0.5, rng.uniform(*MID_FAR_DEPTH)),
                            rng.uniform(6.0, 10.0), rng.uniform(0.35, 0.6), rng)
    parts = structures.Parts()
    for landmark in ctx.style.landmarks:
        if landmark.kind == "windmill":
            x = ctx.to_layer(landmark.left, ctx.floor)[0]
            structures.add_windmill(parts, x, -(ctx.floor_at(x) + 0.3), 100.0, 9.0, rng)
    trunks.build("MidFarTrunks", ctx.collection, ctx.kit.bark)
    crowns.build("MidFarCrowns", ctx.collection, ctx.kit.leaves)
    parts.build("MidFarBuilt", ctx.collection, ctx.kit.built)


def _mid_far_cave(ctx: Context) -> None:
    rng = ctx.rng
    rocks, glow, roots = MeshBuilder(), MeshBuilder(), MeshBuilder()
    for x in ctx.spread((8.0, 13.0)):
        depth = rng.uniform(*MID_FAR_DEPTH)
        minerals.add_rock_column(rocks, x, -(ctx.floor_at(x) + 2.0), 2.0, depth, rng.uniform(1.4, 2.6), rng)
        minerals.add_crystals(glow, at(x + rng.uniform(-1.5, 1.5), ctx.floor_at(x) + 1.0, depth - 2.5), 1.6, 5, rng)
        flora.add_strands(roots, [at(x + rng.uniform(-3.0, 3.0), 0.0, depth - 3.0) for _ in range(3)], (3.0, 7.0),
                          0.15, rng, clump=3)
    rocks.build("MidFarRocks", ctx.collection, ctx.kit.rock)
    glow.build("MidFarCrystals", ctx.collection, ctx.kit.crystal, smooth=False)
    roots.build("MidFarRoots", ctx.collection, ctx.kit.moss)


def _mid_far_hall(ctx: Context) -> None:
    rng = ctx.rng
    parts = structures.Parts()
    for index, x in enumerate(ctx.spread((7.0, 10.0))):
        depth = rng.uniform(*MID_FAR_DEPTH)
        if index % 2 == 0:
            structures.add_arch(parts, x, x + 6.0, -(ctx.floor_at(x) + 1.0), -(ctx.floor_at(x) - 8.0), depth, 1.2, rng)
        else:
            structures.add_column(parts, x, -(ctx.floor_at(x) + 1.0), -(ctx.floor_at(x) - 12.0), depth, 0.7, rng)
    parts.build("MidFarHall", ctx.collection, ctx.kit.built)


def build_light_shafts(ctx: Context) -> None:
    """Fog lit through the gaps of a hidden canopy, or through single openings in a ceiling."""
    shafts = ctx.style.shafts
    if shafts is None:
        return
    reach = ctx.reach().grown(4.0, 4.0)
    fog, canopy = MeshBuilder(), MeshBuilder()
    near_y, far_y = SHAFT_DEPTH
    top = reach.top - 1.0
    add_box(fog, Vector((reach.left, near_y, -reach.bottom)), Vector((reach.right, far_y, -top)))
    for left, right in _canopy_spans(ctx, reach.left - 25.0, reach.right + 25.0):
        add_box(canopy, Vector((left, near_y - 4.0, -top)), Vector((right, far_y + 4.0, -top + CANOPY_SLAB)))
    fog.build("ShaftFog", ctx.collection, materials.light_shafts("ShaftFog", shafts.color, 0.03), smooth=False)
    canopy.build("ShaftCanopy", ctx.collection, ctx.kit.silhouette, smooth=False).visible_camera = False
    render.add_sun(ctx.collection, "ShaftLight", Vector(shafts.direction), shafts.color, shafts.strength, 0.03,
                   lights_volumes=True)


def _canopy_spans(ctx: Context, left: float, right: float) -> list[tuple[float, float]]:
    """The solid parts of the hidden canopy: random gaps outdoors, or gaps only at the beams."""
    shafts = ctx.style.shafts
    if shafts is not None and shafts.beams:
        drop = ctx.floor_line() - (ctx.reach().top - 5.0)  # From the canopy down to the floor.
        drift = drop * abs(shafts.direction[0] / shafts.direction[2])
        gaps = sorted(ctx.to_layer(x, ctx.floor)[0] - math.copysign(drift, shafts.direction[0]) for x in shafts.beams)
        edges = [left] + [edge for gap in gaps for edge in (gap - 1.3, gap + 1.3)] + [right]
        return [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    spans, x = [], left
    while x < right:
        width = ctx.rng.uniform(2.5, 7.0)
        spans.append((x, x + width))
        x += width + ctx.rng.uniform(1.2, 3.2)
    return spans


def build_mid(ctx: Context) -> None:
    _dispatch(ctx, {"forest": _mid_forest, "canopy": _mid_canopy, "open": _mid_open, "cave": _mid_cave,
                    "hall": _mid_hall})
    if ctx.style.fireflies is not None:
        _fireflies(ctx, MID_DEPTH - 4.0, 0.05, 1.0 / 6.0)


def _ground_strip(ctx: Context, depth: float, material_name: str = "ground") -> list[tuple[float, float]]:
    """A rolling ground line along the layer's floor; returns its points (layer x, y)."""
    reach = ctx.reach()
    phase = ctx.rng.uniform(0.0, math.tau)
    xs = [reach.left - 1.0 + (reach.width + 2.0) * i / STRIP_STEPS for i in range(STRIP_STEPS + 1)]
    line = [(x, ctx.floor_at(x) + 0.3 - 0.9 * math.sin(x * 0.21 + phase) - 0.45 * math.sin(x * 0.53)) for x in xs]
    strip = MeshBuilder()
    add_prism(strip, tuple(reversed(tuple(line) + ((xs[-1], reach.bottom + 3.0), (xs[0], reach.bottom + 3.0)))),
              depth - 3.0, depth + 3.0)
    strip.build("MidGround", ctx.collection, getattr(ctx.kit, material_name), smooth=False)
    return line


def _mid_forest(ctx: Context) -> None:
    rng = ctx.rng
    line = _ground_strip(ctx, MID_DEPTH)
    trees, ferns, fungi, moss = (MeshBuilder() for _ in range(4))
    for x in ctx.spread((6.5, 9.0)):
        shape = TreeShape(height=34.0, radius=rng.uniform(0.55, 1.0), lean=rng.uniform(-1.5, 1.5), wander=0.7,
                          roots=4, branches=(Branch(rng.uniform(0.3, 0.45), -1.0, rng.uniform(3.0, 5.0), 0.3),
                                             Branch(rng.uniform(0.5, 0.65), 1.0, rng.uniform(3.0, 5.5), 0.15)))
        for branch in flora.add_tree(trees, at(x, _line_y(line, x) + 0.3, MID_DEPTH), shape, rng):
            flora.add_strands(moss, branch[4::4], (0.8, 2.4), 0.07, rng, clump=4)
    for x in ctx.spread((3.0, 5.0)):
        flora.add_fern(ferns, at(x, _line_y(line, x) + 0.1, MID_DEPTH - 2.0), rng.uniform(0.9, 1.5), rng)
    trees.build("MidTrees", ctx.collection, ctx.kit.bark)
    ferns.build("MidFerns", ctx.collection, ctx.kit.fern)
    moss.build("MidMoss", ctx.collection, ctx.kit.moss)
    if ctx.style.has_mushrooms:
        for x in ctx.spread((12.0, 20.0)):
            flora.add_mushrooms(fungi, at(x, _line_y(line, x), MID_DEPTH - 2.5), 0.45, 6, rng)
            render.add_point_light(ctx.collection, at(x, _line_y(line, x) - 0.7, MID_DEPTH - 3.5), ctx.style.accent,
                                   60.0, 0.3)
        if not fungi.is_empty:
            fungi.build("MidFungi", ctx.collection, ctx.kit.mushroom)["glow_color"] = ctx.style.accent[:3]


def _line_y(line: list[tuple[float, float]], x: float) -> float:
    """The height of a ground line at x (nearest point)."""
    return min(line, key=lambda point: abs(point[0] - x))[1]


def _mid_canopy(ctx: Context) -> None:
    rng = ctx.rng
    branches, leaves = MeshBuilder(), MeshBuilder()
    for x in ctx.spread((10.0, 16.0)):
        y = ctx.floor_at(x) - rng.uniform(4.0, 12.0)
        path = [at(x - 8.0, y + rng.uniform(-1.0, 1.0), MID_DEPTH), at(x, y, MID_DEPTH),
                at(x + 8.0, y + rng.uniform(-1.5, 1.5), MID_DEPTH)]
        curve = catmull_rom(path, 6)
        add_tube(branches, curve, [0.55 * (1.0 - 0.6 * i / (len(curve) - 1)) for i in range(len(curve))], 10)
        for point in curve[2::3]:
            flora.add_crown(leaves, point + Vector((0.0, -0.5, 0.6)), Vector((1.8, 1.0, 1.0)), 3, rng)
    for x in ctx.spread((4.0, 7.0)):
        flora.add_crown(leaves, at(x, ctx.floor_at(x) + 1.0, MID_DEPTH), Vector((rng.uniform(3, 5), 2.0, 2.5)), 5, rng)
    branches.build("MidBranches", ctx.collection, ctx.kit.bark)
    leaves.build("MidLeaves", ctx.collection, ctx.kit.leaves)


def _mid_open(ctx: Context) -> None:
    rng = ctx.rng
    line = _ground_strip(ctx, MID_DEPTH)
    parts, crowns, trunks, field = structures.Parts(), MeshBuilder(), MeshBuilder(), MeshBuilder()
    is_village = any(landmark.kind == "house" for landmark in ctx.style.landmarks)
    for x in ctx.spread((9.0, 15.0)):
        ground = -(_line_y(line, x) + 0.2)
        if is_village and rng.random() < 0.7:
            structures.add_house(parts, x, x + rng.uniform(5.0, 8.0), ground, ground + rng.uniform(3.5, 5.0),
                                 MID_DEPTH - 3.0, rng)
        else:
            flora.add_broadleaf(trunks, crowns, at(x, -ground, MID_DEPTH), rng.uniform(5.0, 7.0), 0.4, rng)
        structures.add_fence(parts, x + 7.0, x + 11.0, ground, MID_DEPTH - 4.0, rng)
    if not is_village:
        edges = [Segment((line[i][0], line[i][1]), (line[i + 1][0], line[i + 1][1])) for i in range(len(line) - 1)]
        flora.add_grass(field, edges, GrassStyle((0.5, 1.0), (MID_DEPTH - 5.0, MID_DEPTH - 3.0), 7.0, 0.06, 0.25),
                        rng)
        field.build("MidField", ctx.collection, ctx.kit.grass)
    parts.build("MidBuilt", ctx.collection, ctx.kit.built)
    trunks.build("MidTrunks", ctx.collection, ctx.kit.bark)
    crowns.build("MidCrowns", ctx.collection, ctx.kit.leaves)


def _mid_cave(ctx: Context) -> None:
    rng = ctx.rng
    rocks, glow, fungi = MeshBuilder(), MeshBuilder(), MeshBuilder()
    for x in ctx.spread((2.5, 5.0)):
        minerals.add_spike(rocks, at(x, -0.5, MID_DEPTH), rng.uniform(1.5, 5.0), rng.uniform(0.3, 0.8), rng)
    for x in ctx.spread((4.0, 7.0)):
        minerals.add_spike(rocks, at(x, ctx.floor_at(x) + 1.5, MID_DEPTH), rng.uniform(1.0, 3.5), rng.uniform(0.4, 0.9), rng,
                           hanging=False)
    for x in ctx.spread((7.0, 12.0)):
        if ctx.style.has_mushrooms or ctx.style.platform == "root":
            flora.add_mushrooms(fungi, at(x, ctx.floor_at(x) + 0.5, MID_DEPTH - 2.0), 0.5, 6, rng)
        else:
            minerals.add_crystals(glow, at(x, ctx.floor_at(x) + 0.6, MID_DEPTH - 2.0), 1.3, 6, rng)
        render.add_point_light(ctx.collection, at(x, ctx.floor_at(x) - 0.6, MID_DEPTH - 3.5), ctx.style.accent, 50.0, 0.4)
    rocks.build("MidRocks", ctx.collection, ctx.kit.rock)
    if not glow.is_empty:
        glow.build("MidCrystals", ctx.collection, ctx.kit.crystal, smooth=False)
    if not fungi.is_empty:
        fungi.build("MidFungi", ctx.collection, ctx.kit.mushroom)["glow_color"] = ctx.style.accent[:3]


def _mid_hall(ctx: Context) -> None:
    rng = ctx.rng
    parts, rubble = structures.Parts(), MeshBuilder()
    for x in ctx.spread((6.0, 10.0)):
        broken = rng.random() < 0.6
        structures.add_column(parts, x, -(ctx.floor_at(x) + 0.5), -(ctx.floor_at(x) - 9.0), MID_DEPTH, 0.6, rng, broken)
        if broken:
            for _ in range(3):
                size = Vector((rng.uniform(0.3, 0.6),) * 3)
                flora.add_rock(rubble, at(x + rng.uniform(-1.5, 1.5), ctx.floor_at(x) + 0.3, MID_DEPTH - 1.0), size, rng)
        if rng.random() < 0.4:
            structures.add_tablet(parts, x + 2.5, -(ctx.floor_at(x) + 0.3), MID_DEPTH - 1.5, rng)
    parts.build("MidHall", ctx.collection, ctx.kit.built)
    if not rubble.is_empty:
        rubble.build("MidRubble", ctx.collection, ctx.kit.rock)


def build_near(ctx: Context) -> None:
    _dispatch(ctx, {"forest": _near_forest, "canopy": _near_forest, "open": _near_open, "cave": _near_cave,
                    "hall": _near_hall})
    if ctx.style.fireflies is not None:
        _fireflies(ctx, NEAR_DEPTH - 4.0, 0.055, 1.0 / 4.0)


def _near_forest(ctx: Context) -> None:
    rng = ctx.rng
    trunks, moss, vines = MeshBuilder(), MeshBuilder(), MeshBuilder()
    for x in ctx.spread((28.0, 42.0), margin=0.0):
        shape = TreeShape(height=40.0, radius=rng.uniform(1.6, 2.2), lean=rng.uniform(-1.0, 1.0), roots=5,
                          root_reach=2.6, sides=20, branches=(Branch(rng.uniform(0.35, 0.5), rng.choice((-1.0, 1.0)),
                                                                     rng.uniform(4.0, 6.0), 0.35, 0.4),))
        for branch in flora.add_tree(trunks, at(x, ctx.floor_at(x) + 0.5, NEAR_DEPTH), shape, rng):
            flora.add_strands(moss, branch[4::3], (0.8, 2.4), 0.08, rng, clump=4)
    for x in ctx.spread((9.0, 15.0)):
        flora.add_strands(vines, [at(x + rng.uniform(-0.8, 0.8), -1.0, NEAR_DEPTH - 4.0) for _ in range(3)],
                          (2.5, 4.8), 0.07, rng)
    trunks.build("NearTrunks", ctx.collection, ctx.kit.bark)
    moss.build("NearMoss", ctx.collection, ctx.kit.moss)
    vines.build("NearVines", ctx.collection, ctx.kit.moss)


def _near_open(ctx: Context) -> None:
    rng = ctx.rng
    trunks, crowns, parts = MeshBuilder(), MeshBuilder(), structures.Parts()
    for x in ctx.spread((30.0, 45.0), margin=0.0):
        flora.add_broadleaf(trunks, crowns, at(x, ctx.floor_at(x) + 0.5, NEAR_DEPTH), rng.uniform(16.0, 22.0), 1.3, rng)
    for x in ctx.spread((14.0, 22.0)):
        light = structures.add_lantern(parts, x, -(ctx.floor_at(x) + 0.3), NEAR_DEPTH - 3.0)
        render.add_point_light(ctx.collection, light, ctx.style.accent, 40.0, 0.2)
    trunks.build("NearTrunks", ctx.collection, ctx.kit.bark)
    crowns.build("NearCrowns", ctx.collection, ctx.kit.leaves)
    parts.build("NearBuilt", ctx.collection, ctx.kit.built)


def _near_cave(ctx: Context) -> None:
    rng = ctx.rng
    rocks, roots, glow = MeshBuilder(), MeshBuilder(), MeshBuilder()
    for x in ctx.spread((22.0, 32.0), margin=0.0):
        minerals.add_rock_column(rocks, x, -(ctx.floor_at(x) + 2.0), 2.0, NEAR_DEPTH, rng.uniform(2.0, 3.0), rng)
        minerals.add_crystals(glow, at(x + 2.5, ctx.floor_at(x) + 0.5, NEAR_DEPTH - 3.0), 1.2, 4, rng)
    for x in ctx.spread((6.0, 10.0)):
        flora.add_strands(roots, [at(x + rng.uniform(-1.0, 1.0), -1.0, NEAR_DEPTH - 4.0) for _ in range(3)],
                          (2.0, 5.5), 0.1, rng, clump=3)
    rocks.build("NearRocks", ctx.collection, ctx.kit.rock)
    roots.build("NearRoots", ctx.collection, ctx.kit.moss)
    glow.build("NearCrystals", ctx.collection, ctx.kit.crystal, smooth=False)


def _near_hall(ctx: Context) -> None:
    rng = ctx.rng
    parts = structures.Parts()
    for x in ctx.spread((18.0, 26.0), margin=0.0):
        structures.add_column(parts, x, -(ctx.floor_at(x) + 1.0), 2.0, NEAR_DEPTH, 1.1, rng)
    parts.build("NearColumns", ctx.collection, ctx.kit.built)


def _fireflies(ctx: Context, depth: float, size: float, per_tile: float) -> None:
    """Glowing specks above the floor line, about per_tile of them for each tile of width."""
    reach, floor = ctx.reach(), ctx.floor_line()
    motes = MeshBuilder()
    count = max(1, round(reach.width * per_tile))
    flora.add_motes(motes, at(reach.left, floor - 1.0, depth), at(reach.right, max(reach.top, floor - 14.0),
                                                                  depth + 1.0), count, size, ctx.rng)
    motes.build("Fireflies", ctx.collection, ctx.kit.motes)
