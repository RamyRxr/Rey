"""Builds one test screen of the Deep Elderwood in Blender and renders it as parallax layers.

Run it from the project folder (it takes a few minutes):
    blender -b --factory-startup --python blender/build_deep_elderwood_test.py
Options go after "--":
    --only LAYER     render only this layer; the others keep their last render
    --samples N      render samples (default 48; fewer is faster but noisier)
    --save-blend P   also save the Blender scene, to open it in Blender

The layers and layers.json go to assets/art/deep_elderwood/test/, and a quick preview to
blender/build/preview.png. scenes/tools/art_test.tscn shows the layers in Godot.
"""
from __future__ import annotations

import argparse
import json
import logging
import math
import random
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import flora, materials, palette, preview, render  # noqa: E402
from rey_art.flora import Branch, GrassStyle, TreeShape  # noqa: E402
from rey_art.geometry import MeshBuilder, add_box, add_prism, add_tube, catmull_rom  # noqa: E402
from rey_art.grid import RoomGrid, Window, load_room  # noqa: E402
from rey_art.layout import LayerSpec, ScreenView  # noqa: E402
from rey_art.terrain import TerrainStyle, build_terrain  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
ROOMS = PROJECT / "docs" / "maps" / "rooms"
OUT_DIR = PROJECT / "assets" / "art" / "deep_elderwood" / "test"
PREVIEW = PROJECT / "blender" / "build" / "preview.png"
ROOM_KEY = "deep_elderwood"
# The "deep" spot of docs/visual: the camera on tile (27.5, 34.75), held up by the room's floor.
SCREEN = Window(7.5, 23.5, 47.5, 46.0)
MARGIN_PX = (192, 96)
SEED = "deep-elderwood-1"
DEFAULT_SAMPLES = 48
MIST_FLOOR_Z = -43.0
MIST_HEIGHT = 7.0
TRUNK_X = 46.6          # The big trunk that holds both branch platforms.
GROUND_TRUNK_Z = -40.0  # Where that trunk meets the ground (the top of the right bump).

FOG_FAR = palette.mix(palette.PALE_HAZE, palette.SPIRIT_CYAN, 0.12)
FOG_MID_FAR = palette.mix(palette.FAR_HAZE, palette.TEAL_MID, 0.25)
FOG_MID = palette.mix(palette.FAR_HAZE, palette.TEAL_MID, 0.55)
FOG_NEAR = palette.mix(palette.TEAL_SHADOW, palette.FAR_HAZE, 0.3)
# The low mist takes "a touch of spore pink" (docs/visual_plan.md, Deep Elderwood mood).
MIST_FAR = palette.mix(palette.MIST, palette.SPORE_PINK, 0.3)
MIST_MID = palette.mix(palette.PALE_HAZE, palette.SPORE_PINK, 0.25)
PLATFORM_TRUNK_HAZE = 0.15  # Pushes the platforms' trunk back a little, so the path reads first.
# Light shafts: a thin slab of fog lit by a light that travels almost flat to the screen, so the
# shadows of the hidden canopy stay sharp through the whole slab.
SHAFT_DIRECTION = Vector((-0.5, -0.1, -0.86))
SHAFT_DEPTH = (40.0, 52.0)  # Y range of the shaft fog.
SHAFT_COLOR = palette.mix(palette.MOONLIGHT, palette.PALE_CYAN, 0.5)
SHAFT_DENSITY = 0.03
SHAFT_STRENGTH = 14.0
CANOPY_Z = (-20.0, -19.7)  # Thin, so slanted light still gets through its gaps.
SKY_DEPTH = 600.0          # Y of the sky plane, behind everything.
MID_GROUND_STEPS = 80      # Points along the mid layer's rolling ground line.

LAYERS = (
    LayerSpec("sky", 0.02, is_opaque=True, has_glow=True, blur=1.0),
    LayerSpec("far", 0.15, haze=0.74, mist=0.25, fog_color=FOG_FAR, mist_color=MIST_FAR, painterly=7.0,
              blur=4.0),
    LayerSpec("mid_far", 0.35, haze=0.5, mist=0.35, fog_color=FOG_MID_FAR, mist_color=MIST_FAR, painterly=7.0,
              blur=1.5),
    LayerSpec("light_shafts", 0.45, is_additive=True, blur=4.0, volume_depth=SHAFT_DEPTH),
    LayerSpec("mid", 0.6, haze=0.3, mist=0.35, fog_color=FOG_MID, mist_color=MIST_MID, has_glow=True,
              painterly=5.0),
    LayerSpec("near", 0.85, haze=0.1, mist=0.2, fog_color=FOG_NEAR, mist_color=MIST_MID, has_glow=True,
              painterly=4.0),
    LayerSpec("gameplay_back", 1.0, haze=0.12, fog_color=FOG_NEAR, painterly=3.0),
    LayerSpec("gameplay", 1.0, fog_color=FOG_NEAR, has_glow=True, painterly=3.0),
    LayerSpec("front_grass", 1.0, painterly=2.0, is_front=True),
    LayerSpec("foreground", 1.3, blur=6.0, is_front=True),
)


@dataclass(frozen=True)
class Kit:
    """The materials the layer builders share."""

    bark: bpy.types.Material
    earth: bpy.types.Material
    rock: bpy.types.Material
    mushroom: bpy.types.Material
    grass: bpy.types.Material
    fern: bpy.types.Material
    moss: bpy.types.Material
    glow_moss: bpy.types.Material
    needles: bpy.types.Material
    leaves: bpy.types.Material
    silhouette: bpy.types.Material
    motes: bpy.types.Material


@dataclass(frozen=True)
class Context:
    """Everything a layer builder needs."""

    collection: bpy.types.Collection
    kit: Kit
    view: ScreenView
    grid: RoomGrid
    rng: random.Random

    def reach(self, scroll: float) -> Window:
        return self.view.reach(scroll)


def make_kit() -> Kit:
    foliage = materials.FoliageLook
    return Kit(
        bark=materials.bark(),
        earth=materials.earth(),
        rock=materials.rock(),
        mushroom=materials.mushroom(),
        grass=materials.foliage("Grass", foliage(palette.TEAL_SHADOW, palette.SAGE,
                                                 palette.scaled(palette.SPIRIT_CYAN, 0.6))),
        fern=materials.foliage("Fern", foliage(palette.DEEP_NIGHT, palette.MOSS_TEAL)),
        moss=materials.foliage("Moss", foliage(palette.DEEP_NIGHT, palette.MOSS_TEAL, translucency=0.5)),
        glow_moss=materials.foliage("GlowMoss", foliage(palette.TEAL_SHADOW, palette.SAGE,
                                                        palette.scaled(palette.SPIRIT_CYAN, 0.5), 0.5)),
        needles=materials.foliage("Needles", foliage(palette.ABYSS, palette.TEAL_SHADOW, translucency=0.2)),
        leaves=materials.foliage("Leaves", foliage(palette.ABYSS, palette.DEEP_NIGHT, translucency=0.3)),
        silhouette=materials.silhouette(palette.ABYSS),
        motes=materials.glow_dots(palette.FIREFLY_GOLD, 3.0),
    )


def add_lights(scene: bpy.types.Scene) -> None:
    """Moonlight from behind the trees (upper right), a cool rim from behind-left, a soft fill.

    Directions are where the light travels; -Y is toward the camera, so the first two light the
    scene from behind and outline every shape.
    """
    lights = render.lights_collection(scene)
    render.add_sun(lights, "Moon", Vector((-0.45, -0.5, -0.74)), palette.MOONLIGHT, 5.0, 0.08)
    render.add_sun(lights, "Rim", Vector((0.65, -0.65, -0.35)), palette.mix(palette.SPIRIT_CYAN,
                                                                        palette.MOONLIGHT, 0.5), 2.5, 0.1)
    render.add_sun(lights, "Fill", Vector((0.3, 0.8, -0.5)), palette.mix(palette.FAR_HAZE,
                                                                      palette.SHADOW_BLUE, 0.5), 0.8, 0.3)


def ground_z(grid: RoomGrid, x: float, from_y: float = 0.0) -> float:
    """The Blender height of the walkable ground below a point of the grid."""
    surface = grid.surface_below(x, from_y)
    if surface is None:
        raise ValueError(f"No ground below x={x} in {grid.key}")
    return -surface


def build_sky(ctx: Context) -> None:
    """A plane with the night sky material, a little bigger than the sky layer."""
    reach = ctx.reach(0.02).grown(1.0, 1.0)
    half_width, half_height = reach.width / 2.0, reach.height / 2.0
    plane = MeshBuilder()
    corners = [(-half_width, -half_height), (half_width, -half_height), (half_width, half_height),
               (-half_width, half_height)]
    plane.add_face(*(plane.add_vertex(Vector((x, 0.0, z))) for x, z in corners))
    look = materials.SkyLook(half_height, (half_width * 0.55, half_height * 0.5), 9.0)
    sky = plane.build("Sky", ctx.collection, materials.sky(look))
    sky.location = Vector((reach.center[0], SKY_DEPTH, -reach.center[1]))


def build_far(ctx: Context) -> None:
    """Very distant firs and a few giant trunks, almost lost in the haze."""
    reach, rng = ctx.reach(0.15), ctx.rng
    firs, trunks = MeshBuilder(), MeshBuilder()
    x = reach.left - 2.0
    while x < reach.right + 2.0:
        base = Vector((x, rng.uniform(150.0, 190.0), -reach.bottom - rng.uniform(0.5, 2.5)))
        flora.add_fir(firs, base, rng.uniform(11.0, 21.0), rng.uniform(3.0, 5.5), rng)
        x += rng.uniform(1.6, 3.0)
    for x in (10.5, 24.0, 33.0, 44.0):
        shape = TreeShape(height=36.0, radius=rng.uniform(0.55, 0.85), lean=rng.uniform(-1.0, 1.0), roots=2)
        flora.add_tree(trunks, Vector((x + rng.uniform(-1.5, 1.5), 140.0, -reach.bottom - 1.0)), shape, rng)
    firs.build("FarFirs", ctx.collection, ctx.kit.needles)
    trunks.build("FarTrunks", ctx.collection, ctx.kit.bark)


def build_mid_far(ctx: Context) -> None:
    """Giant trunks with long hanging moss, fading into the mist."""
    rng = ctx.rng
    trunks, moss = MeshBuilder(), MeshBuilder()
    for x in (9.0, 18.0, 28.5, 37.0, 46.0):
        side = rng.choice((-1.0, 1.0))
        shape = TreeShape(height=40.0, radius=rng.uniform(1.3, 2.2), lean=rng.uniform(-2.0, 2.0), wander=0.6,
                          flare=1.2, roots=6, root_reach=2.8,
                          branches=(Branch(rng.uniform(0.5, 0.62), side, rng.uniform(6.0, 9.0), 0.22),
                                    Branch(rng.uniform(0.66, 0.75), -side, rng.uniform(4.0, 6.0), 0.4, 0.25)))
        base = Vector((x + rng.uniform(-1.5, 1.5), rng.uniform(90.0, 110.0), MIST_FLOOR_Z - 0.5))
        for branch in flora.add_tree(trunks, base, shape, rng):
            flora.add_strands(moss, branch[5::4], (2.0, 5.0), 0.12, rng, clump=4)
    trunks.build("MidFarTrunks", ctx.collection, ctx.kit.bark)
    moss.build("MidFarMoss", ctx.collection, ctx.kit.moss)


def build_light_shafts(ctx: Context) -> None:
    """Moonlight shafts: fog lit through gaps in a hidden canopy above the screen."""
    rng, reach = ctx.rng, ctx.reach(0.45).grown(4.0, 4.0)
    fog, canopy = MeshBuilder(), MeshBuilder()
    near_y, far_y = SHAFT_DEPTH
    add_box(fog, Vector((reach.left, near_y, -reach.bottom)), Vector((reach.right, far_y, CANOPY_Z[0])))
    x = reach.left
    while x < reach.right + 20.0:  # The light slants left, so the canopy reaches past the right edge.
        width = rng.uniform(2.5, 7.0)
        add_box(canopy, Vector((x, near_y - 4.0, CANOPY_Z[0])), Vector((x + width, far_y + 4.0, CANOPY_Z[1])))
        x += width + rng.uniform(1.2, 3.2)
    fog.build("ShaftFog", ctx.collection, materials.light_shafts(SHAFT_COLOR, SHAFT_DENSITY), smooth=False)
    canopy.build("ShaftCanopy", ctx.collection, ctx.kit.silhouette, smooth=False).visible_camera = False
    render.add_sun(ctx.collection, "ShaftLight", SHAFT_DIRECTION, SHAFT_COLOR, SHAFT_STRENGTH, 0.03,
                   lights_volumes=True)


def _mid_ground_z(x: float) -> float:
    return -40.8 + 0.9 * math.sin(x * 0.21 + 1.3) + 0.45 * math.sin(x * 0.53)


def build_mid(ctx: Context) -> None:
    """A rolling forest floor with twisted trees, ferns and glowing fungi."""
    reach, rng = ctx.reach(0.6), ctx.rng
    ground, trees, ferns, fungi, moss = (MeshBuilder() for _ in range(5))
    steps = MID_GROUND_STEPS
    xs = [reach.left - 1.0 + (reach.width + 2.0) * i / steps for i in range(steps + 1)]
    outline = tuple((x, -_mid_ground_z(x)) for x in xs) + ((xs[-1], 52.0), (xs[0], 52.0))
    add_prism(ground, tuple(reversed(outline)), 40.0, 46.0)
    for x in (8.5, 15.5, 23.0, 31.0, 38.5, 45.5):
        x += rng.uniform(-1.5, 1.5)
        shape = TreeShape(height=30.0, radius=rng.uniform(0.55, 1.0), lean=rng.uniform(-1.5, 1.5), wander=0.7,
                          roots=4, branches=(Branch(rng.uniform(0.3, 0.45), -1.0, rng.uniform(3.0, 5.0), 0.3),
                                             Branch(rng.uniform(0.5, 0.65), 1.0, rng.uniform(3.0, 5.5), 0.15)))
        for branch in flora.add_tree(trees, Vector((x, 43.0, _mid_ground_z(x) - 0.3)), shape, rng):
            flora.add_strands(moss, branch[4::4], (0.8, 2.4), 0.07, rng, clump=4)
    for x in (10.0, 13.0, 19.5, 26.0, 29.0, 35.0, 41.0, 47.0):
        flora.add_fern(ferns, Vector((x, 41.0, _mid_ground_z(x) - 0.1)), rng.uniform(0.9, 1.5), rng)
    for x in (12.0, 27.5, 43.0):
        flora.add_mushrooms(fungi, Vector((x, 40.5, _mid_ground_z(x))), 0.45, 6, rng)
        render.add_point_light(ctx.collection, Vector((x, 39.5, _mid_ground_z(x) + 0.7)), palette.SPIRIT_CYAN,
                               60.0, 0.3)
    fireflies = MeshBuilder()
    flora.add_motes(fireflies, Vector((reach.left, 38.0, -40.0)), Vector((reach.right, 39.0, -27.0)), 10, 0.05, rng)
    fireflies.build("MidFireflies", ctx.collection, ctx.kit.motes)
    ground.build("MidGround", ctx.collection, ctx.kit.earth, smooth=False)
    trees.build("MidTrees", ctx.collection, ctx.kit.bark)
    ferns.build("MidFerns", ctx.collection, ctx.kit.fern)
    moss.build("MidMoss", ctx.collection, ctx.kit.moss)
    fungi.build("MidFungi", ctx.collection, ctx.kit.mushroom)["glow_color"] = palette.SPIRIT_CYAN[:3]


def build_near(ctx: Context) -> None:
    """A massive dark trunk framing the left side, and vines hanging from the canopy."""
    rng = ctx.rng
    trunk, moss, vines, pods = (MeshBuilder() for _ in range(4))
    shape = TreeShape(height=34.0, radius=2.1, lean=0.8, roots=5, root_reach=2.6, sides=20,
                      branches=(Branch(0.42, 1.0, 5.5, 0.35, 0.4),))
    for branch in flora.add_tree(trunk, Vector((9.0, 22.0, -41.5)), shape, rng):
        flora.add_strands(moss, branch[4::3], (0.8, 2.4), 0.08, rng, clump=4)
    for x in (20.5, 33.5, 40.0):
        anchors = [Vector((x + rng.uniform(-0.8, 0.8), 18.0, -21.0)) for _ in range(3)]
        flora.add_strands(vines, anchors, (2.5, 4.8), 0.07, rng)
        for anchor in anchors:
            low = anchor - Vector((0.6, 0.5, 4.6))
            flora.add_motes(pods, low, low + Vector((1.2, 0.2, 1.4)), 2, 0.06, rng)
    flora.add_motes(pods, Vector((9.0, 16.0, -39.5)), Vector((46.0, 17.0, -27.0)), 14, 0.055, rng)
    trunk.build("NearTrunk", ctx.collection, ctx.kit.bark)
    moss.build("NearMoss", ctx.collection, ctx.kit.moss)
    vines.build("NearVines", ctx.collection, ctx.kit.moss)
    pods.build("NearPods", ctx.collection, ctx.kit.motes)


def build_gameplay_back(ctx: Context) -> None:
    """Ferns just behind the walkable edges."""
    rng = ctx.rng
    ferns = MeshBuilder()
    for x in (13.0, 19.5, 24.6, 29.2, 34.4, 39.0):
        base = Vector((x, 2.2, ground_z(ctx.grid, x, 30.0) - 0.05))
        flora.add_fern(ferns, base, rng.uniform(1.0, 1.5), rng, 7)
    ferns.build("BackFerns", ctx.collection, ctx.kit.fern)


def build_gameplay(ctx: Context) -> None:
    """The ground itself, the trunk with its branch platforms, and the props that sit on them."""
    rng, grid, reach = ctx.rng, ctx.grid, ctx.reach(1.0)
    build_terrain(grid, reach.grown(2.0, 2.0), ctx.collection, ctx.kit.earth, TerrainStyle())
    grass, lip = MeshBuilder(), MeshBuilder()
    edges = grid.top_edges(reach)
    flora.add_grass(grass, edges, GrassStyle((0.15, 0.45), (-0.5, 1.1), 30.0, 0.07), rng)
    flora.add_grass(lip, edges, GrassStyle((0.05, 0.16), (-0.75, -0.45), 40.0, 0.06, 0.6), rng)
    under = [Vector((edge.point_at(rng.random())[0], 0.0, -edge.start[1] + 0.05))
             for edge in grid.bottom_edges(reach) for _ in range(2)]
    roots = MeshBuilder()
    flora.add_strands(roots, under, (0.4, 2.0), 0.06, rng, clump=3)
    grass.build("Grass", ctx.collection, ctx.kit.grass)
    lip.build("MossLip", ctx.collection, ctx.kit.glow_moss)
    roots.build("HangingRoots", ctx.collection, ctx.kit.moss)
    _add_platforms(ctx)
    _add_props(ctx)


def _add_platforms(ctx: Context) -> None:
    """The trunk on the right bump, and a mossy branch along each thin-platform row."""
    rng, grid = ctx.rng, ctx.grid
    trunk, branches, tops, beards, leaves = (MeshBuilder() for _ in range(5))
    shape = TreeShape(height=30.0, radius=1.45, wander=0.2, flare=0.8, roots=4, root_reach=2.4, sides=18)
    flora.add_tree(trunk, Vector((TRUNK_X, 1.6, GROUND_TRUNK_Z)), shape, rng)
    for run in grid.platform_runs(ctx.reach(1.0)):
        is_left = run.end[0] <= TRUNK_X
        tip_x = run.start[0] - 0.4 if is_left else run.end[0] + 0.4
        trunk_x = TRUNK_X - 0.9 if is_left else TRUNK_X + 0.9
        flora.add_platform_branch(branches, trunk_x, tip_x, -run.start[1], 0.0, (0.62, 0.3), rng)
        _add_branch_tip(branches, leaves, Vector((tip_x, 0.0, -run.start[1] - 0.3)), -1.0 if is_left else 1.0,
                        rng)
        flora.add_grass(tops, [run], GrassStyle((0.08, 0.26), (-0.4, 0.4), 36.0, 0.06, 0.5), rng)
        underside = [Vector((run.start[0] + run.length * rng.random(), 0.1, -run.start[1] - 0.7))
                     for _ in range(round(run.length * 1.2))]
        flora.add_strands(beards, underside, (0.4, 1.6), 0.06, rng, clump=3)
    trunk_object = trunk.build("PlatformTrunk", ctx.collection, ctx.kit.bark)
    trunk_object[render.HAZE_OFFSET] = PLATFORM_TRUNK_HAZE
    branches.build("BranchPlatforms", ctx.collection, ctx.kit.bark)
    tops.build("BranchMoss", ctx.collection, ctx.kit.glow_moss)
    beards.build("BranchBeards", ctx.collection, ctx.kit.moss)
    leaves.build("BranchLeaves", ctx.collection, ctx.kit.fern)


def _add_branch_tip(twigs: MeshBuilder, leaves: MeshBuilder, tip: Vector, direction: float,
                    rng: random.Random) -> None:
    """Thin twigs and a clump of leaves past a platform's end, so the branch looks alive."""
    for lift in (0.45, -0.25):
        path = catmull_rom([tip, tip + Vector((direction * 0.8, 0.0, lift * 0.5)),
                            tip + Vector((direction * 1.6, 0.1, lift * 1.1))], 3)
        add_tube(twigs, path, [0.12 * (1.0 - 0.75 * i / (len(path) - 1)) for i in range(len(path))], 6)
    flora.add_leaves(leaves, tip + Vector((direction * 1.3, 0.0, 0.2)), Vector((0.6, 0.4, 0.4)), 18, 0.38, rng)


def _add_props(ctx: Context) -> None:
    """Mossy rocks and glowing mushrooms on the ground, each mushroom cluster with its own light."""
    rng, grid = ctx.rng, ctx.grid
    rocks = MeshBuilder()
    for x, size in ((12.6, Vector((0.9, 0.6, 0.5))), (21.6, Vector((0.7, 0.5, 0.45))),
                    (39.4, Vector((0.8, 0.5, 0.42))), (43.6, Vector((1.1, 0.7, 0.55)))):
        flora.add_rock(rocks, Vector((x, 0.9, ground_z(grid, x, 30.0) - size.z * 0.25)), size, rng)
    rocks.build("Rocks", ctx.collection, ctx.kit.rock)
    clusters = ((11.3, 0.7, 6, palette.SPIRIT_CYAN), (17.2, 0.5, 5, palette.SPIRIT_CYAN),
                (22.4, 0.8, 7, palette.SPIRIT_CYAN), (32.3, 0.65, 6, palette.SPORE_PINK),
                (44.2, 0.85, 8, palette.SPIRIT_CYAN))
    for index, (x, size, count, color) in enumerate(clusters):
        fungi = MeshBuilder()
        base = Vector((x, 0.3, ground_z(grid, x, 30.0)))
        flora.add_mushrooms(fungi, base, size, count, rng)
        cluster = fungi.build(f"Mushrooms{index}", ctx.collection, ctx.kit.mushroom)
        cluster["glow_color"] = color[:3]
        render.add_point_light(ctx.collection, base + Vector((0.0, -0.9, size * 1.1)), color, 90.0, 0.3)


def build_front_grass(ctx: Context) -> None:
    """Sparse tall blades in front of the walkable edges, drawn over Rey's feet."""
    grass = MeshBuilder()
    style = GrassStyle((0.2, 0.55), (-1.15, -0.7), 5.0, 0.08, 0.45)
    flora.add_grass(grass, ctx.grid.top_edges(ctx.reach(1.0)), style, ctx.rng)
    grass.build("FrontGrass", ctx.collection, ctx.kit.grass)


def build_foreground(ctx: Context) -> None:
    """Dark, blurred leaves hanging into the top corners, where they frame the bright mist."""
    rng = ctx.rng
    leaves, branches = MeshBuilder(), MeshBuilder()
    for controls in ((Vector((55.0, -12.0, -19.8)), Vector((49.5, -12.0, -21.8)), Vector((43.5, -12.0, -24.2))),
                     (Vector((1.0, -12.0, -20.0)), Vector((5.5, -12.0, -21.4)), Vector((11.0, -12.0, -23.4)))):
        path = catmull_rom(list(controls), 6)
        add_tube(branches, path, [0.26 * (1.0 - 0.8 * i / (len(path) - 1)) for i in range(len(path))], 8)
        for point in path[3::3]:
            flora.add_leaves(leaves, point, Vector((1.5, 1.0, 0.9)), 26, 0.75, rng)
    leaves.build("ForegroundLeaves", ctx.collection, ctx.kit.silhouette)
    branches.build("ForegroundBranches", ctx.collection, ctx.kit.silhouette)


BUILDERS: dict[str, Callable[[Context], None]] = {
    "sky": build_sky, "far": build_far, "mid_far": build_mid_far, "light_shafts": build_light_shafts,
    "mid": build_mid, "near": build_near,
    "gameplay_back": build_gameplay_back, "gameplay": build_gameplay, "front_grass": build_front_grass,
    "foreground": build_foreground,
}


def parse_options(argv: list[str]) -> argparse.Namespace:
    arguments = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser(prog="build_deep_elderwood_test.py")
    parser.add_argument("--only", choices=[spec.name for spec in LAYERS])
    parser.add_argument("--samples", type=int, default=DEFAULT_SAMPLES)
    parser.add_argument("--save-blend", type=Path)
    options = parser.parse_args(arguments)
    if options.samples < 1:
        parser.error("--samples must be at least 1")
    return options


def build_scene(samples: int, grid: RoomGrid, view: ScreenView) -> bpy.types.Scene:
    scene = render.reset_scene(samples)
    render.set_world(scene, palette.scaled(palette.DEEP_NIGHT, 1.8), 1.0)
    add_lights(scene)
    materials.set_mist(MIST_FLOOR_Z, MIST_HEIGHT)
    kit = make_kit()
    for spec in LAYERS:
        logging.info("Building %s", spec.name)
        collection = render.layer_collection(scene, spec.name)
        BUILDERS[spec.name](Context(collection, kit, view, grid, random.Random(f"{SEED}-{spec.name}")))
    return scene


def render_layers(scene: bpy.types.Scene, view: ScreenView, only: str | None) -> dict[str, object]:
    """Renders the layers and returns the manifest; with only, keeps the other layers' entries."""
    manifest_path = OUT_DIR / render.MANIFEST
    previous: dict[str, dict[str, object]] = {}
    if only is not None and manifest_path.is_file():
        layers = json.loads(manifest_path.read_text(encoding="utf-8"))["layers"]
        previous = {entry["name"]: entry for entry in layers}
    entries: list[dict[str, object]] = []
    for spec in LAYERS:
        if only is None or spec.name == only:
            logging.info("Rendering %s", spec.name)
            entries.append(render.render_layer(scene, spec, view, OUT_DIR))
        elif spec.name in previous:
            entries.append(_checked_entry(previous[spec.name], spec, view))
    render.write_manifest(OUT_DIR, ROOM_KEY, view, entries)
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def _checked_entry(entry: dict[str, object], spec: LayerSpec, view: ScreenView) -> dict[str, object]:
    """A layer kept from the last render, if it still fits the screen; --only can't fix it otherwise."""
    if entry.get("size") != list(view.size_px(spec.scroll)):
        raise ValueError(f"The {spec.name} layer was rendered for another screen or margin. "
                         "Render every layer (leave out --only).")
    return entry


def main(argv: list[str]) -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    options = parse_options(argv)
    grid = load_room(ROOMS, ROOM_KEY)
    view = ScreenView(SCREEN, *MARGIN_PX)
    scene = build_scene(options.samples, grid, view)
    if options.save_blend is not None:
        blend_path = options.save_blend.resolve()
        blend_path.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = render_layers(scene, view, options.only)
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    preview.write_preview(OUT_DIR, manifest, PREVIEW)
    logging.info("Done: %s and %s", OUT_DIR / render.MANIFEST, PREVIEW)
    return 0


if __name__ == "__main__":
    try:
        exit_code = main(sys.argv)
    except Exception:  # Blender would otherwise exit with 0 after a failed script.
        logging.exception("The build failed")
        exit_code = 1
    sys.exit(exit_code)
