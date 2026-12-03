"""Cuts a character's pose sheets into animation frames for Godot.

Run from the project folder with Blender's own Python (it needs no Blender scene):
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 blender/build_character.py --character rey

It reads the sheets from blender/characters/ and writes one PNG per pose and frames.json into
assets/art/characters/<character>/. Then scripts/tools/sprite_builder.gd builds the animations:
    godot --headless --path . --import
    godot --headless --path . --script res://scripts/tools/sprite_builder.gd
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rey_art import raster  # noqa: E402
from rey_art.characters import CHARACTERS, Character  # noqa: E402
from rey_art.raster import Array  # noqa: E402
from rey_art.sprite_sheet import Frames, anchors, cut_sheet, on_canvas, scaled  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
SHEETS_DIR = PROJECT / "blender" / "characters"
ART_DIR = PROJECT / "assets" / "art" / "characters"
MARGIN = 4   # Empty px around the frames.

log = logging.getLogger("build_character")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--character", choices=sorted(CHARACTERS), required=True)
    character = CHARACTERS[parser.parse_args().character]
    frames, alone = build(character)
    write(character, frames, ART_DIR / character.key)
    for name, image in alone:
        raster.save_image(ART_DIR / character.key / f"{name}.png", image)
        log.info("Wrote %s alone (%d x %d)", name, image.shape[1], image.shape[0])


def build(character: Character) -> tuple[Frames, tuple[tuple[str, Array], ...]]:
    """The character's frames on their shared canvas, and its things drawn alone (cropped)."""
    cut = []
    for sheet in character.sheets:
        image = raster.load_image(SHEETS_DIR / sheet.file, channels=3)
        cut.extend(cut_sheet(image, sheet, character.torso))
        log.info("Cut %d poses from %s", len(sheet.poses), sheet.file)
    standing = next((point for pose, _image, point in cut if pose.name == character.standing), None)
    if standing is None:
        raise ValueError(f"{character.key} has no pose {character.standing}")
    scale = character.height / float(standing[2])
    torso_height = float(standing[2] - standing[1])
    named = [(pose.name, scaled(image, scale), (anchor[0] * scale, anchor[1] * scale))
             for (pose, image, _point), anchor in zip(cut, anchors(cut, torso_height)) if not pose.is_alone]
    alone = tuple((pose.name, scaled(image, scale)) for pose, image, _point in cut if pose.is_alone)
    return on_canvas(named, MARGIN), alone


def write(character: Character, frames: Frames, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    names = {name for name, _image in frames.images}
    for name, image in frames.images:
        raster.save_image(folder / f"{name}.png", image)
    animations = []
    for animation in character.animations:
        missing = [pose for pose, _beats in animation.frames if pose not in names]
        if missing:
            raise ValueError(f"{animation.name} uses poses that aren't drawn: {missing}")
        animations.append({"name": animation.name, "fps": animation.fps, "loops": animation.loops,
                           "frames": [[f"{pose}.png", beats] for pose, beats in animation.frames]})
    data = {"canvas": list(frames.size), "feet": list(frames.feet), "animations": animations}
    (folder / "frames.json").write_text(json.dumps(data, indent=1) + "\n")
    log.info("Wrote %d frames (%d x %d) and %d animations to %s", len(frames.images), *frames.size,
             len(animations), folder.relative_to(PROJECT))


if __name__ == "__main__":
    main()
