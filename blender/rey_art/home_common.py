"""What Rey's Home's layer modules share: its numbers, its colour scheme and materials, and the
Home being built (collections, Godot extras, sprites rendered on their own).

home_layers.py builds the background and foreground layers, home_stage.py the gameplay layer,
and home_sprites.py the moving sprites.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import bpy

from . import ink
from .geometry import MeshBuilder
from .layout import LayerSpec, RoomView
from .palette import Color, hex_color
from .schemes import recolor_hex
from .village_parts import Parts

ROOM_KEY = "reys_home"
BOTTOM = 23.6                     # Ground faces reach a little below the room.
WATER_BELOW_FLOOR = 0.55          # The river's surface sits this far under the floor's level.
LINE, LINE_BIG, LINE_FAR = 0.05, 0.065, 0.035  # Outline thickness, in tiles.
LINE_LEAF = 0.022                 # The thin dark outline of each small leaf in a mass.
WINDOW_COLOR = "#FFB45A"          # Lamp and window light stays warm in every scheme.
LEAF_EDGE = "#7E7A52"
MASS_INK = "#060A08"

Box = tuple[float, float, float, float]  # left, top, right, bottom in tiles (y down)

# The three hues of small leaves in masses, (dark, bright) for each, per scheme: olive, green and
# amber in the golden afternoon; teal, green and violet at teal dusk.
LEAF_HUES: dict[str, tuple[tuple[str, str, str], tuple[str, str, str]]] = {
    "golden": (("#14241A", "#1C2A14", "#2C2412"), ("#4A6A3A", "#6A7A38", "#9A7A3A")),
    "teal": (("#0C2026", "#0E241C", "#1A1832"), ("#3E7A7E", "#4A8A62", "#6A5E9A")),
}
SPARKLE = {"golden": "#FFE7A8", "teal": "#D8FFF4"}
MASS_BACK = {"golden": ("#0B120C", "#16201A"), "teal": ("#081216", "#10202A")}

HUT_LOOK = {"walls": "wood", "roof": "roof", "door": "door", "frame": "frame", "glow": "glass", "stone": "stone",
            "pipe": "pipe"}
LAMP_LOOK = {"frame": "frame", "metal": "metal", "glow": "glass", "string": "string"}
MILL_LOOK = {"walls": "frame", "roof": "roof", "door": "door", "frame": "frame", "glow": "glass"}
JETTY_LOOK = {"deck": "deck", "posts": "frame", "rope": "rope"}
TREE_LOOK = {"bark": "bark", "front_roots": "bark", "knots": "knot", "fungi": "fungus", "ivy_stem": "bark",
             "ivy_leaves": "leaves"}
FLAT_ROLES = {"door", "frame", "deck", "posts", "ivy_leaves"}  # Flat faces: no smooth shading, normals rebuilt.
UNLINED_ROLES = {"glow", "string", "rope", "ivy_stem"}


def make_looks(scheme: str) -> dict[str, bpy.types.Material]:
    """Every material of the room, in the scheme's colours (lamp and window light stays warm)."""
    def c(code: str) -> Color:
        return hex_color(recolor_hex(code, scheme))

    def tone(dark: str, lit: str, line: str = "#000000", edge: str = "#E2BE84") -> ink.Tone:
        return ink.Tone(c(dark), c(lit), c(line), c(edge))

    dark, bright = LEAF_HUES[scheme]
    back_dark, back_lit = MASS_BACK[scheme]
    return {
        "wood": ink.ink("Wood", tone("#1E1612", "#3E2E22", "#5A4632"), ink.plank_lines(26.0)),
        "roof": ink.ink("Roof", tone("#191512", "#3A3024", "#5E4C36"), ink.tier_lines(6.0, 11.0)),
        "door": ink.ink("Door", tone("#120D0A", "#261B14", "#3E2E22"), ink.board_lines(0.36)),
        "frame": ink.ink("Frame", tone("#2A2016", "#4E3C2A")),
        "metal": ink.ink("Metal", tone("#121010", "#2A2522")),
        "stone": ink.ink("Stone", tone("#1C1A18", "#3C3732")),
        "rock": ink.ink("Rock", tone("#131110", "#2E2A26")),
        "pipe": ink.ink("Pipe", tone("#1A1412", "#3E2A22")),
        "bark": ink.bark("Bark", tone("#14110F", "#34291F", "#55422E"), c("#1C2216"), c("#58623A")),
        "leaves": ink.foliage("Leaves", tone("#0C1410", "#203026", edge="#A8A070"), c("#34462F")),
        "mass": ink.leaf_mass("Mass", tuple(hex_color(code) for code in dark),
                              tuple(hex_color(code) for code in bright), c("#C8BA7A")),
        "mass_back": ink.ink("MassBack", ink.Tone(hex_color(back_dark), hex_color(back_lit), hex_color(back_dark)),
                             rim=0.0),
        "sparkle": ink.window_light("Sparkle", hex_color(SPARKLE[scheme]), 1.4),
        "knot": ink.ink("Knot", tone("#090807", "#1E1712")),
        "fungus": ink.ink("Fungus", tone("#3A2E22", "#A08A68", edge="#F0D8A8")),
        "moss": ink.blades("Moss", c("#101309"), c("#6E7848")),
        "deck": ink.ink("Deck", tone("#211812", "#46362A", "#5E4A36"), ink.board_lines(0.55)),
        "boat": ink.ink("Boat", tone("#1B140F", "#3A2C20", "#4E3C2C"), ink.board_lines(0.3, "Z")),
        "barrel": ink.ink("Barrel", tone("#1E1510", "#43311F", "#5A4430"), ink.tier_lines(3.0, 0.0)),
        "petals": ink.ink("Petals", tone("#2A1E14", "#8A6A3A", edge="#F0CC88")),
        "reed_head": ink.ink("ReedHead", tone("#1A120C", "#3E2C1E")),
        "grass": ink.blades("Grass", c("#0D0B09"), c("#6E6440")),
        "reed": ink.blades("Reed", c("#0E0C0A"), c("#7A6A42")),
        "stem": ink.blades("Stem", c("#0E0F0B"), c("#4A4A30")),
        "frond": ink.blades("Frond", c("#0F120E"), c("#6A6A44")),
        "shade": ink.flat("Shade", c("#080605")),
        "shade_blades": ink.blades("ShadeBlades", c("#080605"), c("#1A140E")),
        "rope": ink.flat("Rope", c("#6E5A40")),
        "string": ink.flat("String", ink.INK),
        "lip": ink.flat("Lip", c("#D2AE74")),
        "ink": ink.flat("Ink", ink.INK),
        "water_band": ink.flat("WaterBand", c("#1C2422")),
        "glass": ink.window_light("Glass", hex_color(WINDOW_COLOR), 1.0),
        "ground": ink.ground("Ground", ((0.0, c("#B08A56")), (0.012, c("#4A3A28")), (0.04, c("#241B14")),
                                        (0.12, c("#15100C")), (0.4, c("#0D0A08")), (1.0, c("#0A0807")))),
        "bed": ink.ground("Bed", ((0.0, c("#3A3A30")), (0.03, c("#1C1C18")), (0.2, c("#0E0E0C")),
                                  (1.0, c("#0A0A09")))),
    }


def make_painter(scheme: str) -> ink.Painter:
    """A painter with the room's materials and outlines: sunlit ink by default, dimmer for big
    leaves (they come in crowds), and plain dark for the small leaves of masses."""
    painter = ink.Painter(ink.edge_material(), make_looks(scheme))
    painter.edge_for["leaves"] = ink.edge_material("LeafEdge", hex_color(recolor_hex(LEAF_EDGE, scheme)))
    painter.edge_for["mass"] = ink.edge_material("MassInk", hex_color(MASS_INK))
    return painter


@dataclass
class Extras:
    """What Godot adds over the layer images (scripts/tools/room_life_builder.gd builds it)."""

    props: list[dict[str, object]] = field(default_factory=list)
    lights: list[dict[str, object]] = field(default_factory=list)
    beams: list[dict[str, object]] = field(default_factory=list)
    emitters: list[dict[str, object]] = field(default_factory=list)
    water: list[dict[str, object]] = field(default_factory=list)
    life: list[dict[str, object]] = field(default_factory=list)
    flocks: list[dict[str, object]] = field(default_factory=list)

    def light(self, layer: str, point: tuple[float, float], radius: float, energy: float, flicker: float = 0.0,
              color: str = WINDOW_COLOR) -> None:
        self.lights.append({"layer": layer, "x": round(point[0], 3), "y": round(point[1], 3), "radius": radius,
                            "energy": energy, "flicker": flicker, "color": color})

    def as_manifest(self, sprites: dict[str, dict[str, object]]) -> dict[str, object]:
        return {"sprites": sprites, "props": self.props, "lights": self.lights, "beams": self.beams,
                "emitters": self.emitters, "water": self.water, "life": self.life, "flocks": self.flocks}


@dataclass(frozen=True)
class Piece:
    """A sprite drawn once from its own collection (Layer_<name>), hazed like its layer."""

    spec: LayerSpec
    box: Box


@dataclass
class Home:
    """Rey's Home while it is built: its layers' collections, what Godot adds, and its scheme."""

    view: RoomView
    painter: ink.Painter
    collections: dict[str, bpy.types.Collection]
    scheme: str
    extras: Extras = field(default_factory=Extras)
    pieces: list[Piece] = field(default_factory=list)

    def col(self, code: str) -> Color:
        """A colour of the art in this scheme."""
        return hex_color(recolor_hex(code, self.scheme))

    def tint(self, code: str) -> str:
        """A light colour Godot draws (sky glow, mist, motes), as hex in this scheme."""
        return recolor_hex(code, self.scheme)


def add_parts(home: Home, parts: Parts, name: str, collection: bpy.types.Collection, looks: dict[str, str],
              outline: float) -> None:
    """Every role of a built thing as an object, each in its material from looks."""
    for role, builder in parts.builders.items():
        if role not in looks:
            raise KeyError(f"{name} has no material for its {role}")
        home.painter.add(builder, f"{name}_{role}", collection, looks[role],
                         0.0 if role in UNLINED_ROLES else outline, smooth=role not in FLAT_ROLES,
                         fix_normals=role in FLAT_ROLES)


def add_masses(home: Home, name: str, collection: bpy.types.Collection, leaves: MeshBuilder, backing: MeshBuilder,
               sparkles: MeshBuilder, outline: float = LINE_LEAF) -> None:
    """The objects of leaf masses: their dark backings, their small outlined leaves, and their specks."""
    home.painter.add(backing, f"{name}Backing", collection, "mass_back")
    home.painter.add(leaves, f"{name}Leaves", collection, "mass", outline, smooth=False, fix_normals=True)
    home.painter.add(sparkles, f"{name}Specks", collection, "sparkle")
