"""Scene setup and rendering: one orthographic render per parallax layer, plus layers.json.

Each layer is a collection. Rendering a layer hides every other layer's collection, frames an
orthographic camera on the screen (one tile = 48 px), and writes:
- <layer>.png: the colour layer (transparent, except the sky),
- <layer>_glow.png: its glowing parts as light on black, for layers with has_glow.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

from . import materials
from .layout import PIXELS_PER_TILE, LayerSpec, ScreenView
from .palette import Color

CAMERA_DEPTH = -200.0   # The camera's Y: in front of every layer.
CAMERA_CLIP_START = 0.1
CAMERA_CLIP = 1000.0
LAYER_PREFIX = "Layer_"
LIGHTS = "Lights"
COMPOSITOR = "ReyComposite"
MANIFEST = "layers.json"
HAZE_OFFSET = "haze_offset"
VOLUME_TILE_PX = "4"   # Size of EEVEE's volume cells on screen: smaller makes sharper shafts.
VOLUME_SLICES = 64
TELEPHOTO_DISTANCE = 2000.0  # So far that the fog's depth barely changes its size on screen.
VOLUME_PADDING = 1.0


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


def render_layer(scene: bpy.types.Scene, spec: LayerSpec, view: ScreenView, out_dir: Path) -> dict[str, object]:
    """Renders one layer and returns its layers.json entry."""
    _show_only(scene, spec.name)
    _apply_haze(spec)
    width, height = view.size_px(spec.scroll)
    _frame_camera(scene, width, height, view.window.center, spec.volume_depth)
    entry: dict[str, object] = {
        "name": spec.name, "scroll": spec.scroll, "size": [width, height],
        "top_left": list(view.top_left_px(spec.scroll)), "additive": spec.is_additive, "front": spec.is_front,
        "color": _render_pass(scene, spec, out_dir / f"{spec.name}.png", is_glow=False),
    }
    if spec.has_glow:
        entry["glow"] = _render_pass(scene, spec, out_dir / f"{spec.name}_glow.png", is_glow=True)
    return entry


def write_manifest(out_dir: Path, room_key: str, view: ScreenView, entries: list[dict[str, object]]) -> Path:
    """layers.json: what Godot needs to place each layer (see scenes/tools/art_test.gd)."""
    window = view.window
    manifest = {
        "room": room_key,
        "pixels_per_tile": PIXELS_PER_TILE,
        "screen": [window.left * PIXELS_PER_TILE, window.top * PIXELS_PER_TILE,
                   window.width * PIXELS_PER_TILE, window.height * PIXELS_PER_TILE],
        "margin": [view.margin_x, view.margin_y],
        "layers": entries,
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


def _frame_camera(scene: bpy.types.Scene, width: int, height: int, center: tuple[float, float],
                  volume_depth: tuple[float, float] | None) -> None:
    """Frames the layer: orthographic, or a telephoto camera aimed at the layer's fog volume."""
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = scene.camera
    view_width = max(width, height) / PIXELS_PER_TILE
    if volume_depth is None:
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = view_width
        camera.data.clip_end = CAMERA_CLIP
        camera.location = (center[0], CAMERA_DEPTH, -center[1])
        return
    nearest, farthest = volume_depth
    middle = (nearest + farthest) / 2.0
    camera.data.type = "PERSP"
    camera.data.sensor_fit = "AUTO"
    camera.data.lens = camera.data.sensor_width * TELEPHOTO_DISTANCE / view_width
    camera.data.clip_end = TELEPHOTO_DISTANCE + CAMERA_CLIP
    camera.location = (center[0], middle - TELEPHOTO_DISTANCE, -center[1])
    scene.eevee.volumetric_start = TELEPHOTO_DISTANCE - (middle - nearest) - VOLUME_PADDING
    scene.eevee.volumetric_end = TELEPHOTO_DISTANCE + (farthest - middle) + VOLUME_PADDING


def _render_pass(scene: bpy.types.Scene, spec: LayerSpec, path: Path, is_glow: bool) -> str:
    """Renders the colour or the glow of a layer to path and returns the file name."""
    is_black_backed = is_glow or spec.is_additive
    background = scene.world.node_tree.nodes["Background"].inputs["Strength"]
    ambient = background.default_value
    path.unlink(missing_ok=True)  # So an old render can't pass for a new one.
    try:
        materials.set_glow_pass(is_glow)
        scene.render.film_transparent = not (is_black_backed or spec.is_opaque)
        scene.render.image_settings.color_mode = "RGBA" if scene.render.film_transparent else "RGB"
        if is_black_backed:
            background.default_value = 0.0
        _set_compositor(scene, 0.0 if is_glow else spec.painterly, spec.blur)
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True, scene=scene.name)
    finally:
        background.default_value = ambient
        materials.set_glow_pass(False)
    if not path.is_file():
        raise RuntimeError(f"Blender did not write {path}")
    return path.name


def _set_compositor(scene: bpy.types.Scene, painterly: float, blur: float) -> None:
    """Optional painterly brush (Kuwahara) and blur on the rendered image."""
    tree = bpy.data.node_groups.get(COMPOSITOR) or bpy.data.node_groups.new(COMPOSITOR, "CompositorNodeTree")
    tree.nodes.clear()
    if not tree.interface.items_tree:
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    g = materials.Graph(tree)
    image = g.node("CompositorNodeRLayers").outputs["Image"]
    if painterly > 0.0:
        image = g.node("CompositorNodeKuwahara", {"Image": image, "Size": painterly}).outputs["Image"]
    if blur > 0.0:
        image = g.node("CompositorNodeBlur", {"Image": image, "Size": (blur, blur)}).outputs["Image"]
    g.set(g.node("NodeGroupOutput").inputs[0], image)
    scene.compositing_node_group = tree
