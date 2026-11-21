"""Rey's Home's moving sprites: each is drawn once in Blender and placed many times by Godot,
which makes it sway, hang and swing, or fall (see scripts/tools/room_life_builder.gd).

Each variant is built round its anchor, the point (0, 0) where Godot places it: the base of
standing plants, the top of hanging ones.
"""
from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass

import bpy
from mathutils import Vector

from . import ink
from .geometry import MeshBuilder, catmull_rom
from .shapes import add_clump, add_frond, add_ivy, add_leaf, add_strands
from .village_parts import add_droop_flower, add_reeds, add_swing

Box = tuple[float, float, float, float]  # left, top, right, bottom in tiles (y down) round the anchor
Builder = Callable[[ink.Painter, bpy.types.Collection, Vector, random.Random], None]
SPRITE_LINE = 0.03   # Outline thickness of the sprites' solid parts, in tiles.
SWING_LENGTH = 2.3   # From the branch to the swing's seat, in tiles.


@dataclass(frozen=True)
class Variant:
    """A sprite drawn once and placed many times: built round the anchor (0, 0) and framed on box."""

    name: str
    box: Box
    build: Builder


def variants() -> dict[str, Variant]:
    """Every moving sprite of the room, by name."""
    found: dict[str, Variant] = {}
    for index in range(5):
        found[f"tuft_{index}"] = Variant(f"tuft_{index}", (-1.1, -1.7, 1.1, 0.2), _tuft)
    for index in range(3):
        found[f"reeds_{index}"] = Variant(f"reeds_{index}", (-1.3, -3.6, 1.3, 0.2), _reeds)
    for index in range(2):
        found[f"flower_{index}"] = Variant(f"flower_{index}", (-1.3, -3.0, 1.3, 0.2), _flower)
    for index, length in enumerate((2.4, 3.0, 3.6, 4.2)):
        found[f"frond_{index}"] = Variant(f"frond_{index}", (-1.4, -0.3, 1.4, length + 0.4), _frond(length))
    for index in range(3):
        found[f"moss_{index}"] = Variant(f"moss_{index}", (-0.9, -0.2, 0.9, 2.0), _moss)
    for index, length in enumerate((2.2, 3.2)):
        found[f"vine_{index}"] = Variant(f"vine_{index}", (-1.0, -0.2, 1.0, length + 0.5), _vine(length))
    found["swing"] = Variant("swing", (-1.0, -0.2, 1.0, SWING_LENGTH + 0.4), _swing)
    found["leaf"] = Variant("leaf", (-0.45, -0.45, 0.45, 0.45), _leaf)
    return found


def _leaf(p: ink.Painter, collection: bpy.types.Collection, base: Vector, rng: random.Random) -> None:
    """One falling leaf, centred on the anchor."""
    leaf = MeshBuilder()
    add_leaf(leaf, base + Vector((0.0, 0.0, -0.32)), math.pi / 2.0, 0.64, 0.22, 0.4, shade=0.6)
    p.add(leaf, "Leaf", collection, "leaves", SPRITE_LINE, smooth=False, fix_normals=True)


def _tuft(p: ink.Painter, collection: bpy.types.Collection, base: Vector, rng: random.Random) -> None:
    blades = MeshBuilder()
    add_clump(blades, base, rng.randint(7, 11), (0.55, 1.25), 0.13, 0.45, rng)
    p.add(blades, "Tuft", collection, "grass")


def _reeds(p: ink.Painter, collection: bpy.types.Collection, base: Vector, rng: random.Random) -> None:
    stems, heads = MeshBuilder(), MeshBuilder()
    add_reeds(stems, heads, base, rng.randint(5, 7), (1.8, 3.0), rng)
    p.add(stems, "Reeds", collection, "reed")
    p.add(heads, "ReedHeads", collection, "reed_head", SPRITE_LINE)


def _flower(p: ink.Painter, collection: bpy.types.Collection, base: Vector, rng: random.Random) -> None:
    stems, heads = MeshBuilder(), MeshBuilder()
    add_droop_flower(stems, heads, base, rng.uniform(1.8, 2.4), rng)
    add_clump(stems, base, 4, (0.4, 0.8), 0.1, 0.3, rng)
    p.add(stems, "Stems", collection, "stem")
    p.add(heads, "Heads", collection, "petals", SPRITE_LINE)


def _frond(length: float) -> Builder:
    def build(p: ink.Painter, collection: bpy.types.Collection, base: Vector, rng: random.Random) -> None:
        leaves = MeshBuilder()
        add_frond(leaves, base, length, rng)
        p.add(leaves, "Frond", collection, "frond")
    return build


def _moss(p: ink.Painter, collection: bpy.types.Collection, base: Vector, rng: random.Random) -> None:
    """Strands of moss hanging from a branch."""
    strands = MeshBuilder()
    add_strands(strands, base, rng.randint(7, 10), (0.5, 1.7), 0.4, rng)
    p.add(strands, "Moss", collection, "moss")


def _vine(length: float) -> Builder:
    """A leafy vine hanging from a branch, curling a little at its end."""
    def build(p: ink.Painter, collection: bpy.types.Collection, base: Vector, rng: random.Random) -> None:
        stem, leaves = MeshBuilder(), MeshBuilder()
        drift = rng.uniform(-0.35, 0.35)
        path = catmull_rom([base, base + Vector((drift * 0.4, 0.0, -length * 0.5)),
                            base + Vector((drift, 0.0, -length * 0.9)), base + Vector((drift * 0.6, 0.0, -length))], 4)
        add_ivy(stem, leaves, path, rng, 0.32)
        p.add(stem, "VineStem", collection, "bark")
        p.add(leaves, "VineLeaves", collection, "leaves", SPRITE_LINE, smooth=False, fix_normals=True)
    return build


def _swing(p: ink.Painter, collection: bpy.types.Collection, base: Vector, rng: random.Random) -> None:
    """The rope swing on the climbing tree's low branch."""
    ropes, seat = MeshBuilder(), MeshBuilder()
    add_swing(ropes, seat, base, SWING_LENGTH)
    p.add(ropes, "SwingRopes", collection, "rope")
    p.add(seat, "SwingSeat", collection, "deck", SPRITE_LINE, smooth=False, fix_normals=True)
