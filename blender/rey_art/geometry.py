"""Mesh-building tools: a vertex and face collector, tubes along paths, and smooth paths.

Blender axes: X is the game's x, Z is up (the game's -y), and Y is depth, growing away
from the camera. One Blender unit is one design tile (48 px in the game).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import bpy
from mathutils import Vector

UP = Vector((0.0, 0.0, 1.0)).freeze()
SIDEWAYS = Vector((1.0, 0.0, 0.0)).freeze()
# Below this, a reference axis is too close to a tangent to build a frame from.
_PARALLEL_LIMIT = 0.9
TIP_LENGTH = 0.35  # How far a tube's pointed tip sticks out, as a fraction of its last radius.


@dataclass
class MeshBuilder:
    """Collects vertices, faces and per-vertex float attributes, then makes one object.

    Attributes are read by the materials (for example "tip", from a blade's base to its tip).
    A vertex added without some attribute gets 0 for it.
    """

    vertices: list[Vector] = field(default_factory=list)
    faces: list[tuple[int, ...]] = field(default_factory=list)
    attributes: dict[str, list[float]] = field(default_factory=dict)

    def add_vertex(self, position: Vector, **values: float) -> int:
        index = len(self.vertices)
        self.vertices.append(position.copy())
        for name in values.keys() - self.attributes.keys():
            self.attributes[name] = [0.0] * index
        for name, column in self.attributes.items():
            column.append(values.get(name, 0.0))
        return index

    def add_face(self, *indices: int) -> None:
        self.faces.append(indices)

    @property
    def is_empty(self) -> bool:
        return not self.faces

    def build(self, name: str, collection: bpy.types.Collection,
              material: bpy.types.Material | None, smooth: bool = True) -> bpy.types.Object:
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([tuple(vertex) for vertex in self.vertices], [], self.faces)
        for attribute_name, values in self.attributes.items():
            attribute = mesh.attributes.new(attribute_name, "FLOAT", "POINT")
            attribute.data.foreach_set("value", values)
        mesh.validate()
        if smooth:
            mesh.shade_smooth()
        if material is not None:
            mesh.materials.append(material)
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        return obj


def catmull_rom(points: list[Vector], samples_per_span: int) -> list[Vector]:
    """A smooth path through every control point."""
    if len(points) < 2:
        return [point.copy() for point in points]
    padded = [points[0] * 2.0 - points[1], *points, points[-1] * 2.0 - points[-2]]
    path: list[Vector] = []
    for index in range(1, len(padded) - 2):
        p0, p1, p2, p3 = padded[index - 1:index + 3]
        for step in range(samples_per_span):
            t = step / samples_per_span
            path.append(0.5 * (2.0 * p1 + (p2 - p0) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t * t
                               + (3.0 * p1 - p0 - 3.0 * p2 + p3) * t * t * t))
    path.append(points[-1].copy())
    return path


def path_frames(path: list[Vector]) -> list[tuple[Vector, Vector, Vector]]:
    """A (tangent, normal, binormal) frame per path point that turns smoothly along the path."""
    count = len(path)
    tangents = [(path[min(i + 1, count - 1)] - path[max(i - 1, 0)]).normalized() for i in range(count)]
    reference = UP if abs(tangents[0].dot(UP)) < _PARALLEL_LIMIT else SIDEWAYS
    normal = tangents[0].cross(reference).normalized()
    frames: list[tuple[Vector, Vector, Vector]] = []
    for tangent in tangents:
        normal = (normal - tangent * normal.dot(tangent)).normalized()
        frames.append((tangent, normal, tangent.cross(normal)))
    return frames


def add_tube(builder: MeshBuilder, path: list[Vector], radii: list[float], sides: int,
             cap_start: bool = False, **values: float) -> None:
    """A tube along a path with a radius per point, closed by a pointed tip at the end.

    cap_start also rounds off the start, for tubes whose start shows (a branch on a trunk).
    Each vertex gets an "along" attribute (0 at the start, 1 at the tip) plus any values given.
    """
    _check_path(path, radii, "radius")
    rings: list[list[int]] = []
    last = len(path) - 1
    for index, (point, (_, normal, binormal)) in enumerate(zip(path, path_frames(path))):
        ring: list[int] = []
        for side in range(sides):
            angle = math.tau * side / sides
            offset = normal * math.cos(angle) + binormal * math.sin(angle)
            ring.append(builder.add_vertex(point + offset * radii[index], along=index / last, **values))
        rings.append(ring)
    for ring, next_ring in zip(rings, rings[1:]):
        for side in range(sides):
            following = (side + 1) % sides
            builder.add_face(ring[side], ring[following], next_ring[following], next_ring[side])
    tip_direction = (path[-1] - path[-2]).normalized()
    tip = builder.add_vertex(path[-1] + tip_direction * radii[-1] * TIP_LENGTH, along=1.0, **values)
    for side in range(sides):
        builder.add_face(rings[-1][side], rings[-1][(side + 1) % sides], tip)
    if cap_start:
        back_direction = (path[0] - path[1]).normalized()
        start = builder.add_vertex(path[0] + back_direction * radii[0] * TIP_LENGTH, along=0.0, **values)
        for side in range(sides):
            builder.add_face(rings[0][(side + 1) % sides], rings[0][side], start)


def add_ribbon(builder: MeshBuilder, path: list[Vector], widths: list[float], facing: Vector,
               **values: float) -> None:
    """A flat strip along a path, as wide as widths says, turned to face a direction.

    Used for grass blades, moss strands and leaflets. Each vertex gets a "tip" attribute.
    """
    _check_path(path, widths, "width")
    last = len(path) - 1
    pairs: list[tuple[int, int]] = []
    for index, point in enumerate(path):
        tangent = (path[min(index + 1, last)] - path[max(index - 1, 0)]).normalized()
        side = tangent.cross(facing).normalized() * (widths[index] / 2.0)
        tip = index / last
        pairs.append((builder.add_vertex(point - side, tip=tip, **values),
                      builder.add_vertex(point + side, tip=tip, **values)))
    for (left, right), (next_left, next_right) in zip(pairs, pairs[1:]):
        builder.add_face(left, right, next_right, next_left)


def _check_path(path: list[Vector], sizes: list[float], size_name: str) -> None:
    if len(path) < 2:
        raise ValueError(f"A path needs at least 2 points, got {len(path)}")
    if len(sizes) != len(path):
        raise ValueError(f"Expected one {size_name} per path point ({len(path)}), got {len(sizes)}")


def to_blender(point: tuple[float, float], depth: float = 0.0) -> Vector:
    """A grid point (x, y down, in tiles) as a Blender position at a depth."""
    return Vector((point[0], depth, -point[1]))


def add_box(builder: MeshBuilder, low: Vector, high: Vector) -> None:
    """An axis-aligned box between two corners."""
    corners = [builder.add_vertex(Vector((x, y, z))) for z in (low.z, high.z) for y in (low.y, high.y)
               for x in (low.x, high.x)]
    for face in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        builder.add_face(*(corners[index] for index in face))


def add_prism(builder: MeshBuilder, polygon: tuple[tuple[float, float], ...], front: float, back: float) -> None:
    """A grid polygon (y down, in tiles) pushed back from depth front to depth back."""
    front_ids = [builder.add_vertex(to_blender(point, front)) for point in polygon]
    back_ids = [builder.add_vertex(to_blender(point, back)) for point in polygon]
    builder.add_face(*front_ids)
    builder.add_face(*reversed(back_ids))
    count = len(polygon)
    for index in range(count):
        following = (index + 1) % count
        builder.add_face(front_ids[following], front_ids[index], back_ids[index], back_ids[following])
