"""Builds Rey's Home (room 1) in the ink look and renders it for Godot.

Out of use since 2026-12-05: Rey's Home is now cut from its night picture (docs/visual_plan.md,
section 15). Without --preview this would overwrite that room's art in assets/art/reys_home/.

Run from the project folder:
    blender -b --factory-startup --python blender/build_reys_home.py -- [--scheme teal|golden]
        [--preview CAMERA_X] [--samples N]

Without --preview it renders every layer (assets/art/reys_home/<layer>_N.webp), every moving sprite
(assets/art/reys_home/sprites/) and layers.json, which scripts/tools/room_builder.gd reads.
With --preview it renders one 1920x1080 screen, all layers stacked with the camera's left edge at
CAMERA_X tiles, to blender/build/reys_home_<scheme>_preview.png (the moving sprites stand still
there). --scheme picks the colours (rey_art/schemes.py); teal, the one chosen for the game, is the default.
"""
from __future__ import annotations

import argparse
import logging
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import home_common, home_layers, home_sprites, materials, render  # noqa: E402
from rey_art.schemes import DEFAULT_SCHEME, SCHEMES  # noqa: E402
from rey_art.grid import load_room  # noqa: E402
from rey_art.layout import PIXELS_PER_TILE, LayerSpec, RoomView  # noqa: E402
from rey_art.palette import hex_color  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
ROOMS_DIR = PROJECT / "docs" / "maps" / "rooms"
OUT_DIR = PROJECT / "assets" / "art" / home_common.ROOM_KEY
BUILD_DIR = PROJECT / "blender" / "build"
SEED = "reys-home"
MIST_HEIGHT = 5.0
LAYER_FLOORS = {"sky": 0.0, "far": 15.6, "mid_far": 16.5, "mid": 17.3, "near": 17.85, "gameplay": 18.0,
                "foreground": 23.0}  # Where each layer's low mist sits (layer y).

log = logging.getLogger("build_reys_home")


def parse_options(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--preview", type=float, default=None, metavar="CAMERA_X",
                        help="render one stacked screen with the camera's left edge here (tiles)")
    parser.add_argument("--samples", type=int, default=32, help="EEVEE samples per pixel (default 32)")
    parser.add_argument("--scheme", choices=SCHEMES, default=DEFAULT_SCHEME,
                        help=f"colour scheme (default {DEFAULT_SCHEME})")
    options = parser.parse_args(argv)
    if options.samples < 1:
        parser.error("--samples needs at least 1")
    return options


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    options = parse_options(argv)
    started = time.time()
    grid = load_room(ROOMS_DIR, home_common.ROOM_KEY)
    view = RoomView(float(grid.width), float(grid.height))
    scene = render.reset_scene(options.samples)
    render.set_world(scene, hex_color("#000000"), 0.0)
    home = home_layers.build_home(scene, grid, view, random.Random(SEED), options.preview is not None,
                                  options.scheme)
    if options.preview is not None:
        render_preview(scene, home, options.preview, BUILD_DIR / f"reys_home_{options.scheme}_preview.png")
    else:
        render_room(scene, home, view)
    log.info("Done in %.0f s", time.time() - started)
    return 0


def render_preview(scene: bpy.types.Scene, home: home_common.Home, camera_x: float, path: Path) -> None:
    """All layers in one image, each shifted as its Parallax2D would be for this camera."""
    view_layer = scene.view_layers[0]
    for child in view_layer.layer_collection.children:
        child.exclude = False
    for spec in home_layers.layer_specs(home.scheme):
        render._apply_haze(spec)
        for obj in home.collections[spec.name].all_objects:
            obj.location.x -= camera_x * spec.scroll
    materials.set_mist(-LAYER_FLOORS["mid"], MIST_HEIGHT)
    width, height = home.view.screen
    scene.render.resolution_x, scene.render.resolution_y = round(width * PIXELS_PER_TILE), round(height * PIXELS_PER_TILE)
    camera = scene.camera
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = width
    camera.location = (width / 2.0, render.CAMERA_DEPTH, -height / 2.0)
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGB"
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True, scene=scene.name)
    log.info("Preview: %s", path)


def render_room(scene: bpy.types.Scene, home: home_common.Home, view: RoomView) -> None:
    """Every layer, every sprite and layers.json, into assets/art/reys_home/."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    entries: list[dict[str, object]] = []
    for spec in home_layers.layer_specs(home.scheme):
        log.info("Layer %s", spec.name)
        entry = render.render_layer(scene, spec, view, OUT_DIR, (-LAYER_FLOORS[spec.name], MIST_HEIGHT))
        if entry is not None:
            entries.append(entry)
    sprites: dict[str, dict[str, object]] = {}
    for name, variant in home_sprites.variants().items():
        collection = render.layer_collection(scene, f"sprite_{name}")
        variant.build(home.painter, collection, Vector((0.0, 0.0, 0.0)), random.Random(name))
        sprites[name] = _render_sprite(scene, LayerSpec(f"sprite_{name}", 1.0), variant.box, name)
    for piece in home.pieces:
        sprites[piece.spec.name] = _render_sprite(scene, piece.spec, piece.box, piece.spec.name)
    path = render.write_manifest(OUT_DIR, home_common.ROOM_KEY, view, entries, home.extras.as_manifest(sprites))
    log.info("Wrote %s", path)


def _render_sprite(scene: bpy.types.Scene, spec: LayerSpec, box: home_common.Box, name: str) -> dict[str, object]:
    log.info("Sprite %s", name)
    info = render.render_sprite(scene, spec, box, OUT_DIR / "sprites" / f"{name}.{render.FILE_EXTENSION}")
    return {"file": f"sprites/{name}.{render.FILE_EXTENSION}", **info}


if __name__ == "__main__":
    try:
        code = main()
    except Exception:  # Blender ignores a script's exit code unless it quits itself.
        logging.exception("The build failed")
        code = 1
    sys.stdout.flush()
    if code:
        bpy.ops.wm.quit_blender()
        sys.exit(code)
