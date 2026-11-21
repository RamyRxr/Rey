"""Scene setup and rendering: one orthographic render per parallax layer, plus layers.json.

Each layer is a collection. Rendering a layer hides every other layer's collection, frames an
orthographic camera on the layer's whole extent (one tile = 48 px), and writes:
- <layer>_<n>.webp: the colour layer (transparent, except the sky), in strips at most 4096 px wide,
- <layer>_glow_<n>.webp: its glowing parts as light on black, for layers with has_glow.
"""
from __future__ import annotations

import json
import math
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

from . import materials
from .layout import PIXELS_PER_TILE, LayerSpec, RoomView
from .palette import Color

CAMERA_DEPTH = -200.0   # The camera's Y: in front of every layer.
CAMERA_CLIP_START = 0.1
CAMERA_CLIP = 1000.0
LAYER_PREFIX = "Layer_"
LIGHTS = "Lights"
COMPOSITOR = "ReyComposite"
MANIFEST = "layers.json"
HAZE_OFFSET = "haze_offset"
VOLUME_TILE_PX = "8"   # Size of EEVEE's volume cells on screen (the shafts are blurred anyway).
VOLUME_SLICES = 64
TELEPHOTO_DISTANCE = 2000.0  # So far that the fog's depth barely changes its size on screen.
VOLUME_PADDING = 1.0
FILE_FORMAT = "WEBP"     # About five times smaller than PNG; Godot imports it directly.
FILE_EXTENSION = "webp"
FILE_QUALITY = 92
STRIP_PX = 4096          # The widest a saved image gets; wider layers are saved as several strips.
SECTION_PAD = 64         # Extra pixels rendered on each side of a strip, then cut off.
RENDER_SUFFIX = ".png"   # Each section renders losslessly to a temporary file first.
PARTIAL_SUFFIX = ".part"  # Strips are written under this suffix, then renamed when complete.
CHANNELS = 4


def reset_scene(samples: int) -> bpy.types.Scene:
    """An empty scene with the render settings every layer uses."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_shadows = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    scene.render.use_compositing = True
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.eevee.use_volumetric_shadows = True
    scene.eevee.use_volume_custom_range = True
    scene.eevee.volumetric_tile_size = VOLUME_TILE_PX
    scene.eevee.volumetric_samples = VOLUME_SLICES
    _add_camera(scene)
    return scene


def set_world(scene: bpy.types.Scene, color: Color, strength: float) -> None:
    """The ambient light that fills every shadow."""
    world = bpy.data.worlds.new("Night")
    scene.world = world
    background = world.node_tree.nodes.get("Background") if world.node_tree is not None else None
    if background is None:
        raise RuntimeError("The new world has no Background node (this needs Blender 5 or newer)")
    background.inputs["Color"].default_value = color
    background.inputs["Strength"].default_value = strength


def _add_camera(scene: bpy.types.Scene) -> None:
    camera = bpy.data.cameras.new("LayerCamera")
    camera.type = "ORTHO"
    camera.clip_start = CAMERA_CLIP_START
    camera.clip_end = CAMERA_CLIP
    camera_object = bpy.data.objects.new("LayerCamera", camera)
    camera_object.rotation_euler = (math.radians(90.0), 0.0, 0.0)  # Looks along +Y, with Z up.
    scene.collection.objects.link(camera_object)
    scene.camera = camera_object


def layer_collection(scene: bpy.types.Scene, name: str) -> bpy.types.Collection:
    """A new collection that holds one layer's objects (and lights that only light that layer)."""
    collection = bpy.data.collections.new(LAYER_PREFIX + name)
    scene.collection.children.link(collection)
    return collection


def lights_collection(scene: bpy.types.Scene) -> bpy.types.Collection:
    """Lights that shine on every layer."""
    existing = bpy.data.collections.get(LIGHTS)
    if existing is not None:
        return existing
    collection = bpy.data.collections.new(LIGHTS)
    scene.collection.children.link(collection)
    return collection


def add_sun(collection: bpy.types.Collection, name: str, direction: Vector, color: Color, strength: float,
            softness: float, lights_volumes: bool = False) -> bpy.types.Object:
    """A directional light shining along direction. softness is its angle in radians.

    Only lights with lights_volumes shine into fog volumes (the light shafts layer).
    """
    light = bpy.data.lights.new(name, "SUN")
    light.color = color[:3]
    light.energy = strength
    light.angle = softness
    light.volume_factor = 1.0 if lights_volumes else 0.0
    sun = bpy.data.objects.new(name, light)
    sun.rotation_euler = direction.normalized().to_track_quat("-Z", "Y").to_euler()
    collection.objects.link(sun)
    return sun


def add_point_light(collection: bpy.types.Collection, position: Vector, color: Color, power: float,
                    radius: float) -> bpy.types.Object:
    """A soft point light (power in watts, radius in tiles), such as the glow of a mushroom cluster."""
    light = bpy.data.lights.new("Glow", "POINT")
    light.color = color[:3]
    light.energy = power
    light.shadow_soft_size = radius
    lamp = bpy.data.objects.new("Glow", light)
    lamp.location = position
    collection.objects.link(lamp)
    return lamp


def render_layer(scene: bpy.types.Scene, spec: LayerSpec, view: RoomView, out_dir: Path,
                 mist: tuple[float, float]) -> dict[str, object] | None:
    """Renders one layer of a room and returns its layers.json entry; None if the layer is empty.

    mist is (floor_z, height): where this layer's low mist sits (materials.set_mist).
    """
    collection = bpy.data.collections.get(LAYER_PREFIX + spec.name)
    if collection is None or not collection.all_objects:
        return None
    _show_only(scene, spec.name)
    _apply_haze(spec)
    materials.set_mist(*mist)
    full_width, full_height = view.size_px(spec.scroll)
    frame = Frame(math.ceil(full_width * spec.resolution), math.ceil(full_height * spec.resolution),
                  PIXELS_PER_TILE * spec.resolution)
    entry: dict[str, object] = {
        "name": spec.name, "scroll": spec.scroll, "size": [full_width, full_height],
        "scale": 1.0 / spec.resolution, "additive": spec.is_additive,
        "front": spec.is_front, "color": _render_pass(scene, spec, out_dir, spec.name, frame, False),
    }
    if spec.has_glow:
        entry["glow"] = _render_pass(scene, spec, out_dir, f"{spec.name}_glow", frame, True)
    return entry


def render_sprite(scene: bpy.types.Scene, spec: LayerSpec, box: tuple[float, float, float, float],
                  path: Path) -> dict[str, object]:
    """Renders one sprite: the collection of spec (Layer_<spec.name>) alone, hazed like its layer,
    framed on box (left, top, right, bottom in tiles, y down), on a transparent background.

    Returns its size in pixels and where its top-left sits, in tiles.
    """
    left, top, right, bottom = box
    if right <= left or bottom <= top:
        raise ValueError(f"The sprite box {box} is empty")
    _show_only(scene, spec.name)
    _apply_haze(spec)
    width, height = (math.ceil((right - left) * PIXELS_PER_TILE), math.ceil((bottom - top) * PIXELS_PER_TILE))
    scene.render.resolution_x, scene.render.resolution_y = width, height
    camera = scene.camera
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(width, height) / PIXELS_PER_TILE
    camera.data.clip_end = CAMERA_CLIP
    camera.location = ((left + right) / 2.0, CAMERA_DEPTH, -(top + bottom) / 2.0)
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    _set_compositor(scene, 0.0, spec.blur)
    temporary = Path(tempfile.gettempdir()) / f"rey_{os.getpid()}_{path.stem}{RENDER_SUFFIX}"
    temporary.unlink(missing_ok=True)
    scene.render.filepath = str(temporary)
    try:
        bpy.ops.render.render(write_still=True, scene=scene.name)
        if not temporary.is_file():
            raise RuntimeError(f"Blender did not write {temporary}")
        pixels = _load_pixels(temporary)
    finally:
        temporary.unlink(missing_ok=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    _save_webp(pixels, path)
    return {"size": [width, height], "origin": [left, top]}


def write_manifest(out_dir: Path, room_key: str, view: RoomView, entries: list[dict[str, object]],
                   extras: dict[str, object] | None = None) -> Path:
    """layers.json: what Godot needs to stack a room's layers (see scripts/components/room_art.gd),
    plus any extras (moving props, lights, smoke, water, animals: scripts/tools/room_life_builder.gd)."""
    manifest = {
        "room": room_key,
        "pixels_per_tile": PIXELS_PER_TILE,
        "room_tiles": [view.width, view.height],
        "screen_tiles": list(view.screen),
        "layers": entries,
        **(extras or {}),
    }
    path = out_dir / MANIFEST
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return path


def _show_only(scene: bpy.types.Scene, name: str) -> None:
    for child in scene.view_layers[0].layer_collection.children:
        if child.name.startswith(LAYER_PREFIX):
            child.exclude = child.name != LAYER_PREFIX + name


def _apply_haze(spec: LayerSpec) -> None:
    """Sets the haze custom properties the materials read. An object's own "haze_offset"
    property pushes it a little further into (or out of) its layer's haze."""
    collection = bpy.data.collections.get(LAYER_PREFIX + spec.name)
    if collection is None:
        raise KeyError(f"No collection for the layer {spec.name}")
    mist_color = spec.fog_color if spec.mist_color is None else spec.mist_color
    for obj in collection.all_objects:
        obj["haze"] = min(1.0, max(0.0, spec.haze + float(obj.get(HAZE_OFFSET, 0.0))))
        obj["mist"] = spec.mist
        obj["fog_color"] = spec.fog_color[:3]
        obj["mist_color"] = mist_color[:3]


@dataclass(frozen=True)
class Frame:
    """A layer image's size in rendered pixels, and how many of them make a tile."""

    width: int
    height: int
    pixels_per_tile: float

    def sections(self) -> list[tuple[int, int]]:
        """The [left, right) pixel ranges rendered one at a time: none wider than STRIP_PX."""
        return [(left, min(self.width, left + STRIP_PX)) for left in range(0, self.width, STRIP_PX)]


def _frame_camera(scene: bpy.types.Scene, frame: Frame, left: int, right: int,
                  volume_depth: tuple[float, float] | None) -> None:
    """Frames the pixel columns [left, right) of a layer: orthographic, or a telephoto camera
    aimed at the layer's fog volume."""
    scene.render.resolution_x = right - left
    scene.render.resolution_y = frame.height
    camera = scene.camera
    view_width = max(right - left, frame.height) / frame.pixels_per_tile
    center_x = (left + right) / 2.0 / frame.pixels_per_tile
    center_y = frame.height / 2.0 / frame.pixels_per_tile
    if volume_depth is None:
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = view_width
        camera.data.clip_end = CAMERA_CLIP
        camera.location = (center_x, CAMERA_DEPTH, -center_y)
        return
    nearest, farthest = volume_depth
    middle = (nearest + farthest) / 2.0
    camera.data.type = "PERSP"
    camera.data.sensor_fit = "AUTO"
    camera.data.lens = camera.data.sensor_width * TELEPHOTO_DISTANCE / view_width
    camera.data.clip_end = TELEPHOTO_DISTANCE + CAMERA_CLIP
    camera.location = (center_x, middle - TELEPHOTO_DISTANCE, -center_y)
    scene.eevee.volumetric_start = TELEPHOTO_DISTANCE - (middle - nearest) - VOLUME_PADDING
    scene.eevee.volumetric_end = TELEPHOTO_DISTANCE + (farthest - middle) + VOLUME_PADDING


def _render_pass(scene: bpy.types.Scene, spec: LayerSpec, out_dir: Path, stem: str, frame: Frame,
                 is_glow: bool) -> list[dict[str, object]]:
    """Renders the colour or the glow of a layer, one section at a time, saved as strips.

    Each section is rendered with SECTION_PAD extra pixels on both sides, cut off afterwards, so
    the painterly filter and blur see across the joins and leave no seams. Rendering sections
    also avoids very wide renders, which crash Blender 5.3 when it writes them.
    """
    for old in [*out_dir.glob(f"{stem}_[0-9]*.{FILE_EXTENSION}"), out_dir / f"{stem}.{FILE_EXTENSION}"]:
        old.unlink(missing_ok=True)
    is_black_backed = is_glow or spec.is_additive
    background = scene.world.node_tree.nodes["Background"].inputs["Strength"]
    ambient = background.default_value
    try:
        materials.set_glow_pass(is_glow)
        scene.render.film_transparent = not (is_black_backed or spec.is_opaque)
        scene.render.image_settings.color_mode = "RGBA" if scene.render.film_transparent else "RGB"
        if is_black_backed:
            background.default_value = 0.0
        _set_compositor(scene, 0.0 if is_glow else spec.painterly, spec.blur)
        return [_render_strip(scene, spec, out_dir, f"{stem}_{index}", frame, section)
                for index, section in enumerate(frame.sections())]
    finally:
        background.default_value = ambient
        materials.set_glow_pass(False)


def _render_strip(scene: bpy.types.Scene, spec: LayerSpec, out_dir: Path, name: str, frame: Frame,
                  section: tuple[int, int]) -> dict[str, object]:
    left, right = section
    padded_left, padded_right = max(0, left - SECTION_PAD), min(frame.width, right + SECTION_PAD)
    _frame_camera(scene, frame, padded_left, padded_right, spec.volume_depth)
    # Rendered outside the project, so an open Godot editor never imports a half-written file.
    path = Path(tempfile.gettempdir()) / f"rey_{os.getpid()}_{name}{RENDER_SUFFIX}"
    path.unlink(missing_ok=True)  # So an old render can't pass for a new one.
    scene.render.filepath = str(path)
    try:
        bpy.ops.render.render(write_still=True, scene=scene.name)
        if not path.is_file():
            raise RuntimeError(f"Blender did not write {path}")
        pixels = _load_pixels(path)
    finally:
        path.unlink(missing_ok=True)
    file_name = f"{name}.{FILE_EXTENSION}"
    _save_webp(pixels[:, left - padded_left:right - padded_left], out_dir / file_name)
    return {"file": file_name, "x": left}


def _load_pixels(path: Path) -> np.ndarray:
    """An image's pixels as rows (bottom row first, as Blender stores them) of RGBA values."""
    image = bpy.data.images.load(str(path), check_existing=False)
    try:
        width, height = image.size
        pixels = np.empty(width * height * CHANNELS, dtype=np.float32)
        image.pixels.foreach_get(pixels)
    finally:
        bpy.data.images.remove(image)
    return pixels.reshape(height, width, CHANNELS)


def _save_webp(pixels: np.ndarray, path: Path) -> None:
    """Saves under a name Godot ignores, then renames: an open editor only sees finished files."""
    height, width = pixels.shape[:2]
    partial = path.with_name(path.name + PARTIAL_SUFFIX)
    image = bpy.data.images.new(path.stem, width, height, alpha=True)
    try:
        image.pixels.foreach_set(np.ascontiguousarray(pixels).ravel())
        image.filepath_raw = str(partial)
        image.file_format = FILE_FORMAT
        image.save(quality=FILE_QUALITY)
    finally:
        bpy.data.images.remove(image)
    if not partial.is_file():
        raise RuntimeError(f"Blender did not write {partial}")
    os.replace(partial, path)


def _set_compositor(scene: bpy.types.Scene, painterly: float, blur: float) -> None:
    """Optional painterly brush (Kuwahara) and blur on the rendered image."""
    tree = bpy.data.node_groups.get(COMPOSITOR) or bpy.data.node_groups.new(COMPOSITOR, "CompositorNodeTree")
    tree.nodes.clear()
    if not tree.interface.items_tree:
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    g = materials.Graph(tree)
    image = g.node("CompositorNodeRLayers").outputs["Image"]
    if painterly > 0.0:
        image = g.node("CompositorNodeKuwahara", {"Image": image, "Size": painterly,
                                                  "High Precision": True}).outputs["Image"]  # No banding.
    if blur > 0.0:
        image = g.node("CompositorNodeBlur", {"Image": image, "Size": (blur, blur)}).outputs["Image"]
    g.set(g.node("NodeGroupOutput").inputs[0], image)
    scene.compositing_node_group = tree
