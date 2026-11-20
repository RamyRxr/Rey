"""The gameplay ground: a room grid's solid tiles, merged into smooth, rounded meshes.

The tiles become prisms, a voxel remesh merges them, and smoothing rounds the steps and
corners. The walkable tops stay within a few pixels of the collision tiles.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import bpy
from mathutils import noise

from .geometry import MeshBuilder, add_prism
from .grid import RoomGrid, Window

# Sideways offsets, in tiles, whose surface depths are averaged for each vertex.
DEPTH_SAMPLE_OFFSETS = (-1.2, -0.6, 0.0, 0.6, 1.2)
# Overhead masses sit this far behind the ground's front face, so the ground covers their overlap.
OVERHEAD_SETBACK = 0.1


@dataclass(frozen=True)
class TerrainStyle:
    front: float = -0.6      # Y of the face toward the camera.
    back: float = 1.6        # Y of the back face.
    voxel_size: float = 0.08  # Remesh detail, in tiles.
    smoothing: int = 120     # Smoothing passes: more rounds the steps and corners more.
    wall_lumps: float = 0.18  # How far noise pushes walls and the front in and out, in tiles.
    top_lumps: float = 0.04  # The same on walkable tops, kept small so feet stay on the ground.
    lump_scale: float = 0.6  # Bigger values make smaller lumps.


def build_terrain(grid: RoomGrid, window: Window, collection: bpy.types.Collection,
                  material: bpy.types.Material, style: TerrainStyle, overhead: bool = False) -> bpy.types.Object | None:
    """The ground (or, with overhead, the masses hanging over open space) of a window of the room.

    Returns one object with a "surface_depth" attribute (depth below the walkable surface, or
    above the opening for overhead masses), or None if the window has no such cells.
    """
    builder = MeshBuilder()
    kinds = _cell_kinds(grid, window.grown(1.0, 1.0))
    front = style.front + (OVERHEAD_SETBACK if overhead else 0.0)
    for (x, y), is_overhead in kinds.items():
        if _belongs(kinds, x, y, is_overhead, overhead):
            add_prism(builder, grid.cell_polygon(x, y), front, style.back)
    if builder.is_empty:
        return None
    terrain = builder.build("Overhead" if overhead else "Terrain", collection, material, smooth=False)
    _remesh_and_smooth(terrain, style)
    _add_lumps(terrain.data, style)
    _add_surface_depth(terrain.data, grid.ceiling_depth if overhead else grid.surface_depth)
    terrain.data.shade_smooth()
    return terrain


def _cell_kinds(grid: RoomGrid, window: Window) -> dict[tuple[int, int], bool]:
    """Every solid cell in the window, and whether it is overhead."""
    return {(x, y): grid.is_overhead(x, y) for y in window.rows() for x in window.columns() if grid.is_ground(x, y)}


def _belongs(kinds: dict[tuple[int, int], bool], x: int, y: int, is_overhead: bool, overhead: bool) -> bool:
    """A cell of this kind, or of the other kind but touching this one. The overlap hides the seam
    where ground and overhead masses meet (the ground mass sits in front of the other)."""
    if is_overhead == overhead:
        return True
    return any(kinds.get((x + dx, y + dy)) == overhead for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def _remesh_and_smooth(terrain: bpy.types.Object, style: TerrainStyle) -> None:
    remesh = terrain.modifiers.new("Remesh", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = style.voxel_size
    smooth = terrain.modifiers.new("Smooth", "SMOOTH")
    smooth.factor = 1.0
    smooth.iterations = style.smoothing
    apply_modifiers(terrain)


def apply_modifiers(obj: bpy.types.Object) -> None:
    """Bakes an object's modifiers into its mesh (no bpy.ops, so it works in background mode)."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph))
    old_mesh = obj.data
    obj.modifiers.clear()
    obj.data = mesh
    bpy.data.meshes.remove(old_mesh)


def _add_lumps(mesh: bpy.types.Mesh, style: TerrainStyle) -> None:
    """Pushes the surface in and out with noise: a lot on walls and undersides, a little on tops."""
    flat: list[float] = []
    for vertex in mesh.vertices:
        facing_up = max(0.0, vertex.normal.z)
        amount = style.top_lumps * facing_up + style.wall_lumps * (1.0 - facing_up)
        flat.extend(vertex.co + vertex.normal * amount * noise.noise(vertex.co * style.lump_scale))
    mesh.vertices.foreach_set("co", flat)
    mesh.update()


def _add_surface_depth(mesh: bpy.types.Mesh, depth_at: Callable[[float, float], float]) -> None:
    """How deep each vertex is inside the mass, from its walkable surface (or its underside):
    the materials darken the deep parts.

    The depth is averaged over neighbouring columns, so it doesn't jump (and draw a seam) where
    the ground steps up or down.
    """
    values = [
        sum(depth_at(vertex.co.x + offset, -vertex.co.z) for offset in DEPTH_SAMPLE_OFFSETS) / len(DEPTH_SAMPLE_OFFSETS)
        for vertex in mesh.vertices
    ]
    attribute = mesh.attributes.new("surface_depth", "FLOAT", "POINT")
    attribute.data.foreach_set("value", values)
