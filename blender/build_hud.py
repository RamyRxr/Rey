"""Cuts the HUD's pieces out of its pictures for Godot.

Run from the project folder with Blender's own Python (it needs no Blender scene):
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 blender/build_hud.py

It reads the pictures from assets/ (01_charge_circle.png and 02_health_daggers.png, which stay out of
git) and writes one PNG per piece into assets/art/ui/ (rey_art/hud.py lists them). scenes/ui/hud.gd
draws them at 1 / DETAIL of their size. Then import them:
    godot --headless --path . --import
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import raster  # noqa: E402
from rey_art.hud import GROUPS, build_group  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
PICTURES_DIR = PROJECT / "assets"
UI_DIR = PROJECT / "assets" / "art" / "ui"

log = logging.getLogger("build_hud")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for group in GROUPS:
        picture = raster.load_image(PICTURES_DIR / group.picture, channels=3)
        for name, image in build_group(group, picture):
            raster.save_image(UI_DIR / f"{name}.png", image)
            log.info("Wrote %s (%d x %d)", name, image.shape[1], image.shape[0])


if __name__ == "__main__":
    main()
