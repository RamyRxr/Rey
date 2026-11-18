"""Stylised node materials for the painted layers.

Every material ends in the shared "ReyFinish" group, which adds two things:
- Haze: the object's "haze" and "mist" custom properties blend it toward its "fog_color",
  more near the ground (atmospheric depth, set per layer by render.py).
- Glow pass: when the group's GlowPass value is 1, only the glowing parts are drawn, as light
  on black. Godot adds that image on top of the layer so its glow (bloom) picks it up.
"""
from __future__ import annotations

from dataclasses import dataclass

import bpy

from . import palette
from .palette import Color

FINISH_GROUP = "ReyFinish"
GLOW_PASS_NODE = "GlowPass"
MIST_FLOOR_NODE = "MistFloor"
MIST_HEIGHT_NODE = "MistHeight"
NO_MIST_FLOOR = -1.0e6  # A mist floor so far down that no mist shows until set_mist() is called.

# Socket indices of ShaderNodeMix when data_type is "RGBA" (its sockets share names).
_MIX_FACTOR = 0
_MIX_COLOR_A = 6
_MIX_COLOR_B = 7
_MIX_COLOR_RESULT = 2

Socket = bpy.types.NodeSocket
Inputs = dict[str | int, object]


class Graph:
    """A thin helper for building node trees in a few readable lines."""

    def __init__(self, tree: bpy.types.NodeTree) -> None:
        self.tree = tree

    def node(self, type_name: str, inputs: Inputs | None = None, **properties: object) -> bpy.types.Node:
        node = self.tree.nodes.new(type_name)
        for name, value in properties.items():
            setattr(node, name, value)
        for key, value in (inputs or {}).items():
            self.set(node.inputs[key], value)
        return node

    def set(self, socket: Socket, value: object) -> None:
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, operation: str, first: object, second: object = 0.0, clamp: bool = False) -> Socket:
        node = self.node("ShaderNodeMath", {0: first, 1: second}, operation=operation, use_clamp=clamp)
        return node.outputs[0]

    def mix(self, factor: object, first: object, second: object, blend: str = "MIX") -> Socket:
        node = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        self.set(node.inputs[_MIX_FACTOR], factor)
        self.set(node.inputs[_MIX_COLOR_A], first)
        self.set(node.inputs[_MIX_COLOR_B], second)
        return node.outputs[_MIX_COLOR_RESULT]

    def remap(self, value: object, low: object, high: object, to_low: float = 0.0, to_high: float = 1.0,
              interpolation: str = "SMOOTHSTEP") -> Socket:
        """Maps value from [low, high] to [to_low, to_high], clamped, smooth unless told LINEAR."""
        node = self.node("ShaderNodeMapRange", {"Value": value, "From Min": low, "From Max": high,
                                                "To Min": to_low, "To Max": to_high},
                         interpolation_type=interpolation, clamp=True)
        return node.outputs["Result"]

    def ramp(self, factor: object, stops: list[tuple[float, Color]]) -> Socket:
        node = self.node("ShaderNodeValToRGB", {"Fac": factor})
        elements = node.color_ramp.elements
        while len(elements) < len(stops):
            elements.new(1.0)
        for element, (position, color) in zip(elements, stops):
            element.position = position
            element.color = color
        return node.outputs["Color"]

    def attribute(self, name: str, kind: str = "GEOMETRY") -> bpy.types.Node:
        return self.node("ShaderNodeAttribute", attribute_type=kind, attribute_name=name)

    def noise(self, vector: object, scale: float, detail: float = 4.0, roughness: float = 0.55) -> Socket:
        node = self.node("ShaderNodeTexNoise", {"Vector": vector, "Scale": scale, "Detail": detail,
                                                "Roughness": roughness})
        return node.outputs["Fac"]

    def position(self) -> Socket:
        return self.node("ShaderNodeNewGeometry").outputs["Position"]

    def normal_z(self) -> Socket:
        normal = self.node("ShaderNodeNewGeometry").outputs["Normal"]
        return self.node("ShaderNodeSeparateXYZ", {"Vector": normal}).outputs["Z"]

    def stretched(self, scale: tuple[float, float, float]) -> Socket:
        """Object-space coordinates scaled per axis (for bark streaks and similar)."""
        coordinates = self.node("ShaderNodeTexCoord").outputs["Object"]
        return self.node("ShaderNodeMapping", {"Vector": coordinates, "Scale": scale}).outputs["Vector"]


def finish_group() -> bpy.types.ShaderNodeTree:
    """The shared last step of every material: haze, then the glow-pass switch."""
    existing = bpy.data.node_groups.get(FINISH_GROUP)
    if existing is not None:
        return existing
    group = bpy.data.node_groups.new(FINISH_GROUP, "ShaderNodeTree")
    group.interface.new_socket("Surface", in_out="INPUT", socket_type="NodeSocketShader")
    glow_socket = group.interface.new_socket("Glow", in_out="INPUT", socket_type="NodeSocketColor")
    glow_socket.default_value = palette.BLACK
    group.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    g = Graph(group)
    group_in = g.node("NodeGroupInput")
    haze, low = _haze_amount(g)
    fog_color = g.mix(low, g.attribute("fog_color", "OBJECT").outputs["Color"],
                      g.attribute("mist_color", "OBJECT").outputs["Color"])
    fog = g.node("ShaderNodeEmission", {"Color": fog_color})
    light = g.node("ShaderNodeEmission", {"Color": group_in.outputs["Glow"]})
    lit = g.node("ShaderNodeAddShader", {0: group_in.outputs["Surface"], 1: light.outputs[0]})
    beauty = g.node("ShaderNodeMixShader", {0: haze, 1: lit.outputs[0], 2: fog.outputs[0]})
    glow_only = g.node("ShaderNodeEmission", {"Color": group_in.outputs["Glow"],
                                              "Strength": g.math("SUBTRACT", 1.0, haze)})
    switch = g.node("ShaderNodeValue", name=GLOW_PASS_NODE)
    out = g.node("ShaderNodeMixShader", {0: switch.outputs[0], 1: beauty.outputs[0], 2: glow_only.outputs[0]})
    g.set(g.node("NodeGroupOutput").inputs["Shader"], out.outputs[0])
    set_glow_pass(False)
    set_mist(NO_MIST_FLOOR, 1.0)
    return group


def _haze_amount(g: Graph) -> tuple[Socket, Socket]:
    """(haze + mist near the ground, clamped to 0..1) and how low the point is (1 at the floor)."""
    height = g.node("ShaderNodeSeparateXYZ", {"Vector": g.position()}).outputs["Z"]
    floor = g.node("ShaderNodeValue", name=MIST_FLOOR_NODE).outputs[0]
    top = g.math("ADD", floor, g.node("ShaderNodeValue", name=MIST_HEIGHT_NODE).outputs[0])
    low = g.remap(height, floor, top, 1.0, 0.0)
    mist = g.math("MULTIPLY", g.attribute("mist", "OBJECT").outputs["Fac"], low)
    return g.math("ADD", g.attribute("haze", "OBJECT").outputs["Fac"], mist, clamp=True), low


def set_glow_pass(is_glow: bool) -> None:
    finish_group().nodes[GLOW_PASS_NODE].outputs[0].default_value = 1.0 if is_glow else 0.0


def set_mist(floor_z: float, height: float) -> None:
    """Where the low mist sits: densest at floor_z, gone height units above it."""
    group = finish_group()
    group.nodes[MIST_FLOOR_NODE].outputs[0].default_value = floor_z
    group.nodes[MIST_HEIGHT_NODE].outputs[0].default_value = height


def _new_material(name: str) -> tuple[bpy.types.Material, Graph]:
    material = bpy.data.materials.new(name)
    tree = material.node_tree
    tree.nodes.clear()
    return material, Graph(tree)


def _finish(g: Graph, surface: Socket, glow: object = palette.BLACK) -> None:
    group = g.node("ShaderNodeGroup", node_tree=finish_group())
    g.set(group.inputs["Surface"], surface)
    g.set(group.inputs["Glow"], glow)
    g.set(g.node("ShaderNodeOutputMaterial").inputs["Surface"], group.outputs["Shader"])


def _principled(g: Graph, color: object, roughness: float, normal: Socket | None = None) -> Socket:
    inputs: Inputs = {"Base Color": color, "Roughness": roughness, "Specular IOR Level": 0.25}
    if normal is not None:
        inputs["Normal"] = normal
    return g.node("ShaderNodeBsdfPrincipled", inputs).outputs["BSDF"]


def _bump(g: Graph, height: Socket, strength: float, distance: float) -> Socket:
    return g.node("ShaderNodeBump", {"Height": height, "Strength": strength, "Distance": distance}).outputs["Normal"]


def _moss_on_top(g: Graph, under: Socket, moss: Socket, start: float, end: float) -> Socket:
    """Moss colour on surfaces that face up."""
    return g.mix(g.remap(g.normal_z(), start, end), under, moss)


def earth() -> bpy.types.Material:
    """Terrain: layered dark earth, a teal band under the lip that sinks into darkness, moss on top."""
    material, g = _new_material("Earth")
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    strata = g.noise(g.stretched((0.35, 1.0, 1.4)), 1.1, 5.0, 0.55)
    earth_color = g.ramp(strata, [(0.32, palette.ABYSS), (0.5, palette.DEEP_NIGHT), (0.62, palette.SHADOW_BLUE),
                                  (0.75, palette.TEAL_SHADOW)])
    depth = g.attribute("surface_depth").outputs["Fac"]
    band = g.mix(g.remap(depth, 0.15, 2.0), palette.TEAL_MID, earth_color)
    patches = g.remap(g.noise(coordinates, 0.12, 2.0), 0.35, 0.65, 0.75, 1.25)  # Big, soft light and dark areas.
    earth_color = g.mix(1.0, band, g.math("MULTIPLY", g.remap(depth, 0.6, 4.0, 1.0, 0.55), patches),
                        blend="MULTIPLY")
    moss = g.ramp(g.noise(coordinates, 2.2), [(0.35, palette.TEAL_MID), (0.55, palette.MOSS_TEAL),
                                              (0.78, palette.SAGE)])
    color = _moss_on_top(g, earth_color, moss, 0.15, 0.7)
    normal = _bump(g, g.noise(coordinates, 2.5, 8.0, 0.65), 0.5, 0.12)
    sparkle = g.node("ShaderNodeTexVoronoi", {"Vector": coordinates, "Scale": 4.0}).outputs["Distance"]
    glow_mask = g.math("MULTIPLY", g.remap(sparkle, 0.045, 0.0), g.remap(g.normal_z(), 0.6, 0.95))
    glow = g.mix(glow_mask, palette.BLACK, palette.scaled(palette.SPIRIT_CYAN, 1.5))
    _finish(g, _principled(g, color, 0.95, normal), glow)
    return material


def bark() -> bpy.types.Material:
    """Tree bark: long vertical streaks, mossy where it faces up or near the roots."""
    material, g = _new_material("Bark")
    streaks = g.stretched((1.8, 1.8, 0.22))
    grain = g.noise(streaks, 2.6, 8.0, 0.62)
    color = g.ramp(grain, [(0.32, palette.ABYSS), (0.5, palette.DEEP_NIGHT), (0.66, palette.SHADOW_BLUE),
                           (0.82, palette.TEAL_SHADOW)])
    moss = g.ramp(g.noise(g.stretched((1.0, 1.0, 1.0)), 1.6), [(0.4, palette.TEAL_SHADOW),
                                                                 (0.7, palette.MOSS_TEAL)])
    near_ground = g.remap(g.attribute("along").outputs["Fac"], 0.12, 0.0)
    color = g.mix(g.math("MAXIMUM", near_ground, g.remap(g.normal_z(), 0.35, 0.8)), color, moss)
    normal = _bump(g, grain, 0.7, 0.18)
    _finish(g, _principled(g, color, 0.85, normal))
    return material


@dataclass(frozen=True)
class FoliageLook:
    """Colours of a foliage material, from the base of each blade to its tip."""

    base: Color
    tip: Color
    glow: Color = palette.BLACK
    translucency: float = 0.35


def foliage(name: str, look: FoliageLook) -> bpy.types.Material:
    """Grass, ferns, leaves and moss strands: lighter toward the tips and lit from behind."""
    material, g = _new_material(name)
    tip = g.attribute("tip").outputs["Fac"]
    variation = g.attribute("variation").outputs["Fac"]
    color = g.mix(g.math("POWER", tip, 1.4), look.base, look.tip)
    color = g.mix(g.math("MULTIPLY", variation, 0.45), color, palette.scaled(look.base, 0.5))
    bsdf = _principled(g, color, 0.7)
    translucent = g.node("ShaderNodeBsdfTranslucent", {"Color": color}).outputs[0]
    surface = g.node("ShaderNodeMixShader", {0: look.translucency, 1: bsdf, 2: translucent}).outputs[0]
    glow = g.mix(g.math("POWER", tip, 6.0), palette.BLACK, look.glow)
    _finish(g, surface, glow)
    return material


def mushroom() -> bpy.types.Material:
    """Glowing fungi: pale stems, caps that glow in the object's "glow_color"."""
    material, g = _new_material("Mushroom")
    cap = g.attribute("cap").outputs["Fac"]
    glow_color = g.attribute("glow_color", "OBJECT").outputs["Color"]
    stem = palette.mix(palette.TEAL_MID, palette.PALE_HAZE, 0.35)
    color = g.mix(cap, stem, g.mix(0.35, glow_color, palette.DEEP_NIGHT))
    underside = g.remap(g.normal_z(), 0.2, -0.6, 0.45, 1.0)
    strength = g.math("MULTIPLY", cap, g.math("MULTIPLY", underside, 1.3))
    glow = g.mix(1.0, glow_color, strength, blend="MULTIPLY")
    _finish(g, _principled(g, color, 0.5), glow)
    return material


def rock() -> bpy.types.Material:
    """Rounded stones: cracked teal-grey, moss on top."""
    material, g = _new_material("Rock")
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    grain = g.noise(coordinates, 2.0, 6.0, 0.6)
    color = g.ramp(grain, [(0.3, palette.DEEP_NIGHT), (0.55, palette.SHADOW_BLUE), (0.75, palette.TEAL_SHADOW)])
    moss = g.ramp(g.noise(coordinates, 3.0), [(0.4, palette.TEAL_MID), (0.7, palette.SAGE)])
    color = _moss_on_top(g, color, moss, 0.35, 0.8)
    _finish(g, _principled(g, color, 0.9, _bump(g, grain, 0.5, 0.06)))
    return material


def glow_dots(color: Color, strength: float) -> bpy.types.Material:
    """Fireflies, spores and seed pods: pure light."""
    material, g = _new_material("GlowDots")
    light = palette.scaled(color, strength)
    surface = g.node("ShaderNodeEmission", {"Color": light}).outputs[0]
    _finish(g, surface, light)
    return material


@dataclass(frozen=True)
class SkyLook:
    """Where things are on the sky plane, in tiles from its centre (x right, z up)."""

    half_height: float
    moon: tuple[float, float]
    moon_radius: float        # Radius of the soft glow around the moon.
    star_scale: float = 0.8   # Star cells per tile.


def sky(look: SkyLook) -> bpy.types.Material:
    """The sky plane: a night gradient, a soft moon glow and faint stars."""
    material, g = _new_material("Sky")
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    height = g.remap(g.node("ShaderNodeSeparateXYZ", {"Vector": coordinates}).outputs["Z"],
                     -look.half_height, look.half_height, interpolation="LINEAR")
    gradient = g.ramp(height, [(0.0, palette.MIST), (0.3, palette.PALE_HAZE),
                               (0.65, palette.FAR_HAZE), (1.0, palette.SHADOW_BLUE)])
    moon_offset = g.node("ShaderNodeVectorMath", {0: coordinates, 1: (look.moon[0], 0.0, look.moon[1])},
                         operation="SUBTRACT").outputs[0]
    distance = g.node("ShaderNodeVectorMath", {0: moon_offset}, operation="LENGTH").outputs["Value"]
    halo = g.math("POWER", g.remap(distance, look.moon_radius, 0.0, interpolation="LINEAR"), 2.2)
    disc = g.remap(distance, look.moon_radius * 0.1, look.moon_radius * 0.075)
    color = g.mix(halo, gradient, palette.scaled(palette.PALE_CYAN, 1.3), blend="ADD")
    stars = g.node("ShaderNodeTexVoronoi", {"Vector": coordinates, "Scale": look.star_scale})
    star_mask = g.math("MULTIPLY", g.remap(stars.outputs["Distance"], 0.045, 0.0),
                       g.remap(g.node("ShaderNodeSeparateColor", {"Color": stars.outputs["Color"]}).outputs[0],
                               0.7, 0.95))
    star_mask = g.math("MULTIPLY", star_mask, g.remap(height, 0.45, 0.9))
    color = g.mix(star_mask, color, palette.PALE_CYAN, blend="ADD")
    color = g.mix(disc, color, palette.scaled(palette.PALE_CYAN, 2.0))
    surface = g.node("ShaderNodeEmission", {"Color": color}).outputs[0]
    _finish(g, surface, g.mix(disc, palette.BLACK, palette.scaled(palette.PALE_CYAN, 2.5)))
    return material


def silhouette(color: Color) -> bpy.types.Material:
    """Near-black foreground shapes, lit only at their rims."""
    material, g = _new_material("Silhouette")
    _finish(g, _principled(g, color, 0.8))
    return material


def light_shafts(color: Color, density: float) -> bpy.types.Material:
    """A thin scattering volume: it shows the light shafts of the god-ray layer."""
    material, g = _new_material("LightShafts")
    volume = g.node("ShaderNodeVolumePrincipled", {"Color": color, "Density": density, "Anisotropy": 0.55})
    g.set(g.node("ShaderNodeOutputMaterial").inputs["Volume"], volume.outputs[0])
    return material
