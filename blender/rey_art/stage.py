"""The gameplay layer and the layers in front of Rey.

Everything here follows the room grid exactly (gameplay layers scroll at 1, so layer and room
coordinates are the same): the terrain, what grows on its edges, the thin platforms, the props
the grid marks (lore tablets, the save point, the nest, relics, the trapdoor, the breakable wall,
thorns, water, the lookout) and the place's landmarks (houses, the watchtower, the big tree...).
"""
from __future__ import annotations

import math
import random

from mathutils import Vector

from . import flora, minerals, render, structures
from .compose import Context, at
from .flora import GrassStyle, TreeShape
from .geometry import MeshBuilder, add_box, add_tube, catmull_rom
from .grid import Segment
from .terrain import TerrainStyle, build_terrain

PROP_DEPTH = 0.4            # Props stand just behind the walkable lip.
BACK_DEPTH = 2.2            # Trunks and buildings stand further back.
BACK_HAZE = 0.15            # Pushes them a little into the haze, so the path reads first.
TRUNK_SHARE = 5.0           # Branch platforms within this many tiles share one trunk.
LIGHT_POWER = 70.0
LANDMARK_SEARCH = 10.0      # Landmarks look for their ground from this far above the main floor.


def build_gameplay(ctx: Context) -> None:
    window = ctx.reach().grown(2.0, 2.0)
    build_terrain(ctx.grid, window, ctx.collection, ctx.kit.ground, TerrainStyle())
    build_terrain(ctx.grid, window, ctx.collection, ctx.kit.overhead, TerrainStyle(), overhead=True)
    _edges(ctx)
    _platforms(ctx)
    _markers(ctx)
    _landmarks(ctx)
    _props(ctx)


def _ground_edges(ctx: Context, top: bool) -> list[Segment]:
    """Walkable tops (or undersides) of the room, without the overhead masses' hidden tops."""
    grid, window = ctx.grid, ctx.reach()
    if top:
        return [edge for edge in grid.top_edges(window)
                if not grid.is_overhead(int(edge.start[0]), math.floor(min(edge.start[1], edge.end[1])))]
    return grid.bottom_edges(window)


def _edges(ctx: Context) -> None:
    """Growth on the walkable tops, and what hangs from the undersides."""
    rng, family = ctx.rng, ctx.style.family
    tops, bottoms = _ground_edges(ctx, True), _ground_edges(ctx, False)
    growth, lip, hanging, spikes = MeshBuilder(), MeshBuilder(), MeshBuilder(), MeshBuilder()
    if family in ("forest", "open", "canopy"):
        flora.add_grass(growth, tops, GrassStyle((0.15, 0.45), (-0.5, 1.1), 30.0, 0.07), rng)
        flora.add_grass(lip, tops, GrassStyle((0.05, 0.16), (-0.75, -0.45), 40.0, 0.06, 0.6), rng)
        anchors = [at(edge.point_at(rng.random())[0], edge.start[1] - 0.05, 0.0) for edge in bottoms for _ in range(2)]
        flora.add_strands(hanging, anchors, (0.4, 2.0), 0.06, rng, clump=3)
    elif family == "cave":
        flora.add_grass(growth, tops, GrassStyle((0.1, 0.3), (-0.4, 0.8), 8.0, 0.06), rng)
        anchors = [at(edge.point_at(rng.random())[0], edge.start[1] - 0.05, 0.0) for edge in bottoms]
        flora.add_strands(hanging, anchors[::2], (0.6, 2.6), 0.08, rng, clump=3)
        for anchor in anchors[1::3]:
            minerals.add_spike(spikes, anchor + Vector((0.0, 0.3, 0.1)), rng.uniform(0.6, 1.6), 0.25, rng)
    else:
        for edge in tops[::4]:
            x, y = edge.point_at(rng.random())
            flora.add_rock(lip, at(x, y + 0.1, PROP_DEPTH + 0.4), Vector((0.25, 0.2, 0.18)) * rng.uniform(1.0, 2.0), rng)
    is_built_place = family in ("hall", "cellar")
    lip_material = ctx.kit.rock if is_built_place else ctx.kit.glow_moss
    for builder, name, material in ((growth, "EdgeGrowth", ctx.kit.grass), (lip, "EdgeLip", lip_material),
                                    (hanging, "EdgeHanging", ctx.kit.moss), (spikes, "EdgeSpikes", ctx.kit.rock)):
        if not builder.is_empty:
            builder.build(name, ctx.collection, material)


def _platforms(ctx: Context) -> None:
    runs = ctx.grid.platform_runs(ctx.reach())
    if not runs:
        return
    kind = ctx.style.platform
    if kind == "branch" or kind == "root":
        _branch_platforms(ctx, runs, with_trunks=kind == "branch")
    else:
        parts = structures.Parts()
        for run in runs:
            if kind == "plank":
                structures.add_planks(parts, run.start[0], run.end[0], -run.start[1], 0.0, ctx.rng)
            else:
                _slab(parts, run)
        parts.build("Platforms", ctx.collection, ctx.kit.built)


def _slab(parts: structures.Parts, run: Segment) -> None:
    top = -run.start[1]
    add_box(parts.get("stone"), Vector((run.start[0], -0.5, top - 0.45)), Vector((run.end[0], 1.4, top)))
    for x in (run.start[0] + 0.3, run.end[0] - 0.7):
        add_box(parts.get("stone"), Vector((x, 0.2, top - 1.1)), Vector((x + 0.4, 0.8, top - 0.45)))


def _branch_platforms(ctx: Context, runs: list[Segment], with_trunks: bool) -> None:
    """Mossy branches (or thick roots) along each platform row, joined to shared trunks."""
    rng = ctx.rng
    trunks, branches, tops, beards, leaves = (MeshBuilder() for _ in range(5))
    trunk_xs: list[float] = []
    for run in runs:
        trunk_x, tip_x = _branch_ends(ctx, run, trunk_xs)
        if with_trunks and trunk_x not in trunk_xs:
            _add_trunk(ctx, trunks, trunk_x, run.start[1])
            trunk_xs.append(trunk_x)
        flora.add_platform_branch(branches, trunk_x, tip_x, -run.start[1], 0.0, (0.62, 0.3), rng)
        direction = 1.0 if tip_x > trunk_x else -1.0
        _branch_tip(branches, leaves, Vector((tip_x, 0.0, -run.start[1] - 0.3)), direction, rng)
        flora.add_grass(tops, [run], GrassStyle((0.08, 0.26), (-0.4, 0.4), 36.0, 0.06, 0.5), rng)
        anchors = [Vector((run.start[0] + run.length * rng.random(), 0.1, -run.start[1] - 0.7))
                   for _ in range(round(run.length * 1.2))]
        flora.add_strands(beards, anchors, (0.4, 1.6), 0.06, rng, clump=3)
        if not with_trunks:
            _hang_from_ceiling(trunks, run, rng)
    if not trunks.is_empty:
        trunks.build("PlatformTrunks", ctx.collection, ctx.kit.bark)[render.HAZE_OFFSET] = BACK_HAZE
    branches.build("BranchPlatforms", ctx.collection, ctx.kit.bark)
    tops.build("BranchMoss", ctx.collection, ctx.kit.glow_moss)
    beards.build("BranchBeards", ctx.collection, ctx.kit.moss)
    leaves.build("BranchLeaves", ctx.collection, ctx.kit.fern)


def _hang_from_ceiling(roots: MeshBuilder, run: Segment, rng: random.Random) -> None:
    """Two thick roots from a root platform up into the ceiling, so it hangs from something."""
    for x in (run.start[0] + 0.6, run.end[0] - 0.6):
        path = catmull_rom([Vector((x, 0.6, -run.start[1] - 0.3)), Vector((x + rng.uniform(-0.8, 0.8), 0.8,
                                                                          -run.start[1] + 4.0)),
                            Vector((x + rng.uniform(-1.5, 1.5), 1.0, 2.0))], 5)
        add_tube(roots, path, [0.28 * (1.0 - 0.3 * i / (len(path) - 1)) for i in range(len(path))], 8)


def _branch_ends(ctx: Context, run: Segment, trunk_xs: list[float]) -> tuple[float, float]:
    """Where a platform branch meets its trunk, and where its tip ends."""
    for trunk_x in trunk_xs:
        if run.end[0] - 0.5 <= trunk_x <= run.end[0] + TRUNK_SHARE:
            return trunk_x, run.start[0] - 0.4
        if run.start[0] - TRUNK_SHARE <= trunk_x <= run.start[0] + 0.5:
            return trunk_x, run.end[0] + 0.4
    if run.end[0] + 1.5 < ctx.view.width - 2.0:
        return run.end[0] + 0.9, run.start[0] - 0.4
    return run.start[0] - 0.9, run.end[0] + 0.4


def _add_trunk(ctx: Context, trunks: MeshBuilder, x: float, run_y: float) -> None:
    ground = ctx.grid.surface_below(x, run_y)
    base = ground if ground is not None else ctx.view.height
    height = base + 6.0  # Up through the top of the room, into the canopy.
    shape = TreeShape(height=height, radius=ctx.rng.uniform(1.2, 1.5), wander=0.2, flare=0.8, roots=4,
                      root_reach=2.4, sides=18)
    flora.add_tree(trunks, at(x, base, BACK_DEPTH - 0.6), shape, ctx.rng)


def _branch_tip(twigs: MeshBuilder, leaves: MeshBuilder, tip: Vector, direction: float, rng: random.Random) -> None:
    """Thin twigs and a clump of leaves past a platform's end, so the branch looks alive."""
    for lift in (0.45, -0.25):
        path = catmull_rom([tip, tip + Vector((direction * 0.8, 0.0, lift * 0.5)),
                            tip + Vector((direction * 1.6, 0.1, lift * 1.1))], 3)
        add_tube(twigs, path, [0.12 * (1.0 - 0.75 * i / (len(path) - 1)) for i in range(len(path))], 6)
    flora.add_leaves(leaves, tip + Vector((direction * 1.3, 0.0, 0.2)), Vector((0.6, 0.4, 0.4)), 18, 0.38, rng)


def _markers(ctx: Context) -> None:
    """Props at the grid's marker characters."""
    grid, rng, window = ctx.grid, ctx.rng, ctx.reach()
    parts, glow, pods = structures.Parts(), MeshBuilder(), MeshBuilder()
    for x, y in grid.cells("LSUWMOB", window):
        ground = _ground_at(ctx, x + 0.5, y, on_platforms=True)
        kind = grid.rows[y][x]
        if kind == "L":
            structures.add_tablet(parts, x + 0.5, ground, PROP_DEPTH, rng)
        elif kind == "O":
            structures.add_lookout(parts, x + 0.5, ground, PROP_DEPTH)
        elif kind == "B":
            minerals.add_pod(pods, Vector((x + 0.5, PROP_DEPTH + 1.0, ground + 1.6)), Vector((2.2, 1.6, 2.4)), rng)
            minerals.add_eggs(pods, Vector((x + 0.5, PROP_DEPTH, ground)), 7, 0.35, rng)
            _light(ctx, Vector((x + 0.5, -1.5, ground + 1.5)), 2.0)
        else:
            top = structures.add_pedestal(parts, x + 0.5, ground, PROP_DEPTH) if kind != "S" else \
                Vector((x + 0.5, PROP_DEPTH, ground))
            minerals.add_crystals(glow, top, 1.6 if kind == "S" else 0.8, 7 if kind == "S" else 4, rng)
            _light(ctx, top + Vector((0.0, -1.0, 0.8)), 1.5)
    structures.add_trapdoor(parts, grid.cells("D", window), 0.0)
    minerals.add_cracked_wall(pods, grid.cells("X", window), 0.0)
    for x, y in grid.cells("~", window):
        add_box(parts.get("water"), Vector((x, -0.7, -y - 1.0)), Vector((x + 1.0, 1.6, -y - 0.15)))
    brambles = MeshBuilder()
    flora.add_brambles(brambles, grid.cells("^", window), 0.0, rng)
    parts.build("Markers", ctx.collection, ctx.kit.built)
    for builder, name, material in ((glow, "Relics", ctx.kit.crystal), (pods, "Nest", ctx.kit.built["pod"]),
                                    (brambles, "Brambles", ctx.kit.brambles)):
        if not builder.is_empty:
            builder.build(name, ctx.collection, material, smooth=name != "Relics")


def _ground_at(ctx: Context, x: float, y: float, on_platforms: bool = False) -> float:
    """The Blender height of the ground (or, with on_platforms, a thin platform) under a grid point."""
    surface = ctx.grid.surface_below(x, y, include_platforms=on_platforms)
    return -(surface if surface is not None else ctx.view.height)


def _ground_under(ctx: Context, left: float, right: float, from_y: float) -> float:
    """The highest ground under a span (a house must not sink into a pit or a trapdoor shaft)."""
    xs = [left + 0.5, (left + right) / 2.0, right - 0.5] if right > left else [left]
    return max(_ground_at(ctx, x, from_y) for x in xs)


def _light(ctx: Context, position: Vector, strength: float) -> None:
    render.add_point_light(ctx.collection, position, ctx.style.accent, LIGHT_POWER * strength, 0.3)


def _landmarks(ctx: Context) -> None:
    rng = ctx.rng
    parts, trunks, crowns, hay = structures.Parts(), MeshBuilder(), MeshBuilder(), MeshBuilder()
    for landmark in ctx.style.landmarks:
        ground = _ground_under(ctx, landmark.left, landmark.right or landmark.left,
                               landmark.top or max(0.0, ctx.floor - LANDMARK_SEARCH))
        if landmark.kind == "house":
            structures.add_house(parts, landmark.left, landmark.right, ground, -landmark.top, BACK_DEPTH, rng)
        elif landmark.kind == "tower":
            structures.add_tower(parts, landmark.left, landmark.right, ground, -landmark.top, BACK_DEPTH)
        elif landmark.kind == "big_tree":
            flora.add_broadleaf(trunks, crowns, at(landmark.left, -ground, BACK_DEPTH), -ground + 2.0, 1.6, rng)
        elif landmark.kind == "haystack":
            flora.add_rock(hay, Vector((landmark.left, BACK_DEPTH, ground + 0.6)), Vector((2.2, 1.4, 1.8)), rng)
        elif landmark.kind == "fence":
            structures.add_fence(parts, landmark.left, landmark.right, ground, PROP_DEPTH, rng)
        elif landmark.kind == "shelves":
            structures.add_shelf(parts, landmark.left, ground, BACK_DEPTH, rng)
        elif landmark.kind == "lantern":
            light = structures.add_lantern(parts, landmark.left, ground, BACK_DEPTH - 1.0)
            _light(ctx, light + Vector((0.0, -1.0, 0.0)), 2.0)
    for obj in parts.build("Landmarks", ctx.collection, ctx.kit.built):
        obj[render.HAZE_OFFSET] = BACK_HAZE
    if not trunks.is_empty:
        trunks.build("BigTree", ctx.collection, ctx.kit.bark)[render.HAZE_OFFSET] = BACK_HAZE
        crowns.build("BigTreeCrown", ctx.collection, ctx.kit.leaves)[render.HAZE_OFFSET] = BACK_HAZE
    if not hay.is_empty:
        hay.build("Haystack", ctx.collection, ctx.kit.built["straw"])


def _props(ctx: Context) -> None:
    """Sparse decorations on the walkable tops: mushrooms and rocks, lanterns, crystals."""
    rng, family = ctx.rng, ctx.style.family
    tops = _ground_edges(ctx, True)
    rocks, glow, parts = MeshBuilder(), MeshBuilder(), structures.Parts()
    for index, edge in enumerate(tops[::7]):
        x, y = edge.point_at(0.5)
        base = at(x, y, PROP_DEPTH)
        if family == "forest" and ctx.style.has_mushrooms and index % 2 == 0:
            fungi = MeshBuilder()
            flora.add_mushrooms(fungi, base, rng.uniform(0.5, 0.85), rng.randint(5, 8), rng)
            fungi.build("Mushrooms", ctx.collection, ctx.kit.mushroom)["glow_color"] = ctx.style.accent[:3]
            _light(ctx, base + Vector((0.0, -0.9, 0.8)), 1.0)
        elif family == "cave" and index % 2 == 0:
            minerals.add_crystals(glow, base, rng.uniform(0.6, 1.1), 5, rng)
            _light(ctx, base + Vector((0.0, -0.9, 0.7)), 0.8)
        elif family in ("forest", "canopy", "open") and index % 3 == 1:
            flora.add_rock(rocks, base + Vector((0.0, 0.5, -0.15)), Vector((0.8, 0.5, 0.45)) * rng.uniform(0.7, 1.3),
                           rng)
        elif family == "open" and index % 3 == 2 and any(mark.kind == "house" for mark in ctx.style.landmarks):
            light = structures.add_lantern(parts, x, -y, BACK_DEPTH - 1.0)
            _light(ctx, light + Vector((0.0, -1.0, 0.0)), 0.8)
    if not rocks.is_empty:
        rocks.build("Rocks", ctx.collection, ctx.kit.rock)
    if not glow.is_empty:
        glow.build("EdgeCrystals", ctx.collection, ctx.kit.crystal, smooth=False)
    parts.build("Lanterns", ctx.collection, ctx.kit.built)


def build_front_grass(ctx: Context) -> None:
    """Sparse tall blades in front of the walkable edges, drawn over Rey's feet (outdoors only)."""
    if ctx.style.family not in ("forest", "open", "canopy"):
        return
    grass = MeshBuilder()
    flora.add_grass(grass, _ground_edges(ctx, True), GrassStyle((0.2, 0.55), (-1.15, -0.7), 5.0, 0.08, 0.45), ctx.rng)
    grass.build("FrontGrass", ctx.collection, ctx.kit.grass)


def build_foreground(ctx: Context) -> None:
    """Dark, blurred shapes hanging into the top of the screen, every so often."""
    rng, family = ctx.rng, ctx.style.family
    leaves, branches, rocks = MeshBuilder(), MeshBuilder(), MeshBuilder()
    for x in ctx.spread((26.0, 38.0), margin=0.0):
        if family in ("forest", "open", "canopy"):
            path = catmull_rom([at(x - 6.0, -0.8, -12.0), at(x - 1.5, 0.8, -12.0), at(x + 4.0, 3.0, -12.0)], 6)
            add_tube(branches, path, [0.26 * (1.0 - 0.8 * i / (len(path) - 1)) for i in range(len(path))], 8)
            for point in path[3::3]:
                flora.add_leaves(leaves, point, Vector((1.5, 1.0, 0.9)), 26, 0.75, rng)
        elif family == "cave":
            minerals.add_spike(rocks, at(x, -1.0, -12.0), rng.uniform(2.5, 4.5), rng.uniform(0.8, 1.3), rng)
    for builder, name in ((leaves, "ForegroundLeaves"), (branches, "ForegroundBranches"), (rocks, "ForegroundRocks")):
        if not builder.is_empty:
            builder.build(name, ctx.collection, ctx.kit.silhouette)
