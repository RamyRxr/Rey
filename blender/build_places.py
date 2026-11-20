"""Builds the demo's places in Blender and renders each one as parallax layers.

Run it from the project folder (a few minutes per place):
    blender -b --factory-startup --python blender/build_places.py -- --all
Options after "--":
    --place KEY      build one place (repeat it for several); KEY is a room key from world.json
    --all            build every place of the demo map
    --only LAYER     render only this layer; the place's other layers keep their last render
    --samples N      render samples (default 32; fewer is faster but noisier)
    --save-blend P   also save the Blender scene (when building one place), to open it in Blender

Each place's layers and layers.json go to assets/art/<key>/; scripts/tools/room_builder.gd adds
them to the room scenes. Preview screens go to blender/build/ (not in git).
"""
from __future__ import annotations

import argparse
import json
import logging
import random
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import preview, render, scenery, stage  # noqa: E402
from rey_art.compose import (MIST_HEIGHT, Context, floor_level, floor_profile, layer_floor,  # noqa: E402
                             layer_specs, make_kit)
from rey_art.grid import RoomGrid, load_room  # noqa: E402
from rey_art.layout import LayerSpec, RoomView  # noqa: E402
from rey_art.places import PLACES, Lighting, PlaceStyle  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
ROOMS = PROJECT / "docs" / "maps" / "rooms"
ART = PROJECT / "assets" / "art"
PREVIEWS = PROJECT / "blender" / "build"
DEFAULT_SAMPLES = 32
FILL_DIRECTION = Vector((0.3, 0.8, -0.5))  # A soft light from the camera's side, the same everywhere.
PREVIEW_FLOOR = 0.7     # Previews frame the floor this far down the screen.
MIST_LIFT = 1.0         # The mist floor sits this far below a layer's floor line.

BUILDERS: dict[str, Callable[[Context], None]] = {
    "sky": scenery.build_sky, "far": scenery.build_far, "mid_far": scenery.build_mid_far,
    "light_shafts": scenery.build_light_shafts, "mid": scenery.build_mid, "near": scenery.build_near,
    "gameplay": stage.build_gameplay, "front_grass": stage.build_front_grass, "foreground": stage.build_foreground,
}


def parse_options(argv: list[str]) -> argparse.Namespace:
    arguments = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser(prog="build_places.py")
    parser.add_argument("--place", action="append", choices=sorted(PLACES), default=[])
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--only", choices=sorted(BUILDERS))
    parser.add_argument("--samples", type=int, default=DEFAULT_SAMPLES)
    parser.add_argument("--save-blend", type=Path)
    options = parser.parse_args(arguments)
    if options.samples < 1:
        parser.error("--samples must be at least 1")
    if not options.all and not options.place:
        parser.error("name a place with --place, or use --all")
    if options.save_blend is not None and (options.all or len(options.place) != 1):
        parser.error("--save-blend works with exactly one --place")
    return options


def add_lights(scene: bpy.types.Scene, lighting: Lighting) -> None:
    lights = render.lights_collection(scene)
    render.add_sun(lights, "Key", Vector(lighting.key_direction), lighting.key_color, lighting.key_strength, 0.08)
    render.add_sun(lights, "Rim", Vector(lighting.rim_direction), lighting.rim_color, lighting.rim_strength, 0.1)
    render.add_sun(lights, "Fill", FILL_DIRECTION, lighting.fill_color, lighting.fill_strength, 0.3)


def build_scene(style: PlaceStyle, grid: RoomGrid, view: RoomView, samples: int) -> tuple[LayerSpec, ...]:
    """Builds every layer of a place into a fresh scene; returns the layer list."""
    scene = render.reset_scene(samples)
    render.set_world(scene, style.lighting.ambient, 1.0)
    add_lights(scene, style.lighting)
    kit = make_kit(style)
    floor = floor_level(grid)
    profile = floor_profile(grid)
    specs = layer_specs(style)
    for spec in specs:
        logging.info("  building %s", spec.name)
        collection = render.layer_collection(scene, spec.name)
        rng = random.Random(f"{style.key}-{spec.name}")
        points = layer_floor(view, profile, spec.scroll)
        BUILDERS[spec.name](Context(collection, kit, style, view, grid, spec, rng, floor, points))
    return specs


def render_place(style: PlaceStyle, specs: tuple[LayerSpec, ...], view: RoomView, floor: float,
                 only: str | None) -> dict[str, object]:
    """Renders the layers, writes layers.json, and returns it."""
    out_dir = ART / style.key
    out_dir.mkdir(parents=True, exist_ok=True)
    previous = _previous_entries(out_dir) if only else {}
    if only is None:
        _clear_renders(out_dir)
    entries: list[dict[str, object]] = []
    for spec in specs:
        if only is not None and spec.name != only:
            if spec.name in previous:
                entries.append(_checked_entry(previous[spec.name], spec, view))
            continue
        logging.info("  rendering %s", spec.name)
        floor_line = view.to_layer((view.width / 2.0, floor), spec.scroll)[1]
        entry = render.render_layer(bpy.context.scene, spec, view, out_dir, (-floor_line - MIST_LIFT, MIST_HEIGHT))
        if entry is not None:
            entries.append(entry)
    manifest_path = render.write_manifest(out_dir, style.key, view, entries)
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def _clear_renders(out_dir: Path) -> None:
    """Removes a place's old layer images before a full render, so none are left over."""
    for old in out_dir.glob(f"*.{render.FILE_EXTENSION}"):
        old.unlink()


def _previous_entries(out_dir: Path) -> dict[str, dict[str, object]]:
    path = out_dir / render.MANIFEST
    if not path.is_file():
        return {}
    return {entry["name"]: entry for entry in json.loads(path.read_text(encoding="utf-8"))["layers"]}


def _checked_entry(entry: dict[str, object], spec: LayerSpec, view: RoomView) -> dict[str, object]:
    """A layer kept from the last render, if it still fits the room; --only can't fix it otherwise."""
    if entry.get("size") != list(view.size_px(spec.scroll)):
        raise ValueError(f"The {spec.name} layer was rendered for another room size. Render every layer.")
    return entry


def write_previews(key: str, manifest: dict[str, object], view: RoomView, floor: float) -> list[Path]:
    """Up to three screens across the room (start, middle, end), framing the main floor."""
    travel_x, travel_y = view.travel()
    camera_y = min(max(floor - view.screen[1] * PREVIEW_FLOOR, 0.0), travel_y)
    stops = sorted({0.0, travel_x / 2.0, travel_x})
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    return [preview.write_preview(ART / key, manifest, (x, camera_y), PREVIEWS / f"{key}_{index}.png")
            for index, x in enumerate(stops)]


def build_place(style: PlaceStyle, options: argparse.Namespace) -> None:
    logging.info("%s", style.key)
    grid = load_room(ROOMS, style.key)
    view = RoomView(float(grid.width), float(grid.height))
    specs = build_scene(style, grid, view, options.samples)
    if options.save_blend is not None:
        blend_path = options.save_blend.resolve()
        blend_path.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    floor = floor_level(grid)
    manifest = render_place(style, specs, view, floor, options.only)
    for path in write_previews(style.key, manifest, view, floor):
        logging.info("  preview %s", path)


def build_separately(keys: list[str], options: argparse.Namespace) -> int:
    """Builds each place in its own Blender process, so memory can't pile up from place to place."""
    shared = ["--samples", str(options.samples)] + (["--only", options.only] if options.only else [])
    for key in keys:
        command = [bpy.app.binary_path, "-b", "--factory-startup", "--python", str(Path(__file__).resolve()),
                   "--", "--place", key, *shared]
        result = subprocess.run(command, check=False)
        if result.returncode != 0:
            logging.error("Building %s failed (exit code %d)", key, result.returncode)
            return result.returncode
    return 0


def main(argv: list[str]) -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    options = parse_options(argv)
    keys = sorted(PLACES) if options.all else options.place
    if len(keys) > 1:
        exit_code = build_separately(keys, options)
    else:
        build_place(PLACES[keys[0]], options)
        exit_code = 0
    if exit_code == 0:
        logging.info("Done: %d place(s) in %s", len(keys), ART)
    return exit_code


if __name__ == "__main__":
    try:
        exit_code = main(sys.argv)
    except Exception:  # Blender would otherwise exit with 0 after a failed script.
        logging.exception("The build failed")
        exit_code = 1
    sys.exit(exit_code)
