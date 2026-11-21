"""The ink look: dark shapes lit from behind by a low sun, pale edges on the side facing it, and
drawn detail lines, with every layer fading into its haze.

Lighting is worked out in the shaders from each surface's normal, not from Blender lights: the
fill bands stay exact, with no shadow-map grain, and Godot could redo the same shading later.
Every material ends in materials.finish(), so render.render_layer() hazes it like the old layers.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Vector

from . import materials, palette, render
from .geometry import MeshBuilder
from .materials import Graph, finish, new_material
from .palette import Color, hex_color

Socket = bpy.types.NodeSocket
Pattern = Callable[[Graph], Socket]

TO_LIGHT = Vector((-0.75, 0.35, 0.55)).normalized()  # Toward the low sun: up, left, behind the scene.
TO_SUN_2D = Vector((-0.8, 0.0, 0.6)).normalized()    # The same in the screen plane, for edges.
INK = hex_color("#0A0A0C")
SUNLIT_EDGE = hex_color("#E2BE84")
GRAIN_SCALE = 0.45          # Size of the faint mottling in the fills (bigger is finer).
GRAIN_STRENGTH = 0.25
LINE_STRENGTH = 0.5
LEAF_SHADE_STRENGTH = 0.6   # How far a leaf's "shade" can lift it toward the lighter green.
GRAIN_STRETCH = (0.35, 3.2)  # Bark noise squeezed along the branch (first) and across it (second).
MOSS_SCALE = 1.3            # Size of the moss patches (bigger is smaller patches).
MOSS_UP = (0.35, 0.75)      # How much a surface must face up to start and to be fully mossy.
MASS_SUN_LIFT = 0.25        # How much facing the sun lightens a leaf in a mass (its shade does the rest).


@dataclass(frozen=True)
class Tone:
    """A material's colours: its fill away from and toward the sun, its drawn lines, its rim."""

    dark: Color
    lit: Color
    line: Color
    edge: Color = SUNLIT_EDGE


def ink(name: str, tone: Tone, lines: Pattern | None = None, rim: float = 0.85) -> bpy.types.Material:
    """A solid shape: a soft two-tone fill by how much it faces the sun, faint grain, drawn lines,
    and a thin rim of sunlight on its sun-facing outline."""
    material, g = new_material(name)
    color = g.mix(g.remap(_facing(g, TO_LIGHT), -0.1, 0.45), tone.dark, tone.lit)
    grain = g.noise(g.node("ShaderNodeTexCoord").outputs["Object"], GRAIN_SCALE, 3.0)
    color = g.mix(g.math("MULTIPLY", g.remap(grain, 0.45, 0.7), GRAIN_STRENGTH), color, palette.scaled(tone.dark, 0.6))
    if lines is not None:
        color = g.mix(g.math("MULTIPLY", lines(g), LINE_STRENGTH), color, tone.line)
    finish(g, g.node("ShaderNodeEmission", {"Color": _with_rim(g, color, tone.edge, rim)}).outputs[0])
    return material


def foliage(name: str, tone: Tone, lighter: Color, rim: float = 0.85) -> bpy.types.Material:
    """Leaves: a solid shape's shading, with each leaf's own "shade" (0..1, set per leaf) lifting it
    toward lighter, so a clump reads as many leaves instead of one dark blob."""
    material, g = new_material(name)
    color = g.mix(g.remap(_facing(g, TO_LIGHT), -0.1, 0.45), tone.dark, tone.lit)
    color = g.mix(g.math("MULTIPLY", g.attribute("shade").outputs["Fac"], LEAF_SHADE_STRENGTH), color, lighter)
    finish(g, g.node("ShaderNodeEmission", {"Color": _with_rim(g, color, tone.edge, rim)}).outputs[0])
    return material


def leaf_mass(name: str, dark: tuple[Color, Color, Color], bright: tuple[Color, Color, Color], edge: Color,
              rim: float = 0.6) -> bpy.types.Material:
    """Small leaves packed in masses: each leaf's "hue" (0, 0.5 or 1) picks one of three colours,
    and its "shade" (0 low in the mass to 1 on top) runs from that colour's dark to its bright
    version, with a little lift where it faces the sun."""
    material, g = new_material(name)
    hue = g.attribute("hue").outputs["Fac"]
    low = g.ramp(hue, [(0.0, dark[0]), (0.5, dark[1]), (1.0, dark[2])])
    high = g.ramp(hue, [(0.0, bright[0]), (0.5, bright[1]), (1.0, bright[2])])
    sunny = g.math("MULTIPLY", g.remap(_facing(g, TO_LIGHT), -0.2, 0.5), MASS_SUN_LIFT)
    amount = g.math("ADD", g.math("MULTIPLY", g.attribute("shade").outputs["Fac"], 1.0 - MASS_SUN_LIFT), sunny,
                    clamp=True)
    finish(g, g.node("ShaderNodeEmission", {"Color": _with_rim(g, g.mix(amount, low, high), edge, rim)}).outputs[0])
    return material


def bark(name: str, tone: Tone, moss_dark: Color, moss_lit: Color, rim: float = 0.85) -> bpy.types.Material:
    """Tree wood: a solid shape's shading, drawn lines running along each branch (its "grain"
    attribute is the branch's direction) and patches of moss where the wood faces up."""
    material, g = new_material(name)
    facing = g.remap(_facing(g, TO_LIGHT), -0.1, 0.45)
    color = g.mix(facing, tone.dark, tone.lit)
    color = g.mix(g.math("MULTIPLY", _grain_lines(g), LINE_STRENGTH), color, tone.line)
    normal = g.node("ShaderNodeNewGeometry").outputs["Normal"]
    up = g.node("ShaderNodeSeparateXYZ", {"Vector": normal}).outputs["Z"]
    patches = g.remap(g.noise(g.position(), MOSS_SCALE, 3.0), 0.42, 0.6)
    moss = g.math("MULTIPLY", g.remap(up, MOSS_UP[0], MOSS_UP[1]), patches)
    color = g.mix(moss, color, g.mix(facing, moss_dark, moss_lit))
    finish(g, g.node("ShaderNodeEmission", {"Color": _with_rim(g, color, tone.edge, rim)}).outputs[0])
    return material


def _with_rim(g: Graph, color: Socket, edge: Color, rim: float) -> Socket:
    """color with a thin rim of sunlight on the outline's sun-facing side."""
    if rim <= 0.0:
        return color
    facing = g.node("ShaderNodeLayerWeight", {"Blend": 0.5}).outputs["Facing"]
    amount = g.math("MULTIPLY", g.remap(facing, 0.72, 0.9), g.remap(_facing(g, TO_SUN_2D), 0.25, 0.6))
    return g.mix(g.math("MULTIPLY", amount, rim), color, edge)


def _grain_lines(g: Graph) -> Socket:
    """Long streaks along each branch: world x and z turned by the branch's "grain" angle, then
    noise stretched along that direction."""
    position = g.node("ShaderNodeSeparateXYZ", {"Vector": g.position()})
    angle = g.attribute("grain").outputs["Fac"]
    cos, sin = g.math("COSINE", angle), g.math("SINE", angle)
    x, y, z = position.outputs["X"], position.outputs["Y"], position.outputs["Z"]
    along = g.math("ADD", g.math("MULTIPLY", x, cos), g.math("MULTIPLY", z, sin))
    across = g.math("SUBTRACT", g.math("MULTIPLY", z, cos), g.math("MULTIPLY", x, sin))
    stretched = g.node("ShaderNodeCombineXYZ", {"X": g.math("MULTIPLY", along, GRAIN_STRETCH[0]),
                                                "Y": g.math("MULTIPLY", across, GRAIN_STRETCH[1]),
                                                "Z": g.math("MULTIPLY", y, GRAIN_STRETCH[1])}).outputs[0]
    return g.remap(g.noise(stretched, 1.6, 3.0), 0.56, 0.64)


def _facing(g: Graph, direction: Vector) -> Socket:
    normal = g.node("ShaderNodeNewGeometry").outputs["Normal"]
    return g.node("ShaderNodeVectorMath", {0: normal, 1: tuple(direction)}, operation="DOT_PRODUCT").outputs["Value"]


def edge_material(name: str = "InkEdge", edge: Color = SUNLIT_EDGE) -> bpy.types.Material:
    """The outline shell around shapes: ink all round, sunlit on the side facing the sun.

    The shell's normals are flipped, so its sun side is where they point away from the sun.
    """
    material, g = new_material(name)
    material.use_backface_culling = True
    color = g.mix(g.remap(_facing(g, -TO_SUN_2D), 0.3, 0.65), INK, edge)
    finish(g, g.node("ShaderNodeEmission", {"Color": color}).outputs[0])
    return material


def flat(name: str, color: Color) -> bpy.types.Material:
    """One colour, no light (silhouettes, ink strokes)."""
    material, g = new_material(name)
    finish(g, g.node("ShaderNodeEmission", {"Color": color}).outputs[0])
    return material


def ground(name: str, stops: tuple[tuple[float, Color], ...], depth: float = 5.0) -> bpy.types.Material:
    """A ground face: its "below" attribute (distance under the surface) runs through stops, from
    the lit lip at the top to near black depth tiles down, with faint strata."""
    material, g = new_material(name)
    below = g.attribute("below").outputs["Fac"]
    color = g.ramp(g.remap(below, 0.0, depth, interpolation="LINEAR"), list(stops))
    strata = g.noise(g.stretched((0.3, 1.0, 1.6)), 0.8, 3.0)
    color = g.mix(g.math("MULTIPLY", g.remap(strata, 0.5, 0.72), 0.35), color, INK)
    finish(g, g.node("ShaderNodeEmission", {"Color": color}).outputs[0])
    return material


def blades(name: str, base: Color, tip: Color) -> bpy.types.Material:
    """Grass, reeds and leaves: dark at the base, catching the light toward the tip."""
    material, g = new_material(name)
    tip_amount = g.math("POWER", g.attribute("tip").outputs["Fac"], 1.8)
    finish(g, g.node("ShaderNodeEmission", {"Color": g.mix(tip_amount, base, tip)}).outputs[0])
    return material


def window_light(name: str, color: Color, strength: float) -> bpy.types.Material:
    """A lit window or lantern glass: bright, and in the glow pass so Godot blooms it."""
    return materials.light_surface(name, color, strength)


# --- Detail lines ------------------------------------------------------------------------------

def _band_edge(g: Graph, value: Socket, count: float) -> Socket:
    """1 near each whole step of value * count (a thin line between boards or tiers), else 0."""
    step = g.math("FRACT", g.math("MULTIPLY", value, count))
    return g.remap(g.math("ABSOLUTE", g.math("SUBTRACT", step, 0.5)), 0.42, 0.47)


def plank_lines(count: float) -> Pattern:
    """Upright boards round a turned shape (its "around" attribute)."""
    return lambda g: _band_edge(g, g.attribute("around").outputs["Fac"], count)


def tier_lines(count: float, waves: float) -> Pattern:
    """Rows of shingles or thatch up a turned shape, wavy round it."""
    def pattern(g: Graph) -> Socket:
        around = g.attribute("around").outputs["Fac"]
        wobble = g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", around, math.tau * waves)), 0.03)
        return _band_edge(g, g.math("ADD", g.attribute("along").outputs["Fac"], wobble), count)
    return pattern


def board_lines(spacing: float, axis: str = "X") -> Pattern:
    """Straight boards across the world axis (a door's planks, a jetty's deck)."""
    def pattern(g: Graph) -> Socket:
        value = g.node("ShaderNodeSeparateXYZ", {"Vector": g.position()}).outputs[axis]
        return _band_edge(g, value, 1.0 / spacing)
    return pattern


# --- Turning builders into objects -------------------------------------------------------------

def recalc_normals(obj: bpy.types.Object) -> None:
    """Points every face outward (for pieces built from flat faces in no fixed order)."""
    mesh = bmesh.new()
    try:
        mesh.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(mesh, faces=list(mesh.faces))
        mesh.to_mesh(obj.data)
    finally:
        mesh.free()


@dataclass
class Painter:
    """Turns builders into objects in a layer's collection, with a material and an ink outline."""

    edge: bpy.types.Material
    looks: dict[str, bpy.types.Material]
    edge_for: dict[str, bpy.types.Material] = field(default_factory=dict)  # Other outlines, by look.

    def add(self, builder: MeshBuilder, name: str, collection: bpy.types.Collection, look: str,
            outline: float = 0.0, smooth: bool = True, fix_normals: bool = False,
            haze_offset: float = 0.0) -> bpy.types.Object | None:
        """outline is the ink shell's thickness in tiles (0 for none); haze_offset pushes the object
        further into (or out of) its layer's haze."""
        if builder.is_empty:
            return None
        if look not in self.looks:
            raise KeyError(f"No material called {look}")
        obj = builder.build(name, collection, self.looks[look], smooth=smooth)
        if fix_normals:
            recalc_normals(obj)
        if outline > 0.0:
            add_outline(obj, self.edge_for.get(look, self.edge), outline)
        if haze_offset:
            obj[render.HAZE_OFFSET] = haze_offset
        return obj


def add_outline(obj: bpy.types.Object, edge: bpy.types.Material, thickness: float) -> None:
    """An inverted hull: a slightly bigger inside-out copy that only shows round the outline."""
    obj.data.materials.append(edge)
    hull = obj.modifiers.new("Outline", "SOLIDIFY")
    hull.thickness = thickness
    hull.offset = 1.0
    hull.use_flip_normals = True
    hull.use_rim = False
    hull.use_even_offset = True
    hull.material_offset = len(obj.data.materials) - 1
