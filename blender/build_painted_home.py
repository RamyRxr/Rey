"""Cuts the painting of Rey's Home (room 1) into moving layers for Godot.

Run from the project folder:
    blender -b --factory-startup --python blender/build_painted_home.py

It reads blender/paintings/reys_home.png and writes the layers, the moving sprites, the motion maps
and layers.json into assets/art/reys_home/, which scripts/tools/room_builder.gd turns into the room.
blender/animate_painted_home.py then builds the same room as an animated Blender scene.
"""
from __future__ import annotations

import json
import logging
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import cutting, painted_export, painted_home, raster  # noqa: E402
from rey_art.grid import load_room  # noqa: E402
from rey_art.layout import RoomView  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
ROOMS_DIR = PROJECT / "docs" / "maps" / "rooms"
PAINTING = PROJECT / "blender" / "paintings" / "reys_home.png"
OUT_DIR = PROJECT / "assets" / "art" / painted_home.ROOM_KEY
KEPT_SPRITES = ("leaf",)  # Made by the first version of the room and still used (falling leaves).

log = logging.getLogger("build_painted_home")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    started = time.time()
    painting = raster.load_image(PAINTING)
    if (painting.shape[1], painting.shape[0]) != painted_home.PAINTING_SIZE:
        raise ValueError(f"{PAINTING} is {painting.shape[1]}x{painting.shape[0]}, expected {painted_home.PAINTING_SIZE}")
    grid = load_room(ROOMS_DIR, painted_home.ROOM_KEY)
    masks = cutting.find_masks(painting)
    log.info("Cutting the painting (about two minutes)...")
    layers = cutting.cut(painting, masks)
    difference = np.abs(cutting.recomposed(layers) - painting)
    log.info("Put back together, the layers differ from the painting by %.2f%% on average", difference.mean() * 100.0)
    manifest = painted_export.export(layers, RoomView(float(grid.width), float(grid.height)), OUT_DIR,
                                     _kept_sprites())
    path = OUT_DIR / "layers.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    log.info("Wrote %s in %.0f s", path, time.time() - started)


def _kept_sprites() -> dict[str, dict[str, object]]:
    path = OUT_DIR / "layers.json"
    sprites = json.loads(path.read_text(encoding="utf-8")).get("sprites", {}) if path.exists() else {}
    missing = [name for name in KEPT_SPRITES if name not in sprites]
    if missing:
        raise FileNotFoundError(f"{path} does not list the sprites {', '.join(missing)}")
    return {name: sprites[name] for name in KEPT_SPRITES}


if __name__ == "__main__":
    try:
        main()
    except Exception:  # Blender ignores a script's exit code unless it quits itself.
        logging.exception("The build failed")
        sys.exit(1)
