"""Rey's Home's gameplay layer: the ground and its leafy edge, the river with its jetty, boat and
willow, Rey's hut and yard, the climbing tree with its crown, and the small details, plus where
the moving sprites, lights, smoke, water and animals go.

Points are room tiles (y down); at() turns them into Blender positions.
"""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from .geometry import MeshBuilder, add_tube
from .grid import RoomGrid, Window
from .home_common import (BOTTOM, HUT_LOOK, JETTY_LOOK, LAMP_LOOK, LINE, LINE_BIG, LINE_LEAF, TREE_LOOK,
                          WATER_BELOW_FLOOR, Box, Home, Piece, add_masses, add_parts)
from .layout import LayerSpec
from .lines import floor_runs, floor_tops, height_at, spread
from .shapes import (add_clump, add_edge_line, add_ground_run, add_leaf, add_leaf_fan, add_leaf_fringe, add_leaf_mass,
                     add_rock, add_side_line, add_sparkles, add_toadstools, at)
from .trees import TreeSpots, add_gnarled_tree, add_willow
from .village_parts import (Parts, add_barrel, add_boat, add_fence, add_firewood, add_jetty, add_lantern_pole,
                            add_signpost, add_tall_hut)

HUT_X, LANTERN_X, TREE_X, WILLOW_X, BOAT_X = 24.0, 28.8, 47.2, 0.8, 4.4
GARDEN = (32.6, 41.4)
RIVER_ROCK = (10.6, 19.45)
FRONT_DETAIL_DEPTH = -1.15        # Small things on the ground's edge, in front of the ground face.
FRONT_CROWN_MAX_Y = 9.2           # Leaf clumps drawn in front of the tree's branches stay above this.
CROWN_FILL_STEP = 1.9             # Spacing of the clumps that fill the inside of a crown, in tiles.
CROWN_LEAF = 0.28                 # Size of the crown's small leaves, in tiles.
SWING_X = 42.6
SIGN_X = 55.4
HANGS_MAX = 14                    # Moss and vines hanging from the climbing tree, at most.
FRONT_SHARE = 0.35                # Share of the filler clumps (not twig ends) also drawn in front.


def build_gameplay(home: Home, grid: RoomGrid, rng: random.Random) -> None:
    collection = home.collections["gameplay"]
    floor = _build_ground(home, grid, collection, rng)
    water = floor + WATER_BELOW_FLOOR
    _build_river(home, grid, collection, floor, water, rng)
    _build_hut_and_yard(home, collection, floor, rng)
    _build_tree(home, grid, collection, floor, rng)
    _build_details(home, collection, floor, rng)
    _build_east_rocks(home, collection, rng)
    _place_props(home, grid, floor, rng)


def _build_ground(home: Home, grid: RoomGrid, collection: bpy.types.Collection, rng: random.Random) -> float:
    """The ground faces from the grid's floor: a pale lip on the floor's top and on the bank's
    sun-facing side, and a fringe of small leaves with glowing specks along the edge. Returns the
    main floor's height."""
    tops = floor_tops(grid)
    tops = [top if top > 0.0 else next(t for t in tops if t > 0.0) for top in tops]  # Walls stand on the bed.
    floor_builder, bed_builder, lip, grass = MeshBuilder(), MeshBuilder(), MeshBuilder(), MeshBuilder()
    fringe, specks = MeshBuilder(), MeshBuilder()
    spots: list[Vector] = []
    floor = tops[-1]
    runs = floor_runs(tops)
    for index, (start, end, top) in enumerate(runs):
        is_bed = index + 1 < len(runs) and runs[index + 1][2] < top
        line = add_ground_run(bed_builder if is_bed else floor_builder, (float(start), float(end)), top, BOTTOM,
                              -1.0, rng)
        if is_bed:
            continue
        floor = top
        add_edge_line(lip, line, -1.04, 0.07)
        add_side_line(lip, float(start) + 0.07, (top, runs[index - 1][2] if index else top), -1.04, 0.07)
        spots += add_leaf_fringe(fringe, line, FRONT_DETAIL_DEPTH + 0.03, rng)
        for x in spread(rng, (start + 0.2, end - 0.1), (0.6, 1.1)):
            add_clump(grass, at(x, height_at(line, x) + 0.06, -1.2), 3, (0.2, 0.55), 0.08, 0.15, rng)
    add_sparkles(specks, spots, rng)
    home.painter.add(floor_builder, "Ground", collection, "ground")
    home.painter.add(bed_builder, "Riverbed", collection, "bed")
    home.painter.add(lip, "GroundLip", collection, "lip")
    home.painter.add(grass, "EdgeGrass", collection, "grass")
    home.painter.add(fringe, "GroundFringe", collection, "mass", LINE_LEAF, smooth=False, fix_normals=True)
    home.painter.add(specks, "GroundSpecks", collection, "sparkle")
    return floor


def _build_river(home: Home, grid: RoomGrid, collection: bpy.types.Collection, floor: float, water: float,
                 rng: random.Random) -> None:
    cells = grid.cells("~")
    left, right = min(x for x, _ in cells), max(x for x, _ in cells) + 1
    home.extras.water.append({"layer": "gameplay", "rect": [float(left), water, float(right - left), BOTTOM - water],
                              "color": home.tint("#DBB37A")})
    jetty = Parts()
    for run in grid.platform_runs(Window(0.0, 0.0, grid.width, grid.height)):
        if run.start[1] != floor:
            continue
        mooring = add_jetty(jetty, (run.start[0], run.end[0]), floor, floor + 2.0, 0.0, rng)
        home.extras.life.append({"kind": "bird", "x": mooring[0], "y": mooring[1]})
        home.extras.life.append({"kind": "frog", "x": run.start[0] + 0.6, "y": floor})
    add_parts(home, jetty, "Jetty", collection, JETTY_LOOK, LINE)
    boat, stones, trunk = MeshBuilder(), MeshBuilder(), MeshBuilder()
    add_boat(boat, BOAT_X, water - 0.25, 1.2, -0.14)
    add_rock(stones, at(*RIVER_ROCK, 0.6), Vector((0.95, 0.6, 1.0)), rng)
    for x in (3.0, 8.4, 12.8):
        add_rock(stones, at(x, floor + 1.9, 0.8), Vector((0.5, 0.4, 0.35)), rng)
    home.extras.life.append({"kind": "frog", "x": RIVER_ROCK[0], "y": RIVER_ROCK[1] - 1.0})
    anchors = add_willow(trunk, WILLOW_X, floor + 2.0, 3.0, 13.0, rng)
    home.painter.add(boat, "Boat", collection, "boat", LINE, smooth=False, fix_normals=True)
    home.painter.add(stones, "RiverStones", collection, "stone", LINE)
    home.painter.add(trunk, "Willow", collection, "bark", LINE_BIG)
    for index, anchor in enumerate(anchors):
        if anchor.x > 1.5:
            home.extras.props.append({"sprite": f"frond_{index % 4}", "layer": "gameplay", "front": index % 3 == 0,
                                      "x": round(anchor.x, 3), "y": round(-anchor.z, 3), "flip": index % 2 == 1,
                                      "scale": 1.0, "motion": "hang"})


def _build_hut_and_yard(home: Home, collection: bpy.types.Collection, floor: float, rng: random.Random) -> None:
    hut = Parts()
    spots = add_tall_hut(hut, HUT_X, floor + 0.12, 4.2, 1.0, rng)
    add_parts(home, hut, "Hut", collection, HUT_LOOK, LINE_BIG)
    home.extras.light("gameplay", spots.windows[0], 2.0, 0.6)
    home.extras.light("gameplay", spots.windows[1], 1.4, 0.45)
    home.extras.emitters.append({"kind": "smoke", "layer": "gameplay", "x": spots.chimney_top[0],
                                 "y": spots.chimney_top[1], "color": home.tint("#C7BCAC")})
    home.extras.life.append({"kind": "bird", "x": spots.perches[0][0], "y": spots.perches[0][1]})
    lamp = Parts()
    light = add_lantern_pole(lamp, LANTERN_X, floor, 2.0)
    add_parts(home, lamp, "Lantern", collection, LAMP_LOOK, LINE)
    home.extras.light("gameplay", light, 3.0, 0.8, flicker=0.2)
    yard, barrel, fence, garden = MeshBuilder(), MeshBuilder(), MeshBuilder(), MeshBuilder()
    add_firewood(yard, 20.4, floor, 2.4, rng)
    add_barrel(barrel, 18.9, floor, 2.8)
    perches = add_fence(fence, floor, GARDEN, 2.6, rng)
    for x in (34.2, 36.0, 37.8, 39.6):
        add_leaf_fan(garden, at(x, floor - 0.1, 2.0), 0.8, rng, 9, (0.25, 2.89))
    home.painter.add(yard, "Firewood", collection, "frame", LINE)
    home.painter.add(barrel, "Barrel", collection, "barrel", LINE)
    home.painter.add(fence, "Fence", collection, "frame", LINE)
    home.painter.add(garden, "Cabbages", collection, "leaves", LINE, smooth=False, fix_normals=True)
    for perch in perches[1::2]:
        home.extras.life.append({"kind": "bird", "x": perch[0], "y": perch[1]})
    for x, y in ((35.0, floor - 2.4), (38.8, floor - 3.2), (36.6, floor - 1.6), (13.0, floor - 2.5)):
        home.extras.life.append({"kind": "butterfly", "x": x, "y": y})


def _build_tree(home: Home, grid: RoomGrid, collection: bpy.types.Collection, floor: float,
                rng: random.Random) -> None:
    """The climbing tree: its wood in the gameplay layer, its crown as two rustling sprites (behind
    and in front of its branches), moss and vines hanging from it, and the swing."""
    platforms = tuple((run.start[0], run.end[0], run.start[1])
                      for run in grid.platform_runs(Window(0.0, 0.0, grid.width, grid.height))
                      if run.start[1] < floor)
    parts = Parts()
    spots = add_gnarled_tree(parts, TREE_X, floor, 5.0, 12.5, platforms, rng, FRONT_DETAIL_DEPTH)
    add_parts(home, parts, "Tree", collection, TREE_LOOK, LINE_BIG)
    back, front = _build_crown(home, spots, platforms, rng)
    home.extras.props.append({"sprite": "crown", "layer": "gameplay", "front": False, "behind": True, "x": 0.0,
                              "y": 0.0, "motion": "rustle"})
    hangs = sorted(spots.hangs, key=lambda point: point.x)[::max(1, len(spots.hangs) // HANGS_MAX)]
    for index, hang in enumerate(hangs[:HANGS_MAX]):
        sprite = f"vine_{index % 2}" if index % 3 == 0 else f"moss_{index % 3}"
        home.extras.props.append({"sprite": sprite, "layer": "gameplay", "front": False, "x": round(hang.x, 3),
                                  "y": round(-hang.z, 3), "flip": index % 2 == 1,
                                  "scale": round(rng.uniform(0.8, 1.15), 3), "motion": "hang"})
    low = min(platforms, key=lambda platform: -platform[2])
    home.extras.props.append({"sprite": "swing", "layer": "gameplay", "front": False, "x": SWING_X,
                              "y": low[2] + 0.4, "motion": "hang"})
    if front is not None:
        home.extras.props.append({"sprite": "crown_front", "layer": "gameplay", "front": False, "x": 0.0, "y": 0.0,
                                  "motion": "rustle"})
    home.extras.emitters.append({"kind": "leaves", "layer": "gameplay", "texture": "leaf",
                                 "rect": [back[0] + 2.0, back[1] + 3.0, back[2] - back[0] - 4.0, 5.0], "amount": 6})
    tip = max(platforms, key=lambda platform: platform[1])
    home.extras.life.append({"kind": "bird", "x": tip[1] - 0.4, "y": tip[2]})


def _build_crown(home: Home, spots: TreeSpots, platforms: tuple[tuple[float, float, float], ...],
                 rng: random.Random) -> tuple[Box, Box | None]:
    """Masses of small leaves on every twig, and between them so the crown reads as one mass. Some
    masses high in the crown go in front of the branches (lighter); the rest sit behind. Returns
    the boxes of the two crown sprites (the front one is None if it is empty)."""
    builders = {side: (MeshBuilder(), MeshBuilder(), MeshBuilder()) for side in ("back", "front")}
    clumps: dict[str, list[tuple[Vector, float]]] = {"back": [], "front": []}
    specks: dict[str, list[Vector]] = {"back": [], "front": []}
    twigs = {id(centre) for centre, _ in spots.clumps}  # Vectors aren't hashable; _fill_crown keeps these.
    for centre, size in _fill_crown(list(spots.clumps), rng):
        radius = size * 1.25
        behind = centre + Vector((0.0, 1.0, 0.0))
        leaves, backing, _ = builders["back"]
        specks["back"] += add_leaf_mass(leaves, backing, behind, (radius, radius * 0.8), rng, CROWN_LEAF)
        clumps["back"].append((behind, radius))
        is_twig = id(centre) in twigs
        if -centre.z < FRONT_CROWN_MAX_Y and not _covers_platform(centre, radius, platforms) and \
                (is_twig or rng.random() < FRONT_SHARE):
            ahead = centre - Vector((0.0, 1.6, 0.0))
            leaves, backing, _ = builders["front"]
            front_radius = radius * (0.85 if is_twig else 0.7)
            specks["front"] += add_leaf_mass(leaves, backing, ahead, (front_radius, front_radius * 0.8), rng,
                                             CROWN_LEAF, lift=0.15)
            clumps["front"].append((ahead, front_radius))
    boxes: dict[str, Box | None] = {"back": None, "front": None}
    for side, name in (("back", "crown"), ("front", "crown_front")):
        if not clumps[side]:
            continue
        leaves, backing, sparkles = builders[side]
        add_sparkles(sparkles, specks[side], rng)
        add_masses(home, name.title().replace("_", ""), home.collections[name], leaves, backing, sparkles)
        boxes[side] = _clumps_box(clumps[side])
        home.pieces.append(Piece(LayerSpec(name, 1.0), boxes[side]))
    back = boxes["back"]
    if back is None:
        raise ValueError("The climbing tree has no leaf clumps")
    return back, boxes["front"]


def _fill_crown(clumps: list[tuple[Vector, float]], rng: random.Random) -> list[tuple[Vector, float]]:
    """The twig clumps, plus clumps on a jittered grid inside the ellipse they span wherever no
    clump is near, so the crown reads as one full mass instead of a ring of clumps."""
    xs, zs = [centre.x for centre, _ in clumps], [centre.z for centre, _ in clumps]
    middle = Vector((sum(xs) / len(xs), sum(centre.y for centre, _ in clumps) / len(clumps), sum(zs) / len(zs)))
    reach = ((max(xs) - min(xs)) / 2.0 + 0.4, (max(zs) - min(zs)) / 2.0 + 0.4)
    filled = list(clumps)
    steps = (round(2.0 * reach[0] / CROWN_FILL_STEP), round(2.0 * reach[1] / CROWN_FILL_STEP))
    for column in range(steps[0] + 1):
        for row in range(steps[1] + 1):
            point = middle + Vector((-reach[0] + column * CROWN_FILL_STEP + rng.uniform(-0.4, 0.4),
                                     rng.uniform(-0.5, 0.5), -reach[1] + row * CROWN_FILL_STEP + rng.uniform(-0.4, 0.4)))
            inside = ((point.x - middle.x) / reach[0]) ** 2 + ((point.z - middle.z) / reach[1]) ** 2 <= 1.0
            if inside and all((point - centre).length > CROWN_FILL_STEP * 0.8 for centre, _ in filled):
                filled.append((point, rng.uniform(0.9, 1.4)))
    return filled


def _covers_platform(centre: Vector, radius: float, platforms: tuple[tuple[float, float, float], ...]) -> bool:
    """Whether a clump would hide part of a platform or the space just above it."""
    return any(left - radius < centre.x < right + radius and top - radius * 1.2 < -centre.z < top + 1.0
               for left, right, top in platforms)


def _clumps_box(clumps: list[tuple[Vector, float]]) -> Box:
    """The box round leaf clumps (layer tiles), with room for their leaves and outlines."""
    margin = 1.4
    return (min(c.x - r for c, r in clumps) - margin, min(-c.z - r for c, r in clumps) - margin,
            max(c.x + r for c, r in clumps) + margin, max(-c.z + r for c, r in clumps) + margin)


def _build_details(home: Home, collection: bpy.types.Collection, floor: float, rng: random.Random) -> None:
    """Small things that reward a closer look: a signpost by the way east, mushrooms by the roots,
    the hut and the bank, and fallen leaves under the climbing tree."""
    post, boards, stems, caps, leaves = MeshBuilder(), MeshBuilder(), MeshBuilder(), MeshBuilder(), MeshBuilder()
    add_signpost(post, boards, SIGN_X, floor, 2.5)
    for x, count in ((44.4, 4), (50.1, 3), (19.9, 3), (15.3, 2), (31.6, 2)):
        add_toadstools(stems, caps, at(x, floor + 0.12, FRONT_DETAIL_DEPTH), count, rng)
    for _ in range(9):
        x = TREE_X + rng.uniform(-5.5, 5.5)
        add_leaf(leaves, at(x, floor + 0.02, FRONT_DETAIL_DEPTH - 0.02),
                 rng.choice((0.0, math.pi)) + rng.uniform(-0.3, 0.3), rng.uniform(0.26, 0.36), 0.11, 0.0,
                 shade=rng.uniform(0.2, 1.0))
    home.painter.add(post, "SignPost", collection, "frame", LINE)
    home.painter.add(boards, "SignBoards", collection, "deck", LINE, smooth=False, fix_normals=True)
    home.painter.add(stems, "MushroomStems", collection, "fungus")
    home.painter.add(caps, "MushroomCaps", collection, "fungus", LINE * 0.6)
    home.painter.add(leaves, "FallenLeaves", collection, "leaves", LINE * 0.6, smooth=False, fix_normals=True)


def _build_east_rocks(home: Home, collection: bpy.types.Collection, rng: random.Random) -> None:
    """A rocky overhang above the way east to the village, with roots hanging under it."""
    rocks, roots = MeshBuilder(), MeshBuilder()
    for y in (12.0, 9.6, 7.2, 4.8, 2.4, 0.0):
        add_rock(rocks, at(59.4 + rng.uniform(-0.3, 0.3), y, 1.5), Vector((1.6, 1.2, 1.4)) * rng.uniform(0.9, 1.15),
                 rng)
    for x in (57.6, 58.4, 59.3):
        top = at(x, 12.8, 0.8)
        add_tube(roots, [top, top + Vector((0.15, 0.0, -0.9)), top + Vector((-0.1, 0.0, -1.8 - rng.random()))],
                 [0.09, 0.06, 0.03], 5)
    home.painter.add(rocks, "EastRocks", collection, "rock", LINE_BIG)
    home.painter.add(roots, "EastRoots", collection, "bark", LINE)
    for index, x in enumerate((57.9, 58.9)):
        home.extras.props.append({"sprite": f"frond_{index}", "layer": "gameplay", "front": False, "x": x,
                                  "y": 13.0, "flip": index == 1, "scale": 0.8, "motion": "hang"})


def _place_props(home: Home, grid: RoomGrid, floor: float, rng: random.Random) -> None:
    """Grass tufts along the floor, reeds in and by the river, flowers in the garden, and the
    glowing spores drifting over it all."""
    props = home.extras.props
    for x in spread(rng, (14.6, grid.width - 0.4), (0.8, 1.5), skip=((22.3, 25.6), (45.8, 48.6))):
        props.append({"sprite": f"tuft_{rng.randrange(5)}", "layer": "gameplay", "front": rng.random() < 0.45,
                      "x": round(x, 3), "y": floor + 0.05, "flip": rng.random() < 0.5,
                      "scale": round(rng.uniform(0.8, 1.25), 3), "motion": "sway"})
    for x, base, scale, front in ((2.6, floor + 2.0, 1.35, False), (3.4, floor + 2.0, 1.25, True),
                                  (12.6, floor + 2.0, 1.35, False), (13.3, floor + 2.0, 1.3, True),
                                  (14.7, floor + 0.05, 1.0, True), (15.6, floor + 0.05, 0.9, False)):
        props.append({"sprite": f"reeds_{rng.randrange(3)}", "layer": "gameplay", "front": front, "x": x, "y": base,
                      "flip": rng.random() < 0.5, "scale": scale, "motion": "sway"})
    for x in (33.4, 35.1, 36.9, 38.7, 40.5):
        props.append({"sprite": f"flower_{rng.randrange(2)}", "layer": "gameplay", "front": False, "x": x,
                      "y": floor + 0.05, "flip": rng.random() < 0.5, "scale": round(rng.uniform(0.9, 1.15), 3),
                      "motion": "sway"})
    for amount, size in ((70, (0.015, 0.03)), (14, (0.04, 0.07))):
        home.extras.emitters.append({"kind": "motes", "layer": "gameplay", "rect": [0.0, 6.0, float(grid.width), 11.5],
                                     "amount": amount, "size": list(size), "color": home.tint("#FFE2A8")})
