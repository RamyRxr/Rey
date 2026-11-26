"""The painted room as an animated Blender scene, built from the layers in assets/art/<room>/.

One unit is a tile. Each layer is a picture on a plane, moved by its material the same way the
Godot shaders move it, and slides with the camera as its Parallax2D does. Everything repeats
every motion.LOOP_SECONDS, so the animation loops without a seam.
"""
from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path

import bpy

from . import painted_motion as motion
from .layout import PIXELS_PER_TILE
from .shader_math import Value, constant, seconds, vector

TILE = float(PIXELS_PER_TILE)
FRAMES_PER_SECOND = 30
LOOP_FRAMES = round(motion.LOOP_SECONDS * FRAMES_PER_SECOND)
PAN_LOOPS = 2                  # The camera crosses the room and comes back in this many loops.
SKIPPED_LAYERS = ("river_front", "shore")  # They only cover Rey.
LAYER_GAP = 0.5                # Depth between layers (only their order shows).
PIECE_GAP = 0.02
CAMERA_DISTANCE = 30.0
SMOKE_DRIFT_PX = 13.0
RIPPLE_PX = 5.0
FALL_PX = 46.0
FALL_SECONDS = 1.5
STILL_FALL = 1.0               # Tiles.
FIREFLIES = 46
FIREFLY_COLOR = (0.75, 0.9, 0.4)
SAIL_TURNS = 2                 # Quarter turns per loop (about Godot's speed): the four sails look the same after each.


@dataclass(frozen=True)
class Room:
    scene: bpy.types.Scene
    folder: Path
    manifest: dict
    camera: bpy.types.Object
    strength: float            # 0 shows the painting standing still, 1 moving.


def build(folder: Path, strength: float = 1.0, has_pan: bool = True) -> Room:
    """A new scene with the room whose layers.json is in the folder."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    manifest = json.loads((folder / "layers.json").read_text(encoding="utf-8"))
    room = Room(scene, folder, manifest, _camera(scene, manifest, has_pan), strength)
    _set_up_scene(room, has_pan)
    depths: dict[str, float] = {}
    layers: dict[str, bpy.types.Object] = {}
    for index, entry in enumerate(entry for entry in manifest["layers"] if entry["name"] not in SKIPPED_LAYERS):
        holder = _layer_holder(room, entry, -LAYER_GAP * index)
        layers[entry["name"]] = holder
        depths[entry["name"]] = 0.0
        for strip in entry["color"]:
            _add_picture(room, f"{entry['name']}_picture", folder / strip["file"], (strip["x"], strip["y"]), holder,
                         entry.get("motion", {}))
    for prop in manifest["props"]:
        depths[prop["layer"]] += PIECE_GAP
        side = 1.0 if prop.get("behind") else -1.0
        _add_piece(room, prop, layers[prop["layer"]], side * depths[prop["layer"]])
    if strength > 0.0:
        _add_lights(room, layers)
        if not manifest.get("indoors", False):
            _add_fireflies(room, layers["gameplay"])
    return room


# --- The scene and its camera --------------------------------------------------------------------

def _set_up_scene(room: Room, has_pan: bool) -> None:
    scene = room.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 4
    scene.view_settings.view_transform = "Standard"
    scene.render.fps = FRAMES_PER_SECOND
    scene.frame_start, scene.frame_end = 0, LOOP_FRAMES * (PAN_LOOPS if has_pan else 1) - 1
    world = bpy.data.worlds.new("Dark")
    world.color = (0.0, 0.0, 0.0)
    scene.world = world


def _camera(scene: bpy.types.Scene, manifest: dict, has_pan: bool) -> bpy.types.Object:
    width, height = manifest["room_tiles"]
    screen_width, screen_height = manifest["screen_tiles"]
    data = bpy.data.cameras.new("Camera")
    data.type = "ORTHO"
    data.ortho_scale = screen_width if has_pan else width
    data.clip_end = CAMERA_DISTANCE * 2.0
    camera = bpy.data.objects.new("Camera", data)
    scene.collection.objects.link(camera)
    camera.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    camera.location = (width / 2.0, -CAMERA_DISTANCE, -height / 2.0)
    scene.camera = camera
    if has_pan:
        reach = (width - screen_width) / 2.0
        fall = max(0.0, (height - screen_height) / 2.0)
        fall = fall if fall > STILL_FALL else 0.0  # Rooms about a screen tall: no drift.
        turn = f"cos(frame * {math.tau / (LOOP_FRAMES * PAN_LOOPS):.8f})"
        _drive(camera, "location", 0, f"{width / 2.0} - {reach} * {turn}")
        _drive(camera, "location", 2, f"{-height / 2.0} + {fall} * {turn}")  # From the top left to the bottom right.
        scene.render.resolution_x, scene.render.resolution_y = round(screen_width * TILE), round(screen_height * TILE)
    else:
        scene.render.resolution_x, scene.render.resolution_y = round(width * TILE), round(height * TILE)
    return camera


def _drive(target: bpy.types.ID, path: str, index: int, expression: str) -> bpy.types.Driver:
    driver = target.driver_add(path, index).driver
    driver.type = "SCRIPTED"
    driver.expression = expression
    return driver


def _layer_holder(room: Room, entry: dict, depth: float) -> bpy.types.Object:
    """Slides with the camera: a layer that scrolls at s moves with the camera by 1 - s."""
    holder = bpy.data.objects.new(entry["name"], None)
    room.scene.collection.objects.link(holder)
    screen_width, screen_height = room.manifest["screen_tiles"]
    slip = 1.0 - entry["scroll"]
    for axis, name, half in ((0, "x", -screen_width / 2.0), (2, "z", screen_height / 2.0)):
        driver = _drive(holder, "location", axis, f"(camera_{name} + {half}) * {slip:.4f}")
        variable = driver.variables.new()
        variable.name = f"camera_{name}"
        variable.targets[0].id = room.camera
        variable.targets[0].data_path = f"location.{name}"
    holder.location.y = depth
    return holder


# --- Pictures ------------------------------------------------------------------------------------

def _add_picture(room: Room, name: str, path: Path, at: tuple[float, float], holder: bpy.types.Object,
                 move: dict) -> bpy.types.Object:
    """An image on a plane, its top-left corner at a point of the layer (px, y down)."""
    image = bpy.data.images.load(str(path), check_existing=True)
    image.alpha_mode = "STRAIGHT"
    width, height = image.size
    plane = _plane(room, name, at[0] / TILE, -at[1] / TILE, width / TILE, height / TILE, holder, 0.0)
    plane.data.materials.append(_picture_material(room, name, image, at, move))
    return plane


def _plane(room: Room, name: str, left: float, top: float, width: float, height: float, holder: bpy.types.Object,
           depth: float) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    corners = [(left, 0.0, top - height), (left + width, 0.0, top - height), (left + width, 0.0, top), (left, 0.0, top)]
    mesh.from_pydata(corners, [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new(name="UVMap")
    for loop, uv in enumerate(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        layer.data[loop].uv = uv
    plane = bpy.data.objects.new(name, mesh)
    room.scene.collection.objects.link(plane)
    plane.parent = holder
    plane.location = (0.0, depth, 0.0)
    return plane


def _picture_material(room: Room, name: str, image: bpy.types.Image, at: tuple[float, float], move: dict) \
        -> bpy.types.Material:
    material, tree = _new_material(name)
    width, height = image.size
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    tree.links.new(coordinates.outputs["UV"], split.inputs[0])
    u, v = Value(tree, split.outputs[0]), Value(tree, split.outputs[1])
    x, y = u * width + at[0], (v * -1.0 + 1.0) * height + at[1]
    offset_x, offset_y, light, opacity = _motion(room, tree, move, x, y)
    texture = tree.nodes.new("ShaderNodeTexImage")
    texture.image = image
    texture.extension = "EXTEND"
    tree.links.new(vector(u - offset_x / width, v + offset_y / height), texture.inputs[0])
    emission = tree.nodes.new("ShaderNodeEmission")
    color = texture.outputs["Color"]
    if move.get("kind") == "fall" and room.strength > 0.0:
        color = _falling(tree, texture, u, v, y, move)
    tree.links.new(color, emission.inputs["Color"])
    if light is not None:
        bright = _glint(tree, texture, light)
        tree.links.new(bright.socket, emission.inputs["Strength"])
    alpha = Value(tree, texture.outputs["Alpha"])
    _blend(tree, emission, alpha * opacity if opacity is not None else alpha)
    return material


def _new_material(name: str) -> tuple[bpy.types.Material, bpy.types.NodeTree]:
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.surface_render_method = "BLENDED"
    tree = material.node_tree
    tree.nodes.clear()
    return material, tree


def _blend(tree: bpy.types.NodeTree, emission: bpy.types.Node, alpha: Value) -> None:
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    mix = tree.nodes.new("ShaderNodeMixShader")
    tree.links.new(alpha.socket, mix.inputs[0])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(emission.outputs[0], mix.inputs[2])
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(mix.outputs[0], out.inputs[0])


# --- Motion (the same sums as assets/shaders/painted_*.gdshader) -----------------------------------

def _motion(room: Room, tree: bpy.types.NodeTree, move: dict, x: Value, y: Value) \
        -> tuple[Value, Value, Value | None, Value | None]:
    """The offset to look the picture up at (px), the water's sparkle and the smoke's opacity."""
    still = constant(tree, 0.0)
    if not move or room.strength <= 0.0:
        return still, still, None, None
    turn = seconds(tree, FRAMES_PER_SECOND) * (math.tau / motion.LOOP_SECONDS)
    kind = move["kind"]
    if kind == "wind":
        sway, rustle = _wind_weights(room, tree, move, x, y)
        offset_x, offset_y = _wind(turn, x, y, sway, rustle)
        return offset_x, offset_y, None, None
    if kind == "water":
        return _water(turn, x, y, move)
    if kind == "smoke":
        return _smoke(turn, y, move)
    if kind == "shear":
        depth = y - move["pivot_y"]
        lean = -math.tan(math.radians(move["degrees"]))  # Godot's skew leans the bottom left first.
        return (turn * (motion.LOOP_SECONDS / move["seconds"])).sin() * depth * lean, still, None, None
    if kind == "fall":
        return still, still, None, None  # _falling() moves it.
    if kind == "flicker":
        waver = (turn * 13.0).sin() * 0.6 + (turn * 29.0).sin() * 0.4
        return still, still, None, waver * move["amount"] + 1.0
    raise ValueError(f"Unknown motion {kind!r}")


def _wind_weights(room: Room, tree: bpy.types.NodeTree, move: dict, x: Value, y: Value) -> tuple[Value, Value]:
    if not move["map"]:
        return constant(tree, move["sway"]), constant(tree, move["rustle"])
    left, top, width, height = move["rect"]
    texture = tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(room.folder / move["map"]), check_existing=True)
    texture.image.colorspace_settings.name = "Non-Color"
    texture.extension = "EXTEND"
    tree.links.new(vector((x - left) / width, (y - top) / height * -1.0 + 1.0), texture.inputs[0])
    split = tree.nodes.new("ShaderNodeSeparateColor")
    tree.links.new(texture.outputs["Color"], split.inputs[0])
    return Value(tree, split.outputs[0]), Value(tree, split.outputs[1])


def _wind(turn: Value, x: Value, y: Value, sway: Value, rustle: Value) -> tuple[Value, Value]:
    slow = (turn * 2.0 + x * 0.0045 - y * 0.004).sin() * 0.62 + (turn * 5.0 + x * 0.011 - y * 0.009).sin() * 0.38
    lift = (turn * 2.0 + x * 0.006).cos() * 0.22
    flutter_x = (turn * 9.0 + x * 0.055 + y * 0.035).sin()
    flutter_y = (turn * 8.0 + x * 0.04 - y * 0.06).cos()
    far, quick = sway * motion.SWAY_PX, rustle * motion.RUSTLE_PX
    return far * slow + quick * flutter_x, far * lift + quick * flutter_y


def _water(turn: Value, x: Value, y: Value, move: dict) -> tuple[Value, Value, Value, None]:
    near = ((y - move["top"]) / (move["bottom"] - move["top"])).clamped()
    rows = near.sqrt() * 34.0
    shift = (rows * 1.7 - turn * 7.0 + x * 0.006).sin() * 0.6 + (rows * 3.1 + turn * 5.0 - x * 0.011).sin() * 0.4
    rise = (turn * 4.0 + x * 0.02 + rows).sin() * 0.35
    reach = (near * 0.85 + 0.15) * (near / 0.06).smoothed() * RIPPLE_PX
    sparkle = (turn * 6.0 + x * 0.045 + rows * 5.0).sin() * 0.5 + 0.5
    return shift * reach, rise * reach, sparkle * sparkle - 0.3, None


def _smoke(turn: Value, y: Value, move: dict) -> tuple[Value, Value, None, Value]:
    height = ((y * -1.0 + move["bottom"]) / (move["bottom"] - move["top"])).clamped()
    reach = height * SMOKE_DRIFT_PX
    offset_x = (turn * 3.0 - height * 7.0).sin() + (turn * 7.0 - height * 17.0).sin() * 0.35
    offset_y = (turn * 4.0 - height * 9.0).sin() * 0.6
    return offset_x * reach, offset_y * reach, None, (turn * 5.0 - height * 11.0).sin() * 0.14 + 0.86


def _falling(tree: bpy.types.NodeTree, texture: bpy.types.Node, u: Value, v: Value, y: Value, move: dict) \
        -> bpy.types.NodeSocket:
    """A waterfall's colour: two copies sliding down, fading into each other."""
    phase = (seconds(tree, FRAMES_PER_SECOND) / FALL_SECONDS).math("FRACT")
    first = _slid(tree, texture, u, v, y, phase, move)
    second = _slid(tree, texture, u, v, y, (phase + 0.5).math("FRACT"), move)
    return _mixed(tree, first, second, (phase * 2.0 - 1.0).math("ABSOLUTE"))


def _slid(tree: bpy.types.NodeTree, texture: bpy.types.Node, u: Value, v: Value, y: Value, phase: Value, move: dict) \
        -> bpy.types.NodeSocket:
    source = (y - (phase - 0.5) * FALL_PX).math("MAXIMUM", move["top"]).math("MINIMUM", move["bottom"])
    copy = tree.nodes.new("ShaderNodeTexImage")
    copy.image = texture.image
    copy.extension = "EXTEND"
    tree.links.new(vector(u, v - (source - y) / texture.image.size[1]), copy.inputs[0])
    share = (Value(tree, copy.outputs["Alpha"]) * 2.0).smoothed()
    return _mixed(tree, texture.outputs["Color"], copy.outputs["Color"], share)


def _mixed(tree: bpy.types.NodeTree, first: bpy.types.NodeSocket, second: bpy.types.NodeSocket, share: Value) \
        -> bpy.types.NodeSocket:
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    tree.links.new(share.socket, mix.inputs["Factor"])
    tree.links.new(first, next(socket for socket in mix.inputs if socket.name == "A" and socket.type == "RGBA"))
    tree.links.new(second, next(socket for socket in mix.inputs if socket.name == "B" and socket.type == "RGBA"))
    return next(socket for socket in mix.outputs if socket.type == "RGBA")


def _glint(tree: bpy.types.NodeTree, texture: bpy.types.Node, sparkle: Value) -> Value:
    grey = tree.nodes.new("ShaderNodeRGBToBW")
    tree.links.new(texture.outputs["Color"], grey.inputs[0])
    bright = ((Value(tree, grey.outputs[0]) - 0.12) / 0.28).smoothed()
    return bright * sparkle * 0.5 + 1.0


# --- Pieces, lights and fireflies -----------------------------------------------------------------

def _add_piece(room: Room, prop: dict, holder: bpy.types.Object, depth: float) -> None:
    info = room.manifest["sprites"][prop["sprite"]]
    origin = (info["origin"][0] * TILE, info["origin"][1] * TILE)
    kind = prop["motion"]
    move = {"kind": "shear", "pivot_y": 0.0, "degrees": prop["degrees"], "seconds": prop["seconds"]} \
        if prop.get("shear") else {"kind": "flicker", "amount": prop["amount"]} if kind == "flicker" else {}
    pivot = bpy.data.objects.new(f"{prop['sprite']}_pivot", None)
    room.scene.collection.objects.link(pivot)
    pivot.parent = holder
    pivot.location = (prop["x"], depth, -prop["y"])
    _add_picture(room, prop["sprite"], room.folder / info["file"], origin, pivot, move)
    if room.strength <= 0.0 or move:
        return
    turn = math.tau / LOOP_FRAMES
    if kind == "spin":
        _drive(pivot, "rotation_euler", 1, f"frame * {SAIL_TURNS * math.pi / 2.0 / LOOP_FRAMES:.8f}")
    elif kind in ("pendulum", "bob"):
        swings = motion.LOOP_SECONDS / prop["seconds"]
        rock = swings / 2.0 if kind == "bob" else swings
        _drive(pivot, "rotation_euler", 1, f"{math.radians(prop['degrees']):.6f} * sin(frame * {turn * rock:.8f})")
        if kind == "bob":
            _drive(pivot, "location", 2, f"{-prop['y']:.5f} - {prop['lift'] / TILE:.5f} * sin(frame * {turn * swings:.8f})")


def _add_lights(room: Room, layers: dict[str, bpy.types.Object]) -> None:
    for index, light in enumerate(room.manifest["lights"]):
        color = tuple(_linear(int(light["color"][at:at + 2], 16) / 255.0) for at in (1, 3, 5))
        radius = light["radius"]
        plane = _plane(room, f"light_{index}", -radius, radius, radius * 2.0, radius * 2.0, layers[light["layer"]],
                       -LAYER_GAP / 2.0)
        plane.location.x, plane.location.z = light["x"], -light["y"]
        plane.data.materials.append(_light_material(f"light_{index}", color, light["energy"], light["flicker"], index))


def _linear(channel: float) -> float:
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def _light_material(name: str, color: tuple[float, ...], energy: float, flicker: float, phase: float) \
        -> bpy.types.Material:
    """A soft round light added over what is behind it."""
    material, tree = _new_material(name)
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    tree.links.new(coordinates.outputs["UV"], split.inputs[0])
    u, v = Value(tree, split.outputs[0]) * 2.0 - 1.0, Value(tree, split.outputs[1]) * 2.0 - 1.0
    falloff = ((u * u + v * v).sqrt() * -1.0 + 1.0).clamped()
    turn = seconds(tree, FRAMES_PER_SECOND) * (math.tau / motion.LOOP_SECONDS)
    waver = (turn * 13.0 + phase * 2.1).sin() * 0.6 + (turn * 29.0 + phase).sin() * 0.4
    emission = tree.nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (*color, 1.0)
    tree.links.new((falloff * falloff * energy * (waver * flicker + 1.0)).socket, emission.inputs["Strength"])
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    add = tree.nodes.new("ShaderNodeAddShader")
    tree.links.new(clear.outputs[0], add.inputs[0])
    tree.links.new(emission.outputs[0], add.inputs[1])
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(add.outputs[0], out.inputs[0])
    return material


def _add_fireflies(room: Room, holder: bpy.types.Object) -> None:
    rng = random.Random("fireflies")
    width = room.manifest["room_tiles"][0]
    turn = math.tau / LOOP_FRAMES
    for index in range(FIREFLIES):
        size = rng.uniform(0.08, 0.2)
        plane = _plane(room, f"firefly_{index}", -size, size, size * 2.0, size * 2.0, holder, -LAYER_GAP * 0.8)
        x, z = rng.uniform(0.0, width), -rng.uniform(8.0, 17.6)
        for axis, (middle, reach) in {0: (x, rng.uniform(0.4, 1.2)), 2: (z, rng.uniform(0.2, 0.7))}.items():
            _drive(plane, "location", axis, f"{middle:.3f} + {reach:.3f} * sin(frame * {turn * rng.choice((1, 2, 3)):.8f}"
                                            f" + {rng.uniform(0.0, math.tau):.3f})")
        plane.data.materials.append(_light_material(f"firefly_{index}", FIREFLY_COLOR, rng.uniform(0.5, 1.1), 0.8, index))
