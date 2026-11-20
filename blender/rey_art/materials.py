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


def new_material(name: str) -> tuple[bpy.types.Material, Graph]:
    material = bpy.data.materials.new(name)
    tree = material.node_tree
    tree.nodes.clear()
    return material, Graph(tree)


def finish(g: Graph, surface: Socket, glow: object = palette.BLACK) -> None:
    group = g.node("ShaderNodeGroup", node_tree=finish_group())
    g.set(group.inputs["Surface"], surface)
    g.set(group.inputs["Glow"], glow)
    g.set(g.node("ShaderNodeOutputMaterial").inputs["Surface"], group.outputs["Shader"])


def principled(g: Graph, color: object, roughness: float, normal: Socket | None = None) -> Socket:
    inputs: Inputs = {"Base Color": color, "Roughness": roughness, "Specular IOR Level": 0.25}
    if normal is not None:
        inputs["Normal"] = normal
    return g.node("ShaderNodeBsdfPrincipled", inputs).outputs["BSDF"]


def bump(g: Graph, height: Socket, strength: float, distance: float) -> Socket:
    return g.node("ShaderNodeBump", {"Height": height, "Strength": strength, "Distance": distance}).outputs["Normal"]


def moss_on_top(g: Graph, under: Socket, moss: Socket, start: float, end: float) -> Socket:
    """Moss colour on surfaces that face up."""
    return g.mix(g.remap(g.normal_z(), start, end), under, moss)


@dataclass(frozen=True)
class GroundLook:
    """Colours of a terrain material, from deep inside the ground to what grows on top."""

    deep: Color
    body: Color
    streak: Color
    lighter: Color
    band: Color                      # The band right under a walkable lip (or above an underside).
    top_low: Color                   # What grows on top (moss, grass): darker tone...
    top_high: Color                  # ...and lighter tone. Use band-like colours for bare rock.
    sparkle: Color = palette.BLACK   # Tiny glowing specks on top; black for none.
    deep_shade: float = 0.55         # Brightness deep inside, relative to the surface.


def ground(name: str, look: GroundLook) -> bpy.types.Material:
    """Terrain: layered body, a lighter band under the lip that sinks into darkness, growth on top."""
    material, g = new_material(name)
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    strata = g.noise(g.stretched((0.35, 1.0, 1.4)), 1.1, 5.0, 0.55)
    body = g.ramp(strata, [(0.32, look.deep), (0.5, look.body), (0.62, look.streak), (0.75, look.lighter)])
    depth = g.attribute("surface_depth").outputs["Fac"]
    band = g.mix(g.remap(depth, 0.15, 2.0), look.band, body)
    patches = g.remap(g.noise(coordinates, 0.12, 2.0), 0.35, 0.65, 0.75, 1.25)  # Big, soft light and dark areas.
    shade = g.math("MULTIPLY", g.remap(depth, 0.6, 4.0, 1.0, look.deep_shade), patches)
    body = g.mix(1.0, band, shade, blend="MULTIPLY")
    top = g.ramp(g.noise(coordinates, 2.2), [(0.35, look.band), (0.55, look.top_low), (0.78, look.top_high)])
    color = moss_on_top(g, body, top, 0.15, 0.7)
    normal = bump(g, g.noise(coordinates, 2.5, 8.0, 0.65), 0.5, 0.12)
    finish(g, principled(g, color, 0.95, normal), _sparkle(g, coordinates, look.sparkle))
    return material


def _sparkle(g: Graph, coordinates: Socket, color: Color) -> object:
    """Sparse glowing specks on surfaces that face up (spirit moss); none for black."""
    if color == palette.BLACK:
        return palette.BLACK
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": coordinates, "Scale": 4.0}).outputs["Distance"]
    mask = g.math("MULTIPLY", g.remap(cells, 0.045, 0.0), g.remap(g.normal_z(), 0.6, 0.95))
    return g.mix(mask, palette.BLACK, color)


@dataclass(frozen=True)
class BarkLook:
    """Colours of bark, dark to light, and of the moss on it."""

    darkest: Color
    dark: Color
    mid: Color
    light: Color
    moss_low: Color
    moss_high: Color


def bark(name: str, look: BarkLook) -> bpy.types.Material:
    """Tree bark (and other wood in the wild): long streaks, mossy where it faces up or near the roots."""
    material, g = new_material(name)
    streaks = g.stretched((1.8, 1.8, 0.22))
    grain = g.noise(streaks, 2.6, 8.0, 0.62)
    color = g.ramp(grain, [(0.32, look.darkest), (0.5, look.dark), (0.66, look.mid), (0.82, look.light)])
    moss = g.ramp(g.noise(g.stretched((1.0, 1.0, 1.0)), 1.6), [(0.4, look.moss_low), (0.7, look.moss_high)])
    near_ground = g.remap(g.attribute("along").outputs["Fac"], 0.12, 0.0)
    color = g.mix(g.math("MAXIMUM", near_ground, g.remap(g.normal_z(), 0.35, 0.8)), color, moss)
    normal = bump(g, grain, 0.7, 0.18)
    finish(g, principled(g, color, 0.85, normal))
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
    material, g = new_material(name)
    tip = g.attribute("tip").outputs["Fac"]
    variation = g.attribute("variation").outputs["Fac"]
    color = g.mix(g.math("POWER", tip, 1.4), look.base, look.tip)
    color = g.mix(g.math("MULTIPLY", variation, 0.45), color, palette.scaled(look.base, 0.5))
    bsdf = principled(g, color, 0.7)
    translucent = g.node("ShaderNodeBsdfTranslucent", {"Color": color}).outputs[0]
    surface = g.node("ShaderNodeMixShader", {0: look.translucency, 1: bsdf, 2: translucent}).outputs[0]
    glow = g.mix(g.math("POWER", tip, 6.0), palette.BLACK, look.glow)
    finish(g, surface, glow)
    return material


def mushroom() -> bpy.types.Material:
    """Glowing fungi: pale stems, caps that glow in the object's "glow_color"."""
    material, g = new_material("Mushroom")
    cap = g.attribute("cap").outputs["Fac"]
    glow_color = g.attribute("glow_color", "OBJECT").outputs["Color"]
    stem = palette.mix(palette.TEAL_MID, palette.PALE_HAZE, 0.35)
    color = g.mix(cap, stem, g.mix(0.35, glow_color, palette.DEEP_NIGHT))
    underside = g.remap(g.normal_z(), 0.2, -0.6, 0.45, 1.0)
    strength = g.math("MULTIPLY", cap, g.math("MULTIPLY", underside, 1.3))
    glow = g.mix(1.0, glow_color, strength, blend="MULTIPLY")
    finish(g, principled(g, color, 0.5), glow)
    return material


def rock(name: str, look: GroundLook) -> bpy.types.Material:
    """Rounded stones and rock formations in a terrain's colours, with its growth on top."""
    material, g = new_material(name)
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    grain = g.noise(coordinates, 2.0, 6.0, 0.6)
    color = g.ramp(grain, [(0.3, look.body), (0.55, look.streak), (0.75, look.lighter)])
    growth = g.ramp(g.noise(coordinates, 3.0), [(0.4, look.top_low), (0.7, look.top_high)])
    color = moss_on_top(g, color, growth, 0.35, 0.8)
    finish(g, principled(g, color, 0.9, bump(g, grain, 0.5, 0.06)))
    return material


def light_surface(name: str, color: Color, strength: float) -> bpy.types.Material:
    """Pure light: fireflies, spores, seed pods, lit windows, runes."""
    material, g = new_material(name)
    light = palette.scaled(color, strength)
    surface = g.node("ShaderNodeEmission", {"Color": light}).outputs[0]
    finish(g, surface, light)
    return material


@dataclass(frozen=True)
class SkyLook:
    """A sky plane's gradient and its sun or moon, in tiles from the plane's centre (x right, z up)."""

    half_height: float
    stops: tuple[tuple[float, Color], ...]   # Gradient from the bottom (0) to the top (1).
    sun: tuple[float, float]
    sun_radius: float                        # Radius of the soft glow around the sun or moon.
    sun_color: Color = palette.PALE_CYAN
    stars: float = 1.0                       # How many stars show: 0 for a day sky.
    star_scale: float = 0.8                  # Star cells per tile.


def sky(name: str, look: SkyLook) -> bpy.types.Material:
    """The sky plane: a gradient, a soft sun or moon with a bright disc, and faint stars."""
    material, g = new_material(name)
    coordinates = g.node("ShaderNodeTexCoord").outputs["Object"]
    height = g.remap(g.node("ShaderNodeSeparateXYZ", {"Vector": coordinates}).outputs["Z"],
                     -look.half_height, look.half_height, interpolation="LINEAR")
    color = g.ramp(height, list(look.stops))
    offset = g.node("ShaderNodeVectorMath", {0: coordinates, 1: (look.sun[0], 0.0, look.sun[1])},
                    operation="SUBTRACT").outputs[0]
    distance = g.node("ShaderNodeVectorMath", {0: offset}, operation="LENGTH").outputs["Value"]
    halo = g.math("POWER", g.remap(distance, look.sun_radius, 0.0, interpolation="LINEAR"), 2.2)
    disc = g.remap(distance, look.sun_radius * 0.1, look.sun_radius * 0.075)
    color = g.mix(halo, color, palette.scaled(look.sun_color, 1.3), blend="ADD")
    if look.stars > 0.0:
        color = g.mix(_stars(g, coordinates, height, look), color, palette.PALE_CYAN, blend="ADD")
    color = g.mix(disc, color, palette.scaled(look.sun_color, 2.0))
    surface = g.node("ShaderNodeEmission", {"Color": color}).outputs[0]
    finish(g, surface, g.mix(disc, palette.BLACK, palette.scaled(look.sun_color, 2.5)))
    return material


def _stars(g: Graph, coordinates: Socket, height: Socket, look: SkyLook) -> Socket:
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": coordinates, "Scale": look.star_scale})
    random_value = g.node("ShaderNodeSeparateColor", {"Color": cells.outputs["Color"]}).outputs[0]
    mask = g.math("MULTIPLY", g.remap(cells.outputs["Distance"], 0.045, 0.0), g.remap(random_value, 0.7, 0.95))
    return g.math("MULTIPLY", g.math("MULTIPLY", mask, g.remap(height, 0.45, 0.9)), look.stars)


def silhouette(name: str, color: Color) -> bpy.types.Material:
    """Near-black foreground shapes, lit only at their rims."""
    material, g = new_material(name)
    finish(g, principled(g, color, 0.8))
    return material


def light_shafts(name: str, color: Color, density: float) -> bpy.types.Material:
    """A thin scattering volume: it shows the light shafts of the god-ray layer."""
    material, g = new_material(name)
    volume = g.node("ShaderNodeVolumePrincipled", {"Color": color, "Density": density, "Anisotropy": 0.55})
    g.set(g.node("ShaderNodeOutputMaterial").inputs["Volume"], volume.outputs[0])
    return material
