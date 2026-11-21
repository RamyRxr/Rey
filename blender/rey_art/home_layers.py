"""Rey's Home (room 1) in the ink look: the layer list, the background and foreground layers,
and build_home(), which builds every layer (the gameplay layer is in home_stage.py).

Each background layer has its own points: one screen plus its share of the camera's travel
(layout.RoomView), so its contents are placed by eye. Colours go through the Home's scheme.
"""
from __future__ import annotations

import dataclasses
import math
import random

import bpy
from mathutils import Vector

from . import materials, render
from .geometry import MeshBuilder, add_tube
from .grid import RoomGrid
from .home_common import (BOTTOM, HUT_LOOK, LINE, LINE_FAR, MILL_LOOK, Home, Piece, add_masses, add_parts,
                          make_painter)
from .home_sprites import variants
from .home_stage import build_gameplay
from .layout import LayerSpec, RoomView
from .lines import height_at, spread, wavy_line
from .palette import hex_color
from .schemes import DEFAULT_SCHEME, recolor_hex
from .shapes import (add_clump, add_edge_line, add_frond, add_ground_line, add_ground_run, add_leaf_fan, add_leaf_mass,
                     add_sparkles, at)
from .trees import add_feather_spire, add_round_tree, add_willow
from .village_parts import Parts, add_fence, add_reeds, add_tall_hut, add_windmill_sails, add_windmill_tower

FRONT_DEPTH, BACK_DEPTH = -1.6, 2.0  # Where props stand in the gameplay layer (preview only).
SUN = (13.0, 14.6)                   # Low, just behind the far hills: its glow shows, its disc does not.
LEAF_SIZES = {"mid_far": 0.55, "mid": 0.42, "near": 0.34}  # Small leaves grow with distance (fewer, blurred).


def layer_specs(scheme: str = DEFAULT_SCHEME) -> tuple[LayerSpec, ...]:
    """The layers, back to front: hazier, paler and softer with distance, the foreground near black."""
    def c(code: str) -> tuple[float, float, float, float]:
        return hex_color(recolor_hex(code, scheme))

    return (
        LayerSpec("sky", 0.02, is_opaque=True, has_glow=True, resolution=0.5),
        LayerSpec("far", 0.15, haze=0.7, mist=0.25, fog_color=c("#A88458"), mist_color=c("#C9A26E"), blur=2.2,
                  resolution=0.5),
        LayerSpec("mid_far", 0.35, haze=0.52, mist=0.3, fog_color=c("#86664A"), mist_color=c("#B08A60"),
                  has_glow=True, blur=1.6),
        LayerSpec("mid", 0.6, haze=0.34, mist=0.3, fog_color=c("#5E4A38"), mist_color=c("#8E7052"), has_glow=True,
                  blur=0.9),
        LayerSpec("near", 0.85, haze=0.14, mist=0.2, fog_color=c("#33281F"), mist_color=c("#5A4634"), blur=0.3),
        LayerSpec("gameplay", 1.0, has_glow=True),
        LayerSpec("foreground", 1.25, blur=2.5, is_front=True, resolution=0.5),
    )


def build_home(scene: bpy.types.Scene, grid: RoomGrid, view: RoomView, rng: random.Random, is_preview: bool,
               scheme: str = DEFAULT_SCHEME) -> Home:
    """Builds every layer's collection in a colour scheme. In a preview the moving sprites are
    built in place too."""
    specs = {spec.name: spec for spec in layer_specs(scheme)}
    collections = {name: render.layer_collection(scene, name) for name in specs}
    home = Home(view, make_painter(scheme), collections, scheme)
    for name, layer in (("crown", "gameplay"), ("crown_front", "gameplay"), ("sails", "far")):
        home.collections[name] = collections[layer] if is_preview else render.layer_collection(scene, name)
    _build_sky(home)
    _build_far(home, specs["far"], rng)
    _build_mid_far(home, rng)
    _build_mid(home, rng)
    _build_near(home, rng)
    build_gameplay(home, grid, rng)
    _build_foreground(home, rng)
    if is_preview:
        _build_props_in_place(home)
    return home


def _build_sky(home: Home) -> None:
    width, height = home.view.extent(0.02)
    half_w, half_h = width / 2.0 + 1.0, height / 2.0 + 1.0
    plane = MeshBuilder()
    plane.add_face(*(plane.add_vertex(Vector(corner)) for corner in ((-half_w, 0, -half_h), (half_w, 0, -half_h),
                                                                     (half_w, 0, half_h), (-half_w, 0, half_h))))
    look = materials.SkyLook(half_h, ((0.0, home.col("#E0B06C")), (0.22, home.col("#C0925E")),
                                      (0.42, home.col("#8E6E52")), (0.62, home.col("#5C4C44")),
                                      (0.82, home.col("#33343A")), (1.0, home.col("#1C2128"))),
                             (SUN[0] - width / 2.0, height / 2.0 - SUN[1]), 7.5, home.col("#FFDCA0"), 0.0)
    sky = plane.build("Sky", home.collections["sky"], materials.sky("Sky", look))
    sky.location = (width / 2.0, 400.0, -height / 2.0)
    home.extras.light("sky", SUN, 9.0, 0.22, color=home.tint("#FFD08A"))


def _build_far(home: Home, spec: LayerSpec, rng: random.Random) -> None:
    width, _ = home.view.extent(0.15)
    collection = home.collections["far"]
    line = wavy_line(rng, 15.6, ((0.7, 0.18), (0.35, 0.47)), (-1.0, width + 1.0), 160,
                     lambda x: -1.6 * math.exp(-((x - 35.0) / 6.0) ** 2))
    hills = MeshBuilder()
    add_ground_line(hills, line, BOTTOM, 150.0)
    home.painter.add(hills, "FarHills", collection, "ground")
    trunks, crowns = MeshBuilder(), MeshBuilder()
    for x in spread(rng, (-1.0, width + 1.0), (1.2, 2.6), skip=((32.5, 37.5),)):
        add_feather_spire(trunks, crowns, x, height_at(line, x), 152.0, rng.uniform(3.0, 6.0), rng)
    home.painter.add(trunks, "FarTrunks", collection, "bark")
    home.painter.add(crowns, "FarCrowns", collection, "leaves", smooth=False, fix_normals=True)
    mill = Parts()
    hub = add_windmill_tower(mill, 35.0, height_at(line, 35.0), 148.0, 0.7)
    add_parts(home, mill, "Windmill", collection, MILL_LOOK, LINE_FAR)
    sails = MeshBuilder()
    add_windmill_sails(sails, at(*hub, 146.0) if home.collections["sails"] is collection else at(0.0, 0.0, 0.0), 0.7)
    home.painter.add(sails, "Sails", home.collections["sails"], "frame", LINE_FAR, smooth=False, fix_normals=True)
    reach = 5.0 * 0.7 + 1.0
    home.pieces.append(Piece(dataclasses.replace(spec, name="sails"), (-reach, -reach, reach, reach)))
    home.extras.props.append({"sprite": "sails", "layer": "far", "x": hub[0], "y": hub[1], "motion": "spin",
                              "speed": 0.35})
    for x in (29.0, 31.6, 39.6):
        huts = Parts()
        spots = add_tall_hut(huts, x, height_at(line, x) + 0.1, 151.0, 0.32, rng)
        add_parts(home, huts, f"FarHut{x:.0f}", collection, HUT_LOOK, LINE_FAR)
        home.extras.light("far", spots.windows[0], 0.5, 0.35)
    home.extras.emitters.append({"kind": "mist", "layer": "far", "rect": [0.0, 13.5, width, 2.5], "amount": 3,
                                 "color": home.tint("#F2D19E")})
    home.extras.flocks.append({"layer": "far", "y": 6.0, "every": 16.0, "count": 5})


def _build_mid_far(home: Home, rng: random.Random) -> None:
    width, _ = home.view.extent(0.35)
    collection = home.collections["mid_far"]
    line = wavy_line(rng, 16.5, ((0.35, 0.22), (0.15, 0.6)), (-1.0, width + 1.0), 160)
    ground = MeshBuilder()
    add_ground_line(ground, line, BOTTOM, 90.0)
    home.painter.add(ground, "MidFarGround", collection, "ground")
    trunks, needles, leaves, backing, specks = (MeshBuilder() for _ in range(5))
    spots: list[Vector] = []
    for x in spread(rng, (-1.0, 26.0), (1.1, 2.2)):
        if rng.random() < 0.7:
            add_feather_spire(trunks, needles, x, height_at(line, x), 92.0, rng.uniform(5.5, 9.0), rng)
        else:
            spots += add_round_tree(trunks, leaves, backing, x, height_at(line, x), 91.0, rng.uniform(5.0, 7.0), rng,
                                    LEAF_SIZES["mid_far"])
    add_sparkles(specks, spots, rng)
    home.painter.add(trunks, "MidFarTrunks", collection, "bark", LINE_FAR)
    home.painter.add(needles, "MidFarNeedles", collection, "leaves", LINE_FAR, smooth=False, fix_normals=True)
    add_masses(home, "MidFarCrowns", collection, leaves, backing, specks, 0.0)
    for x, size in ((30.0, 0.55), (34.5, 0.5), (41.0, 0.58)):
        huts = Parts()
        hut_spots = add_tall_hut(huts, x, height_at(line, x) + 0.1, 92.0, size, rng)
        add_parts(home, huts, f"MidFarHut{x:.0f}", collection, HUT_LOOK, LINE_FAR)
        for window in hut_spots.windows:
            home.extras.light("mid_far", window, 0.9, 0.4)
    tower = Parts()
    _add_watchtower(tower, 45.0, height_at(line, 45.0), 93.0)
    add_parts(home, tower, "Watchtower", collection, HUT_LOOK, LINE_FAR)
    home.extras.light("mid_far", (45.0, height_at(line, 45.0) - 8.6), 1.0, 0.45)
    for x, angle, width_end in ((3.0, 52.0, 4.0), (9.5, 56.0, 5.6), (16.5, 60.0, 4.4), (24.0, 63.0, 3.2)):
        home.extras.beams.append({"layer": "mid_far", "x": x, "y": -2.0, "angle": angle, "length": 28.0,
                                  "width": width_end, "energy": 0.16, "color": home.tint("#FFE2A8")})


def _add_watchtower(parts: Parts, x: float, ground_y: float, depth: float) -> None:
    """Four tall legs with a small hut on top: the Village Square's lookout, seen from afar."""
    legs = parts.get("frame")
    for offset in (-1.1, -0.4, 0.4, 1.1):
        add_tube(legs, [at(x + offset * 1.3, ground_y + 0.3, depth), at(x + offset * 0.7, ground_y - 7.0, depth)],
                 [0.14, 0.11], 6)
    add_tall_hut(parts, x, ground_y - 7.0, depth, 0.36, random.Random("watchtower"))


def _build_mid(home: Home, rng: random.Random) -> None:
    width, _ = home.view.extent(0.6)
    collection = home.collections["mid"]
    line = wavy_line(rng, 17.3, ((0.25, 0.25), (0.1, 0.7)), (13.0, width + 1.0), 120)
    ground, bank, water = MeshBuilder(), MeshBuilder(), MeshBuilder()
    add_ground_line(ground, line, BOTTOM, 45.0)
    add_ground_run(bank, (-1.0, 13.2), 18.1, BOTTOM, 45.5, rng)
    add_edge_line(water, [(x, 17.55) for x in (-1.0, 13.4)], 45.2, 0.45)
    home.painter.add(ground, "MidGround", collection, "ground")
    home.painter.add(bank, "MidBank", collection, "bed")
    home.painter.add(water, "MidWater", collection, "water_band")
    trunk, stems, heads, fronds = MeshBuilder(), MeshBuilder(), MeshBuilder(), MeshBuilder()
    for anchor in add_willow(trunk, 3.0, 17.6, 47.0, 8.0, rng)[::2]:
        add_frond(fronds, anchor, rng.uniform(1.4, 2.8), rng)
    for x in (1.5, 5.5, 9.5, 12.5):
        add_reeds(stems, heads, at(x, 17.6, 44.0), 6, (1.4, 2.4), rng)
    home.painter.add(fronds, "MidFronds", collection, "frond")
    home.painter.add(trunk, "MidWillow", collection, "bark", LINE_FAR)
    home.painter.add(stems, "MidReeds", collection, "reed")
    home.painter.add(heads, "MidReedHeads", collection, "reed_head")
    trunks, leaves, backing, specks, fence = (MeshBuilder() for _ in range(5))
    spots: list[Vector] = []
    for x in (22.0, 30.5, 45.0):
        spots += add_round_tree(trunks, leaves, backing, x, height_at(line, x), 47.0, rng.uniform(6.0, 8.0), rng,
                                LEAF_SIZES["mid"])
    for x in spread(rng, (15.0, width), (2.5, 4.5)):
        size = rng.uniform(1.0, 1.5)
        spots += add_leaf_mass(leaves, backing, at(x, height_at(line, x) - size * 0.5, 44.0), (size * 1.2, size * 0.8),
                               rng, LEAF_SIZES["mid"])
    add_sparkles(specks, spots, rng)
    add_fence(fence, height_at(line, 36.0), (33.0, 42.0), 44.5, rng)
    home.painter.add(trunks, "MidTrunks", collection, "bark", LINE_FAR)
    home.painter.add(fence, "MidFence", collection, "frame", LINE_FAR)
    add_masses(home, "MidCrowns", collection, leaves, backing, specks)
    home.extras.emitters.append({"kind": "mist", "layer": "mid", "rect": [0.0, 15.6, width, 2.4], "amount": 4,
                                 "color": home.tint("#F2D19E")})


def _build_near(home: Home, rng: random.Random) -> None:
    width, _ = home.view.extent(0.85)
    collection = home.collections["near"]
    ground = MeshBuilder()
    add_ground_run(ground, (13.5, width + 1.0), 17.85, BOTTOM, 20.0, rng)
    home.painter.add(ground, "NearGround", collection, "ground")
    trunks, leaves, backing, specks, blades = (MeshBuilder() for _ in range(5))
    spots: list[Vector] = []
    for x in (16.0, 19.5, 31.0, 43.5, 52.0):
        size = rng.uniform(1.4, 2.0)
        spots += add_leaf_mass(leaves, backing, at(x, 17.9 - size * 0.55, 21.0), (size * 1.25, size * 0.85), rng,
                               LEAF_SIZES["near"])
    for x in (33.5, 50.5):
        spots += add_round_tree(trunks, leaves, backing, x, 17.9, 22.0, rng.uniform(5.0, 6.5), rng, LEAF_SIZES["near"])
    for x in spread(rng, (14.0, width), (1.4, 2.6)):
        add_clump(blades, at(x, 17.95, 19.5), 7, (0.8, 1.6), 0.15, 0.5, rng)
    add_sparkles(specks, spots, rng)
    stems, heads = MeshBuilder(), MeshBuilder()
    for x in (2.0, 6.0, 10.5):
        add_reeds(stems, heads, at(x, 19.2, 19.0), 7, (2.4, 3.6), rng)
    for name, builder, look, line in (("NearTrunks", trunks, "bark", LINE), ("NearBlades", blades, "grass", 0.0),
                                      ("NearReeds", stems, "reed", 0.0), ("NearReedHeads", heads, "reed_head", 0.0)):
        home.painter.add(builder, name, collection, look, line)
    add_masses(home, "NearCrowns", collection, leaves, backing, specks)
    home.extras.emitters.append({"kind": "mist", "layer": "near", "rect": [0.0, 16.4, width, 2.0], "amount": 3,
                                 "color": home.tint("#F2D19E")})


def _build_props_in_place(home: Home) -> None:
    """For a preview: builds each placed sprite right where it goes (no flipping or scaling)."""
    found = variants()
    for prop in home.extras.props:
        variant = found.get(str(prop["sprite"]))
        if variant is None:
            continue
        depth = FRONT_DEPTH if prop.get("front") else BACK_DEPTH
        variant.build(home.painter, home.collections["gameplay"], at(float(prop["x"]), float(prop["y"]), depth),
                      random.Random(variant.name))


def _build_foreground(home: Home, rng: random.Random) -> None:
    width, _ = home.view.extent(1.25)
    collection = home.collections["foreground"]
    shade, blades = MeshBuilder(), MeshBuilder()
    for x, y, radius in ((0.5, 22.6, 2.6), (3.2, 23.2, 2.0), (width - 0.5, 22.4, 2.4), (width - 3.0, 23.3, 1.8)):
        add_leaf_fan(shade, at(x, y, -30.0), radius, rng, 12)
    for x in (1.5, 5.0, 7.0, width - 5.5, width - 2.0):
        add_clump(blades, at(x, 23.4, -31.0), 9, (1.6, 3.2), 0.22, 0.8, rng)
    for x in spread(rng, (-0.5, 10.0), (0.8, 1.4)):
        add_frond(blades, at(x, -0.4, -31.0), rng.uniform(2.0, 4.0), rng)
    for x, y, radius in ((width - 6.0, -0.6, 2.0), (width - 2.5, 0.2, 2.4)):
        add_leaf_fan(shade, at(x, y, -30.0), radius, rng, 12)
    home.painter.add(shade, "ForeShade", collection, "shade")
    home.painter.add(blades, "ForeBlades", collection, "shade_blades")
