"""Draws the game's title and the menus' small dagger for Godot (rey_art/title.py says how).

Run from the project folder with Blender's own Python (it needs no Blender scene and no pictures):
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 blender/build_title.py

It writes assets/art/ui/title.png and menu_dagger.png at twice their size in the game, like the HUD's
pieces. Then import them:
    godot --headless --path . --import
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import raster, title  # noqa: E402
from rey_art.hud import DETAIL  # noqa: E402

UI_DIR = Path(__file__).resolve().parents[1] / "assets" / "art" / "ui"
TITLE_SCALE = 2.0     # px in the game to a unit of the title: its big letters are 200 px high.
MARKER_SCALE = 0.8    # px in the game to a unit of the small dagger.

log = logging.getLogger("build_title")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    pictures = {"title": title.draw_title(TITLE_SCALE * DETAIL), "menu_dagger": title.draw_marker(MARKER_SCALE * DETAIL)}
    for name, image in pictures.items():
        raster.save_image(UI_DIR / f"{name}.png", image)
        log.info("Wrote %s (%d x %d)", name, image.shape[1], image.shape[0])


if __name__ == "__main__":
    main()
