"""Materials for built things and special places: carved stone, leafy canopy masses, wood,
plaster, roofs, crystals, water, and the backdrop wall of caves and halls.

They all end in materials.finish(), so the layers' haze and the glow pass work on them too.
"""
from __future__ import annotations

from dataclasses import dataclass

import bpy

from . import palette
from .materials import Graph, Socket, bump, finish, moss_on_top, new_material, principled
from .palette import Color

BRICK_WIDTH = 1.0       # In tiles: one stone block is 48 x 24 px.
BRICK_HEIGHT = 0.5
MORTAR_SIZE = 0.03
LEAF_SCALE = 2.4        # Leaf clumps per tile in a canopy mass.


def _depth_shade(g: Graph, floor: float) -> Socket:
    """1 at a walkable lip (or an underside), down to floor deep inside the mass."""
    return g.remap(g.attribute("surface_depth").outputs["Fac"], 0.5, 4.0, 1.0, floor)


def _wall_coordinates(g: Graph) -> Socket:
    """Object coordinates turned so a texture's 2D plane lies on the walls we see (x and z)."""
    split = g.node("ShaderNodeSeparateXYZ", {"Vector": g.node("ShaderNodeTexCoord").outputs["Object"]})
    return g.node("ShaderNodeCombineXYZ", {"X": split.outputs["X"], "Y": split.outputs["Z"],
                                           "Z": split.outputs["Y"]}).outputs["Vector"]


@dataclass(frozen=True)
class StoneLook:
    mortar: Color
    dark: Color
    light: Color
    moss: Color = palette.BLACK   # Moss on top; black for none.


def stone(name: str, look: StoneLook) -> bpy.types.Material:
    """Carved stone blocks, worn and uneven, darker deep inside a wall."""
    material, g = new_material(name)
    coordinates = _wall_coordinates(g)
    wear = g.noise(coordinates, 1.4, 4.0)
    bricks = g.node("ShaderNodeTexBrick", {"Vector": coordinates, "Color1": look.dark, "Color2": look.light,
                                           "Mortar": look.mortar, "Scale": 1.0, "Mortar Size": MORTAR_SIZE,
                                           "Brick Width": BRICK_WIDTH, "Row Height": BRICK_HEIGHT})
    color = g.mix(g.math("MULTIPLY", wear, 0.5), bricks.outputs["Color"], look.dark)
    color = g.mix(1.0, color, _depth_shade(g, 0.65), blend="MULTIPLY")
    if look.moss != palette.BLACK:
        color = moss_on_top(g, color, look.moss, 0.5, 0.9)
    normal = bump(g, g.math("SUBTRACT", 1.0, bricks.outputs["Fac"]), 0.6, 0.05)
    finish(g, principled(g, color, 0.9, normal))
    return material


@dataclass(frozen=True)
class MassLook:
    """A dense mass of leaves (or roots), from its shadowed inside to its lit clumps."""

    dark: Color
    mid: Color
    light: Color


def canopy(name: str, look: MassLook) -> bpy.types.Material:
    """A solid mass of leaf clumps: the leafy ceilings and walls of outdoor places."""
    material, g = new_material(name)
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": coordinates, "Scale": LEAF_SCALE}).outputs["Distance"]
    clumps = g.math("ADD", g.math("SUBTRACT", 1.0, cells), g.math("MULTIPLY", g.noise(coordinates, 0.8), 0.4))
    color = g.ramp(clumps, [(0.45, look.dark), (0.75, look.mid), (1.0, look.light)])
    color = g.mix(1.0, color, _depth_shade(g, 0.35), blend="MULTIPLY")
    bsdf = principled(g, color, 0.8, bump(g, g.math("SUBTRACT", 1.0, cells), 0.9, 0.12))
    translucent = g.node("ShaderNodeBsdfTranslucent", {"Color": color}).outputs[0]
    finish(g, g.node("ShaderNodeMixShader", {0: 0.25, 1: bsdf, 2: translucent}).outputs[0])
    return material


@dataclass(frozen=True)
class WoodLook:
    dark: Color
    mid: Color
    light: Color


def wood(name: str, look: WoodLook) -> bpy.types.Material:
    """Sawn wood: planks, posts, fences and beams, with a long grain."""
    material, g = new_material(name)
    grain = g.noise(g.stretched((0.2, 2.0, 2.0)), 3.0, 6.0, 0.6)
    color = g.ramp(grain, [(0.35, look.dark), (0.55, look.mid), (0.75, look.light)])
    finish(g, principled(g, color, 0.8, bump(g, grain, 0.4, 0.04)))
    return material


def plaster(name: str, color: Color, grime: Color) -> bpy.types.Material:
    """House walls: mottled plaster, grimier toward the ground."""
    material, g = new_material(name)
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    mottle = g.noise(coordinates, 1.8, 5.0)
    height = g.node("ShaderNodeSeparateXYZ", {"Vector": coordinates}).outputs["Z"]
    base = g.mix(g.math("MULTIPLY", mottle, 0.35), color, grime)
    base = g.mix(g.remap(height, 1.5, 0.0, 0.0, 0.6), base, grime)
    finish(g, principled(g, base, 0.95, bump(g, mottle, 0.2, 0.05)))
    return material


def roof(name: str, dark: Color, light: Color) -> bpy.types.Material:
    """Shingles or thatch: rows of bands with noise."""
    material, g = new_material(name)
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    rows = g.node("ShaderNodeTexWave", {"Vector": coordinates, "Scale": 1.6, "Distortion": 2.0},
                  wave_type="BANDS", bands_direction="Z").outputs["Fac"]
    shade = g.math("ADD", g.math("MULTIPLY", rows, 0.6), g.math("MULTIPLY", g.noise(coordinates, 3.0), 0.4))
    color = g.ramp(shade, [(0.3, dark), (0.8, light)])
    finish(g, principled(g, color, 0.9, bump(g, rows, 0.5, 0.05)))
    return material


def crystal(name: str, color: Color, strength: float) -> bpy.types.Material:
    """Glowing crystal: glassy faces, brightest where a face turns toward the camera."""
    material, g = new_material(name)
    normal = g.node("ShaderNodeNewGeometry").outputs["Normal"]
    facing = g.remap(g.node("ShaderNodeSeparateXYZ", {"Vector": normal}).outputs["Y"], 0.2, -0.9, 0.45, 1.0)
    glow = g.mix(1.0, palette.scaled(color, strength), facing, blend="MULTIPLY")
    bsdf = principled(g, palette.scaled(color, 0.35), 0.15)
    finish(g, bsdf, glow)
    return material


def water(name: str, deep: Color, surface: Color) -> bpy.types.Material:
    """Still water seen from the side: see-through and dark, with a light line along the top."""
    material, g = new_material(name)
    material.surface_render_method = "BLENDED"
    top = g.remap(g.normal_z(), 0.5, 0.95)
    color = g.mix(top, deep, surface)
    bsdf = g.node("ShaderNodeBsdfPrincipled", {"Base Color": color, "Roughness": 0.08, "Alpha": 0.8}).outputs[0]
    finish(g, bsdf, g.mix(top, palette.BLACK, palette.scaled(surface, 0.5)))
    return material


@dataclass(frozen=True)
class BackdropLook:
    """The far wall of a cave or hall, drawn as dim light (it needs no lamps)."""

    half_height: float
    low: Color                    # Colour near the bottom...
    high: Color                   # ...and the top.
    vein: Color                   # Lighter rock layers.
    glow: Color = palette.BLACK   # Distant glowing specks (fungi, crystals); black for none.


def backdrop(name: str, look: BackdropLook) -> bpy.types.Material:
    """Rock layers in a soft gradient, with distant specks of light."""
    material, g = new_material(name)
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    height = g.remap(g.node("ShaderNodeSeparateXYZ", {"Vector": coordinates}).outputs["Z"],
                     -look.half_height, look.half_height, interpolation="LINEAR")
    color = g.mix(height, look.low, look.high)
    strata = g.noise(g.stretched((0.08, 1.0, 0.6)), 1.0, 5.0)
    color = g.mix(g.remap(strata, 0.5, 0.75, 0.0, 0.6), color, look.vein)
    specks = g.node("ShaderNodeTexVoronoi", {"Vector": coordinates, "Scale": 0.6}).outputs["Distance"]
    glow = g.mix(g.remap(specks, 0.06, 0.0), palette.BLACK, look.glow)
    surface = g.node("ShaderNodeEmission", {"Color": g.mix(1.0, color, glow, blend="ADD")}).outputs[0]
    finish(g, surface, glow)
    return material
