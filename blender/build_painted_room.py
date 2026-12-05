"""Cuts the painting of a room into moving layers for Godot.

Run from the project folder:
    blender -b --factory-startup --python blender/build_painted_room.py -- --room elderwood_edge

It reads blender/paintings/<room>.png and writes the layers, the moving sprites, the motion maps and
layers.json into assets/art/<room>/, which scripts/tools/room_builder.gd turns into the room.
blender/animate_painted_room.py then builds the same room as an animated Blender scene.
"""
from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import cutting, painted_export, raster  # noqa: E402
from rey_art.grid import load_room  # noqa: E402
from rey_art.layout import RoomView  # noqa: E402
from rey_art.painted_room import PaintedRoom  # noqa: E402
from rey_art.painted_rooms import ROOMS  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
ROOMS_DIR = PROJECT / "docs" / "maps" / "rooms"
PAINTINGS_DIR = PROJECT / "blender" / "paintings"
ART_DIR = PROJECT / "assets" / "art"
SHARED_ROOM = "reys_home"     # Sprites every painted room uses are kept in this room's folder...
SHARED_SPRITES = ("leaf",)    # ...and copied to the others (falling leaves).

log = logging.getLogger("build_painted_room")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--room", choices=sorted(ROOMS), required=True, help="the room to build")
    options = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    build(ROOMS[options.room])


def build(room: PaintedRoom) -> None:
    started = time.time()
    path = PAINTINGS_DIR / f"{room.key}.png"
    painting = raster.load_image(path)
    if (painting.shape[1], painting.shape[0]) != room.size:
        raise ValueError(f"{path} is {painting.shape[1]}x{painting.shape[0]}, expected {room.size}")
    grid = load_room(ROOMS_DIR, room.key)
    masks = cutting.find_masks(painting, room)
    log.info("Cutting the painting (about two minutes)...")
    layers = cutting.cut(painting, masks, room)
    difference = np.abs(cutting.recomposed(layers) - painting)
    log.info("Put back together, the layers differ from the painting by %.2f%% on average", difference.mean() * 100.0)
    folder = ART_DIR / room.key
    view = RoomView(float(grid.width), float(grid.height))
    manifest = painted_export.export(layers, room, view, folder, _shared_sprites(folder))
    manifest_path = folder / "layers.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    log.info("Wrote %s in %.0f s", manifest_path, time.time() - started)


def _shared_sprites(folder: Path) -> dict[str, dict[str, object]]:
    source = ART_DIR / SHARED_ROOM
    sprites = json.loads((source / "layers.json").read_text(encoding="utf-8"))["sprites"]
    missing = [name for name in SHARED_SPRITES if name not in sprites]
    if missing:
        raise FileNotFoundError(f"{source / 'layers.json'} does not list the sprites {', '.join(missing)}")
    found = {name: sprites[name] for name in SHARED_SPRITES}
    for sprite in found.values():
        target = folder / str(sprite["file"])
        if folder != source:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / str(sprite["file"]), target)
    return found


if __name__ == "__main__":
    try:
        main()
    except Exception:  # Blender ignores a script's exit code unless it quits itself.
        logging.exception("The build failed")
        sys.exit(1)
