"""What every layer builder shares: a place's materials, the build context, and the layer list.

Layer-local coordinates are tiles with y pointing down, starting at the layer image's top-left
(see layout.RoomView). Blender positions use to_blender(): x, depth, -y.
"""
from __future__ import annotations

import random
import statistics
from dataclasses import dataclass

import bpy
from mathutils import Vector

from . import materials, palette, surfaces
from .grid import RoomGrid, Window
from .layout import LayerSpec, RoomView
from .materials import FoliageLook
from .places import PlaceStyle

SHAFT_DEPTH = (40.0, 52.0)     # Y range of the light shafts' fog.
PROFILE_SMOOTHING = 3          # The floor profile is averaged over this many columns on each side.
HALF = 0.5                     # Render resolution of soft layers (drawn at double size in Godot).
WINDOW_LIGHT = 0.9             # Brightness of lit windows (lanterns and runes use 3).
MIST_HEIGHT = 7.0              # How high the low mist reaches above a layer's floor line, in tiles.


@dataclass(frozen=True)
class Kit:
    """One place's materials, made once and shared by all its layers."""

    ground: bpy.types.Material
    overhead: bpy.types.Material
    bark: bpy.types.Material
    rock: bpy.types.Material
    mushroom: bpy.types.Material
    grass: bpy.types.Material
    fern: bpy.types.Material
    moss: bpy.types.Material
    glow_moss: bpy.types.Material
    leaves: bpy.types.Material
    silhouette: bpy.types.Material
    motes: bpy.types.Material
    accent_light: bpy.types.Material
    crystal: bpy.types.Material
    brambles: bpy.types.Material
    built: dict[str, bpy.types.Material]  # Materials of built things, by Parts role.


def make_kit(style: PlaceStyle) -> Kit:
    leaves = surfaces.canopy("Leaves", style.leaves)
    ground = _terrain_material("Ground", style, style.ground_kind, leaves)
    stone = surfaces.stone("Stone", style.stone) if style.stone else materials.rock("Stone", style.ground)
    glow = materials.light_surface("Glow", style.accent, 3.0)
    return Kit(
        ground=ground,
        overhead=ground if style.overhead_kind == style.ground_kind else
        _terrain_material("Overhead", style, style.overhead_kind, leaves),
        bark=materials.bark("Bark", style.bark),
        rock=materials.rock("Rock", style.ground),
        mushroom=materials.mushroom(),
        grass=materials.foliage("Grass", style.grass),
        fern=materials.foliage("Fern", style.fern),
        moss=materials.foliage("Moss", FoliageLook(style.moss.base, style.moss.tip, translucency=0.5)),
        glow_moss=materials.foliage("GlowMoss", FoliageLook(style.grass.base, style.grass.tip,
                                                            palette.scaled(style.accent, 0.5), 0.5)),
        leaves=leaves,
        silhouette=materials.silhouette("Silhouette", palette.scaled(style.ground.deep, 0.6)),
        motes=materials.light_surface("Motes", style.fireflies or style.accent, 3.0),
        accent_light=glow,
        crystal=surfaces.crystal("Crystal", style.accent, 2.2),
        brambles=materials.foliage("Brambles", FoliageLook(style.bark.darkest, palette.hex_color("#A8303A"),
                                                           translucency=0.2)),
        built=_built_materials(style, stone, glow),
    )


def _terrain_material(name: str, style: PlaceStyle, kind: str, leaves: bpy.types.Material) -> bpy.types.Material:
    if kind == "canopy":
        return leaves
    if kind == "stone" and style.stone is not None:
        return surfaces.stone(name, style.stone)
    return materials.ground(name, style.ground)


def _built_materials(style: PlaceStyle, stone: bpy.types.Material,
                     glow: bpy.types.Material) -> dict[str, bpy.types.Material]:
    wood = surfaces.wood("Wood", surfaces.WoodLook(palette.hex_color("#1E140E"), palette.hex_color("#3A2A1E"),
                                                   palette.hex_color("#5A4430")))
    return {
        "wood": wood,
        "beams": surfaces.wood("Beams", surfaces.WoodLook(palette.hex_color("#120C08"),
                                                          palette.hex_color("#241A12"),
                                                          palette.hex_color("#36281C"))),
        "walls": surfaces.plaster("Plaster", palette.hex_color("#8A7A68"), palette.hex_color("#3A3028")),
        "roof": surfaces.roof("Roof", palette.hex_color("#2A1E22"), palette.hex_color("#5A3A34")),
        "glow": glow,
        # Lit windows: a warm glow, much dimmer than lanterns, so they read as windows, not lamps.
        "windows": materials.light_surface("Windows", palette.mix(style.accent, palette.hex_color("#FF9A5A"), 0.4),
                                           WINDOW_LIGHT),
        "stone": stone,
        "straw": surfaces.wood("Straw", surfaces.WoodLook(palette.hex_color("#6A5020"), palette.hex_color("#B08A40"),
                                                          palette.hex_color("#E0C070"))),
        "sails": materials.foliage("Cloth", FoliageLook(palette.hex_color("#8A7A60"),
                                                        palette.hex_color("#C8B898"), translucency=0.6)),
        "water": surfaces.water("Water", palette.scaled(style.ground.band, 0.6), palette.mix(
            style.fog.mist, palette.PALE_CYAN, 0.3)),
        "pod": materials.ground("Pod", materials.GroundLook(
            style.ground.deep, style.ground.body, style.ground.streak, style.ground.lighter, style.ground.band,
            style.ground.top_low, style.ground.top_high, palette.scaled(style.accent, 2.5))),
    }


@dataclass(frozen=True)
class Context:
    """Everything a layer builder needs."""

    collection: bpy.types.Collection
    kit: Kit
    style: PlaceStyle
    view: RoomView
    grid: RoomGrid
    spec: LayerSpec
    rng: random.Random
    floor: float           # The room's main floor height (room y, tiles).
    floor_points: tuple[tuple[float, float], ...]  # The floor profile, in this layer's coordinates.

    def reach(self) -> Window:
        return self.view.reach(self.spec.scroll)

    def to_layer(self, x: float, y: float) -> tuple[float, float]:
        return self.view.to_layer((x, y), self.spec.scroll)

    def floor_line(self) -> float:
        """The main floor's height in this layer (layer y, tiles)."""
        return self.to_layer(self.view.width / 2.0, self.floor)[1]

    def floor_at(self, x: float) -> float:
        """The floor's height under a layer x, following the room's own floor (layer y, tiles)."""
        points = self.floor_points
        if x <= points[0][0]:
            return points[0][1]
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            if x <= x1:
                return y0 if x1 <= x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return points[-1][1]

    def spread(self, spacing: tuple[float, float], margin: float = 2.0) -> list[float]:
        """Layer x positions across the whole layer, a random spacing apart."""
        reach = self.reach()
        positions: list[float] = []
        x = reach.left - margin + self.rng.uniform(0.0, spacing[1])
        while x < reach.right + margin:
            positions.append(x)
            x += self.rng.uniform(*spacing)
        return positions


def floor_level(grid: RoomGrid) -> float:
    """The room's main floor: the median, over columns, of the lowest walkable surface."""
    lows: list[float] = []
    for x in range(grid.width):
        tops = [y for y in range(grid.height) if grid.is_ground(x, y) and not grid.is_ground(x, y - 1)]
        if tops:
            lows.append(float(max(tops)))
    return statistics.median(lows) if lows else float(grid.height)


def floor_profile(grid: RoomGrid) -> tuple[float, ...]:
    """The main floor's height in each column (room y): the lowest walkable surface, smoothed,
    with gaps (holes, walls) filled from their neighbours."""
    lows: list[float | None] = []
    for x in range(grid.width):
        tops = [y for y in range(grid.height)
                if grid.is_ground(x, y) and not grid.is_ground(x, y - 1) and not grid.is_overhead(x, y)]
        lows.append(float(max(tops)) if tops else None)
    known = [(x, y) for x, y in enumerate(lows) if y is not None]
    if not known:
        return tuple(float(grid.height) for _ in lows)
    filled = [y if y is not None else min(known, key=lambda point: abs(point[0] - x))[1] for x, y in enumerate(lows)]
    smoothed: list[float] = []
    for x in range(len(filled)):
        window = filled[max(0, x - PROFILE_SMOOTHING):x + PROFILE_SMOOTHING + 1]
        smoothed.append(sum(window) / len(window))
    return tuple(smoothed)


def layer_floor(view: RoomView, profile: tuple[float, ...], scroll: float) -> tuple[tuple[float, float], ...]:
    """The floor profile seen in a layer that scrolls at scroll."""
    return tuple(view.to_layer((x + 0.5, y), scroll) for x, y in enumerate(profile))


def at(x: float, y: float, depth: float) -> Vector:
    """A layer point (tiles, y down) at a depth, as a Blender position."""
    return Vector((x, depth, -y))


def layer_specs(style: PlaceStyle) -> tuple[LayerSpec, ...]:
    """The layer stack of docs/visual_plan.md, section 4, in this place's fog colours."""
    fog = style.fog
    specs = [
        LayerSpec("sky", 0.02, is_opaque=True, has_glow=True, resolution=HALF),
        LayerSpec("far", 0.15, haze=0.74, mist=0.25, fog_color=fog.far, mist_color=fog.mist, painterly=4.0, blur=2.0,
                  resolution=HALF),
        LayerSpec("mid_far", 0.35, haze=0.5, mist=0.35, fog_color=fog.mid_far, mist_color=fog.mist, painterly=7.0,
                  blur=1.5),
        LayerSpec("mid", 0.6, haze=0.3, mist=0.35, fog_color=fog.mid, mist_color=fog.mist_near, has_glow=True,
                  painterly=5.0),
        LayerSpec("near", 0.85, haze=0.1, mist=0.2, fog_color=fog.near, mist_color=fog.mist_near, has_glow=True,
                  painterly=4.0),
        LayerSpec("gameplay", 1.0, fog_color=fog.near, has_glow=True, painterly=3.0),
        LayerSpec("front_grass", 1.0, painterly=2.0, is_front=True),
        LayerSpec("foreground", 1.25, blur=3.0, is_front=True, resolution=HALF),
    ]
    if style.shafts is not None:
        specs.insert(3, LayerSpec("light_shafts", 0.45, is_additive=True, blur=4.0, volume_depth=SHAFT_DEPTH))
    return tuple(specs)
